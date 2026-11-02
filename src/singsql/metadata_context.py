from abc import ABC, abstractmethod

from singsql.sub_schema import ColumnLevelSubSchema


class MetadataContext(ABC):

    @abstractmethod
    def get_topic(self, sub_schema: ColumnLevelSubSchema) -> str | None:
        pass

    @abstractmethod
    def get_additional_context(self, sub_schema: ColumnLevelSubSchema) -> str | None:
        pass
