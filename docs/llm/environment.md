---
title: 実験環境
summary: ハードウェア、OS、Strata のバージョン、使ったモデルと量子化
not_here: 実験の結果(experiments/)
---

# 実験環境

記事に載せる環境情報はここが正です。実験ファイルからはここを参照します。

## ハードウェアと OS

| 項目 | 値 |
|---|---|
| OS | Windows 11 Pro |
| GPU | NVIDIA GeForce RTX 4090(24GB) |
| RAM | 64GB |

## Strata

| 項目 | 値 |
|---|---|
| バージョン | Terminal 0.1.70(リリース v0.2.23) |
| インストール | 公式の `install.ps1`(ユーザー自身のターミナルで実行) |
| 起動方法 | `strata launch --family qwen --model iq3_xxs --access local --no-api-key --yes --no-tui` |

Claude デスクトップアプリの中から入れると AppData への書き込みがアプリ専用の領域に振り替えられるため、インストールと起動はアプリの外のターミナルで行う。

## モデル

| モデル | 量子化 / パック | 提供元 | API 上の ID | 備考 |
|---|---|---|---|---|
| Qwen3.8-Flash-Next | IQ3_XXS | ISTA-DASLab | `qwen3.8-flash-next-iq3_xxs` | コンテキスト 131072、画像入力あり |

### 保存先

`strata models explain qwen/IQ3_XXS` で確認した。

| 項目 | 値 |
|---|---|
| データフォルダ | `%LOCALAPPDATA%\Strata\Strata-data` |
| モデルのフォルダ | `%LOCALAPPDATA%\Strata\Strata-data\models\IQ3_XXS` |
| ファイル | `Qwen3.8-Flash-Next-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf`(47.04 GB)、`...-00002-of-00002.gguf`(28.80 GB) |
| 合計 | 75.8 GB |

重みを消すときは、`strata launch --stop` でサーバを止めてからモデルのフォルダを削除する。Strata が重みを自動で消すことはない。

## 疎通確認の結果

| 日付 | 結果 |
|---|---|
| 2026-12-01 | モデル一覧の取得 OK、ツール呼び出し(ping)OK、応答 1.42 秒 |
