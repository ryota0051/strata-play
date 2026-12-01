---
title: agent(エージェントのループ)
summary: ループの仕組み、ツールの変換、実行ログの形式
not_here: 個別ゲームのルールやツール、Strata の接続設定
---

# agent(エージェントのループ)

コード: `src/strata_play/agent/`、`src/strata_play/runner.py`

<!-- index:start -->
<!-- 自動生成: scripts/gen_index.py。手で編集しない -->
| 領域 | 内容 |
|---|---|
| [agent の判断(ADR)](decisions/README.md) | エージェントのループとツール設計に関する ADR |

| ファイル | 内容 |
|---|---|
| [エージェントのループ](loop.md) | 1ターンの流れ、ツールを呼ばなかったときの扱い、終了条件 |
| [実行ログの形式](run-log.md) | runs/*.jsonl の各イベントの項目 |
<!-- index:end -->
