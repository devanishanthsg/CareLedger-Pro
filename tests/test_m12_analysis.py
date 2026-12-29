"""Only synthetic aggregate inputs."""
import ast
import inspect
import unittest

from model_evaluation import analysis as a


def score(n):
    # One true positive, one false positive, no false negatives.
    sp = (n-2)/(n-1)
    return dict(confusion=[[n-2, 1], [0, 1]], predicted_counts=[n-2, 2], undefined={},
                metrics=dict(accuracy=(n-1)/n, precision=.5, recall=1., specificity=sp,
                             f1=2/3, balanced_accuracy=(1+sp)/2, average_precision=.5,
                             roc_auc=.5, brier=.25, trapezoidal_pr_auc=.5))


def fixture():
    parts = dict(validation=dict(records=43, positive=1), testing=dict(records=44, positive=1))
    plan = dict(task="heart", profile="heart-minimal-v1", width=6, threshold=.5, positive=1,
                fold=0, population=parts["testing"], assignment="split", models=[], metrics="fixture")
    sessions, results = {}, []
    for seed in a.SEEDS:
        sessions["heart", seed] = dict(plan=str(seed), scores={})
        for arm, scenario, site in a.roles():
            common = dict(seed=seed, arm=arm, scenario=scenario, scope=site, version=3)
            plan["models"].append(dict(common, task="heart", plan=str(seed), profile=plan["profile"],
                                       threshold=.5, assignment="split", validation=43))
            sessions["heart", seed]["scores"][f"{arm}/{scenario}/{site}/3"] = score(43)
            record = score(44)
            record["metrics"]["average_precision"] = .75 if arm == "federated" else .5
            results.append(dict(common, **record, ordinal=len(results), disease="heart", samples=44,
                                population="M02-05.1/testing/0", schema="m12-aggregate-v1",
                                definition="fixture", available=dict.fromkeys(a.METRICS, True)))
    return plan, sessions, results, parts


class Analysis(unittest.TestCase):
    def test_local(self):
        values = {r: 0 for r in a.roles()}
        values["local", "iid-proxy", "sim-c"] = .75
        self.assertEqual(a.arms(values)["LI"], .25)

    def test_sample(self):
        self.assertEqual(a.summary([1, 2, 3])["sd"], 1)

    def test_signed(self):
        d = a.paired("roc_auc", [0, .5, 1], [.5]*3)
        self.assertEqual(d["values"], (-.5, 0., .5))
        self.assertEqual(d["sd"], .5)

    def test_population(self):
        args = fixture()
        args[2][0]["population"] = "validation"
        self.assertRaises(ValueError, a.analyze, *args)

    def test_identity(self):
        args = fixture()
        args[2][1]["version"] = 2
        self.assertRaises(ValueError, a.analyze, *args)

    def test_missing_duplicate(self):
        args = fixture()
        args[2].pop()
        self.assertRaises(ValueError, a.analyze, *args)
        args[2].append(args[2][0])
        self.assertRaises(ValueError, a.analyze, *args)

    def test_null(self):
        values = {r: 0 for r in a.roles()}
        values["local", "quantity-skew", "sim-a"] = None
        self.assertIsNone(a.arms(values)["LQ"])
        d = a.paired("precision", [0, None, .5], [None, 1, .25])
        self.assertEqual((d["defined"], d["mean"], d["sd"]), (1, .25, None))

    def test_zero(self):
        self.assertEqual(a.summary([None, 0, 0])["mean"], 0)

    def test_confusion(self):
        row = score(44)
        row["metrics"]["precision"] = 0
        self.assertRaises(ValueError, a.verify_score, row, dict(records=44, positive=1))

    def test_loss(self):
        self.assertEqual(a.paired("brier", [.1]*3, [.2]*3)["direction"], "favorable")
        self.assertEqual(a.paired("roc_auc", [.1]*3, [.2]*3)["direction"], "adverse")

    def test_global(self):
        _, gaps, _ = a.analyze(*fixture())
        self.assertEqual(gaps["reserved"]["average_precision"]["A"]["mean"], .25)

    def test_determinism(self):
        args = fixture()
        data = a.encode(a.analyze(*args))
        args[2].reverse()
        self.assertEqual(data, a.encode(a.analyze(*args)))

    def test_matched(self):
        args = fixture()
        _, gaps, _ = a.analyze(*args)
        self.assertEqual(gaps["reserved_minus_validation"]["average_precision"]["FI"]["mean"], .25)
        args[1]["heart", 42]["plan"] = "wrong"
        self.assertRaises(ValueError, a.analyze, *args)

    def test_disclosure(self):
        result = a.public_status(dict.fromkeys(a.PROFILES, "restricted"))
        self.assertEqual(set(result), {"schema", "studies", "metrics_released"})
        self.assertNotIn(b"restricted", a.encode(result))

    def test_isolation(self):
        tree = ast.parse(inspect.getsource(a))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, {"statistics", "math"})
            if isinstance(node, ast.Import):
                self.assertEqual([v.name for v in node.names], ["json"])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, {"open", "exec", "eval", "__import__"})
