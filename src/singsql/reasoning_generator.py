from abc import ABC, abstractmethod

from singsql.example import Example


class ReasoningGenerator(ABC):
    """Interface for reasoning generator"""

    @abstractmethod
    def generate(self, example: Example) -> Example:
        """Generate reasoning for the example; return new instance of Example"""
