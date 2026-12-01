---
title: 実験ノート
summary: 実験ごとの条件と結果。雛形は docs/harness/templates/experiment.md
---

# 実験ノート

実験ごとに `EXP-NNN-<短い名前>.md` を1つ作ります。ログの解析には `log-analyst` エージェントを使います。

数値は `experiments.json`(自動生成)にまとまり、`dashboard.html` で見られます。開き方は [docs/harness/experiments-dashboard.md](../docs/harness/experiments-dashboard.md) にあります。

<!-- index:start -->
<!-- 自動生成: scripts/gen_index.py。手で編集しない -->
| ファイル | 内容 | 状態 |
|---|---|---|
| [EXP-001 dungeon / Qwen3.8 IQ3_XXS / 既定設定](EXP-001-dungeon-qwen38-iq3xxs.md) | 既定のマップを最短の15ターンでクリア。ツールエラー0、平均応答0.90秒 | done |
<!-- index:end -->
