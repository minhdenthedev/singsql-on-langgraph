import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypedDict

import yaml
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from singsql.configuration_error import ConfigurationError


logger = logging.getLogger(__name__)


@dataclass
class Resources:
    config_path: Path

    @property
    def generator_params(self) -> dict[str, int]:
        if "generator" not in self.config:
            raise ConfigurationError(
                f"Missing `generator` field in {self.config_path.resolve()}"
            )
        generator_config = self.config["generator"]
        mandatory_fields = [
            "window", "stride", "table_count"
        ]
        for field in mandatory_fields:
            if field not in generator_config:
                raise ConfigurationError(
                    f"Missing `{field}` field in `generator` field. File:"
                    f"{self.config_path.resolve()}",
                )

        return TypedDict("GeneratorParams", {
            "w": generator_config["window"],
            "s": generator_config["stride"],
            "tc": generator_config["table_count"]
        })

    @property
    def config(self) -> dict[str, Any]:
        logger.info("Loading resources from config...")
        with self.config_path.open("r") as f:
            config = yaml.safe_load(f)

        return config

    @property
    def model(self) -> BaseChatModel:
        if "model" not in self.config:
            raise ConfigurationError(
                f"Missing `llm` field in {self.config_path.resolve()}",
            )
        llm_config = self.config["model"]
        mandatary_fields = [
            "provider",
            "name",
            "api_key",
            "temperature",
            "enable_thinking"
        ]
        for field in mandatary_fields:
            if field not in llm_config:
                raise ConfigurationError(
                    f"Missing `{field}` field in `llm` field. File:"
                    f"{self.config_path.resolve()}",
                )

        try:
            base_url = llm_config["base_url"]
        except KeyError:
            base_url = None

        match llm_config["provider"]:
            case "openai":
                model = ChatOpenAI(
                    base_url=base_url,
                    model=llm_config["name"],
                    api_key=SecretStr(llm_config["api_key"]),
                    temperature=float(llm_config["temperature"]),
                    extra_body={
                        "extra_body": {
                            "chat_template_kwargs": {
                                "enable_thinking": llm_config["enable_thinking"]
                            }
                        }
                    }
                )
            case _:
                raise NotImplementedError("Only support OpenAI-compatible LLMs")

        return model
