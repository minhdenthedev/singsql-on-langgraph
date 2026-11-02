from dataclasses import dataclass
import logging

from singsql.example import Example
from singsql.example_filter import ExampleFilter
from singsql.example_generator import ExampleGenerator
from singsql.focus_schema import FocusSchema
from singsql.sub_schema_constructor import SubSchemaConstructor


logger = logging.getLogger(__name__)


@dataclass
class DatasetGenerator:
    sub_schema_constructor: SubSchemaConstructor
    example_generator: ExampleGenerator
    focus_schema: FocusSchema | None = None
    example_filter: ExampleFilter | None = None

    def generate(self, w: int, s: int, tc: int) -> list[Example]:
        logger.info("Generating dataset...")
        sub_schemas = self.sub_schema_constructor.get_sub_schemas(w, s, tc)
        examples = self.example_generator.execute(sub_schemas)
        if self.focus_schema:
            focus_sub_schemas = self.focus_schema.find_focusing_schemas(examples)
            focused_examples = self.example_generator.execute(focus_sub_schemas)
            examples.extend(focused_examples)
        if self.example_filter:
            examples = self.example_filter.apply(examples)
        return examples
