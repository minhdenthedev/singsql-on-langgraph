from abc import ABC, abstractmethod


class DatabaseOperations(ABC):

    @abstractmethod
    def get_joinable_tables(self) -> dict[str, set[str]]:
        """Return joinable tables for each table

        {
            "users": {"orders"},
            "orders": {"users", "order_items"},
            "order_items": {"orders"},
            "products": set(),
        }
        """

    @abstractmethod
    def get_table_combinations(self, tc: int) -> list[tuple[str, ...]]:
        """Return list of combinations

        [
            ("users", "orders"),
            ("users", "orders", "order_items"),
            ("users", "products"),
        ]
        """
