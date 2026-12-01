"""1エピソードを実行し、runs/ に JSONL でログを残す。ログ形式: docs/agent/run-log.md"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from strata_play.agent.loop import EpisodeSummary, run_episode
from strata_play.games import create_game
from strata_play.llm.client import LLMClient, LLMConfig


def run(
    game_name: str,
    config: LLMConfig,
    system_prompt: str,
    max_turns: int,
    runs_dir: Path = Path("runs"),
    game_options: dict[str, Any] | None = None,
) -> tuple[EpisodeSummary, Path]:
    runs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    log_path = runs_dir / f"{stamp}_{game_name}.jsonl"
    game_options = game_options or {}

    game = create_game(game_name, **game_options)
    client = LLMClient(config)

    with log_path.open("w", encoding="utf-8") as f:

        def log(event: dict[str, Any]) -> None:
            f.write(json.dumps(event, ensure_ascii=False, default=str) + "\n")
            f.flush()

        # api_key はログに残さない
        log(
            {
                "event": "meta",
                "game": game_name,
                "game_options": game_options,
                "model": config.model,
                "base_url": config.base_url,
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
                "max_turns": max_turns,
                "started_at": stamp,
            }
        )
        summary = run_episode(game, client, system_prompt, max_turns, log)
    return summary, log_path
