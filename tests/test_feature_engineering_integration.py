"""Synthetic tests by default. Explicit module invocation performs real verification."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
import unittest

import numpy as np

from machine_learning.feature_engineering import diabetes, heart, readmission
from machine_learning.feature_engineering.compatibility import canonical, digest, require_compatible
from machine_learning.preprocessing.boundaries import PARTS, VerifiedPartitions


DOCS = Path('docs/m03')
MODULES = (diabetes, heart, readmission)
NAMES = ('minimal', 'expanded')
OUTCOMES = {
    'diabetes': ['reported reference including pregnancy-only history (0)', 'reported diabetes (2)'],
    'heart': ['recorded absence (0)', 'recorded presence (1-4)'],
    'readmission': ['no recorded early return (>30 or NO)', 'recorded early return (<30)'],
}


def evidence(task):
    data = json.loads((DOCS / f'{task}-feature-verification.json').read_bytes())
    return data[task] if task == 'heart' else data


def registry():
    entries = []
    for module in MODULES:
        task = module.TASK
        published = evidence(task)
        for name in NAMES:
            spec = module.specification(name)
            entry = json.loads(canonical(spec))
            entry.update(id=f'{task}-{name}-v{spec.version}', inputs=list(spec.inputs),
                         outputs=list(spec.outputs), sha256=digest(spec), module=module.__name__,
                         missing='reject', unknown='reject', classes=[0, 1], outcomes=OUTCOMES[task],
                         provenance='docs/m01/' + module.m02.SCHEMAS[task].provenance,
                         partition='M02-05.1', eligibility='M02-04.1')
            for key in ('sha256', 'inputs', 'outputs', 'dimension', 'dtype'):
                if entry[key] != published[name][key]:
                    raise ValueError(f'{task} {name} mismatch: {key}')
            entries.append(entry)
    return entries


def stable(report):
    """Compare published JSON semantics, preserving coordinate order and excluding timers."""
    def without_times(values):
        return {k: v for k, v in values.items() if not k.endswith('seconds')}

    return json.loads(json.dumps(report, allow_nan=False), object_hook=without_times)


def audit(root):
    start = perf_counter()
    frozen = (DOCS.parent / 'm02/partition-manifest.json').read_bytes()
    checksum = sha256(frozen).hexdigest()
    if checksum != 'a3a783a92fb94e72c8bd1af98f1153cdba263d24767765cfcda15f6cd53ddd0a':
        raise ValueError('Manifest changed')
    manifest = json.loads(frozen)
    if registry() != json.loads((DOCS / 'feature-registry.json').read_bytes()):
        raise ValueError('Registry changed')
    session = VerifiedPartitions(root)
    result = dict(manifest_sha256=checksum, sources=manifest['source_sha256'],
                  session_seconds=perf_counter() - start, studies={})
    for module in MODULES:
        task = module.TASK
        tick = perf_counter()
        if module is diabetes:
            actual = diabetes.verify(None, session=session)
        elif module is heart:
            actual = heart.verify_heart(session)
        else:
            actual = readmission.verify_session(session)
        stats = manifest['studies'][task]
        if stable(actual) != stable(evidence(task)) or actual['assignment'] != stats['assignment_sha256']:
            raise ValueError(f'Aggregate mismatch for {task}')
        for part in PARTS:
            ref = stats['partitions'][part]
            for name in NAMES:
                counts = actual[name]['records'][part]
                if module is diabetes:
                    counts = dict(total=counts, **actual[part])
                if (counts['total'], counts['negative'], counts['positive']) != (
                        ref['records'], ref['negative'], ref['positive']):
                    raise ValueError('Class mismatch')
        actual['audit_seconds'] = perf_counter() - tick
        result['studies'][task] = actual
    result['total_seconds'] = perf_counter() - start
    return result


def cases():
    for module in MODULES:
        for name in NAMES:
            yield module, name, module.specification(name)


def synthetic(spec, i=0):
    return {f.name: f.categories[i % len(f.categories)] if f.categories else '1'
            for f in spec.features}


class IntegratedFeatures(unittest.TestCase):
    def test_inventory(self):
        items = registry()
        self.assertEqual(len({e['id'] for e in items}), 6)
        self.assertEqual([e['dimension'] for e in items], [14, 20, 6, 18, 13, 25])
        for item in items:
            self.assertTrue(Path(item['provenance']).is_file())

    def test_registry(self):
        self.assertEqual(registry(), json.loads((DOCS / 'feature-registry.json').read_bytes()))

    def test_order_and_fingerprints(self):
        for module, name, spec in cases():
            prior = evidence(module.TASK)[name]
            self.assertEqual(digest(spec), prior['sha256'])
            self.assertEqual(spec.outputs, tuple(prior['outputs']))
            self.assertEqual(spec.inputs, tuple(prior['inputs']))
            self.assertEqual(len(set(spec.outputs)), spec.dimension)

    def test_clients(self):
        for module, name, spec in cases():
            probe = synthetic(spec)
            expected = module.transform(spec, probe)
            for i, hospital in enumerate('ABC'):
                with self.subTest(task=spec.task, variant=name, hospital=hospital):
                    client = module.specification(name)
                    self.assertIsNot(client, spec)
                    require_compatible(spec, client)
                    self.assertEqual(client.outputs, spec.outputs)
                    self.assertEqual(digest(client), digest(spec))
                    for _ in range(i + 1):
                        module.transform(client, synthetic(client, i))
                    x = module.transform(client, probe)
                    self.assertEqual(x.shape, (spec.dimension,))
                    self.assertEqual(x.dtype, np.float32)
                    self.assertTrue(np.isfinite(x).all())
                    self.assertEqual(x.tobytes(), expected.tobytes())

    def test_cross_task(self):
        for left, _, a in cases():
            for right, _, b in cases():
                if left is not right:
                    with self.assertRaises(ValueError):
                        require_compatible(a, b)

    def test_cross_variant(self):
        for module in MODULES:
            with self.assertRaises(ValueError):
                require_compatible(module.MINIMAL, module.EXPANDED)

    def test_modified(self):
        for _, _, spec in cases():
            cat = next(f for f in spec.features if f.categories)
            num = next(f for f in spec.features if f.op == 'log1p')
            changes = (replace(cat, outputs=cat.outputs[::-1]),
                       replace(cat, categories=cat.categories[:-1] + ('unregistered',)),
                       replace(num, op='identity'))
            variants = [replace(spec, dtype='float64'), replace(spec, version='99')]
            for changed in changes:
                fields = tuple(changed if f.name == changed.name else f for f in spec.features)
                variants.append(replace(spec, features=fields))
            for altered in variants:
                self.assertNotEqual(digest(spec), digest(altered))
                with self.assertRaises(ValueError):
                    require_compatible(spec, altered)

    def test_malformed(self):
        for _, _, spec in cases():
            with self.assertRaises(ValueError):
                replace(spec, dimension=spec.dimension + 1)

    def test_missing_unknown(self):
        for module, _, spec in cases():
            for field in spec.features:
                row = synthetic(spec)
                del row[field.name]
                with self.assertRaises(ValueError):
                    module.transform(spec, row)
                row[field.name] = 'unknown' if field.categories else '?'
                with self.assertRaises(ValueError):
                    module.transform(spec, row)

    def test_restricted(self):
        forbidden = {'num', 'Diabetes_012', 'readmitted', 'binary_outcome', 'partition',
                     'patient_nbr', 'encounter_id', 'group_id', 'discharge_disposition_id',
                     'number_diagnoses', 'ca', 'thal'}
        for module, _, spec in cases():
            self.assertFalse(forbidden.intersection(spec.inputs))
            for key in forbidden:
                with self.assertRaises(ValueError):
                    module.transform(spec, dict(synthetic(spec), **{key: '0'}))

    def test_alignment(self):
        import test_preprocessing_integration as fixtures

        fixture = fixtures.SyntheticWorkflow()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        session = VerifiedPartitions(fixture.root)
        for module, _, spec in cases():
            task = spec.task
            for tag, part in enumerate(PARTS, 1):
                expected = [(i, row) for i, (t, row) in enumerate(
                    zip(fixture.tags[task], fixture.rows[task], strict=True)) if t == tag]
                pairs = module.supervised(session, spec, part)
                for (x, y), (i, row) in zip(pairs, expected, strict=True):
                    self.assertEqual(y, i % 2)  # SyntheticWorkflow alternates classes.
                    selected = {k: row[k] for k in spec.inputs}
                    np.testing.assert_array_equal(x, module.transform(spec, selected))

    def test_json_coordinate_comparison(self):
        self.assertEqual(stable({'x': ('a', 'b')}), stable({'x': ['a', 'b']}))
        self.assertNotEqual(stable({'x': ('a', 'b')}), stable({'x': ['b', 'a']}))

    def test_previous_evidence(self):
        report = json.loads((DOCS / 'integrated-verification.json').read_bytes())
        for module in MODULES:
            study = report['studies'][module.TASK]
            self.assertEqual(stable(study), stable(evidence(module.TASK)))


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('root')
    print(json.dumps(audit(parser.parse_args().root), indent=2))
