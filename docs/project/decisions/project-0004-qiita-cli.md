---
title: project-0004 記事は Qiita CLI で管理し、投稿は手で行う
summary: 記事の本文を public/ に置いて Qiita CLI でプレビュー・投稿する。push で自動投稿する GitHub Actions は使わない
status: accepted
date: 2026-12-01
---

# project-0004 記事は Qiita CLI で管理し、投稿は手で行う

## 状況

記事の材料(枠組み、実験ノート、画像、図)はリポジトリで管理している。記事の本文もリポジトリで管理し、Qiita と同じ見た目で確かめながら書きたい。

## 決定

- Qiita CLI(`@qiita/qiita-cli`、バージョンは `package.json` で固定)を開発用の依存として入れる。
- 記事の本文は `public/strata-local-llm-agent.md` に置く。章立てと材料の場所は `article/outline.md` が正。
- 下書きの間は frontmatter を `ignorePublish: true` にする。
- 投稿は手で `npx qiita publish strata-local-llm-agent` を実行する。Claude Code からの実行は、権限の設定で毎回確認を求める。
- `qiita init` が作る GitHub Actions(`main` への push で自動投稿)は削除した。

## 理由

- 自動投稿は `QIITA_TOKEN` をリポジトリに登録しないと push のたびに失敗する。登録すると push のたびに投稿・更新されるので、意図しない投稿が起きうる。
- 記事の投稿は外に出る操作なので、人が確認してから行う。

## 影響

- リポジトリは公開なので、`public/` の下書きも push した時点で GitHub 上で読める(project-0003)。
- Qiita のアクセストークンはユーザーが `npx qiita login` で登録する(リポジトリには入れない)。
- 画像は Qiita にアップロードして URL を本文に貼る。元の画像は `article/images/`。
- `npx qiita preview` と `pull` は、Qiita に投稿済みの自分の記事を `public/<記事ID>.md` と `public/.remote/` に保存する。ほかの記事が公開リポジトリに混ざらないよう、`.gitignore` で `public/` はこの記事のファイルだけを対象にしている。
- プレビュー画面の「投稿する」ボタンは押さない(投稿は手でコマンドを実行する)。
