---
title: エージェントとスキル
summary: 用意したサブエージェントとスキルの役割と使いどころ。定義の正は .claude/agents/ と .claude/skills/
---

# エージェントとスキル

定義の正は `.claude/agents/*.md` と `.claude/skills/*/SKILL.md` です。一覧は CLAUDE.md にもあります。

## 役割の分け方

- レビューはコード用(`code-reviewer`)と日本語用(`ja-reviewer`)に分ける。観点が混ざらないようにするため。
- レビュー用のエージェントは指摘だけを返し、ファイルを変更しない。
- 実験ログの集計は `log-analyst` に任せ、メインの会話にログ全体を読み込まない。

## 作業の流れ

| 場面 | 使うもの |
|---|---|
| セッションの開始 | CLAUDE.md が `worklog/STATUS.md` を読み込む |
| Strata につながらない | `/check-server` |
| 実験 | `/play` → `log-analyst` → experiments/ に記録 |
| ゲームの追加 | `/add-game` |
| 判断をした | `/adr` |
| コードを変えた | `code-reviewer` |
| 文章を書いた | `ja-reviewer` |
| 記事の仕上げ | `/yomiyasu` で推敲 → `yomiyasu_check.py run` で前後を比べる |
| セッションの終わり | `/handoff` |

## yomiyasu

外部のスキルです(https://github.com/nanaism/yomiyasu 、MIT ライセンス)。`.claude/skills/yomiyasu/` に入れています。

- 更新: `npx skills update yomiyasu`
- 検査スクリプトは Python の標準ライブラリだけで動くので、`uv run python` で実行します。
- 作業フォルダの外のファイルと、名前が `.` で始まるパスのファイルは検査しません。そのため `.claude/` の文書は対象外です。
