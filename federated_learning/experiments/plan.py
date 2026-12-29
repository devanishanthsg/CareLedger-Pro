"""Public proposal only. No grant or data access during plan construction."""
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from ..experiment_authorization import PROFILE, STEPS, LIMITS, require
from ..local_training_config import Policy
from ..model_artifacts import _canonical
from ..partitioning import SITES
from ..training_population_allocation import _metadata, SCENARIOS

PROJECT = Path(__file__).resolve().parents[2]
PROPOSAL = PROJECT / "docs/m11/heart-pilot-plan.json"
CAPS = dict(LIMITS, visits=3240, prediction_visits=559)
FILES = ("federated_learning", "machine_learning", "experiments")


def digest(data):
    return sha256(data).hexdigest()


def proposal(*, historical_sources=None):
    frozen, names = _metadata()
    study = frozen["studies"]["heart"]
    release = json.loads((PROJECT / "docs/m01/heart-disease-acquisition-manifest.json").read_bytes())
    policy = Policy.reference(PROFILE)
    require(release["artifact_id"] == "H-cleveland-20261227" and
            release["sha256"].lower() == frozen["source_sha256"]["heart"])
    require(names["heart"][0] == PROFILE and
            [study["partitions"][k]["records"] for k in ("training", "validation", "testing")]
            == [216, 43, 44])
    # Fixed files and sorted relative names. Never include receipts or local paths.
    sources = {p.relative_to(PROJECT).as_posix(): digest(p.read_bytes())
               for area in FILES for p in (PROJECT / area).rglob("*.py")}
    return _canonical(dict(
        schema="m11-cleveland-pilot-v1", experiment="m11-heart-pilot-once",
        population="genuine", study="UCI processed Cleveland", release=release["artifact_id"],
        source_sha256=frozen["source_sha256"], assignment=study["assignment_sha256"],
        partition_manifest=digest((PROJECT / "docs/m02/partition-manifest.json").read_bytes()),
        eligibility=frozen["eligibility"], split=frozen["version"], split_seed=frozen["seed"],
        training=216, validation=43, excluded_testing=44, grouping="predictor-pattern",
        model="binary-logistic-sgd", policy=asdict(policy), policy_id=policy.fingerprint,
        width=6, inputs=["age", "cp", "trestbps"], features="float32", parameters="float64",
        initialization="canonical-zero", threshold="0.5", primary="average_precision",
        allocation_seed=7101, scenarios=dict(zip(SCENARIOS, ((10, 10, 10), (15, 9, 6)))),
        denominator=30, share_gap="0.02", prevalence_gap="0.03", both_classes=True,
        sites=SITES, rounds=3, arms=["central", "local", "federated"], limits=CAPS,
        schedule_sha256=digest(_canonical([
            dict(asdict(s), visits=(216 if s.arm == "central" else "verified-site-count")
                 if s.action == "fit" else 0) for s in STEPS])),
        order="one shared pooled reference then local sites and federation per scenario",
        site_counts="verified M07 only",
        access=dict(multi_study_provenance_only=1, training_stream=1, validation_stream=1,
                    test_stream=0, m07_aggregate_read=1, allocations=2, rechecks=2,
                    full_hash_passes=7, heart_only_hash_passes=4),
        resources=dict(seconds=1800, threads=1, peak=2**30, temporary=10000000,
                       retained=2**20, target=3000000000, hard=4000000000, free=2**30),
        retention="private 6 local + 1 pooled + two federated histories v0-3, plan, receipt, ledger, aggregate metrics, resources and provenance until M12 review",
        disclosure="no public results without review", implementation_sha256=historical_sources if historical_sources is not None else sources))


def verified_plan():
    raw = proposal()
    require(PROPOSAL.read_bytes() == raw + b"\n")
    return raw
