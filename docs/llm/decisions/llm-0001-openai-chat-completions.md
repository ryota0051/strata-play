---
title: llm-0001 OpenAI Chat Completions 互換 API を使う
summary: 3種類ある API のうち Chat Completions を使う
status: accepted
date: 2026-12-01
---

# llm-0001 OpenAI Chat Completions 互換 API を使う

## 状況

Strata は OpenAI Chat Completions、OpenAI Responses、Anthropic Messages の3つの API を提供している。

## 決定

OpenAI Chat Completions(`/v1/chat/completions`)を `openai` ライブラリ経由で使う。

## 理由

- ツール呼び出しの形式が広く使われており、他のサーバやクラウド API と比べるときに base_url を変えるだけで済む。
- 会話履歴を自分で持つので、ログに残す内容を制御しやすい。

## 検討した案

- Anthropic Messages: Claude と比べるには便利だが、比較対象を増やすときの互換性で Chat Completions を優先した。必要になれば llm 層にクライアントを追加する。
