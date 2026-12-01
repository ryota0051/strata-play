"""ゲームの登録。新しいゲームはここに追加する(/add-game スキル参照)。"""

from typing import Any

from strata_play.games.base import Game
from strata_play.games.dungeon import DungeonGame

REGISTRY: dict[str, type[Game]] = {
    DungeonGame.name: DungeonGame,
}


def create_game(name: str, **options: Any) -> Game:
    """ゲームを作る。options はゲームごとの設定(設定ファイルの game_options)。"""
    if name not in REGISTRY:
        raise ValueError(f"未登録のゲームです: {name} (登録済み: {sorted(REGISTRY)})")
    return REGISTRY[name](**options)
