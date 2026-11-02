from dataclasses import dataclass
from typing import cast

from dbgraph import SQLGraphBuilder
from dbgraph.entity.rdbgraph import RDatabaseGraph
from dbgraph.entity.aspect import RForeignKeyAspect, RColumnSchemaAspect

from singsql.table_operations import TableOperations


@dataclass
class DBGraphTableOperations(TableOperations):
    uri: str

    def __post_init__(self):
        builder = SQLGraphBuilder(self.uri)
        graph = builder.build_graph()
        self.graph = RDatabaseGraph.from_graph(graph)
        self.foreign_keys = self.graph.get_foreign_keys()
        self.tables = self.graph.get_tables()

    def get_connected_columns(self, table: str) -> list[str]:
        table_asset = next(t for t in self.tables if t.name == table)
        columns = self.graph.get_columns(table_asset.asset_id)
        column_names = [c.name for c in columns]
        connected_columns = []
        for c in columns:
            schema_aspect = cast(RColumnSchemaAspect, c.aspects["schema_properties"])
            if schema_aspect.is_pk:
                connected_columns.append(c.name)
        connected_tables = self.graph.get_connected_tables(table_asset.asset_id)
        for connected_table in connected_tables:
            link = self.graph.get_link(table_asset.asset_id, connected_table.asset_id)
            fk_aspect = cast(RForeignKeyAspect, link.aspects["foreign_key_properties"])
            if fk_aspect.from_column in column_names:
                connected_columns.append(fk_aspect.from_column)

        return connected_columns

    def get_columns(self, table: str) -> list[str]:
        table_asset = next(t for t in self.tables if t.name == table)
        return [c.name for c in self.graph.get_columns(table_asset.asset_id)]

    def get_isolated_columns(self, table: str) -> list[str]:
        connected_columns = set(self.get_connected_columns(table))
        columns = set(self.get_columns(table))
        return list(columns.difference(connected_columns))