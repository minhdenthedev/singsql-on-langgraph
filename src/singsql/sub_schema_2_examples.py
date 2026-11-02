import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import cast, List

from langchain_core.language_models import BaseChatModel

from singsql.example import (
    Example, ExampleLangchainOutput,
    MultipleExampleLangchainOutput,
)
from singsql.sub_schema import ColumnLevelSubSchema


@dataclass
class SubSchema2Examples:
    """Interface for generators that take sub-schema and generate examples"""
    model: BaseChatModel
    difficulties: list[str]
    n_per_difficulty: int
    dialect: str

    def __post_init__(self):
        self.structured_model = self.model.with_structured_output(
            MultipleExampleLangchainOutput,
        )

    def execute(
        self, sub_schema: ColumnLevelSubSchema, topic: str | None = None,
        additional_context: str | None = None,
    ) -> list[Example]:
        """Generate examples with given sub-schema"""
        examples = []
        if topic:
            topic_text = (f" liên quan tới {topic}. Hãy đưa ra các câu hỏi "
                          f"xoay quanh nghiệp vụ đó khi đưa ra ví dụ.")
        else:
            topic_text = "."

        if additional_context:
            additional_text = (f"\n\nDưới đây là mô tả nghiệp vụ của CSDL:\n"
                               f"{additional_context}")
        else:
            additional_text = ""

        for difficulty in self.difficulties:
            prompt = f"""
            Bạn là một giáo viên giảng dạy phân tích dữ liệu bằng SQL. Dựa trên danh 
            sách bảng và cột tôi đưa cho bạn, hãy đưa ra các ví dụ cho học viên thực 
            hành.
            
            Mỗi ví dụ bao gồm 2 phần:
            - `text`: Câu hỏi nghiệp vụ trong ngôn ngữ tự nhiên.
            - `sql`: Câu lệnh SQL tương ứng để trả lời câu hỏi nghiệp vụ đó
            
            Đầu ra của bạn phải đảm bảo các điều kiện sau:
            - Câu hỏi luôn ngắn gọn trong một câu.
            - Sử dụng SQL tương thích với {self.dialect}.
            - Đưa ra chính xác {self.n_per_difficulty} ví dụ.
            - Các ví dụ chỉ được phép ở độ khó {difficulty}.
            
            Bạn BẮT BUỘC phải trả về đầu ra ở dạng **danh sách các JSON** như sau:
            [
                {{`text`: ..., `sql`:...}},     # ví dụ 1
                {{`text`: ..., `sql`:...}},     # ví dụ 2
                ...
                {{`text`: ..., `sql`:...}},     # ví dụ {self.n_per_difficulty}
            ]
            Bạn chỉ được phép trả về plain text, tuyệt đối không thêm Markdown, 
            code fences hay bất kỳ lời giải thích hoặc nhận xét nào của bạn.
            
            Dưới đây là một phần nhỏ schema của một database{topic_text}
            {json.dumps(asdict(sub_schema), indent=2)}{additional_text}
            
            Hãy đưa cho học viên chính xác {self.n_per_difficulty} ví dụ, tuân theo 
            các điều kiện tôi đã dặn bạn.
            """

            response = self.structured_model.invoke(prompt)
            raw_examples = cast(MultipleExampleLangchainOutput, cast(object, response))
            examples_batch = [
                Example(
                    sql=ex.sql,
                    text=ex.text,
                    difficulty=difficulty,
                )
                for ex in raw_examples.examples
            ]
            examples.extend(examples_batch)

        return examples
