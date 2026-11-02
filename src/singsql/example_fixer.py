from abc import ABC, abstractmethod

from singsql.example import Example


class ExampleFixer(ABC):
    """Interface for example fixer"""

    @abstractmethod
    def fix(self, example: Example) -> Example:
        """Fix the example; return new instance of Example"""
