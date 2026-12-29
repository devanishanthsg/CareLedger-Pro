"""Verified access and training-only fitted state for trusted local operators."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import time
from types import MappingProxyType

from . import eligibility, grouping, partitioning
from .ingestion import fingerprints, sources
from .schemas import SCHEMAS
from .transformation_state import Binding, BoundaryError, FittedState, Operation, require
from .validation import read_study

PARTS = ("training", "validation", "testing")
_INTAKE = ("age", "number_outpatient", "number_emergency", "number_inpatient")
_DISCHARGE = _INTAKE + ("time_in_hospital", "num_lab_procedures", "num_procedures",
                        "num_medications", "max_glu_serum", "A1Cresult")
PINNED = {
    "diabetes": "5645d576436014944c95b9a6a8945bbdc4d6753fbc0b5ddb5826956f6f31ca66",
    "heart": "0fdd849c01877e1cbd9607a91939065457df738860737a826660e1deeed32abd",
    "readmission": "74cf0342c949d9ec78611af4f5c475af29d10d2ac9e208e8dd92c8b9af9b7bf5",
}


def projection(schema):
    # Source candidates only. No derived fields, outcome or membership appended.
    blocked = {schema.target, *schema.identifiers, eligibility.DISPOSITION,
               "group", "group_id", "partition", "membership", "binary_outcome"}
    return tuple(i for i, key in enumerate(schema.fields) if key not in blocked)


def definitions(schema):
    return tuple((schema.fields[i], rule.kind, rule.domain, rule.unit, rule.missing)
                 for i in projection(schema) for rule in (schema.rules[i],))


def partition_number(partition):
    require(type(partition) is str and partition in PARTS)
    return PARTS.index(partition) + 1


class VerifiedPartitions:
    """One replay for all studies. Retain only membership bytes and metadata."""

    def __init__(self, root):
        self._root = Path(root).resolve()
        self._manifest = partitioning.FROZEN.read_bytes()
        frozen = json.loads(self._manifest)
        require(frozen["version"] == partitioning.VERSION == "M02-05.1")
        require(frozen["eligibility"] == eligibility.VERSION == "M02-04.1")
        require(frozen["seed"] == partitioning.SEED == 42)
        assignments, _ = partitioning.replay(self._root)
        require(set(assignments) == set(frozen["studies"]) == set(PINNED))
        hashes = fingerprints(sources(self._root))
        require(hashes == frozen["source_sha256"])
        self._sources = tuple(sorted(hashes.items()))
        bindings = {}
        for study, tags in assignments.items():
            stats = frozen["studies"][study]
            require(type(tags) is bytes)
            digest = sha256(tags).hexdigest()
            require(digest == PINNED[study] == stats["assignment_sha256"])
            counts = tuple(stats["partitions"][key]["records"] for key in PARTS)
            require(min(counts) > 0 and sum(counts) == stats["eligible"])
            require(len(tags) == sum(counts) + stats["excluded"])
            require(tuple(tags.count(i) for i in range(4)) == (stats["excluded"], *counts))
            schema = SCHEMAS[study]
            bindings[study] = Binding(study, self._sources, eligibility.VERSION,
                                      partitioning.VERSION, digest, schema.version,
                                      definitions(schema), counts)
        self._bindings = MappingProxyType(bindings)
        self._tags = MappingProxyType(dict(assignments))
        self._issued = {}

    def binding(self, study):
        require(type(study) is str and study in self._bindings)
        return self._bindings[study]

    def _check(self, binding):
        require(type(binding) is Binding and self.binding(binding.study) is binding)
        schema = SCHEMAS[binding.study]
        require(binding.features == definitions(schema) and binding.schema_version == schema.version)
        require(partitioning.FROZEN.read_bytes() == self._manifest)
        require(binding.split == partitioning.VERSION and binding.eligibility == eligibility.VERSION)
        require(sha256(self._tags[binding.study]).hexdigest() == binding.assignment_sha256)
        require(tuple(sorted(fingerprints(sources(self._root)).items())) == binding.sources)

    def predictors(self, binding, partition):
        """Return projected immutable tuples, never row indices or annotated records."""
        number = partition_number(partition)
        self._check(binding)
        return self._stream(binding, number)

    def supervised(self, binding, partition, inputs):
        """Stream (selected predictor tuple, binary label) in verified source order."""
        from .ingestion import observe_access
        observe_access(partition)
        number = partition_number(partition)
        self._check(binding)
        require(type(inputs) is tuple and inputs and all(type(k) is str for k in inputs))
        require(len(set(inputs)) == len(inputs))
        require(set(inputs) <= {item[0] for item in binding.features})
        for predictors, label, _ in self._labeled_rows(binding, number, inputs):
            yield predictors, label

    @contextmanager
    def grouped_training(self, binding, inputs):
        """Consume one verified readmission training stream before using any rows."""
        from .ingestion import observe_access
        observe_access("grouped")
        observe_access("training")
        self._check(binding)
        require(binding.study == "readmission")
        require(type(inputs) is tuple and all(type(k) is str for k in inputs))
        require(inputs in (_INTAKE, _DISCHARGE))
        require(set(inputs) <= {item[0] for item in binding.features})
        complete = False

        def consume():
            nonlocal complete
            yield from self._labeled_rows(binding, partition_number("training"), inputs, grouped=True)
            complete = True

        rows = consume()
        try:
            yield rows
            require(complete)
            self._check(binding)
        finally:
            rows.close()

    def _labeled_rows(self, binding, number, inputs, *, grouped=False):
        study = binding.study
        if grouped:
            require(study == "readmission" and number == partition_number("training"))
            require(inputs in (_INTAKE, _DISCHARGE))
        fields = SCHEMAS[study].fields
        patient = fields.index("patient_nbr") if grouped else None
        tokens = {}
        positives = 0
        indices = tuple(fields.index(key) for key in inputs)
        target = fields.index(SCHEMAS[study].target)
        disposition = fields.index(eligibility.DISPOSITION) if study == "readmission" else None
        tags = self._tags[study]
        counts = [0] * len(PARTS)
        for tag, row in zip(tags, read_study(self._root, study), strict=True):
            code = row[disposition] if disposition is not None else None
            label = eligibility.decide(study, row[target], code).binary
            require(tag <= len(PARTS) and (tag == 0) == (label is None))
            if tag:
                counts[tag - 1] += 1
            if tag == number:
                token = None
                if grouped:
                    key = grouping.identifier(row[patient])
                    token = tokens.setdefault(key, len(tokens))
                    positives += label
                yield tuple(row[i] for i in indices), label, token
        require(tuple(counts) == binding.counts)
        if grouped:
            expected = json.loads(self._manifest)["studies"][study]["partitions"]["training"]
            require(len(tokens) == expected["groups"] and positives == expected["positive"])
            require(counts[0] - positives == expected["negative"])
        self._check(binding)

    def _stream(self, binding, number):
        study = binding.study
        positions = projection(SCHEMAS[study])
        tags = self._tags[study]
        observed = 0
        for tag, row in zip(tags, read_study(self._root, study), strict=True):
            if tag == number:
                observed += 1
                yield tuple(row[i] for i in positions)
        require(observed == binding.counts[number - 1])

    def fit(self, operation, *, partition="training"):
        """A learned operation must consume the complete internal training stream."""
        require(type(operation) is Operation and partition_number(partition) == 1)
        binding = operation.binding
        stream = self.predictors(binding, "training")
        consumed = 0

        def training():
            nonlocal consumed
            for values in stream:
                consumed += 1
                yield values

        try:
            learned = operation.learn(training(), operation.config)
            require(consumed == binding.counts[0] and next(stream, None) is None)
        finally:
            stream.close()
        state = FittedState(binding, operation.name, operation.version,
                            operation.config, learned, consumed)
        self._issued[id(state)] = (operation, state)
        return state

    def transform(self, operation, state, partition):
        require(type(operation) is Operation and type(state) is FittedState)
        pair = self._issued.get(id(state))
        require(pair is not None and pair[0] is operation and pair[1] is state)
        require(state.binding is operation.binding and state.fit_partition == "training")
        require((state.operation, state.version) == (operation.name, operation.version))
        stream = self.predictors(state.binding, partition)
        return (operation.apply(values, state.parameters, state.config) for values in stream)


def verify_access(root):
    start = time.perf_counter()
    session = VerifiedPartitions(root)
    replay_seconds = time.perf_counter() - start
    studies = {}

    def forbidden(*args):
        raise AssertionError("Unexpected fit invocation")

    for name in PINNED:
        binding = session.binding(name)
        check = Operation(binding, "access-check", "1", {}, forbidden, forbidden)
        for held_out in PARTS[1:]:
            try:
                session.fit(check, partition=held_out)
            except BoundaryError:
                continue
            raise AssertionError("Fit guard failed")
        counts = {p: sum(1 for _ in session.predictors(binding, p)) for p in PARTS}
        require(tuple(counts.values()) == binding.counts)
        studies[name] = dict(counts=counts, width=len(binding.features),
                             digest=binding.assignment_sha256)
    expected = {"diabetes": (177891, 35579, 35579), "heart": (216, 43, 44),
                "readmission": (64786, 12957, 12959)}
    require({k: tuple(v["counts"].values()) for k, v in studies.items()} == expected)
    total = sum(sum(s["counts"].values()) for s in studies.values())
    return dict(studies=studies, eligible=total, replay_seconds=round(replay_seconds, 3),
                total_seconds=round(time.perf_counter()-start, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    try:
        print(json.dumps(verify_access(parser.parse_args().data_root)))
    except (ValueError, KeyError, OSError, TypeError):
        parser.exit(1, "Access rejected. Verify sources, schemas and manifest.\n")
