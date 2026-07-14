"""Shared invocation helpers used by the outline sub-agents."""

import json
import re
from typing import Any

from langchain.messages import HumanMessage, SystemMessage

from ...core.llm import get_chat_model


def extract_json(text: str) -> dict[str, Any]:
    """Extract the first JSON object from a model response."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("模型没有返回合法 JSON 对象")
    return json.loads(cleaned[start : end + 1], strict=False)


def invoke_json_agent(system_prompt: str, user_prompt: str) -> dict[str, Any]:
    """Invoke one specialised sub-agent and parse its structured JSON output."""
    response = get_chat_model().invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    )
    return extract_json(str(response.content))

