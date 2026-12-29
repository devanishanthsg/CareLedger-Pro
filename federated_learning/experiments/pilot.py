"""Private Stage C orchestration. No automatic execution or approval."""
from collections import Counter
from dataclasses import replace
from time import monotonic, process_time

from threadpoolctl import threadpool_limits

from experiments.comparative_runner import (admission, aggregation,
                                           verify_candidate, build_manifest, wire)
from experiments.synthetic_integration import _peak
from ..experiment_authorization import PROFILE, SITES, require
from ..model_artifacts import Lineage, initial_record, _canonical
from ..model_registry import Registry
from .accounting import Journal
from .plan import SCENARIOS, verified_plan, digest
from .provider import HeartProvider
from .storage import authorize, _acl


def _publish(ticket, registry, parent, results, counts):
    step = ticket.claim("publish", ("federated",))
    expected = tuple(admission.Expected(
        ticket.book.operation(replace(step, site=site), parent.artifact.payload), n)
        for site, n in zip(SITES, counts, strict=True))
    ctx = admission.Context(expected, partial=False, quorum=3)
    rows = tuple(admission.Contribution(r, "completed", "full", 1, r.visits) for r in results)
    snapshot = admission.admit(ctx, rows)
    require(snapshot.total == ticket.book.training)
    ticket.charge("primary")
    model = aggregation.aggregate(ctx, rows, snapshot=snapshot)
    ticket.done()
    ticket.charge("verify")
    require(verify_candidate(model, ctx, rows, snapshot=snapshot) is True)
    ticket.done()
    ticket.charge("manifest")
    manifest = build_manifest(model, ctx, rows, lineage=parent.lineage)
    ticket.done()
    ticket.charge("accept")
    ticket.book.access.check(131072)
    result = registry.publish("round-" + str(step.round), model, ctx, rows, manifest=manifest)
    require(result.version == step.round and result.parent_sha256 == parent.fingerprint)
    ticket.done()
    return result


def _reuse(provider, initial):
    # One immutable, source-ordered training/validation context shared across scenarios.
    return (provider.access.plan_id, provider.reference_identity(), initial.fingerprint)


def _execute(provider, book, counts):
    access = book.access
    feature = book.policy.feature if book.policy else PROFILE
    seed = book.policy.expanded_seed if book.policy else None
    initial = initial_record(Lineage(book.prefix+"reference", "iid-proxy", feature, seed)).artifact
    common = _reuse(provider, initial)
    pooled = initial.state()
    local, scores, stores, updates = {}, {}, {}, []
    elapsed = Counter()
    uploads = downloads = 0
    for s in book.steps:
        start = monotonic()
        key = s.scenario, s.site
        with book.reserve(s) as ticket:
            require(common == _reuse(provider, initial))
            if s.action == "score":
                if s.arm == "central":
                    state = pooled
                    access.save("central", wire.dumps(state))
                elif s.arm == "local":
                    state = wire.loads(local[key], pooled.spec)
                    index = SCENARIOS.index(s.scenario)*3 + SITES.index(s.site)
                    access.save(f"local-{index}", local.pop(key))
                else:
                    state = parent.artifact.state()
                label = f"{s.arm}/{s.scenario}/{s.site}/{s.round}"
                scores[label] = provider.score(ticket, state)
            elif s.arm == "central":
                pooled = provider.central(ticket, pooled)
            elif s.arm == "local":
                payload = initial.payload if s.round == 1 else local[key]
                local[key] = wire.dumps(provider.hospital(ticket, payload).state)
            elif s.action == "zero":
                ticket.claim("zero", ("federated",))
                access.check(131072)
                line = Lineage(book.prefix+"federated-"+s.scenario, s.scenario, feature, seed)
                root = access.root / s.scenario
                root.mkdir()
                _acl(root)
                registry = stores[s.scenario] = Registry(root, line)
                parent = registry.initialize(initial_record(line))
            elif s.action == "fit":
                parent = registry.get(lineage_id=line.lineage_id, feature=feature)
                payload = parent.artifact.payload
                op = book.operation(s, payload)
                require(wire.dumps(registry.distribute(op, trusted=replace(op))) == payload)
                result = provider.hospital(ticket, payload)
                updates.append(result)
                uploads += len(wire.dumps(result.state))
                downloads += len(payload)
                del result
            else:
                parent = _publish(ticket, registry, parent, updates, counts[s.scenario])
                updates.clear()
        elapsed[s.arm + "-" + s.action] += monotonic() - start
    book.verify()
    require(len(stores) == 2 and all(len(store.recover()) == 4 for store in stores.values()))
    require(not local and not updates and len(scores) == 13 and book.nested == 24
            and book.index == 60 and book.state == "complete")
    return dict(validation=scores, phases=elapsed, uploads=uploads, downloads=downloads,
                completed=book.index, nested_charges=book.nested)


def run(confirmation=None):
    """Requires a separately provisioned, protected plan-specific decision."""
    cpu = process_time()
    access = authorize(confirmation)
    provider = HeartProvider(access)
    try:
        with threadpool_limits(limits=1):
            counts = provider.prepare()
            book = Journal(access, counts)
            report = _execute(provider, book, counts)
            require(access.plan_id == digest(verified_plan()))
            report.update(plan=access.plan_id, preparation=provider.timings,
                          seconds=monotonic()-access.start, cpu=process_time()-cpu,
                          peak_bytes=_peak(), storage_checkpoint=access.peak_disk)
            access.save("results", _canonical(report))
            access.check()
    finally:
        provider.close()
