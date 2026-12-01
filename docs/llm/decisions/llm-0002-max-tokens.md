---
title: llm-0002 max_tokens を 8192 にし、推論の打ち切りを避ける
summary: max_tokens=1024 では Strata が推論を512トークンで打ち切っていたため、8192 に上げて設定ファイルで変えられるようにする
status: accepted
date: 2026-12-01
---

# llm-0002 max_tokens を 8192 にし、推論の打ち切りを避ける

## 状況

EXP-001 と EXP-002 では、1ターン目の推論トークンが毎回ちょうど 529 だった。調べると、クライアントの `max_tokens=1024` が原因で、Strata が推論を途中で打ち切っていた。

Strata の `answer_room`(既定で有効)は、推論が有効で、推論の上限を指定せず、`max_tokens` が 1024 以上のリクエストに上限を付ける。上限の4分の1(最低 512 トークン)が残った時点で推論を締めくくる。締めるときは推論の末尾に「I have thought about this long enough; time to give my answer.」という一文(約17トークン)を足す。出典は Strata リポジトリの `docs/DETAILS.md`。

1ターン目のプロンプトで測った結果(2026-12-01):

| リクエスト | 推論トークン | 推論の終わり方 |
|---|---|---|
| max_tokens=1024 | 529 | 経路を数えている途中で打ち切り |
| max_tokens=1024、reasoning_budget_tokens=2048 | 529 | 打ち切り(上限の指定より answer_room が効く) |
| max_tokens=2048 | 1329 | 自然に終わる |
| max_tokens=4096 | 1214 | 自然に終わる |
| max_tokens=4096、reasoning_budget_tokens=256 | 273 | 打ち切り |
| reasoning_effort=low | 827 | 自然に終わる |
| reasoning_effort=none | 0 | 推論なし |

## 決定

- `max_tokens` を `configs/default.yaml` で設定できるようにし、既定を 8192 にする。
- 推論の中身(`reasoning_content`)を実行ログに残し、締めの一文があるかで打ち切りを判定する(`scripts/gen_experiments.py` の `reasoning_cut`)。
- 実行ログの meta に `max_tokens` を記録する。

## 理由

- 難しいマップでは推論の量が結果に効くはずで、打ち切りがあると「モデルの力」と「設定の制約」を区別できない。
- 8192 なら、1ターン目の自然な推論(約1,100〜1,300トークン)に十分な余裕がある。

## 影響

- EXP-001 と EXP-002 は、推論を 512 トークンで打ち切った条件の結果になる。以降の実験とは条件が違う。
- 推論が長くなるので、1ターン目の応答時間は伸びる(測定では約3秒から約6秒)。
- 推論の中身は英語で、ログが大きくなる。
