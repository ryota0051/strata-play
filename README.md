# strata-play

ローカル推論エンジン [Strata](https://github.com/Niko1221/Strata) で動かした LLM に、ツール呼び出しで迷路(ダンジョン)を解かせる実験です。

- モデル: Qwen3.8-Flash-Next IQ3_XXS(RTX 4090 24GB、RAM 64GB、Windows 11)
- エージェントは OpenAI 互換の Chat Completions API とツール呼び出し(`move(direction)`)だけで動きます
- 実験ノート、実行ログ、実験管理画面もすべて含めています

## 結果の概要

| 実験 | 条件 | 結果 |
|---|---|---|
| [EXP-001](experiments/EXP-001-dungeon-qwen38-iq3xxs.md) | 9×7 のマップ | 最短の15ターンでクリア |
| [EXP-002](experiments/EXP-002-dungeon-qwen38-iq3xxs-repeat.md) | 同じ条件で10回 | 全回クリア。4回は位置を数え違えて壁に1回ぶつかった |
| [EXP-003](experiments/EXP-003-dungeon-maze1.md) | 15×11 の迷路(全体が見える) | 全回クリア。1ターン目に全経路を計画する |
| [EXP-004](experiments/EXP-004-dungeon-maze1-vision2.md) | 同じ迷路、視界2マス | 全回クリア(平均64ターン)。歩きながら考える |

途中で、`max_tokens` を小さくすると Strata が推論を途中で打ち切ることも分かりました([llm-0002](docs/llm/decisions/llm-0002-max-tokens.md))。

## 動かし方

1. Strata をインストールして起動する(Windows の場合。詳しくは [Strata の README](https://github.com/Niko1221/Strata))。

   ```powershell
   strata launch --family qwen --model iq3_xxs --access local --no-api-key --yes --no-tui
   ```

2. このリポジトリで実行する([uv](https://docs.astral.sh/uv/) が必要)。

   ```powershell
   uv sync
   uv run python scripts/check_server.py                          # 疎通確認
   uv run strata-play --game dungeon                              # 小さいマップ
   uv run strata-play --config configs/dungeon-maze1.yaml         # 大きい迷路
   uv run strata-play --config configs/dungeon-maze1-vision2.yaml # 視界2マス
   ```

   接続先を変えるときは `.env.example` を `.env` にコピーして編集します。

3. 実験管理画面を開く。

   ```powershell
   uv run python -m http.server 8765 -d experiments
   ```

   ブラウザで `http://127.0.0.1:8765/dashboard.html` を開きます。

チャットボットとして使う例と生成速度の測定は `uv run python scripts/chat_demo.py "質問"` で試せます。

## 構成

| 場所 | 内容 |
|---|---|
| `src/strata_play/` | games(ゲーム)/ agent(ループ)/ llm(Strata との通信)の3層 |
| `configs/` | 実験の設定とシステムプロンプト |
| `experiments/` | 実験ノート、実行ログ、`experiments.json`(自動生成)、実験管理画面 |
| `docs/` | 仕様と判断の記録(ADR)。入口は [docs/README.md](docs/README.md) |
| `worklog/` | 作業記録と現在の状態 |
| `article/` | Qiita 記事の枠組みと材料 |
| `.claude/` | Claude Code の設定(hooks、エージェント、スキル)。[docs/harness/](docs/harness/README.md) で説明 |

## ライセンス

MIT。ただし `.claude/skills/yomiyasu/` は [nanaism/yomiyasu](https://github.com/nanaism/yomiyasu)(MIT)の複製で、そのディレクトリにある LICENSE と UNICODE-LICENSE.txt に従います。
