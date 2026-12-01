---
title: hooks と権限
summary: 何を止め、何を自動化しているか。設定の正は .claude/settings.json と .claude/hooks/
---

# hooks と権限

設定の正は `.claude/settings.json` と `.claude/hooks/*.py` です。ここには目的だけを書きます。

## 権限(permissions)

- allow: `uv run`、`uv sync`、読み取り系の git コマンド
- ask: `git commit`、`git push`、`npx qiita publish`(記事の投稿。project-0004)
- deny: `.env` の読み書き、`runs/` の編集、`pip install`、force push

## hooks

hooks は Windows でも動くよう Python で書き、`uv run --no-sync python` で実行します。

| hook | 時点 | 内容 |
|---|---|---|
| `guard_command.py` | Bash / PowerShell の実行前 | 再帰的な削除、force push、`reset --hard`、pip、ダウンロードしたスクリプトの直接実行、`.env` の表示を止める。実行ログ(`runs/`、`experiments/logs/`)への書き込み(リダイレクト、Set-Content、Out-File、tee、sed -i)は、書き込み先がログのパスのときだけ止める |
| `guard_edit.py` | Edit / Write の前 | `runs/`、`experiments/logs/`、`experiments/experiments.json`、`.env`、`uv.lock`、`.venv` の編集を止める。公開する可能性のあるファイル(article/、public/、docs/、experiments/、README.md)にユーザー名を含むパス、メールアドレス、トークンが入るのを止める |
| `after_edit.py` | Edit / Write の後 | .py に ruff format と ruff check --fix をかける。docs/ と experiments/ の .md を編集したら目次を再生成する。実験ノートを編集したら experiments.json を再生成する |

止めたときは終了コード 2 で理由を返し、Claude はその理由を読んでやり方を変えます。

## 個人設定

自分だけの設定は `.claude/settings.local.json` に書きます(git の対象外)。
