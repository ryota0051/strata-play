---
name: play
description: Strata に対してゲームを1エピソード実行し、結果を要約する。「プレイさせて」「実験を回して」と言われたときに使う。
---

# play

引数: ゲーム名(省略時は configs/default.yaml の値)、`--model`、`--max-turns` など。

1. `uv run python scripts/check_server.py` で Strata の疎通を確認する。失敗したら原因を伝えて止める(Strata の起動はユーザーが行う)。
2. `uv run strata-play --game <ゲーム> [オプション]` を実行する。時間がかかる場合はバックグラウンドで実行する。
3. 出力されたログのパスを使い、`log-analyst` エージェントで結果をまとめる。
4. 結果をユーザーに伝え、experiments/ に記録するか確認する。記録するときは `docs/harness/templates/experiment.md` を使い、連番は experiments/ の既存ファイルから決める。
