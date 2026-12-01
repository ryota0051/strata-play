---
title: Strata の API と接続設定
summary: 使うエンドポイント、環境変数、疎通確認の方法
not_here: ハードウェアとモデルの情報(environment.md)
---

# Strata の API と接続設定

## エンドポイント

Strata の既定のアドレスは `http://127.0.0.1:8080` です(`strata launch --port` で変わります)。

| API | パス | このプロジェクトでの利用 |
|---|---|---|
| OpenAI Chat Completions | `POST /v1/chat/completions` | 使う |
| OpenAI Responses | `POST /v1/responses` | 使わない |
| Anthropic Messages | `POST /v1/messages` | 使わない |

出典: Strata リポジトリの `docs/AI_REFERENCE.md`。

## 環境変数

`.env.example` を `.env` にコピーして設定します。変数の一覧と既定値は `.env.example` が正です。

## 疎通確認

```powershell
uv run python scripts/check_server.py
```

モデル一覧の取得と、ツール呼び出し1回を確かめます。Strata 側の確認コマンドは `strata connect <app> --check` です。
