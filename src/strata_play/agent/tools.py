"""ゲームの ToolSpec を OpenAI のツール形式に変換する。仕様: docs/agent/loop.md"""

from __future__ import annotations

from typing import Any

from strata_play.games.base import ToolSpec


def to_openai_tools(specs: list[ToolSpec]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": s.name,
                "description": s.description,
                "parameters": s.parameters,
            },
        }
        for s in specs
    ]
