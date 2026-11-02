from abc import ABC, abstractmethod

from singsql.example import Example


class ExampleFilter(ABC):
    """Filter examples on condition"""

    @abstractmethod
    def apply(self, examples: list[Example]) -> list[Example]:
        """Apply the filter"""
