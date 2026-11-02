
from abc import ABC
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError


@dataclass
class SQLExecutor:
    uri: str
    engine: Engine = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.engine = create_engine(self.uri)

    def is_executable(self, sql: str) -> bool:
        """Return True if the SQL can be executed; otherwise False."""
        if not sql or not sql.strip():
            return False

        try:
            with self.engine.connect() as connection:
                transaction = connection.begin()
                try:
                    connection.execute(text(sql))
                finally:
                    if transaction.is_active:
                        transaction.rollback()

            return True

        except SQLAlchemyError:
            return False

    def execute(self, sql: str) -> list[tuple[Any, ...]]:
        """Execute the SQL query and return its result as tuples."""
        with self.engine.connect() as connection:
            result = connection.execute(text(sql))

            if not result.returns_rows:
                return []

            return [tuple(row) for row in result.fetchall()]

    def dispose(self) -> None:
        """Release database connections."""
        self.engine.dispose()
