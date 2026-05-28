"""Custom database column types used by the persistence layer."""

from sqlalchemy.types import UserDefinedType


class Vector(UserDefinedType):
    """Minimal SQLAlchemy type for pgvector columns."""

    cache_ok = True

    def __init__(self, dimensions: int) -> None:
        self.dimensions = dimensions

    def get_col_spec(self, **_: object) -> str:
        """Return the PostgreSQL column specification."""
        return f"vector({self.dimensions})"

