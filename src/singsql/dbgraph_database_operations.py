from dataclasses import dataclass

import itertools
from dbgraph.builder.sql_graph_builder import SQLGraphBuilder
from dbgraph.entity.rdbgraph import RDatabaseGraph

from singsql.database_operations import DatabaseOperations


@dataclass
class DBGraphDatabaseOperations(DatabaseOperations):
    uri: str

    def __post_init__(self):
        graph_builder = SQLGraphBuilder(self.uri)
        graph = graph_builder.build_graph()
        self.graph = RDatabaseGraph.from_graph(graph)

    def get_joinable_tables(self) -> dict[str, set[str]]:
        answers = {}
        tables = self.graph.get_tables()
        for table in tables:
            neighbors = self.graph.get_connected_tables(table.asset_id)
            answers[table.name] = {n.name for n in neighbors}

        return answers

    def get_table_combinations(self, tc: int) -> list[tuple[str, ...]]:
        tables = [t.name for t in self.graph.get_tables()]
        result = [
            combo
            for r in range(2, tc + 1)
            for combo in itertools.combinations(tables, r)
        ]
        return result
