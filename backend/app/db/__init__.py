"""Load all mappings into one registry without opening a connection."""

from .base import Base
from . import identity, training, models, operations, ledger, evaluation

metadata = Base.metadata
