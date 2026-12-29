"""Fixed synthetic comparison. Only the trusted provider handles input arrays."""
from dataclasses import replace
from hashlib import sha256
from time import monotonic

import numpy as np
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from machine_learning.evaluation.binary_metrics import evaluate
from machine_learning.models import serialization as wire
from machine_learning.models.logistic import epoch_order, probabilities
from machine_learning.models.state import State
from federated_learning import admission, aggregation, local_training
from federated_learning.candidate_verification import verify_candidate
from federated_learning.contribution_manifest import build_manifest
from federated_learning.experiment_authorization import COUNTS, PROFILE, SITES, STEPS, check, require
from federated_learning.hospital_client import HospitalClient
from federated_learning.local_training_config import Policy, carrier
from federated_learning.model_artifacts import Lineage, initial_record
from federated_learning.model_registry import Registry
from federated_learning.training_identity import Operation


def _grid(start, count):
    i = np.arange(start, start + count)
    x = ((i[:, None] * np.arange(1, 7) % 17 - 8) / 16).astype(np.float32)
    x[:, 0] = i / 72
    y = (i % 2).astype(np.uint8)
    x[:, 1] += (2 * y.astype(float) - 1) * 0.2
    return x, y


def _site_range(step):
    sizes = COUNTS[step.scenario]
    index = SITES.index(step.site)
    require(sizes[index] == step.visits)
    return sum(sizes[:index]), sizes[index]


def _operation(step, payload):
    return Operation(session="m11-" + step.arm + "-" + step.scenario, site=step.site,
                     scenario=step.scenario, policy=Policy.reference(PROFILE),
                     round_number=step.round, parent_version=step.round - 1,
                     parent_sha256=sha256(payload).hexdigest())


class SyntheticProvider:
    def __init__(self):
        # Each round has two independent synthetic uses per site/scenario.
        self.round_caps = {i: local_training.Budget() for i in range(1, 4)}

    def hospital(self, token, payload):
        step = token.claim("fit", ("local", "federated"))
        trusted = _operation(step, payload)
        spec, _ = carrier(trusted.policy)
        client = HospitalClient(step.site)
        try:
            x, y = _grid(*_site_range(step))
            scope = client._prepare(step.scenario, spec, step.visits, x, y, population="synthetic")
            check(token.ledger.plan, token.ledger.grant)
            result = local_training.train_local(
                client, scope, payload, replace(trusted), trusted=trusted, synthetic=True,
                deadline=token.ledger.grant.deadline, budget=self.round_caps[step.round])
            require(result.visits == step.visits and result.operation == trusted)
            return result
        finally:
            client.close()

    def central(self, token, parent):
        step = token.claim("fit", ("central",))
        x, y = _grid(0, 60)
        require(step.visits == len(y))
        order = epoch_order(parent.config, step.round - 1, len(y))
        w, b = parent.extract()
        model = SGDClassifier(**parent.config.settings())
        with threadpool_limits(limits=1):
            check(token.ledger.plan, token.ledger.grant)
            model.fit(x[order].astype(np.float64), y[order], coef_init=w, intercept_init=b)
        require(model.n_iter_ == 1 and model.t_ == 61 and np.array_equal(model.classes_, [0, 1]))
        return State(parent.spec, parent.config, model.coef_, model.intercept_)

    def score(self, token, state, *, partition="validation"):
        require(partition == "validation")
        token.claim("score", ("central", "local", "federated"))
        x, y = _grid(60, 12)
        return evaluate(y, probabilities(state.spec, state, x)[:, 1], 0.5)


def _publish(token, registry, parent, results):
    step = token.claim("publish", ("federated",))
    roster = tuple(admission.Expected(
        _operation(replace(step, site=site), parent.artifact.payload), n)
        for site, n in zip(SITES, COUNTS[step.scenario], strict=True))
    ctx = admission.Context(roster, partial=False, quorum=3)
    rows = tuple(admission.Contribution(item, "completed", "full", 1, item.visits)
                 for item in results)
    snapshot = admission.admit(ctx, rows)
    model = aggregation.aggregate(ctx, rows, snapshot=snapshot)
    require(verify_candidate(model, ctx, rows, snapshot=snapshot) is True)
    manifest = build_manifest(model, ctx, rows, lineage=parent.lineage)
    successor = registry.publish("round-" + str(step.round), model, ctx, rows, manifest=manifest)
    require(successor.version == step.round and successor.parent_sha256 == parent.fingerprint)
    return successor


def _run(ledger, monitor):
    provider = SyntheticProvider()
    initial = initial_record(Lineage("m11-reference", "iid-proxy", PROFILE)).artifact
    pooled = initial.state()
    scores, histories, sizes = {}, {}, []
    registries, pending = {}, []
    for step in STEPS:
        key = (step.scenario, step.site)
        label = "/".join((step.arm, step.scenario, step.site, str(step.round)))
        phase = step.arm + "-" + step.action
        start = monotonic()
        monitor.check()
        with ledger.reserve(step) as token:
            if step.action == "score":
                if step.arm == "central":
                    state = pooled
                elif step.arm == "local":
                    state = wire.loads(histories[key][-1], pooled.spec)
                else:
                    state = parent.artifact.state()
                scores[label] = provider.score(token, state)
            elif step.arm == "central":
                pooled = provider.central(token, pooled)
            elif step.arm == "local":
                history = histories.setdefault(key, [initial.payload])
                require(len(history) == step.round)
                result = provider.hospital(token, history[-1])
                history.append(wire.dumps(result.state))
            elif step.action == "zero":
                token.claim("zero", ("federated",))
                line = Lineage("m11-federated-" + step.scenario, step.scenario, PROFILE)
                root = ledger.root / step.scenario
                root.mkdir()
                registry = registries[step.scenario] = Registry(root, line)
                parent = registry.initialize(initial_record(line))
            elif step.action == "fit":
                parent = registry.get(lineage_id=line.lineage_id, feature=PROFILE)
                payload = parent.artifact.payload
                op = _operation(step, payload)
                require(wire.dumps(registry.distribute(op, trusted=replace(op))) == payload)
                result = provider.hospital(token, payload)
                pending.append(result)
                sizes.append([len(payload), len(wire.dumps(result.state))])
            else:
                parent = _publish(token, registry, parent, pending)
                pending.clear()
        monitor.record(phase, monotonic() - start)
    require(all(len(store.recover()) == 4 for store in registries.values()))
    require(len(histories) == 6 and all(len(h) == 4 for h in histories.values()))
    require(all((cap.completed, cap.visits) == (12, 240)
                for cap in provider.round_caps.values()))
    require(len(scores) == 13 and len(sizes) == 18 and not any(ledger.snapshot()["remaining"].values()))
    return dict(validation=scores, payload_pairs_bytes=sizes,
                download_bytes=sum(a for a, b in sizes), upload_bytes=sum(b for a, b in sizes))
