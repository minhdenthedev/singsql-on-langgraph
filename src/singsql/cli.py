from argparse import ArgumentParser, Namespace
from pathlib import Path

from singsql.column_level_constructor import ColumnLevelConstructor
from singsql.resources import Resources
from singsql.sub_schema_constructor import SubSchemaConstructor
from singsql.table_level_constructor import TableLevelConstructor

parser = ArgumentParser(prog="singsql")

parser.add_argument(
    "db_uri", help="Source database URI"
)

parser.add_argument(
    "desc_path", help="Path to the description CSV file"
)

parser.add_argument(
    "output_path", help="Path to the output CSV file"
)

parser.add_argument(
    "--config_path", "-cf",
    help="Path to config file",
    default="config/singsql.yaml"
)

def process(args: Namespace):
    resources = Resources(Path(args.config_path))
    print(resources.model)
    # table_constructor = TableLevelConstructor(
    #     object
    # )
    # column_constructor = ColumnLevelConstructor(
    #     object
    # )
    # constructor = SubSchemaConstructor(
    #     table_constructor, column_constructor
    # )

