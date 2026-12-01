---
title: 実験管理画面
summary: experiments.json の生成の仕組みと、dashboard.html の開き方と使い方
---

# 実験管理画面

## データの流れ

```
experiments/EXP-*.md の frontmatter(条件、状態、使うログ)
experiments/logs/*.jsonl(数値の正)
        ↓ scripts/gen_experiments.py
experiments/experiments.json(自動生成。手で編集しない)
        ↓
experiments/dashboard.html
```

| 情報 | 正になる場所 |
|---|---|
| クリア、ターン数、エラー、応答時間、トークン | ログ |
| 条件、状態(planned / running / done)、使うログ | 実験ノートの frontmatter |
| 気づき、考察 | 実験ノートの本文 |

frontmatter の項目は `docs/harness/templates/experiment.md` を参照してください。

## 生成と確認

```powershell
uv run python scripts/gen_experiments.py
```

- 実験ノートを編集すると hook が自動で実行します。ログを写しただけのときは手で実行します。
- `tests/docs/test_experiments.py` は、json が古いときに失敗します。
- frontmatter の `game` と `model` がログの記録と違うとき、`status: done` なのにログがないときはエラーになります。

## 開き方

ブラウザで HTML ファイルを直接開くと、json を読み込めません(ブラウザの制限)。ローカルのサーバ経由で開きます。

```powershell
uv run python -m http.server 8765 -d experiments
```

開いたら `http://127.0.0.1:8765/dashboard.html` を表示します。`#EXP-001` のように末尾に ID を付けると、その実験を開きます。

`#` のあとに `&` で区切って、表示する場面も指定できます(スクショ用)。

| 指定 | 内容 |
|---|---|
| `run=N` | N 回目を選ぶ |
| `turn=N` | 再生を N ターン目にする |
| `view=list` / `charts` / `replay` | その部分だけを表示する(操作はできなくなる) |
| `reasoning=open` | 再生欄の推論を開いておく |
| `theme=light` / `dark` | 色の設定を固定する |

例: `dashboard.html#EXP-004&run=7&turn=8&view=replay&reasoning=open&theme=light`

## 記事用のスクショ

```powershell
uv run python scripts/shoot_dashboard.py
```

撮る場面の一覧はスクリプトの `SHOTS` が正です。Edge のヘッドレスモードで撮り、`article/images/` に PNG(2倍の解像度)で保存します。

## 画面

- 実験の一覧: ゲーム、モデル、状態で絞り込み。予定の実験も出る。
- 回ごとの結果: 実験に複数のログがあれば1行ずつ並ぶ。
- 推移: 推論トークン数、応答時間、プロンプトのトークン数のターンごとのグラフ。点をクリックするとそのターンを再生する。数値の表もある。
- 再生: ターンごとの盤面、モデルの発言、行動。← → キーでも進む。観測を記録する前のログ(EXP-001)は盤面を表示できない。
