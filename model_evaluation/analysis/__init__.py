"""Pure M12 aggregate analysis. No filesystem, execution or source interface."""
import json
from math import isclose
from statistics import mean, stdev

SEEDS = (42, 123, 2026)
SCENARIOS = ("iid-proxy", "quantity-skew")
SITES = ("sim-a", "sim-b", "sim-c")
METRICS = ("average_precision", "roc_auc", "accuracy", "precision", "recall",
           "specificity", "f1", "balanced_accuracy", "brier", "trapezoidal_pr_auc")
CONTRASTS = {"A": ("FI", "LI"), "B": ("FQ", "LQ"), "C": ("FI", "C"),
             "D": ("FQ", "C"), "E": ("FQ", "FI")}
PROFILES = {"heart": ("heart-minimal-v1", 6, 43, 44),
            "readmission": ("readmission-minimal-v1", 13, 12957, 12959),
            "diabetes": ("diabetes-expanded-v2", 20, 35579, 35579)}


def check(ok):
    if not ok:
        raise ValueError("Incompatible aggregate evidence")


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def summary(values):
    values = tuple(values)
    check(len(values) == 3)
    valid = [x for x in values if x is not None]
    return dict(values=values, defined=len(valid), mean=mean(valid) if valid else None,
                sd=stdev(valid) if len(valid) > 1 else None,
                minimum=min(valid, default=None), maximum=max(valid, default=None))


def paired(metric, left, right):
    check(metric in METRICS)
    a = summary(None if x is None or y is None else x-y
                for x, y in zip(left, right, strict=True))
    d = a["mean"]
    a["direction"] = ("unavailable" if d is None else "equal" if d == 0 else
                      "favorable" if (d < 0) == (metric == "brier") else "adverse")
    return a


def verify_score(record, population):
    (tn, fp), (fn, tp) = record["confusion"]
    check(all(type(i) is int and i >= 0 for i in (tn, fp, fn, tp)))
    n = population["records"]
    check(tn+fp+fn+tp == n and tp+fn == population["positive"] and 0 < tp+fn < n)
    check(record["predicted_counts"] == [tn+fn, fp+tp])
    recall, specificity = tp/(tp+fn), tn/(tn+fp)
    expected = dict(accuracy=(tp+tn)/n, precision=tp/(tp+fp) if tp+fp else None,
                    recall=recall, specificity=specificity, f1=2*tp/(2*tp+fp+fn),
                    balanced_accuracy=(recall+specificity)/2)
    scores = record["metrics"]
    check(set(scores) == set(METRICS))
    check(record["undefined"] == ({} if tp+fp else {"precision": "no predicted positives"}))
    for k, value in scores.items():
        if value is None:
            check(k in record["undefined"])
        else:
            check(type(value) in (int, float) and 0 <= value <= 1)
        if k in expected:
            ref = expected[k]
            check(value is None if ref is None else
                  value is not None and isclose(value, ref, rel_tol=1e-14, abs_tol=1e-14))
    return scores


def roles():
    yield "central", "shared", "pool"
    for scenario in SCENARIOS:
        for site in SITES:
            yield "local", scenario, site
        yield "federated", scenario, "global"


def key(row):
    return row["seed"], row["arm"], row["scenario"], row["scope"]


def indexed(rows):
    out = {key(row): row for row in rows}
    check(len(rows) == len(out) and set(out) == {(s, *r) for s in SEEDS for r in roles()})
    return out


def arms(values):
    out = {"C": values["central", "shared", "pool"]}
    for suffix, scenario in zip("IQ", SCENARIOS):
        local = [values["local", scenario, site] for site in SITES]
        out["L"+suffix] = None if None in local else mean(local)
        out["F"+suffix] = values["federated", scenario, "global"]
    return out


