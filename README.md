# strata-play

ローカル推論エンジン [Strata](https://github.com/Niko1221/Strata) で動かした LLM に、ツール呼び出しでゲームをプレイさせる実験です。

## 使い方

1. Strata を起動する(`strata launch`)。
2. `.env.example` を `.env` にコピーし、`STRATA_MODEL` を設定する。
3. 実行する。

```powershell
uv sync
uv run python scripts/check_server.py
uv run strata-play --game dungeon
```

## 構成

- `src/strata_play/`: games / agent / llm の3層(`docs/project/architecture.md`)
- `docs/`: 仕様と判断の記録(入口は `docs/README.md`)
- `experiments/`: 実験ノート
- `worklog/`: 作業記録と現在の状態
- `.claude/`: Claude Code の設定、hooks、エージェント、スキル(`docs/harness/`)
