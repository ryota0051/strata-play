# 記事の枠組み(Qiita)

本文は Qiita CLI の記事ファイル `public/strata-local-llm-agent.md` に書く(project-0004)。この文書は章立て、各章で書くこと、材料の場所だけを持つ。数値や事実は材料の文書(docs/、experiments/)が正なので、ここには写さない。

## 記事の軸

- 動機(ユーザー): Qwen3.8-Flash-Next のような大きなモデルが、Strata を使えば家庭用のグラボで動くことを試したかった。冒頭とまとめでは、その驚き(ファイル 75.8GB が VRAM 24GB で約150トークン/秒、迷路を1ターン1〜2秒)を軸にする。
- 一言でいうと: ローカルの推論エンジン Strata で動かしたモデルに、迷路をエージェントとして解かせたら、どこまでできて、どこでつまずいたか。
- 読者: ローカル LLM を試してみたい人、LLM エージェントの作り方に興味がある人。
- 読後に持ち帰ってほしいこと:
  1. Strata を入れれば、手元の GPU で OpenAI 互換 API が使える
  2. `max_tokens` を小さくすると推論が途中で打ち切られる(つまずきやすい点)
  3. 全体が見えると「最初に全部計画する」、見えないと「歩きながら考える」。失敗の型は「文字の盤面で自分の位置を数え違える」

## タイトル

決定: 「Qwen3.8-Flash-Nextが家庭用グラボで動いたので、迷路を解かせてみた(Strata)」(動機と中身の両方が入る。投稿前にユーザーが「75.8GBの」を外した。正は public/ の記事ファイルの frontmatter)

公開: https://qiita.com/toypoo/items/5dff393019b54e615b7e(2026-12-01)

検討した案:
- ローカルLLM(Strata + Qwen3.8)に迷路を解かせたら、自分の位置を数え違えた(初稿。迷路の結果に軸が寄っていた)
- RTX 4090でQwen3.8-Flash-Nextを動かす ― Strataでローカルエージェントを作ってみた
- 家庭用グラボで動いたQwen3.8-Flash-Nextに迷路を解かせたら、自分の位置を数え違えた(Strata)

## 章立て

### 0. はじめに

- 書くこと: 何を試したか、結論の先出し(上の3点)。
- 材料: `docs/project/overview.md`

### 1. Strata とは / 導入

- 書くこと: Strata の概要(ローカルで OpenAI / Anthropic 互換 API を立てる推論エンジン)、使ったモデルと環境、インストールと起動のコマンド。
- つまずき: Claude デスクトップアプリから入れると AppData がアプリ専用の領域に振り替えられる(自分のターミナルで入れる)。モデルの大きさ(数十GB)と消し方。
- 材料: `docs/llm/environment.md`、`docs/llm/strata-api.md`、`docs/project/decisions/project-0002-native-windows.md`

### 2. まずはチャットボットとして使ってみる(導入の例)

- 書くこと: エージェントの前に、普通に質問して答えさせる例。読者が「まず動かす」ところまでを追体験できるようにする。
  - curl か Python(openai ライブラリ)で1問聞く最小のコード
  - 日本語の質問への回答例(1つ)
  - 推論(thinking)が付いて返ってくること、`reasoning_effort` で量を変えられること
  - 体感の速さ: 生成速度(トークン/秒)と、最初の1トークンまでの時間
- 材料: `article/materials/chat-example.md`(測定スクリプトは `scripts/chat_demo.py`)
- 長さの目安: 短く。記事の主役は次章以降なので、1〜2画面に収める。

### 3. ゲームをエージェントとしてプレイさせる仕組み

- 書くこと: ゲーム / エージェント / LLM の3層、行動をツール呼び出しで受け取る理由、1ターンの流れ(観測 → LLM → ツール → 結果)、ダンジョンのルール。
- 図: `article/materials/diagrams.md` の図1(全体の構成)、図2(1ターンの流れ)。Mermaid なので本文にそのまま貼る
- 材料: `docs/project/architecture.md`、`docs/agent/loop.md`、`docs/agent/decisions/agent-0001-actions-as-tools.md`、`docs/games/dungeon/spec.md`

### 4. 実験1: 小さいダンジョン(EXP-001、EXP-002)

- 書くこと: 最短の15ターンで解けた。ただし10回やると4回は壁にぶつかる。原因は「鍵の真下に着いた」と1〜2マス早く判断する位置の数え違い。
- 引用する場面: EXP-002 の5回目 T8〜T10(実験ノートの「記事に使うか」)
- 注意: この2つは推論が 512 トークンで打ち切られた条件(次章で説明)
- 材料: `experiments/EXP-001-*.md`、`experiments/EXP-002-*.md`

### 5. つまずき: 推論が 512 トークンで打ち切られていた

