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
| [EXP-002 dungeon / Qwen3.8 IQ3_XXS / 同じ条件で10回](EXP-002-dungeon-qwen38-iq3xxs-repeat.md) | 10回ともクリア。4回は鍵の手前で位置を数え違えて壁に1回ぶつかった | done |
| [EXP-003 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(全体が見える)](EXP-003-dungeon-maze1.md) | 10回ともクリア(最短53ターンが6回)。推論が打ち切られて計画が崩れた回は2〜4ターン遠回り | done |
| [EXP-004 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(視界2マス)](EXP-004-dungeon-maze1-vision2.md) | 10回ともクリア(平均64ターン)。失敗は1手目の当てずっぽう、盤面の読み違い、ツールの呼び忘れ | done |
<!-- index:end -->
