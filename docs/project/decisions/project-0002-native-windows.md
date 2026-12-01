---
title: project-0002 Docker を使わず Windows で直接動かす
summary: Strata は Windows 向けアプリ、自作部分は uv で直接動かす
status: accepted
date: 2026-12-01
---

# project-0002 Docker を使わず Windows で直接動かす

## 状況

開発機は Windows 11、RTX 4090(24GB)、RAM 64GB。Strata には Docker イメージもある。

## 決定

- Strata は Windows 向けアプリ(またはターミナル版の `strata launch`)で動かす。
- 自作部分は uv で直接動かす。依存は `uv.lock` で固定する。
- hooks とスクリプトは bash ではなく Python で書く。

## 理由

- Strata のドキュメントは、Windows では対応カードならネイティブアプリを使うよう案内している。
- WSL2 は既定で RAM の 50%(32GB)までしか使えず、RAM にオフロードするモデルで制約になる。
- Docker イメージのバージョンは最新リリースより遅れることがある(確認時点で 0.2.20 と 0.2.23)。

## 影響

- 接続先は `.env` の `STRATA_BASE_URL` で切り替えられるので、あとで自作部分をコンテナに移しても変更は設定だけで済む。
