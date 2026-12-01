"""観測 → LLM → ツール実行 → 結果を返す、のループ。仕様: docs/agent/loop.md"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

from strata_play.agent.tools import to_openai_tools
from strata_play.games.base import Game


class ChatLike(Protocol):
    def chat(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> Any: ...


@dataclass
class EpisodeSummary:
    turns: int
    done: bool
    total_reward: float
    tool_errors: int


Logger = Callable[[dict[str, Any]], None]


def run_episode(
    game: Game,
    llm: ChatLike,
    system_prompt: str,
    max_turns: int = 50,
    log: Logger | None = None,
) -> EpisodeSummary:
    log = log or (lambda _event: None)
    tools = to_openai_tools(game.tools())
    initial = game.reset()
    log({"event": "reset", "observation": initial})
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"ゲーム開始。現在の状態:\n{initial}"},
    ]
    total_reward = 0.0
    tool_errors = 0

    for turn in range(1, max_turns + 1):
        result = llm.chat(messages, tools)
        msg = result.message
        calls = msg.tool_calls or []
        log(
            {
                "event": "llm",
                "turn": turn,
                "content": msg.content,
                # 推論の中身(Strata は reasoning_content で返す)。打ち切りの有無を後から確かめるため
                "reasoning": (getattr(msg, "model_extra", None) or {}).get("reasoning_content"),
                "tool_calls": [
                    {"name": c.function.name, "args": c.function.arguments} for c in calls
                ],
                "latency_s": result.latency_s,
                "usage": result.usage,
            }
        )
        messages.append(msg.model_dump(exclude_none=True))

        if not calls:
            # ツールを呼ばなかった場合は行動を促す
            tool_errors += 1
            messages.append({"role": "user", "content": "ツールを呼び出して行動してください。"})
            continue

        for call in calls:
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args, tool_errors = {}, tool_errors + 1
            step = game.step(call.function.name, args)
            total_reward += step.reward
            if "error" in step.info:
                tool_errors += 1
            log(
                {
                    "event": "step",
                    "turn": turn,
                    "action": call.function.name,
                    "args": args,
                    "reward": step.reward,
                    "done": step.done,
                    "info": step.info,
                    "observation": step.observation,
                }
            )
            messages.append({"role": "tool", "tool_call_id": call.id, "content": step.observation})
            if game.is_over:
                break
        if game.is_over:
            break

    summary = EpisodeSummary(turn, game.is_over, total_reward, tool_errors)
    log({"event": "summary", **summary.__dict__})
    return summary
