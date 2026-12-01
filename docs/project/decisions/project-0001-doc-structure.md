---
title: project-0001 ドキュメントを領域ごとに分け、SSOT にする
summary: docs を領域別に分け、目次は frontmatter から自動生成する
status: accepted
date: 2026-12-01
---

# project-0001 ドキュメントを領域ごとに分け、SSOT にする

## 状況

LLM(Claude Code)に文書を読ませて作業する。llm の作業中にゲームの話が入る、ダンジョンの作業中にマインスイーパーの話が入る、といったコンテキストの混ざりを避けたい。セッションが切り替わっても作業を続けられるようにもしたい。

## 決定

- docs を `project / llm / agent / games/<ゲーム> / harness` に分け、各領域は他の領域の詳細を書かない。
- 事実は1か所にだけ書き、他からはリンクする。コードが正になるもの(ツール定義など)はコードのパスを書く。
- 各ファイルの frontmatter(title, summary, not_here)を目次の元にし、各ディレクトリの README.md の目次は `scripts/gen_index.py` で生成する。
- サブディレクトリの CLAUDE.md から、その領域の文書だけを `@` で読み込む。
- 作業の経緯は worklog、判断の理由は ADR、現在の仕様は docs に分ける。

## 検討した案

- 1枚の目次にすべて並べる: 領域をまたいでファイル名が目に入るため却下。
- 手書きの目次: 本文とずれるため却下。

## 影響

- 新しいファイルを足したら `uv run python scripts/gen_index.py` を実行する(テストで未更新を検出する)。