def analyze(plan, validation, reserved, partitions):
    """Require already authenticated plans and M11 sessions keyed by study and seed."""
    task = plan["task"]
    profile, width, nv, nr = PROFILES[task]
    check((plan["profile"], plan["width"], plan["threshold"], plan["positive"], plan["fold"])
          == (profile, width, .5, 1, 0))
    check(plan["population"] == partitions["testing"] and nr == plan["population"]["records"]
          and nv == partitions["validation"]["records"])
    models, results = indexed(plan["models"]), indexed(reserved)
    raw = {"validation": {}, "reserved": {}}
    availability = {}
    for group, pop in (("validation", partitions["validation"]), ("reserved", partitions["testing"])):
        availability[group] = dict(n=pop["records"], prevalence=pop["positive"]/pop["records"],
                                   no_positive_calls=[], defined=dict.fromkeys(METRICS, 0))
    for identity, model in models.items():
        seed, arm, scenario, scope = identity
        session = validation[task, seed]
        check(model["task"] == task and model["profile"] == profile and model["threshold"] == .5
              and model["assignment"] == plan["assignment"] and model["version"] == 3
              and model["plan"] == session["plan"] and model["validation"] == nv)
        row = results[identity]
        check(row["disease"] == task and row["version"] == 3 and row["samples"] == nr
              and row["population"] == "M02-05.1/testing/0" and row["schema"] == "m12-aggregate-v1"
              and row["definition"] == plan["metrics"] and plan["models"][row["ordinal"]] == model)
        check(row["available"] == {k: v is not None for k, v in row["metrics"].items()})
        tag = f"{arm}/{scenario}/{scope}/3"
        for group, record, part in (("validation", session["scores"][tag], "validation"),
                                    ("reserved", row, "testing")):
            scores = verify_score(record, partitions[part])
            raw[group][identity] = scores
            counts = availability[group]
            for metric, score in scores.items():
                counts["defined"][metric] += int(score is not None)
            if scores["precision"] is None:
                counts["no_positive_calls"].append(row["ordinal"])

    stats, contrasts = {}, {}
    for metric in METRICS:
        values = {}
        for group, records in raw.items():
            by_seed = [arms({r: records[s, *r][metric] for r in roles()}) for s in SEEDS]
            values[group] = {arm: [a[arm] for a in by_seed] for arm in by_seed[0]}
            stats.setdefault(group, {})[metric] = {k: summary(v) for k, v in values[group].items()}
            table = contrasts.setdefault(group, {})[metric] = {}
            for name, (left, right) in CONTRASTS.items():
                table[name] = paired(metric, values[group][left], values[group][right])
            if metric == "average_precision":
                for suffix, scenario in zip("IQ", SCENARIOS):
                    for site in SITES:
                        table[suffix+"-"+site] = paired(metric, values[group]["F"+suffix],
                            [records[s, "local", scenario, site][metric] for s in SEEDS])
        gaps = contrasts.setdefault("reserved_minus_validation", {})[metric] = {}
        for arm in values["reserved"]:
            gaps[arm] = paired(metric, values["reserved"][arm], values["validation"][arm])
        for _, scenario, site in roles():
            if site in SITES:
                gaps[scenario+"/"+site] = paired(metric, *[
                    [raw[g][s, "local", scenario, site][metric] for s in SEEDS]
                    for g in ("reserved", "validation")])
    for group in ("validation", "reserved"):
        ap = contrasts[group]["average_precision"]
        check(all(ap[k]["defined"] == 3 for k in CONTRASTS))
        stats[group]["descriptive_checks"] = dict(
            positive_local_gap=[ap[k]["mean"] > 0 for k in "AB"],
            absolute_pool_gap=[abs(ap[k]["mean"]) for k in "CD"],
            within_margin=[abs(ap[k]["mean"]) <= .02 for k in "CD"],
            skew_exceeds_margin=abs(ap["E"]["mean"]) > .01,
            stable=[ap[k]["maximum"]-ap[k]["minimum"] <= .02 for k in "AB"])
    return stats, contrasts, availability


def public_status(results):
    """Only structural completion information may cross the disclosure boundary."""
    check(set(results) == set(PROFILES))
    return {"schema": "analysis-status-v1", "studies": len(results), "metrics_released": False}
