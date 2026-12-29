"""Internal contribution evidence for a freshly reverified M09 candidate."""
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256

from .admission import admit
from .candidate_verification import verify_candidate
from .model_artifacts import Lineage, _canonical

LIMIT = 16384


@dataclass(frozen=True, slots=True, repr=False)
class Manifest:
    payload: bytes
    digest: str


def _encode(batch, candidate, lineage):
    ctx = batch.context
    op = batch.entries[0].operation
    p = op.policy
    if Lineage(op.session, op.scenario, p.feature, p.expanded_seed) != lineage:
        raise ValueError
    contributors = []
    for entry in batch.entries:
        digest = sha256(entry.payload).hexdigest()
        if digest != entry.update_sha256:
            raise ValueError
        contributors.append(dict(site=entry.operation.site, observations=entry.observations,
                                 update_sha256=digest))
    data = _canonical(dict(
        schema="careledger-contributions-v1", lineage_id=lineage.lineage_id,
        session=op.session, scenario=op.scenario, round_number=op.round_number,
        task=p.task, feature=p.feature, revision=p.revision, feature_sha256=p.feature_sha256,
        policy_id=op.policy_id, parent_version=op.parent_version, parent_sha256=op.parent_sha256,
        aggregation_policy=candidate.aggregation_policy, candidate_sha256=candidate.fingerprint,
        total=batch.total, contributors=contributors, quorum=ctx.quorum,
        participation="partial" if ctx.partial else "full",
        expected=[dict(site=e.operation.site, observations=e.observations) for e in ctx.expected]))
    if len(data) > LIMIT:
        raise ValueError
    return Manifest(data, sha256(data).hexdigest())


def _check(manifest, fresh):
    # Exact regeneration also excludes duplicate fields and noncanonical JSON.
    if not (type(manifest) is Manifest and type(manifest.payload) is bytes
            and type(manifest.digest) is str and len(manifest.payload) <= LIMIT
            and manifest == fresh):
        raise ValueError("contribution manifest rejected")


def _prepare(candidate, trusted, original, lineage):
    try:
        if type(lineage) is not Lineage:
            raise ValueError
        line = Lineage.decode(lineage.canonical())
        model, envelopes = deepcopy((candidate, original))
        batch = admit(trusted, envelopes)
        if verify_candidate(model, batch.context, envelopes, snapshot=batch) is not True:
            raise ValueError
        return model, _encode(batch, model, line)
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, ArithmeticError, RecursionError):
        raise ValueError("candidate evidence rejected") from None


def build_manifest(candidate, trusted, original, *, lineage):
    return _prepare(candidate, trusted, original, lineage)[1]


def verify_manifest(manifest, candidate, trusted, original, *, lineage):
    _check(manifest, build_manifest(candidate, trusted, original, lineage=lineage))
    return True
