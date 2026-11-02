import logging
from argparse import ArgumentParser, Namespace
from pathlib import Path

from singsql.column_level_constructor import ColumnLevelConstructor
from singsql.configuration_error import ConfigurationError
from singsql.dataset_generator import DatasetGenerator
from singsql.example_generator import ExampleGenerator
from singsql.logic_validator import LogicValidator
from singsql.metadata_context import MetadataContext
from singsql.resources import Resources
from singsql.sql_executor import SQLExecutor
from singsql.sub_schema_2_examples import SubSchema2Examples
from singsql.sub_schema_constructor import SubSchemaConstructor
from singsql.table_level_constructor import TableLevelConstructor

logging.basicConfig(
    level=logging.INFO,
)

parser = ArgumentParser(prog="singsql")

parser.add_argument(
    "dialect", help="Type of source database's engine",
    choices=["mysql", "sqlite"], default="sqlite",
)

parser.add_argument(
    "db_uri", help="Source database URI",
)

parser.add_argument(
    "desc_path", help="Path to the description CSV file",
)

parser.add_argument(
    "output_path", help="Path to the output JSONL file",
)

parser.add_argument(
    "--config_path", "-cf",
    help="Path to config file",
    default="config/singsql.yaml",
)


def validate(args: Namespace):
    parsed_output_path = Path(args.output_path)
    if parsed_output_path.suffix != ".jsonl":
        raise ConfigurationError(
            f"Invalid output file. Expected `.jsonl` format, "
            f"got {parsed_output_path.resolve()}",
        )
    parsed_config_path = Path(args.config_path)
    if parsed_config_path.suffix != ".yaml":
        raise ConfigurationError(
            f"Invalid config file. Expects `.yaml` format, "
            f"got {parsed_config_path.resolve()}",
        )


def process(args: Namespace):
    validate(args)
    resources = Resources(Path(args.config_path))
    metadata_context = MetadataContext()
    table_constructor = TableLevelConstructor(
        object,
    )
    column_constructor = ColumnLevelConstructor(
        object,
    )
    constructor = SubSchemaConstructor(
        table_constructor, column_constructor,
    )
    model = resources.model
    ss_2_example = SubSchema2Examples(
        model,
        ["easy", "medium", "hard"],
        3,
        args.dialect,
    )

    logic_validator = LogicValidator(model)
    sql_executor = SQLExecutor(args.db_uri)
    example_generator = ExampleGenerator(
        ss_2_example,
        logic_validator,
        sql_executor,
        metadata_context=metadata_context,
        checkpoint_path=args.output_path,
    )
    dataset_generator = DatasetGenerator(
        constructor,
        example_generator
    )

    _ = dataset_generator.generate(
        w=resources.generator_params["w"],
        s=resources.generator_params["s"],
        tc=resources.generator_params["tc"]
    )
