from abc import ABC, abstractmethod

from singsql.example import Example
from singsql.sub_schema import ColumnLevelSubSchema


class FocusSchema(ABC):
    """Focus on underrated columns"""

    @abstractmethod
    def find_focusing_schemas(self, examples: list[Example]) -> list[ColumnLevelSubSchema]:
        """Find schemas that must be focus on"""
