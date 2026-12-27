"""Source representations only. Candidate roles do not confer model eligibility."""
from dataclasses import dataclass
import json

from machine_learning.data_audit import DOCS, SURVEY


@dataclass(frozen=True)
class Field:
    kind: str
    domain: tuple = ()
    unit: str = ""
    missing: bool = False


@dataclass(frozen=True)
class Schema:
    name: str
    fields: tuple[str, ...]
    rules: tuple[Field, ...]
    target: str
    identifiers: tuple[str, ...] = ()
    header: bool = True
    version: str = "1.0"

    @property
    def candidates(self):
        return tuple(f for f in self.fields if f != self.target and f not in self.identifiers)

    @property
    def provenance(self):
        return {"diabetes": "diabetes", "heart": "heart-disease",
                "readmission": "readmission"}[self.name] + "-acquisition-manifest.json"


def manifest(study):
    return json.loads((DOCS / f"{study}-acquisition-manifest.json").read_text("utf-8"))


def category(values):
    return Field("category", tuple(values.split()))


def build(name, fields, rules, target, **kwargs):
    if len(set(fields)) != len(fields) or set(fields) != set(rules):
        raise ValueError("Inconsistent schema definition")
    return Schema(name, tuple(fields), tuple(rules[f] for f in fields), target, **kwargs)


def diabetes():
    rules = dict.fromkeys(SURVEY, Field("integer", (0, 1)))
    rules.update(Diabetes_012=Field("integer", (0, 1, 2)), BMI=Field("integer", unit="kg/m²"),
                 MentHlth=Field("integer", tuple(range(31)), "days"),
                 PhysHlth=Field("integer", tuple(range(31)), "days"))
    for key, levels in (("GenHlth", 5), ("Age", 13), ("Education", 6), ("Income", 8)):
        rules[key] = Field("ordinal", tuple(range(1, levels + 1)))
    return build("diabetes", SURVEY, rules, "Diabetes_012")


def heart():
    order = manifest("heart-disease")["metadata_order"]
    rules = dict(age=Field("integer", unit="years"), sex=Field("integer", (0, 1)),
                 cp=Field("integer", (1, 2, 3, 4)), trestbps=Field("integer", unit="mmHg"),
                 chol=Field("integer", unit="mg/dL"), fbs=Field("integer", (0, 1)),
                 restecg=Field("integer", (0, 1, 2)), thalach=Field("integer", unit="beats/min"),
                 exang=Field("integer", (0, 1)), oldpeak=Field("decimal"),
                 slope=Field("integer", (1, 2, 3)),
                 ca=Field("integer", (0, 1, 2, 3), missing=True),
                 thal=Field("integer", (3, 6, 7), missing=True),
                 num=Field("integer", tuple(range(5))))
    return build("heart", order, rules, "num", header=False)


def readmission():
    main, mapping = manifest("readmission")["files"]
    order = main["ordered_header"].split(",")
    rules = dict(encounter_id=Field("identifier"), patient_nbr=Field("identifier"),
                 race=Field("category", tuple("Caucasian Asian AfricanAmerican Hispanic Other".split()), missing=True),
                 gender=category("Male Female Unknown/Invalid"),
                 age=Field("category", tuple(f"[{i}-{i+10})" for i in range(0, 100, 10)), "years"),
                 weight=Field("category", tuple(f"[{i}-{i+25})" for i in range(0, 200, 25))
                              + (">200",), "kg", True),
                 payer_code=Field("token", missing=True),
                 medical_specialty=Field("token", missing=True),
                 time_in_hospital=Field("count", unit="days"),
                 max_glu_serum=category("None Norm >200 >300"),
                 A1Cresult=category("None Norm >7 >8"), change=category("Ch No"),
                 diabetesMed=category("Yes No"), readmitted=category("<30 >30 NO"))
    rules.update(dict.fromkeys(mapping["sections"], Field("lookup")))
    for key in order[12:18] + ["number_diagnoses"]:
        rules[key] = Field("count")
    for key in ("diag_1", "diag_2", "diag_3"):
        rules[key] = Field("diagnosis", missing=True)
    for key in order[24:47]:
        rules[key] = category("No Steady Up Down")
    return build("readmission", order, rules, "readmitted",
                 identifiers=("encounter_id", "patient_nbr"))


SCHEMAS = {s.name: s for s in (diabetes(), heart(), readmission())}
