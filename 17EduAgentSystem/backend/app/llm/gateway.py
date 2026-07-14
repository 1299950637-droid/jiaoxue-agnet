"""Lazy LLM factory and the single model access boundary."""

from functools import lru_cache
from threading import Lock
from typing import Any

from ..core.config import Settings, get_settings
from ..core.logging import get_logger
from .fake import FakeChatModel


logger = get_logger(__name__)


class LLMGateway:
    """Build models lazily so application startup does not call external APIs."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self._model: Any | None = None
        self._lock = Lock()

    @property
    def model_name(self) -> str:
        return "fake" if self.settings.llm_provider == "fake" else self.settings.llm_model

    def get_chat_model(self, **overrides):
        if overrides:
            return self._build_model(**overrides)
        if self._model is None:
            with self._lock:
                if self._model is None:
                    self._model = self._build_model()
        return self._model

    def _build_model(self, **overrides):
        if self.settings.llm_provider == "fake":
            logger.warning("fake_llm_enabled")
            return FakeChatModel()

        if self.settings.llm_provider == "ollama":
            try:
                from langchain_ollama import ChatOllama
            except ImportError as exc:
                raise RuntimeError(
                    "缺少 Ollama 依赖，请执行 pip install langchain-ollama"
                ) from exc
            options = {
                "model": self.settings.llm_model,
                "base_url": self.settings.ollama_base_url,
                "temperature": self.settings.llm_temperature,
                "num_predict": self.settings.llm_max_tokens,
            }
            options.update(overrides)
            options = {key: value for key, value in options.items() if value is not None}
            logger.bind(
                provider="ollama",
                model=self.settings.llm_model,
                base_url=self.settings.ollama_base_url,
            ).info("llm_initialized")
            return ChatOllama(**options)

        # Importing provider SDKs here is intentional: health endpoints and
        # non-LLM tests remain available even when optional provider packages
        # are not installed.
        try:
            from langchain_community.chat_models.tongyi import ChatTongyi
        except ImportError as exc:
            raise RuntimeError(
                "缺少通义模型依赖，请执行 pip install -r requirements.txt"
            ) from exc

        options = {
            "model": self.settings.llm_model,
            "temperature": self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_tokens,
            "streaming": self.settings.llm_streaming,
            "max_retries": self.settings.llm_max_retries,
            "request_timeout": self.settings.llm_timeout_seconds,
        }
        options.update(overrides)
        options = {key: value for key, value in options.items() if value is not None}
        logger.bind(provider="tongyi", model=self.settings.llm_model).info("llm_initialized")
        return ChatTongyi(**options)


@lru_cache(maxsize=1)
def get_llm_gateway() -> LLMGateway:
    return LLMGateway()