- 書くこと: 推論トークンが毎回ぴったり 529 だった謎 → Strata の `answer_room` が `max_tokens` から推論の上限を決めている → 測定の表 → `max_tokens` を上げた。
- 読者への教訓: `max_tokens` を小さくすると、推論が途中で切られる。
- 図: `article/images/token-budget.png`(1ターンのリクエストのトークンの内訳。元は `article/materials/figures/token-budget.html`、`uv run python scripts/render_figures.py` で PNG にする)
- 先に「コンテキスト長は会話全体の長さの上限(毎ターン会話全体を送り直すため)、max_tokens は1ターンの出力の上限で毎ターン数え直す」ことを説明する(読者が「max_tokens を超えたら終わるのでは」と誤解しやすいため)- 材料: `docs/llm/decisions/llm-0002-max-tokens.md`

### 6. 実験2: 大きい迷路(EXP-003)

- 書くこと: 15×11 の迷路(最短53手)。1ターン目に数千トークン考えて全経路を計画し、あとは淡々と進む。推論の上限(6144)に達して計画が間に合わなかった回は、1手目を誤って考え直した。
- 引用する場面: 1回目 T1(計画が完成)、5回目 T1〜T2(打ち切り → 考え直し)
- 図: `article/images/exp003-run1-plan.png`(1ターン目に盤面を1行ずつ読んで計画する推論)、`exp003-run5-charts.png`(1ターン目に推論が集中する推移。打ち切られた回)
- 小ネタ: 1回目の T1 の推論で鍵の位置をいったん "(5,7)" と書いたが、直後に "Wait let me recount row 5" と数え直して (5,9) に直している(数え違いに自分で気づいた例)
- 材料: `experiments/EXP-003-*.md`、`docs/games/dungeon/decisions/dungeon-0001-maze-and-vision.md`

### 7. 実験3: 視界を2マスに制限した迷路(EXP-004)

- 書くこと: 鍵も扉も最初は見えない。毎ターン少しずつ考え、分からない場所で長く考える「歩きながら考える」形に変わった。全回クリアしたが平均64ターン。失敗は1手目の当てずっぽう、盤面の読み違い、ツールの呼び忘れ。記憶の失敗はなかった。
- 引用する場面: 2回目 T1("Hard to guess")、7回目 T8(床を壁と読む)、4回目 T5〜T6("I need to actually call the tool.")
- 図: `article/images/exp004-run1-charts.png`(推論が途中で何度も跳ねる推移。EXP-003 の図と並べる)、`exp004-run7-misread.png`(床を壁と読み違える場面と推論)、`exp004-run4-notool.png`(ツールを呼ばなかったターン)
- 付録Aで使う: `article/images/dashboard-list.png`(実験の一覧)
- スクショは `uv run python scripts/shoot_dashboard.py` で撮り直せる
- 材料: `experiments/EXP-004-*.md`

### 8. 考察とまとめ

- 書くこと:
  - 3つの実験に共通する失敗の型(列の数え違い)
  - 全体が見えるか/見えないかで考え方が変わる
  - 推論の上限という設定が結果を左右する
  - 限界: モデル1つ、各10回、迷路1つ。EXP-001/002 と EXP-003/004 は推論の上限が違う
- 今後: 画像で盤面を渡せば列の数え違いは減るのか(続編で試す。この記事では1〜2文で触れるだけ)、ほかのモデルとの比較

### 付録A. Claude Code で実験環境を作った話

- 書くこと: CLAUDE.md を案内だけにして docs を SSOT で分けたこと、hooks(危険な操作の防止、個人情報の混入防止、目次と集計の自動生成)、レビュー用エージェント、yomiyasu による日本語の確認、実験管理画面。
- 長さの目安: 記事の主題から外れるので短く。詳しくは別記事にしてもよい。
- 材料: `docs/harness/`、`.claude/`

### 付録B. リポジトリ

- 公開済み: https://github.com/ryota0051/strata-play (project-0003)
- 記事には要点のコード(チャットの最小例、ツール定義、ループの核心)だけを載せ、全体はリポジトリへのリンクにする

## TODO(材料が足りないもの)

| 番号 | 内容 | 章 |
|---|---|---|
| ~~TODO-1~~ | 済み: チャットボットとしての使用例(`article/materials/chat-example.md`) | 2 |
| ~~TODO-2~~ | 済み: 実験管理画面のスクショ6枚(`article/images/`) | 6、7 |
| ~~TODO-3~~ | 済み: 構成図、1ターンの流れ図、推論の上限の図(`article/materials/diagrams.md`) | 3、5 |
| ~~TODO-4~~ | 済み: 生成速度は約150トークン/秒(同上) | 1、2 |
| ~~TODO-5~~ | 済み: https://github.com/ryota0051/strata-play で公開 | 付録B |
| ~~TODO-6~~ | 済み: Qiita CLI を使う(project-0004)。本文は `public/strata-local-llm-agent.md` | 全体 |

## 書くときのルール

- 数値は実験ノートと実験管理画面から取り、出典の実験 ID を書く。
- 推論やモデルの発言の引用は短く(1〜2文)。英語の推論は原文のまま引用し、訳を添える。
- スクショやログに個人情報(ユーザー名入りのパスなど)が写っていないか確認する(hook でも止まる)。
- 書き上げたら `ja-reviewer` でレビューし、仕上げに `/yomiyasu` で推敲する。
