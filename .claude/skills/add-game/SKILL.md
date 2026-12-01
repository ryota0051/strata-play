---
name: add-game
description: 新しいゲームを追加する。コード、テスト、docs、CLAUDE.md の雛形を games の共通インターフェースに沿って作る。
---

# add-game

引数: ゲーム名(英小文字。例: minesweeper)とルールの概要。

既存のゲームのコードや文書は、構成を確かめる目的で `dungeon` のファイル名と構成だけを見る。ルールの中身は読まない(コンテキストを混ぜないため)。

## 作るもの

| ファイル | 内容 |
|---|---|
| `src/strata_play/games/<name>/__init__.py` | ゲームクラスの公開 |
| `src/strata_play/games/<name>/game.py` | `games/base.py` の Game を実装 |
| `src/strata_play/games/<name>/CLAUDE.md` | `@../../../../docs/games/<name>/spec.md` と編集ルール |
| `tests/games/test_<name>.py` | LLM なしのテスト(不正な行動で例外が出ないこと、クリアできる手順があること) |
| `docs/games/<name>/README.md` | frontmatter と目次のマーカー |
| `docs/games/<name>/spec.md` | ルール、観測、行動、終了条件、エラーの種類 |
| `docs/games/<name>/decisions/README.md` | ADR の目次 |

## 手順

1. ルールが曖昧なら、作る前にユーザーに確認する。
2. 上のファイルを作り、`src/strata_play/games/__init__.py` の REGISTRY に登録する。
3. `uv run python scripts/gen_index.py` と `uv run pytest -q` を実行する。
4. ルールの設計で判断したことがあれば `/adr` で `docs/games/<name>/decisions/` に記録する。
