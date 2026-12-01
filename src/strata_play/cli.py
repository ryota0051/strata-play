"""コマンドライン: uv run strata-play --game dungeon"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml
from rich.console import Console

from strata_play.llm.client import LLMClient, LLMConfig
from strata_play.runner import run

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Strata 経由で LLM にゲームをプレイさせる")
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "default.yaml")
    parser.add_argument("--game")
    parser.add_argument("--model")
    parser.add_argument("--max-turns", type=int)
    args = parser.parse_args()

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    game = args.game or cfg["game"]
    max_turns = args.max_turns or cfg["max_turns"]
    prompt = (ROOT / cfg["system_prompt"]).read_text(encoding="utf-8")
    sampling = {"temperature": cfg.get("temperature"), "max_tokens": cfg.get("max_tokens")}
    llm = LLMConfig.from_env(model=args.model, **sampling)
    if not llm.model:
        # 未指定ならサーバが提供しているモデルを使う(Strata は通常1つだけ提供する)
        models = LLMClient(llm).list_models()
        if not models:
            parser.error("サーバにモデルがありません。STRATA_MODEL か --model で指定してください")
        llm = LLMConfig.from_env(model=models[0], **sampling)

    # game_options は設定ファイルのゲーム用。--game で別のゲームにしたときは使わない
    game_options = cfg.get("game_options") or {} if game == cfg["game"] else {}

    console = Console()
    console.print(
        f"[bold]game[/]={game} {game_options} model={llm.model} max_tokens={llm.max_tokens}"
    )
    summary, log_path = run(game, llm, prompt, max_turns, ROOT / "runs", game_options)
    console.print(summary)
    console.print(f"ログ: {log_path}")


if __name__ == "__main__":
    main()
