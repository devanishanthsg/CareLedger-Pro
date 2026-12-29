"""Read-only closure checks. No experiment imports, fitting or aggregation."""
from dataclasses import fields
from hashlib import sha256
from inspect import signature
import json
from pathlib import Path
from unittest import TestCase

from federated_learning.aggregation import Candidate
from federated_learning.candidate_verification import verify_candidate
from federated_learning.local_training_config import Policy, carrier
from machine_learning.models import serialization, state


PROFILES = {
    "diabetes-expanded-v2": (20, 798),
    "heart-minimal-v1": (6, 524),
    "heart-expanded-v2": (18, 754),
    "readmission-minimal-v1": (13, 670),
    "readmission-expanded-v2": (25, 899),
}


class Closure(TestCase):
    def test_handover_surface(self):
        self.assertEqual(tuple(f.name for f in fields(Candidate)), (
            "policy", "session", "scenario", "round_number", "parent_version",
            "parent_sha256", "sites", "total", "weights", "payload", "fingerprint",
            "aggregation_policy", "verified"))
        self.assertEqual(str(signature(verify_candidate)),
                         "(candidate, trusted, original, *, snapshot=None)")
        self.assertEqual(serialization.LIMIT, 16384)
        for feature, (width, _) in PROFILES.items():
            spec, _ = carrier(Policy.reference(feature))
            info = state.identity(spec)
            self.assertEqual((info["architecture"], info["dimension"], info["dtype"],
                              info["classes"], info["revision"]),
                             ("binary-logistic", width, "float64", [0, 1], 1))

    def test_retained_matrix(self):
        path = Path(__file__).resolve().parents[1] / "docs/m09/synthetic-verification-results.json"
        data = path.read_bytes()
        self.assertEqual(sha256(data).hexdigest(),
                         "7f4fabf2f4beef008eaddb0ca366fed31a2682027acb65390d29777533660942")
        evidence = json.loads(data)
        self.assertEqual(evidence["policy"], "m09-full-sample-v1")
        cases = {"A": [20, 20, 20], "B": [50, 30, 20], "C": [25, 10, 25], "D": [80, 10, 20]}
        rows = evidence["records"]
        self.assertEqual(len(rows), 20)
        self.assertEqual({(r["profile"], r["case"]) for r in rows},
                         {(p, c) for p in PROFILES for c in cases})
        for r in rows:
            case = r["case"]
            counts = cases[case]
            partial = case in "CD"
            accepted = counts[::2] if partial else counts
            self.assertEqual(r["scenario"], "iid-proxy" if case in "AC" else "quantity-skew")
            self.assertEqual(r["sites"], ["sim-a", "sim-c"] if partial else ["sim-a", "sim-b", "sim-c"])
            self.assertEqual(r["expected_counts"], counts)
            self.assertEqual(r["accepted_counts"], accepted)
            self.assertEqual(r["total"], sum(accepted))
            self.assertEqual(r["weights"], [n / sum(accepted) for n in accepted])
            self.assertEqual(r["payload_bytes"], PROFILES[r["profile"]][1])
            self.assertRegex(r["synthetic_state_sha256"], r"^[a-f0-9]{64}$")
            for flag in ("identical", "reference_match", "verified_both"):
                self.assertIs(r[flag], True)
            for key in ("primary_s", "verification_s"):
                self.assertEqual(len(r[key]), 2)
                self.assertTrue(all(t > 0 for t in r[key]))
            self.assertGreater(r["reference_s"], 0)
        for key in ("primary_s", "verification_s"):
            self.assertAlmostEqual(sum(sum(r[key]) for r in rows), evidence[key], places=12)
        self.assertAlmostEqual(sum(r["reference_s"] for r in rows), evidence["reference_s"], places=12)
        for key in ("primary_calls", "verification_calls", "recomputations"):
            self.assertEqual(evidence[key], 2 * len(rows))
        self.assertEqual(evidence["reference_batches"], len(rows))
        self.assertEqual(evidence["reproducible_pairs"], sum(r["identical"] for r in rows))
        self.assertEqual(sum(len(r["primary_s"]) * r["payload_bytes"] for r in rows), 29160)
