---
title: 文書の書き方
summary: SSOT、領域の分け方、frontmatter、目次の生成、ADR と作業記録の使い分け
---

# 文書の書き方

## 情報の置き場所

| 情報 | 置き場所 | 更新の仕方 |
|---|---|---|
| 現在の仕様 | `docs/<領域>/*.md` | 常に最新に保つ |
| 判断の理由 | `docs/<領域>/decisions/<領域>-NNNN-*.md` | 書いたら変えない。覆すときは新しい ADR で置き換える |
| 今の状態と次にやること | `worklog/STATUS.md` | 毎回上書き |
| 作業の経緯 | `worklog/YYYY-MM/YYYY-MM-DD.md` | 追記のみ |
| 実験の条件と結果 | `experiments/EXP-NNN-*.md` | 実験ごとに1ファイル |
| 実験ノートが参照する実行ログ | `experiments/logs/` | `runs/` から写して git に含める。写したあとは編集しない |
| その他の実行ログ | `runs/` | git の対象外。消してよい |
| 実験環境 | `docs/llm/environment.md` | 常に最新に保つ |
| 記事の枠組みと材料 | `article/` | 自由 |
| 記事の本文(Qiita CLI) | `public/` | 投稿までは `ignorePublish: true`。投稿は `npx qiita publish`(project-0004) |

## SSOT

- 事実は1か所にだけ書き、他からはリンクする。
- コードが正になるもの(ToolSpec、マップ、環境変数の一覧など)は文書に写さず、コードのパスを書く。
- 作業記録は事実の置き場所ではない。わかったことは docs か ADR に移す。

## 領域を混ぜない

- 領域は `project / llm / agent / games/<ゲーム> / harness`。
- 他の領域の詳細を書かない。必要ならその領域の README へリンクする。
- ゲーム同士の文書は互いを参照しない。共通の話は `games/interface.md` に書く。
- 1ファイル1トピック。長くなったら目次を付けずに分割する。

## frontmatter

すべての文書の先頭に書きます。目次はこれから生成します。

```yaml
---
title: ダンジョンの仕様          # 必須
summary: ルール、観測、行動        # 必須。目次に載る1行
not_here: 共通インターフェース(games/interface.md)  # 任意。ここに書かないこと
status: accepted                 # ADR のみ: proposed / accepted / superseded
date: 2026-12-01                 # ADR のみ
---
```

## 目次

各ディレクトリの README.md の `<!-- index:start -->` と `<!-- index:end -->` の間は自動生成です。手で書きません。

```powershell
uv run python scripts/gen_index.py
```

`tests/test_docs_index.py` が、目次が最新でないときと frontmatter が足りないときに失敗します。

## ADR

- ファイル名は `<領域>-<4桁の連番>-<英小文字の短い名前>.md`。連番は領域ごと。
- 雛形は [templates/adr.md](templates/adr.md)。
- 項目: 状況 / 決定 / 理由 / 検討した案 / 影響。
- 置き換えたときは、古い ADR の status を `superseded` にし、本文の先頭に置き換え先へのリンクを足す(これだけは変更してよい)。

## 作業記録

- 項目の先頭に領域タグを付ける: `[llm]` `[agent]` `[dungeon]` `[harness]` `[article]` など。
- セッションの終わりに `/handoff` で STATUS.md と作業記録を更新する。

## 日本語

`docs/`、`article/`、`public/` の文章は、yomiyasu の lint で確認します(日本語レビュー用エージェント `ja-reviewer`)。
