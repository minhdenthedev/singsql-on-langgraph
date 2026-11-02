from dataclasses import dataclass


@dataclass
class Column:
    name: str
    description: str
    dtype: str
    table: str

@dataclass
class Table:
    name: str
    description: str


@dataclass
class TableLevelSubSchema:
    tables: list[str]


@dataclass
class TableSchema:
    table: str
    columns: list[str]


@dataclass
class ColumnLevelSubSchema:
    table_schemas: list[TableSchema]
