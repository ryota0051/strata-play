---
title: EXP-004 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(視界2マス)
summary: 10回ともクリア(平均64ターン)。失敗は1手目の当てずっぽう、盤面の読み違い、ツールの呼び忘れ
date: 2026-12-01
id: EXP-004
status: done
game: dungeon
model: qwen3.8-flash-next-iq3_xxs
conditions:
  config: configs/dungeon-maze1-vision2.yaml
  map: maze1
  vision: 2
  temperature: 0.2
  max_tokens: 8192
  max_turns: 120
  prompt: configs/prompts/system.md
  runs_planned: 10
logs:
  - logs/20261201-170408_dungeon.jsonl
  - logs/20261201-171735_dungeon.jsonl
  - logs/20261201-171908_dungeon.jsonl
  - logs/20261201-172042_dungeon.jsonl
  - logs/20261201-172255_dungeon.jsonl
  - logs/20261201-172442_dungeon.jsonl
  - logs/20261201-172644_dungeon.jsonl
  - logs/20261201-172857_dungeon.jsonl
  - logs/20261201-173125_dungeon.jsonl
  - logs/20261201-173315_dungeon.jsonl
---

# EXP-004 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(視界2マス)

## 目的

難しさの2段階目。EXP-003 と同じ迷路を、自分から上下左右2マスまでしか見えない状態で解けるかを見る。鍵と扉の場所が最初は見えないので、探索し、見た場所を覚えておく必要がある。同じ場所を行き来しないか、行き止まりから戻れるかを確かめる。

## 条件の補足

- 環境: [docs/llm/environment.md](../docs/llm/environment.md) のとおり
- 迷路の仕様: [docs/games/dungeon/spec.md](../docs/games/dungeon/spec.md)(dungeon-0001)。見たマスも範囲外に出れば `?` に戻る
- 実行: `uv run strata-play --config configs/dungeon-maze1-vision2.yaml` を10回(1回目は試しの実行)
- 視界は 5×5 の正方形で、壁の向こうも見える(壁越しに鍵が見えることがある)

## 結果

数値は実験管理画面(`experiments/experiments.json`)を参照。

- 10回ともクリア。最短の53ターンは2回、多くは63〜65ターン、最も長い回は77ターン。
- 推論は「歩きながら考える」形だった。1ターン目は数百トークンで、毎ターン150〜300トークン考え、分岐や分からない場所で1,000〜5,000トークンに跳ねる。EXP-003 と比べると1回あたりの合計トークンは約1.5〜2倍。

## 気づき

事実:

1. 実質的な分岐は1手目だけだった(南なら最短、東なら合流する遠回りで+10手)。10回中7回が東を選んだ。
2. 最短で解いた2回(2、3回目)は、1手目の南に根拠がなかった("Hard to guess; just explore. Let me move south first.")。盤面以外から鍵の位置が漏れていないことも確認した(k と D は視界に入ってから初めて現れる)。
3. 7回目(77ターン)は、1手目は正しかったのに、8ターン目に床のマスを壁と読み違え("(5,5)='#'")、来た道を引き返して遠回りした。
4. 壁へのエラー5件は、どれも自分の列を1つ数え違えたことが原因だった(EXP-002、EXP-003 と同じ型)。
5. 4回目は、12ターンで「東へ進みます」と書くだけでツールを呼ばなかった。推論の末尾も "Let me move east ..." と行動を決めた形で終わっている。促されると次のターンで "I need to actually call the tool." と考えて呼んだ。ほかの回では起きていない。
6. 見たはずの場所を忘れたような行動はなかった。鍵を取ったあとの帰り道は10回とも最短で、以前に見た場所の記述を履歴から引いて経路を組んでいた。

推測:

7. この迷路は1手目以外の分岐が少ないため、視界が2マスでも差は+10手程度で済んだ。視界の制限で効いたのは「記憶」より「1手目の当てずっぽう」と「盤面の読み違い」だった。
8. 3つの実験を通して、最も多い失敗は「文字の盤面から自分の位置(列)を数え違える」ことだった。

## 次にやること

- 記事をまとめる段階に入る。さらに難しくするなら、分岐や行き止まりの多い迷路(1手目以外でも迷う)にする。

## 記事に使うか

使う。「歩きながら考える」型の例と、失敗の型を載せる。

- 2回目(`logs/20261201-171735_dungeon.jsonl`)T1 "Hard to guess; just explore." → 53ターン。T19 で壁越しに鍵を見つけ、回り込む経路を組み立てる。
- 7回目(`logs/20261201-172644_dungeon.jsonl`)T8: 床を壁と読み違えて引き返し、77ターン。
- 4回目(`logs/20261201-172042_dungeon.jsonl`)T5〜T6: 「東へ進みます」と言ってツールを呼ばず、促されて "I need to actually call the tool."
