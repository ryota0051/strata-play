---
title: 全体にかかわる判断(ADR)
summary: プロジェクト全体の構成や運用に関する ADR
---

# 全体にかかわる判断(ADR)

ADR の書き方は [harness/doc-rules.md](../../harness/doc-rules.md#adr) にあります。

<!-- index:start -->
<!-- 自動生成: scripts/gen_index.py。手で編集しない -->
| ファイル | 内容 | 状態 |
|---|---|---|
| [project-0001 ドキュメントを領域ごとに分け、SSOT にする](project-0001-doc-structure.md) | docs を領域別に分け、目次は frontmatter から自動生成する | accepted |
| [project-0002 Docker を使わず Windows で直接動かす](project-0002-native-windows.md) | Strata は Windows 向けアプリ、自作部分は uv で直接動かす | accepted |
| [project-0003 リポジトリを公開する](project-0003-public-repository.md) | 記事からリンクできるよう、コード・docs・実験ログ・ハーネスを含めてリポジトリを公開する | accepted |
| [project-0004 記事は Qiita CLI で管理し、投稿は手で行う](project-0004-qiita-cli.md) | 記事の本文を public/ に置いて Qiita CLI でプレビュー・投稿する。push で自動投稿する GitHub Actions は使わない | accepted |
<!-- index:end -->
