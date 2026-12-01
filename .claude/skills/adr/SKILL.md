---
name: adr
description: 判断の記録(ADR)を作る。設計や方針を決めたとき、案を比べて1つを選んだときに使う。
---

# adr

引数: 領域(project / llm / agent / games/<ゲーム> / harness)と、決めたこと。

1. 置き場所は `docs/<領域>/decisions/`。harness の場合は `docs/harness/decisions/` を作る(README.md も作る)。
2. 連番はその領域の既存の ADR の最大値 + 1。ファイル名は `<領域名>-NNNN-<英小文字の短い名前>.md`(ゲームの場合は領域名にゲーム名を使う)。
3. `docs/harness/templates/adr.md` の形式で書く。frontmatter の status は、ユーザーが決めたものは `accepted`、提案なら `proposed`。
4. 既存の ADR を置き換える場合は、古い ADR の status を `superseded` にし、本文の先頭に新しい ADR へのリンクを足す。それ以外の変更はしない。
5. 決定によって仕様が変わるなら、対応する docs も更新する(仕様の正は docs、理由の正は ADR)。
6. `uv run python scripts/gen_index.py` を実行する。
7. 今日の作業記録(`worklog/YYYY-MM/YYYY-MM-DD.md`)に `[領域] ... → <ADR 番号>` を1行足す。
