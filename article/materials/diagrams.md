# 構成図(記事3章の材料)

Qiita は ```mermaid のコードブロックを図として表示するので、そのまま本文に貼れる。
構成の正は `docs/project/architecture.md` と `docs/agent/loop.md`。図を変えるときはそちらと食い違わないようにする。

## 図1: 全体の構成

```mermaid
flowchart LR
    subgraph PC["自分のPC(RTX 4090)"]
        subgraph APP["strata-play(自作、Python)"]
            CLI["cli / runner<br/>設定の読み込み・ログ保存"]
            AGENT["agent<br/>観測 → LLM → ツール実行のループ"]
            GAME["games<br/>ダンジョン(ルールと盤面)"]
            LLM["llm<br/>OpenAI 互換クライアント"]
            CLI --> AGENT
            AGENT --> GAME
            AGENT --> LLM
        end
        STRATA["Strata<br/>推論エンジン<br/>127.0.0.1:8080/v1"]
        MODEL[("Qwen3.8-Flash-Next<br/>IQ3_XXS")]
        LOGS[("実行ログ<br/>JSONL")]
        DASH["実験管理画面<br/>dashboard.html"]
    end
    LLM -- "chat/completions<br/>(ツール呼び出し)" --> STRATA
    STRATA --- MODEL
    CLI --> LOGS
    LOGS --> DASH
```

- games は LLM のことを知らない(テストは LLM なしで動く)。llm はゲームのことを知らない。
- Strata は外部のサーバとして使うだけで、改造しない。

## 図2: 1ターンの流れ

```mermaid
sequenceDiagram
    participant A as agent
    participant S as Strata(LLM)
    participant G as ゲーム
    A->>G: reset()
    G-->>A: 観測(盤面のテキスト)
    loop ゲームが終わるまで
        A->>S: 会話履歴 + ツール定義(move)
        Note over S: 推論(thinking)
        S-->>A: 発言 + ツール呼び出し move(direction)
        A->>G: step("move", {direction})
        G-->>A: 結果 + 新しい観測
        A->>A: 結果を role: tool として履歴に足す
    end
```

- ツールを呼ばなかったターンは、「ツールを呼び出して行動してください。」と促して次のターンへ進む。

## 図3: 推論の上限(answer_room)

記事では、この図の代わりに積み上げの帯の図 `article/images/token-budget.png`(元は `figures/token-budget.html`)を使う。入力と出力、推論と回答の内訳が一目で分かるため。

```mermaid
flowchart LR
    M["max_tokens"] --> R["推論の上限<br/>= max_tokens − max(max_tokens ÷ 4, 512)"]
    R --> E1["max_tokens 1024 → 推論は 512 で打ち切り"]
    R --> E2["max_tokens 8192 → 推論は 6144 で打ち切り"]
```

- 打ち切るときは推論の末尾に "I have thought about this long enough; time to give my answer." が足される(約17トークン)。
- 出典: `docs/llm/decisions/llm-0002-max-tokens.md`
