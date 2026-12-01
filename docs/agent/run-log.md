---
title: 実行ログの形式
summary: runs/*.jsonl の各イベントの項目
---

# 実行ログの形式

コード: `src/strata_play/runner.py`、`src/strata_play/agent/loop.py`

1行に1イベントの JSONL で、`runs/<日時>_<ゲーム>.jsonl` に保存します。API キーは記録しません。

| event | 主な項目 |
|---|---|
| meta | game, model, base_url, temperature, max_tokens, max_turns, started_at |
| reset | observation(初期状態) |
| llm | turn, content, reasoning(推論の中身), tool_calls, latency_s, usage |
| step | turn, action, args, reward, done, info(error があれば失敗), observation(行動後の状態) |
| summary | turns, done, total_reward, tool_errors |

reset と step の observation は 2026-12-01 に追加しました(agent-0002)。llm の reasoning と meta の max_tokens はそのあとに追加しました(llm-0002)。それより前のログにはありません。

再生: `uv run python scripts/replay.py runs/<file>.jsonl`、または実験管理画面(`experiments/dashboard.html`)。
