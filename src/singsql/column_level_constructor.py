import logging
from dataclasses import dataclass

import itertools

from singsql.sub_schema import TableLevelSubSchema, ColumnLevelSubSchema, TableSchema
from singsql.table_operations import TableOperations
import random

logger = logging.getLogger(__name__)


@dataclass
class ColumnLevelConstructor:
    table_operations: TableOperations
    max_example_per_tls: int = 3

    def execute(self, w: int, s: int, tlss: list[TableLevelSubSchema]) -> list[
        ColumnLevelSubSchema]:
        sub_schemas = []
        logger.info(
            "Processing table-level sub-schemas. Turning them into column-level "
            "sub-schemas...",
        )
        for i, tls in enumerate(tlss):
            logger.debug("Processing TLSS [%s/%s]...", i + 1, len(tlss))
            table_column_parts = {}
            for j, table in enumerate(tls.tables):
                logger.debug("Processing tables [%s/%s]...", j + 1, len(tls.tables))
                connected_columns = self. \
                    table_operations.get_connected_columns(table)
                isolated_columns = self.table_operations.get_isolated_columns(table)
                if len(isolated_columns) == 0:
                    table_column_parts[table] = [connected_columns]
                else:
                    random.shuffle(isolated_columns)
                    col_parts = []
                    i = 0
                    while i < len(isolated_columns):
                        portion = isolated_columns[i: i + w]
                        portion = connected_columns + portion
                        col_parts.append(portion)
                        i += s
                    table_column_parts[table] = col_parts
            tables = list(table_column_parts.keys())
            partitions = list(table_column_parts.values())

            for j, combination in enumerate(itertools.product(*partitions)):
                table_schemas = [
                    TableSchema(table, columns)
                    for table, columns in zip(tables, combination)
                ]
                sub_schemas.append(ColumnLevelSubSchema(table_schemas))
                if j >= self.max_example_per_tls:
                    break
        logger.info("%s column-level sub-schemas constructed!", len(sub_schemas))
        return sub_schemas