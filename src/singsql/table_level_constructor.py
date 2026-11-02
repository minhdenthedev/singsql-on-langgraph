import logging
from dataclasses import dataclass

from singsql.database_operations import DatabaseOperations
from singsql.sub_schema import TableLevelSubSchema

logger = logging.getLogger(__name__)


@dataclass
class TableLevelConstructor:
    db_operations: DatabaseOperations

    def execute(self, tc: int) -> list[TableLevelSubSchema]:
        if tc <= 0:
            raise ValueError("tc must be a positive integer")

        logger.debug("Getting joinable tables...")
        joinable_tables = self.db_operations.get_joinable_tables()

        logger.debug("Getting table combinations...")
        table_combinations = self.db_operations.get_table_combinations(tc)

        candidates = [
            tuple(tables)
            for tables in table_combinations
            if len(tables) <= tc
        ]
        logger.debug("Found %s candidates for table-level sub schemas.", len(candidates))

        # Kiểm tra tổ hợp có liên thông theo quan hệ join.
        table_level_sub_schemas = []

        for tables in candidates:
            if not all(table in joinable_tables for table in tables):
                continue

            if self._is_connected(tables, joinable_tables):
                table_level_sub_schemas.append(
                    TableLevelSubSchema(list(tables))
                )

        return table_level_sub_schemas

    @staticmethod
    def _is_connected(tables, joinable_tables) -> bool:
        """Kiểm tra các bảng có liên thông theo quan hệ join."""

        if not tables:
            return False

        visited = {tables[0]}
        stack = [tables[0]]
        table_set = set(tables)

        while stack:
            current = stack.pop()

            # Giả sử joinable_tables ánh xạ:
            # table -> các bảng có thể join trực tiếp.
            for neighbor in joinable_tables[current]:
                if neighbor in table_set and neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)

        return visited == table_set
