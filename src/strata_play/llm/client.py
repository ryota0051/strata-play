"""Strata(OpenAI 互換 API)との通信。仕様: docs/llm/strata-api.md

接続先は環境変数で切り替える。ゲームやエージェントのロジックはここに書かない。
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI


@dataclass(frozen=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str
    temperature: float = 0.2
    # 推論を含む出力の上限。小さいと Strata が推論を途中で打ち切る(docs/llm/decisions/llm-0002)
    max_tokens: int = 8192

    @classmethod
    def from_env(cls, **overrides: Any) -> LLMConfig:
        load_dotenv()
        values = {
            "base_url": os.getenv("STRATA_BASE_URL", "http://127.0.0.1:8080/v1"),
            "api_key": os.getenv("STRATA_API_KEY", "local"),
            "model": os.getenv("STRATA_MODEL", ""),
        }
        values.update({k: v for k, v in overrides.items() if v is not None})
        return cls(**values)


@dataclass
class ChatResult:
    message: Any  # openai の ChatCompletionMessage
    latency_s: float
    usage: dict[str, Any] | None


class LLMClient:
    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        self._client = OpenAI(base_url=config.base_url, api_key=config.api_key)

    def list_models(self) -> list[str]:
        return [m.id for m in self._client.models.list().data]

    def chat(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> ChatResult:
        start = time.perf_counter()
        resp = self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            tools=tools or None,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
        latency = time.perf_counter() - start
        usage = resp.usage.model_dump() if resp.usage else None
        return ChatResult(resp.choices[0].message, latency, usage)
