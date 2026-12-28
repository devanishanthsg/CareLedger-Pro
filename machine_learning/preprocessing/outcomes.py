"""Strict mappings of original source strings. No predictor access."""
from types import MappingProxyType

from .ingestion import SourceError

LABELS = MappingProxyType({
    "diabetes": MappingProxyType({"0.0": 0, "1.0": None, "2.0": 1}),
    "heart": MappingProxyType({"0": 0, "1": 1, "2": 1, "3": 1, "4": 1}),
    "readmission": MappingProxyType({"<30": 1, ">30": 0, "NO": 0}),
})


def outcome(study, token):
    """Return a separate binary label or None for the excluded survey class."""
    if not isinstance(study, str) or study not in LABELS or not isinstance(token, str):
        raise SourceError("Invalid outcome input")
    if study == "diabetes" and token in ("0", "1", "2"):
        token += ".0"
    try:
        return LABELS[study][token]
    except KeyError:
        raise SourceError("Unsupported outcome token") from None
