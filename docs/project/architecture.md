---
title: 層の構成と依存の向き
summary: games / agent / llm / runner の役割分担と、どの層がどの層を知ってよいか
not_here: 各層の内部仕様(各領域の README から)
---

# 層の構成と依存の向き

```
cli → runner → agent → games
                 ↓
                llm
```

| 層 | 場所 | 役割 | 知ってよい層 | 詳細 |
|---|---|---|---|---|
| games | `src/strata_play/games/` | ゲームのルールと状態。行動を ToolSpec で公開する | なし | [games](../games/README.md) |
| llm | `src/strata_play/llm/` | Strata との通信 | なし | [llm](../llm/README.md) |
| agent | `src/strata_play/agent/` | 観測 → LLM → ツール実行のループ | games, llm | [agent](../agent/README.md) |
| runner / cli | `src/strata_play/runner.py`, `cli.py` | 設定の読み込み、実行、ログ保存 | すべて | [agent/run-log.md](../agent/run-log.md) |

## 守ること

- games は LLM やプロンプトのことを知りません。ゲームのテストは LLM なしで動きます。
- llm はゲームのことを知りません。接続先は環境変数だけで切り替えます。
- ゲーム同士は互いを参照しません。
