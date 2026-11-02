from abc import ABC, abstractmethod
from dataclasses import dataclass
from langchain.chat_models import BaseChatModel
from langchain_core.messages import SystemMessage, HumanMessage

from singsql.example import Example


@dataclass
class LogicValidator:
    """Validate example logic"""
    model: BaseChatModel
    system_prompt: str = """
    You are SQL logic checker. Given a pair of natural language question and SQL 
    statement, your task is to determine whether or not the logic of the SQL 
    statement is correct.
    
    Do not include any explanations nor comments in your answer. Return exactly 0/1
    as an indicator for correctness.
    If the logic is correct, return EXACTLY 1.
    If the logic is incorrect, return EXACTLY 0.
    """.strip()

    def is_valid(self, example: Example) -> bool:
        """Return True if the example is valid; otherwise False"""
        response = self.model.invoke(
            [
                SystemMessage(content=self.system_prompt),
                HumanMessage(
                    content=f"Is the logic correct for the following pair of question and SQL.\n"
                            f"- Question: {example.text}\n"
                            f"- SQL: {example.sql}"
                    )
            ]
        )
        try:
            result = int(str(response.content))
        except ValueError:
            result = 0

        return result == 1
