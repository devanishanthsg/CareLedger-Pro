"""M12 proposals only. No grants, source sessions or model access on import."""
from dataclasses import asdict
import json
from pathlib import Path

from federated_learning.experiment_authorization import require, SITES
from federated_learning.experiments import matrix as m, storage as st
from machine_learning.models import serialization as wire

ROOT = st.BASE.parent / "m12"
INVENTORY = st.BASE / "reconciliation" / "inventory.json"
STUDIES = {"E1": "heart", "E2": "readmission", "E3": "diabetes"}
encode, digest = st._canonical, m.digest
DOCS = ("evaluation-protocol", "historical-exposure-review", "evaluation-matrix")


def access(task, n):
    mapping = int(task == "readmission")
    counts = dict(replay=1, full=5, selected=2, mapping=1+mapping, mapping_hash=5+2*mapping,
                  diabetes=1, heart=1, readmission=2, testing=1, transform=n,
                  training=0, validation=0, grouped=0)
    counts[task] += 1
    return counts


def roles():
    for seed in (42, 123, 2026):
        yield seed, "central", "shared", "pool"
        for scenario in m.SCENARIOS:
            for site in SITES:
                yield seed, "local", scenario, site
            yield seed, "federated", scenario, "global"


def role(row):
    return tuple(row[k] for k in ("seed", "arm", "scenario", "scope"))


def load(plan, index, row, raw):
    task = plan["task"]
    require(0 <= index < 27 and row == plan["models"][index])
    require(role(row) == tuple(roles())[index] and row["task"] == task
            and row["version"] == row["passes"] == 3 and row["threshold"] == .5
            and row["profile"] == plan["profile"] and row["assignment"] == plan["assignment"]
            and digest(raw) == row["sha256"])
    pilot = task == "heart" and row["seed"] == 42
    policy = (m.Policy.reference(row["profile"]) if pilot else
              m.Policy.expanded(row["profile"], row["seed"]))
    spec, cfg = m.carrier(policy)
    require(row["policy"] == policy.fingerprint and cfg.seed == row["seed"]
            and row["implementation"] == (m.REV if pilot else "1ded658ec41e7df064a2b34e29b346fe35b8894c")
            and encode(asdict(cfg)) == encode(row["config"]) and cfg.threshold == .5
            and spec.task == task and spec.dimension == plan["width"])
    state = wire.loads(raw, spec)
    require(state.config == cfg and wire.dumps(state) == raw)
    return state


def artifact(row):
    ref = Path(row["reference"])
    require(not ref.anchor and ".." not in ref.parts and ":" not in str(ref))
    path = st.BASE / ref
    st._acl(path)
    return st._read(path)


def private(path):
    st._acl(path)
    require(path.is_file() and path.stat().st_size <= 131072 and path.stat().st_nlink == 1)
    return path.read_bytes()


def propose(batch):
    task = STUDIES[batch]
    st._acl(st.BASE)
    inventory = private(INVENTORY)
    entries = json.loads(inventory)["models"]
    require(len(entries) == len({x["reference"] for x in entries}) == 81)
    selected = {role(x): x for x in entries if x["task"] == task}
    require(set(selected) == set(roles()))
    frozen, names = m._metadata()
    require(frozen["folds"]["testing"] == [0] and frozen["seed"] == 42
            and frozen["version"] == "M02-05.1" and frozen["eligibility"] == "M02-04.1")
    study = frozen["studies"][task]
    pop = study["partitions"]["testing"]
    n = pop["records"]
    require(n == m.SIZES[task][2])
    files = [m.PROJECT / "docs/m12" / (name+".md") for name in DOCS]
    files.extend((m.PROJECT / "model_evaluation").glob("*.py"))
    files.extend(m.PROJECT / "docs" / p for p in
                 ("m02/partition-manifest.json", "m03/feature-registry.json"))
    bindings = {p.relative_to(m.PROJECT).as_posix(): digest(p.read_bytes()) for p in files}
    historical = m.sources()
    require(digest(historical) == "a04254ac43abf4fbca710b730cfd1035e0876300b3268821efbd283c3b89e627")
    return dict(schema="m12-plan-v1", batch=batch, task=task, profile=names[task][0],
                width={"heart": 6, "diabetes": 20, "readmission": 13}[task],
                population=pop, assignment=study["assignment_sha256"], fold=0,
                sources=frozen["source_sha256"], inventory=digest(inventory),
                implementation=bindings, historical=digest(historical),
                models=[selected[k] for k in roles()], threshold=.5, positive=1,
                metrics="M11 binary_metrics.evaluate v1", access=access(task, n),
                evaluations=27, visits=n*27, fits=0, aggregations=0,
                retention="operator-only aggregate v1", seconds=1800, memory=2**30,
                threads=1, temporary=10000000, evidence=2**20,
                project_target=3000000000, hard=4000000000, free=2**30)


def verified(batch, confirmation):
    plan = propose(batch)
    raw = encode(plan)
    require(digest(raw) == confirmation and private(ROOT / (batch+".plan")) == raw)
    return plan
