import json
import logging
import os.path
from dataclasses import dataclass, asdict

from singsql.example import Example
from singsql.example_fixer import ExampleFixer
from singsql.metadata_context import MetadataContext
from singsql.reasoning_generator import ReasoningGenerator
from singsql.sql_executor import SQLExecutor
from singsql.logic_validator import LogicValidator
from singsql.sub_schema import ColumnLevelSubSchema
from singsql.sub_schema_2_examples import SubSchema2Examples

logger = logging.getLogger(__name__)


@dataclass
class ExampleGenerator:
    sub_schema_2_examples: SubSchema2Examples
    logic_validator: LogicValidator
    sql_executor: SQLExecutor
    reasoning_generator: ReasoningGenerator | None = None
    example_fixer: ExampleFixer | None = None
    metadata_context: MetadataContext | None = None
    top_level_topic: str | None = None
    top_level_context: str | None = None
    checkpoint_path: str | None = None

    def __post_init__(self):
        if self.checkpoint_path:
            if os.path.exists(self.checkpoint_path):
                os.unlink(self.checkpoint_path)

    def execute(self, sub_schemas: list[ColumnLevelSubSchema]) -> list[Example]:
        logger.info("Generating examples for sub-schemas...")
        examples = []
        for i, sub_schema in enumerate(sub_schemas):
            if self.metadata_context:
                topic = self.metadata_context.get_topic(sub_schema)
                additional_context = self.metadata_context.get_additional_context(
                    sub_schema,
                )
                if topic is None:
                    topic = self.top_level_topic
                if additional_context is None:
                    additional_context = self.top_level_context
                candidates = self.sub_schema_2_examples.execute(
                    sub_schema,
                    topic,
                    additional_context,
                )
            else:
                candidates = self.sub_schema_2_examples.execute(sub_schema)
            logger.debug(
                "[%s/%s schemas] - Generated %s candidates!", i + 1, len(sub_schemas),
                len(candidates),
            )
            for j, candidate in enumerate(candidates):
                if self.logic_validator.is_valid(candidate):
                    if self.sql_executor.is_executable(candidate.sql):
                        example = candidate
                    else:
                        if self.example_fixer:
                            example = self.example_fixer.fix(candidate)
                        else:
                            continue
                    if self.reasoning_generator:
                        example = self.reasoning_generator.generate(example)
                    examples.append(example)
                    if self.checkpoint_path:
                        with open(self.checkpoint_path, "a") as f:
                            f.write(f"{json.dumps(asdict(example))}\n")
                else:
                    logger.warning(
                        "[%s/%s schemas] - Logic validation failed for candidates "
                        "#%s:\n%s",
                        i + 1, len(sub_schemas), j, str(candidate),
                    )
            logger.info(
                "[%s/%s schemas] - Collected %s examples", i + 1, len(sub_schemas),
                len(examples),
            )

        return examples
