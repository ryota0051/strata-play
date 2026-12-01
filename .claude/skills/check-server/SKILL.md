---
name: check-server
description: Strata が起動しているか、ツール呼び出しが通るかを確認する。接続できない、ツールが呼ばれないときに使う。
---

# check-server

1. `uv run python scripts/check_server.py` を実行する。
2. 失敗したら、次の順に切り分けてユーザーに伝える。
   - 接続できない: Strata が起動しているか(`strata launch`)、`.env.example` の `STRATA_BASE_URL` とポートが合っているか。`.env` は読まない。
   - モデルがない: `STRATA_MODEL` が `GET /v1/models` の値と一致しているか。
   - ツールが呼ばれない: モデルやパックがツール呼び出しに対応しているか。Strata 側の確認は `strata connect <app> --check`。
3. わかったことのうち再現性のあるものは `docs/llm/strata-api.md` に追記する。
