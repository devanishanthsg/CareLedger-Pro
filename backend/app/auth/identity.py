"""Resolve a current principal without granting permissions or writing state."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from starlette.concurrency import run_in_threadpool

from app.auth import AuthenticationFailed, AuthenticationUnavailable
from app.auth.passwords import Passwords
from app.auth.tokens import AccessTokens, Subject
from app.db.identity import Hospital, HospitalMembership, User


def normalize_login(value: str) -> str:
    if (not isinstance(value, str) or not 1 <= len(value) <= 64
            or not value.isascii() or not value.isprintable() or " " in value):
        raise AuthenticationFailed
    return value.lower()


@dataclass(frozen=True, slots=True)
class Principal:
    user_id: UUID
    account_role: str
    hospital_id: UUID | None


@dataclass(frozen=True, slots=True)
class _Identity:
    principal: Principal
    username: str = field(repr=False)
    version: int
    credential_at: datetime
    state: tuple[int, int | None, int | None]


@dataclass(frozen=True, slots=True)
class _Credential:
    identity: _Identity
    encoded: str = field(repr=False)


class IdentityReader:
    """Use the N03 Database.sessions factory. Never retain a session across reads."""

    def __init__(self, sessions: sessionmaker[Session]):
        self._sessions = sessions

    def _lookup(self, *, username: str | None = None, subject: UUID | None = None):
        query = (
            select(User.public_id, User.username_norm, User.account_role, User.credential_at,
                   User.token_version, User.is_active, HospitalMembership.user_id,
                   HospitalMembership.membership_state, Hospital.public_id.label("site"),
                   Hospital.is_active.label("site_active"), User.state_version,
                   HospitalMembership.state_version.label("membership_version"),
                   Hospital.state_version.label("site_version"))
            .select_from(User)
            .outerjoin(HospitalMembership, HospitalMembership.user_id == User.id)
            .outerjoin(Hospital, Hospital.id == HospitalMembership.hospital_id)
        )
        if username is not None:
            query = query.add_columns(User.password_hash).where(User.username_norm == username)
        else:
            query = query.where(User.public_id == subject)
        try:
            with self._sessions() as session:
                return session.execute(query).one_or_none()
        except (SQLAlchemyError, OSError, RuntimeError, ValueError, TypeError):
            raise AuthenticationUnavailable from None

    @staticmethod
    def _active(row) -> _Identity:
        if (row is None or row.is_active != 1 or row.token_version < 1
                or normalize_login(row.username_norm) != row.username_norm
                or not isinstance(row.credential_at, datetime) or row.credential_at.utcoffset() is None
                or row.credential_at > datetime.now(UTC)):
            raise AuthenticationFailed
        if row.account_role == "ADMIN":
            if row.user_id is not None or row.site is not None:
                raise AuthenticationFailed
        elif row.account_role in ("HOSPITAL_USER", "HOSPITAL_SERVICE"):
            if (row.user_id is None or row.membership_state != "ACTIVE"
                    or row.site_active != 1 or row.site is None):
                raise AuthenticationFailed
        else:
            raise AuthenticationFailed
        principal = Principal(row.public_id, row.account_role, row.site)
        state = (row.state_version, row.membership_version, row.site_version)
        return _Identity(principal, row.username_norm, row.token_version, row.credential_at, state)

    def credential(self, username: str) -> _Credential:
        login = normalize_login(username)
        row = self._lookup(username=login)
        identity = self._active(row)
        if identity.username != login:
            raise AuthenticationFailed
        return _Credential(identity, row.password_hash)

    def current(self, subject: UUID) -> _Identity:
        if not isinstance(subject, UUID) or subject.version != 4:
            raise AuthenticationFailed
        identity = self._active(self._lookup(subject=subject))
        if identity.principal.user_id != subject:
            raise AuthenticationFailed
        return identity

    def resolve(self, subject: Subject) -> Principal:
        current = self.current(subject.user_id)
        if (subject.token_version != current.version or subject.issued_at < current.credential_at):
            raise AuthenticationFailed
        return current.principal


@dataclass(frozen=True, slots=True)
class Authentication:
    reader: IdentityReader
    passwords: Passwords
    tokens: AccessTokens
    dummy_hash: str = field(repr=False)

    def __post_init__(self):
        # An unavailable account still incurs a comparable verification cost.
        if not self.passwords.matches_policy(self.dummy_hash):
            raise ValueError("Invalid dummy verifier policy")

    async def sign_in(self, username: str, password: str) -> str:
        """Internal only. No HTTP exposure, audit mutation or automatic rehash."""
        try:
            credential = await run_in_threadpool(self.reader.credential, username)
            self.passwords.needs_upgrade(credential.encoded)
        except AuthenticationFailed:
            await self.passwords.verify(password, self.dummy_hash)
            raise AuthenticationFailed from None

        if not await self.passwords.verify(password, credential.encoded):
            raise AuthenticationFailed
        # No connection is held during hashing. Reject concurrent state changes.
        subject = credential.identity.principal.user_id
        current = await run_in_threadpool(self.reader.current, subject)
        if current != credential.identity:
            raise AuthenticationFailed
        return self.tokens.issue(subject, current.version)

    async def authenticate(self, token: str) -> Principal:
        subject = self.tokens.validate(token)
        return await run_in_threadpool(self.reader.resolve, subject)
