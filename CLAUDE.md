# strata-play

Strata(ローカル推論エンジン)で動かした LLM に、ツール呼び出しでゲームをプレイさせる実験。結果は Qiita 記事にする。

このファイルには案内とルールだけを書く。中身は docs/ に置く。

## 最初に読むもの

- 今の状態と次にやること: @worklog/STATUS.md
- 必要になったら: `docs/README.md` → 関係する領域の README.md の順にたどる。関係のない領域の文書は読まない。

| 知りたいこと | 入口 |
|---|---|
| 目的、層の構成、用語 | `docs/project/README.md` |
| Strata の API、接続、実験環境 | `docs/llm/README.md` |
| エージェントのループ、実行ログ | `docs/agent/README.md` |
| ゲームの共通インターフェース、各ゲーム | `docs/games/README.md` |
| 文書の書き方、hooks、スキル | `docs/harness/README.md` |
| 実験の結果 | `experiments/README.md` |

## ルール

- 回答と文書は日本語で書く。
- Python は uv で扱う。`pip install` は使わない。依存の追加は `uv add`、実行は `uv run`。
- 層の依存の向きを守る(`docs/project/architecture.md`)。games は LLM を知らない。
- 文書は `docs/harness/doc-rules.md` に従う。要点:
  - 事実は1か所にだけ書き、ほかからはリンクする。コードが正のものはコードのパスを書く。
  - 領域を混ぜない。ゲーム同士の文書は互いを参照しない。
  - frontmatter(title, summary)を必ず書き、追加や変更のあとは `uv run python scripts/gen_index.py` を実行する。
  - 判断をしたら ADR を書く。作業記録は事実の置き場所にしない。
- `runs/` の実行ログは編集しない(実験の記録のため)。
- `.env` は読まない、書かない。

## よく使うコマンド

```powershell
uv run pytest
uv run ruff check . ; uv run ruff format .
uv run python scripts/check_server.py      # Strata の疎通確認
uv run strata-play --game dungeon          # 1エピソード実行
uv run python scripts/replay.py runs/<file>.jsonl
uv run python scripts/gen_index.py         # 目次の生成
uv run python scripts/gen_experiments.py   # experiments.json の生成
uv run python -m http.server 8765 -d experiments   # 実験管理画面 → http://127.0.0.1:8765/dashboard.html
npx qiita preview                          # 記事のプレビュー → http://localhost:8888(本文は public/)
```

記事の投稿(`npx qiita publish`)は、必ずユーザーの指示を受けてから行う(project-0004)。

## スキルとエージェント

| 名前 | 用途 |
|---|---|
| `/play` | Strata に対して1エピソード実行し、結果を要約する |
| `/check-server` | Strata の疎通確認 |
| `/add-game` | 新しいゲームを追加する |
| `/adr` | ADR を作る |
| `/handoff` | セッションの終わりに STATUS と作業記録を更新する |
| `/yomiyasu` | 日本語の推敲(記事の仕上げ) |
| `code-reviewer` エージェント | コードのレビュー |
| `ja-reviewer` エージェント | docs と記事の日本語レビュー(yomiyasu の lint を使う) |
| `log-analyst` エージェント | `runs/` のログを集計する |
