"""Strata の起動とツール呼び出しの疎通を確認する。

使い方: uv run python scripts/check_server.py
"""

from __future__ import annotations

import sys

from strata_play.llm.client import LLMClient, LLMConfig

PING_TOOL = {
    "type": "function",
    "function": {
        "name": "ping",
        "description": "疎通確認用のツール。必ず message に 'pong' を入れて呼び出す。",
        "parameters": {
            "type": "object",
            "properties": {"message": {"type": "string"}},
            "required": ["message"],
        },
    },
}


def main() -> int:
    config = LLMConfig.from_env()
    client = LLMClient(config)
    print(f"base_url: {config.base_url}")
    try:
        models = client.list_models()
    except Exception as e:  # noqa: BLE001
        print(f"[NG] サーバに接続できません: {e}")
        print("     strata launch で起動しているか確認してください")
        return 1
    print(f"[OK] models: {models}")

    if not config.model:
        config = LLMConfig.from_env(model=models[0])
        client = LLMClient(config)
        print(f"     STRATA_MODEL が未設定のため {config.model} を使います")

    result = client.chat(
        [{"role": "user", "content": "ping ツールを呼び出してください。"}], [PING_TOOL]
    )
    calls = result.message.tool_calls or []
    if calls:
        c = calls[0].function
        print(f"[OK] tool call: {c.name}({c.arguments}) latency={result.latency_s:.2f}s")
        return 0
    print(f"[NG] ツールが呼ばれませんでした: {result.message.content!r}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
