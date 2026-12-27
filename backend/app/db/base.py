"""Wire-safe binary identifiers and UTC instants for the N02 MySQL schema."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.dialects.mysql import BINARY, DATETIME
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import TypeDecorator

TABLE_OPTIONS = dict(mysql_engine="InnoDB", mysql_charset="utf8mb4", mysql_collate="utf8mb4_0900_bin")


class Base(DeclarativeBase):
    pass


class PublicID(TypeDecorator):
    impl = BINARY(16)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if not isinstance(value, UUID) or value.version != 4:
            raise ValueError("Expected UUIDv4")
        return value.bytes

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        identifier = UUID(bytes=value)
        if identifier.version != 4:
            raise ValueError("Invalid stored identifier")
        return identifier


class Digest(TypeDecorator):
    impl = BINARY(32)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None and (not isinstance(value, bytes) or len(value) != 32):
            raise ValueError("Expected exactly 32 digest bytes")
        return value


class UTCDateTime(TypeDecorator):
    impl = DATETIME(fsp=6)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if not isinstance(value, datetime) or value.utcoffset() is None:
            raise ValueError("An aware timestamp is required")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        return None if value is None else value.replace(tzinfo=UTC)
