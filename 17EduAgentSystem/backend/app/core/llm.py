"""Shared Tongyi model configuration for all education agents."""

from functools import lru_cache
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi


DEFAULT_RAG_CONFIG = Path(
    r"D:\pycharm\PyCharmMiscProject\AI大模型RAG与智能体开发_Agent项目\config\rag.yml"
)


@lru_cache(maxsize=1)
def load_rag_config() -> dict:
    load_dotenv()
    config_path = Path(os.getenv("RAG_CONFIG_PATH", str(DEFAULT_RAG_CONFIG)))
    if not config_path.is_file():
        raise FileNotFoundError(f"RAG config file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}
    if not config.get("chat_model_name"):
        raise ValueError(f"chat_model_name is missing in {config_path}")
    return config


def get_chat_model(**kwargs) -> ChatTongyi:
    return ChatTongyi(model=load_rag_config()["chat_model_name"], **kwargs)


def get_chat_model_name() -> str:
    return str(load_rag_config()["chat_model_name"])
