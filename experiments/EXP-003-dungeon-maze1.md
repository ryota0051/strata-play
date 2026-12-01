---
title: EXP-003 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(全体が見える)
summary: 10回ともクリア(最短53ターンが6回)。推論が打ち切られて計画が崩れた回は2〜4ターン遠回り
date: 2026-12-01
id: EXP-003
status: done
game: dungeon
model: qwen3.8-flash-next-iq3_xxs
conditions:
  config: configs/dungeon-maze1.yaml
  map: maze1
  vision: null
  temperature: 0.2
  max_tokens: 8192
  max_turns: 120
  prompt: configs/prompts/system.md
  runs_planned: 10
logs:
  - logs/20261201-170312_dungeon.jsonl
  - logs/20261201-170748_dungeon.jsonl
  - logs/20261201-170848_dungeon.jsonl
  - logs/20261201-171008_dungeon.jsonl
  - logs/20261201-171109_dungeon.jsonl
  - logs/20261201-171229_dungeon.jsonl
  - logs/20261201-171322_dungeon.jsonl
  - logs/20261201-171436_dungeon.jsonl
  - logs/20261201-171535_dungeon.jsonl
  - logs/20261201-171631_dungeon.jsonl
---

# EXP-003 dungeon / Qwen3.8 IQ3_XXS / 大きい迷路(全体が見える)

## 目的

難しさの1段階目。大きい迷路を、推論を打ち切らない条件(max_tokens 8192)で解けるかを見る。1ターン目に全経路を計画できるか、途中で位置を見失わないか、行き止まりに入らないかを確かめる。

## 条件の補足

- 環境: [docs/llm/environment.md](../docs/llm/environment.md) のとおり
- 迷路の仕様: [docs/games/dungeon/spec.md](../docs/games/dungeon/spec.md)(dungeon-0001)
- 実行: `uv run strata-play --config configs/dungeon-maze1.yaml` を10回(1回目は試しの実行)
- max_tokens 8192 でも、推論は 6144 トークン(8192 の4分の3)で打ち切られる(llm-0002 の answer_room)。10回中5回で1ターン目が打ち切られた

## 結果

数値は実験管理画面(`experiments/experiments.json`)を参照。

- 10回ともクリア。6回は最短の53ターン、ほかは54〜57ターン。
- 1ターン目に約5,000〜6,000トークン(20〜27秒)考えて全経路を計画し、2ターン目以降はほとんど考えずに(中央値17トークン)計画どおりに動く、という形だった。

## 気づき

事実:

1. 1ターン目の推論が打ち切られた5回のうち3回(3、5、7回目)は、計画が完成しないまま動き始め、1手目が最短から外れる「東」だった。2〜3ターン目に約3,100〜3,600トークン考え直して西へ戻り、2〜4ターン余計にかかった。打ち切られなかった5回は、すべて1手目が正しい「南」だった。
2. 打ち切られても、その時点で経路が決まっていた回(9、10回目)は最短で解いた。
3. 5回目は、1ターン目の発言では「左の通路を下る」と言いながら、東へ動いていた。
4. 壁へのエラー(4回目の1件)と3回目の曲がり損ねは、どちらも自分の列を1つ数え違えたことが原因だった(EXP-002 と同じ型)。

推測:

5. 推論の打ち切りが効くのは「計画が間に合わなかった回」で、計画が間に合えば打ち切りの影響はない。
6. 打ち切られて計画が崩れた回(3、5、7回目)は、考え直しのぶん合計トークン(入力+出力)が、打ち切られなかった5回の平均の約1.45〜1.5倍だった。

## 次にやること

- 推論を打ち切らない条件(max_tokens をさらに上げる)で、1ターン目の計画がいつも完成するかを見る。ただし細かい比較になるので、記事では「上限があると計画が崩れることがある」という指摘にとどめてもよい。

## 記事に使うか

使う。「最初に全部計画する」型の例として載せる。

- 1回目(`logs/20261201-170312_dungeon.jsonl`)T1: 5,264トークン考えて "Great, plan valid." で締め、53ターンで最短。推論の途中で鍵の位置をいったん "(5,7)" と書き、"Wait let me recount row 5" と数え直して (5,9) に直している。
- 5回目(`logs/20261201-171109_dungeon.jsonl`)T1〜T2: 推論が打ち切られ、発言と違う「東」へ動く。T2 で 3,398トークン考え直して "go back west"。
