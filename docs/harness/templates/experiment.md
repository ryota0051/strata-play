---
title: 実験ノートの雛形
summary: experiments/ に実験を記録するときにコピーする雛形
---

<!--
---
title: EXP-NNN <ゲーム> / <モデル> / <変えた条件>
summary: <結果を1行で。予定の段階では目的を1行で>
date: YYYY-MM-DD
id: EXP-NNN
status: planned        # planned(予定)/ running(実施中)/ done(実施済み)
game: <ゲーム名>
model: <API 上のモデル ID>
conditions:            # 変える条件と主な設定。自由な key: value
  map: default
  temperature: 0.2
  max_turns: 50
  prompt: configs/prompts/system.md
logs: []               # 実施したら experiments/logs/ に写したログを足す(例: logs/20261201-162313_dungeon.jsonl)
---
-->

# EXP-NNN <ゲーム> / <モデル> / <変えた条件>

数値(クリア、ターン数、エラー、応答時間、トークン)はログから `experiments/experiments.json` に自動で集計され、実験管理画面に表示されます。本文には数値を書き写さず、条件の補足と気づきを書きます。

## 目的

## 条件の補足

- 環境: [docs/llm/environment.md](../docs/llm/environment.md) のとおり(違う点だけ書く)

## 気づき

事実:

推測:

## 次にやること

## 記事に使うか
