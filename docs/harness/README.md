---
title: harness(Claude Code の作業環境)
summary: 文書の書き方、hooks、エージェント、スキル、作業記録の運用
not_here: アプリのコードや実験の内容
---

# harness(Claude Code の作業環境)

設定ファイルは `.claude/` にあります(settings.json、hooks、agents、skills)。

<!-- index:start -->
<!-- 自動生成: scripts/gen_index.py。手で編集しない -->
| 領域 | 内容 |
|---|---|
| [雛形](templates/README.md) | ADR と実験ノートの雛形 |

| ファイル | 内容 |
|---|---|
| [エージェントとスキル](agents-and-skills.md) | 用意したサブエージェントとスキルの役割と使いどころ。定義の正は .claude/agents/ と .claude/skills/ |
| [文書の書き方](doc-rules.md) | SSOT、領域の分け方、frontmatter、目次の生成、ADR と作業記録の使い分け |
| [実験管理画面](experiments-dashboard.md) | experiments.json の生成の仕組みと、dashboard.html の開き方と使い方 |
| [hooks と権限](hooks-and-permissions.md) | 何を止め、何を自動化しているか。設定の正は .claude/settings.json と .claude/hooks/ |
<!-- index:end -->
