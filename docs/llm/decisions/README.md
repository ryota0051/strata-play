---
title: llm の判断(ADR)
summary: Strata との通信方法に関する ADR
---

# llm の判断(ADR)

<!-- index:start -->
<!-- 自動生成: scripts/gen_index.py。手で編集しない -->
| ファイル | 内容 | 状態 |
|---|---|---|
| [llm-0001 OpenAI Chat Completions 互換 API を使う](llm-0001-openai-chat-completions.md) | 3種類ある API のうち Chat Completions を使う | accepted |
| [llm-0002 max_tokens を 8192 にし、推論の打ち切りを避ける](llm-0002-max-tokens.md) | max_tokens=1024 では Strata が推論を512トークンで打ち切っていたため、8192 に上げて設定ファイルで変えられるようにする | accepted |
<!-- index:end -->
