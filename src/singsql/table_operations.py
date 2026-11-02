from abc import ABC, abstractmethod


class TableOperations(ABC):

    @abstractmethod
    def get_connected_columns(self, table: str) -> list[str]:
        pass

    @abstractmethod
    def get_columns(self, table: str) -> list[str]:
        pass

    @abstractmethod
    def get_isolated_columns(self, table: str) -> list[str]:
        pass
