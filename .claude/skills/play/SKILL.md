---
name: play
description: Strata に対してゲームを1エピソード実行し、結果を要約する。「プレイさせて」「実験を回して」と言われたときに使う。
---

# play

引数: ゲーム名(省略時は configs/default.yaml の値)、`--model`、`--max-turns` など。

1. `uv run python scripts/check_server.py` で Strata の疎通を確認する。失敗したら原因を伝えて止める(Strata の起動はユーザーが行う)。
2. `uv run strata-play --game <ゲーム> [オプション]` を実行する。予定の実験ノートの conditions に `config` があれば `uv run strata-play --config <設定ファイル>` で実行する。時間がかかる場合はバックグラウンドで実行する。
3. 出力されたログのパスを使い、`log-analyst` エージェントで結果をまとめる。
4. 結果をユーザーに伝え、experiments/ に記録するか確認する。記録するときは次の手順で行う。
   1. ログを `experiments/logs/` に写す(`cp runs/<file> experiments/logs/`)。
   2. 予定の実験ノート(`status: planned`)があればそれを使い、なければ `docs/harness/templates/experiment.md` から作る。連番は experiments/ の既存ファイルから決める。
   3. frontmatter の `logs` にログを足し、`status` を `done`(続けて回すなら `running`)にする。
   4. 本文には数値を書き写さず、気づきと次にやることを書く(数値は experiments.json に自動で集計される)。
   5. `uv run python scripts/gen_experiments.py` を実行する(hook でも実行される)。
