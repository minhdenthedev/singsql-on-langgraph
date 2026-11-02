from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from pydantic import SecretStr

load_dotenv()


def get_default_model(
    temperature: float = 0.0, top_p: float = 0.1,
    enable_thinking: bool = False,
) -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("BASE_URL", ""),
        model=os.getenv("MODEL", ""),
        api_key=SecretStr(os.getenv("API_KEY", "")),
        temperature=temperature,
        top_p=top_p,
        extra_body={
            "extra_body": {
                "chat_template_kwargs": {
                    "enable_thinking": enable_thinking,
                },
            },
        },
    )


def get_default_controller(
    temperature: float = 0.0, top_p: float = 0.1,
    enable_thinking: bool = False,
) -> ChatOpenAI:
    return ChatOpenAI(
        base_url=os.getenv("CONTROLLER_BASE_URL", ""),
        model=os.getenv("CONTROLLER_MODEL", ""),
        api_key=SecretStr(os.getenv("CONTROLLER_API_KEY", "")),
        temperature=temperature,
        top_p=top_p,
        extra_body={
            "extra_body": {
                "chat_template_kwargs": {
                    "enable_thinking": enable_thinking,
                },
            },
        },
    )

