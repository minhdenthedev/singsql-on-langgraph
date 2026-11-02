import logging
from dataclasses import dataclass

from singsql.column_level_constructor import ColumnLevelConstructor
from singsql.sub_schema import ColumnLevelSubSchema
from singsql.table_level_constructor import TableLevelConstructor

logger = logging.getLogger(__name__)


@dataclass
class SubSchemaConstructor:
    table_level_constructor: TableLevelConstructor
    column_level_constructor: ColumnLevelConstructor

    def get_sub_schemas(self, w: int, s: int, tc: int) -> list[ColumnLevelSubSchema]:
        logger.info("Getting sub schemas...")
        tlss = self.table_level_constructor.execute(tc)
        logger.info("Found %s table-level sub-schemas.", len(tlss))
        return self.column_level_constructor.execute(w, s, tlss)
