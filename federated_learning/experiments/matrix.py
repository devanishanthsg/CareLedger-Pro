"""Public, deterministic proposals. No source session or decision on import."""
from collections import Counter
from dataclasses import asdict
import json
from subprocess import check_output

from ..experiment_authorization import STEPS, LIMITS, require
from ..local_training_config import Policy, carrier
from ..model_artifacts import _canonical
from ..training_population_allocation import _metadata, SCENARIOS
from .plan import PROJECT, FILES, PROPOSAL, digest, proposal

DOCS = PROJECT / "docs/m11"
REV = "46300c55771b1dc81da3b1be0e8f76e70a17a118"
PILOT = "dd5dba1c14dbc0a4a98dbcf50d7491b32d6cb4faa54d6585ae2e265788a54b03"
BATCHES = {"C1": ("heart", (123, 2026)), "C2": ("readmission", (42,)),
           "C3": ("diabetes", (42,)), "C4": ("readmission", (123, 2026)),
           "C5": ("diabetes", (123, 2026))}
RELEASE = {"heart": "H-cleveland-20261227", "diabetes": "D-v1-012",
           "readmission": "R-296-zip/R1/R2"}
SIZES = {"heart": (216, 43, 44, 216), "diabetes": (177891, 35579, 35579, 159743),
         "readmission": (64786, 12957, 12959, 46425)}


def historical():
    def git(*args, data=None):
        return check_output(["git", "--no-replace-objects", *args], input=data, cwd=PROJECT)
    raw = git("show", REV + ":docs/m11/heart-pilot-plan.json")
    require(raw == PROPOSAL.read_bytes() and digest(raw[:-1]) == PILOT)
    files = json.loads(raw)["implementation_sha256"]
    require(len(files) == 59)
    blobs = git("cat-file", "--batch", data="".join(REV + ":" + k + "\n" for k in files).encode())
    for expected in files.values():
        header, blobs = blobs.split(b"\n", 1)
        size = int(header.split()[-1])
        require(digest(blobs[:size]) == expected)
        blobs = blobs[size+1:]
    require(not blobs and proposal(historical_sources=files) + b"\n" == raw)
    return raw[:-1]


def sources():
    return _canonical({p.relative_to(PROJECT).as_posix(): digest(p.read_bytes())
                       for area in FILES for p in (PROJECT / area).rglob("*.py")})


def limits(task):
    n, v, *_ = SIZES[task]
    return dict(LIMITS, visits=15*n, prediction_visits=13*v)


def access_limits(task):
    grouped = int(task == "readmission")
    c = Counter(replay=1, full=7+grouped, selected=4, mapping=1+2*grouped,
                mapping_hash=7+5*grouped, training=1, validation=1, grouped=grouped,
                diabetes=1, heart=1, readmission=2, history=1, allocate=2, recheck=2,
                transform=sum(SIZES[task][:2]))
    c[task] += 2
    return dict(c)


def plan(batch):
    task, seeds = BATCHES[batch]
    frozen, names = _metadata()
    study = frozen["studies"][task]
    parts = study["partitions"]
    require(tuple(parts[k]["records"] for k in ("training", "validation", "testing"))
            + (parts["training"]["groups"],) == SIZES[task])
    feature = names[task][0]
    spec, _ = carrier(Policy.expanded(feature, seeds[0]))
    schedule = [dict(asdict(s), seed="current", visits="pooled" if s.arm == "central"
                     else "verified-site") if s.action == "fit" else dict(asdict(s), seed="current")
                for s in STEPS]
    return _canonical(dict(
        schema="m11-expanded-v1", batch=batch, namespace="expanded/"+batch,
        qualification={"C4": "C2", "C5": "C3"}.get(batch), task=task, release=RELEASE[task],
        sources=frozen["source_sha256"], assignment=study["assignment_sha256"],
        software={k: frozen[k] for k in ("python","packages")},
        registry=digest((PROJECT/"docs/m03/feature-registry.json").read_bytes()),
        partition=digest((PROJECT/"docs/m02/partition-manifest.json").read_bytes()),
        eligibility=frozen["eligibility"], split=frozen["version"], split_seed=42,
        sizes=SIZES[task], profile=feature, width=spec.dimension, inputs=spec.inputs,
        dtype="float32", parameters="float64", loss="log_loss", threshold=0.5,
        initialization="zero", seeds=seeds,
        policies=[asdict(Policy.expanded(feature, seed)) for seed in seeds],
        carriers=[asdict(carrier(Policy.expanded(feature, seed))[1]) for seed in seeds],
        scenarios=dict(zip(SCENARIOS, ((10,10,10),(15,9,6)))), denominator=30,
        allocation_seed=7101, share_gap=0.02, prevalence_gap=0.03, both_classes=True,
        access=access_limits(task), per_seed=limits(task), reservations=60, nested=24,
        batch_limits={key: value*len(seeds) for key,value in limits(task).items()},
        batch_reservations=60*len(seeds), batch_nested=24*len(seeds),
        seed_sessions=["m11-"+batch.lower()+"-"+str(seed) for seed in seeds],
        communication=dict(uploads_per_seed=18, downloads_per_seed=18, network_measured=False),
        schedule=digest(_canonical(schedule)), implementation=digest(sources()),
        protocol=digest((DOCS/"research-protocol.md").read_bytes()),
        evaluation=digest((DOCS/"evaluation-protocol.md").read_bytes()),
        primary="average_precision", partition_scored="validation", rounds=3,
        resources=json.loads(PROPOSAL.read_bytes())["resources"],
        retention="private per seed: 6 local, 1 pooled, 2 histories v0-3, aggregate metrics, controls",
        disclosure="engineering only; metrics restricted pending review"))


def verified(batch, confirmation):
    require(type(batch) is str and batch in BATCHES and type(confirmation) is str)
    raw = plan(batch)
    require(digest(raw) == confirmation and
            (DOCS/"plans"/(batch+".json")).read_bytes() == raw+b"\n" and
            (DOCS/"plans"/"implementation.json").read_bytes() == sources()+b"\n")
    return raw
