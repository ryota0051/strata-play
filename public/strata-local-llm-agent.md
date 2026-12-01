---
title: ローカルLLM(Strata + Qwen3.8)に迷路を解かせたら、自分の位置を数え違えた
tags:
  - LLM
  - ローカルLLM
  - AIエージェント
  - Qwen
  - Python
private: false
updated_at: ''
id: null
organization_url_name: null
slide: false
ignorePublish: true
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

<!--
下書き。章立てと材料の場所は article/outline.md が正。
投稿するときは ignorePublish を false にしてから `npx qiita publish strata-local-llm-agent`。
画像は Qiita にアップロードして URL を貼る(元の画像は article/images/)。
-->

## はじめに

<!-- 0章: 何を試したか、結論の先出し(outline の「読後に持ち帰ってほしいこと」3点) -->

## Strata とは

<!-- 1章: 材料 docs/llm/environment.md、docs/llm/strata-api.md、project-0002 -->

## まずはチャットボットとして使ってみる

<!-- 2章: 材料 article/materials/chat-example.md -->

## ゲームをエージェントとしてプレイさせる仕組み

<!-- 3章: 図 article/materials/diagrams.md の図1・図2 -->

## 実験1: 小さいダンジョン

<!-- 4章: 材料 experiments/EXP-001、EXP-002 -->

## つまずき: 推論が 512 トークンで打ち切られていた

<!-- 5章: 材料 docs/llm/decisions/llm-0002-max-tokens.md、図3 -->

## 実験2: 大きい迷路

<!-- 6章: 材料 experiments/EXP-003、画像 exp003-run1-plan.png、exp003-run5-charts.png -->

## 実験3: 視界を2マスに制限した迷路

<!-- 7章: 材料 experiments/EXP-004、画像 exp004-run1-charts.png、exp004-run7-misread.png、exp004-run4-notool.png -->

## 考察とまとめ

<!-- 8章 -->

## 付録: Claude Code で実験環境を作った話

<!-- 付録A: 材料 docs/harness/、画像 dashboard-list.png -->

## リポジトリ

https://github.com/ryota0051/strata-play
