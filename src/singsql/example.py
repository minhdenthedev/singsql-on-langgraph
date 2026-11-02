from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field


@dataclass
class Example:
    sql: str
    text: str
    difficulty: str
    reasoning: str | None = None


class ExampleLangchainOutput(BaseModel):
    """An example to train a Text-2-SQL deep learning model"""
    sql: str = Field(
        description="The SQL statement that answer the natural language question",
    )
    text: str = Field(description="The natural language question")


class MultipleExampleLangchainOutput(BaseModel):
    examples: list[ExampleLangchainOutput]
