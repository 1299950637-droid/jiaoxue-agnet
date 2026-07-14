"""Deterministic model used by tests and explicitly enabled demos."""

from dataclasses import dataclass
from typing import Any


@dataclass
class FakeMessage:
    content: str


class FakeChatModel:
    model_name = "fake"
    is_simulated = True

    def invoke(self, messages: Any, **kwargs) -> FakeMessage:
        return FakeMessage(content="这是测试模型生成的固定响应。")

    async def ainvoke(self, messages: Any, **kwargs) -> FakeMessage:
        return self.invoke(messages, **kwargs)
