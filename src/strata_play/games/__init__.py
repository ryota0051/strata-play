"""ゲームの登録。新しいゲームはここに追加する(/add-game スキル参照)。"""

from strata_play.games.base import Game
from strata_play.games.dungeon import DungeonGame

REGISTRY: dict[str, type[Game]] = {
    DungeonGame.name: DungeonGame,
}


def create_game(name: str) -> Game:
    try:
        return REGISTRY[name]()
    except KeyError as e:
        raise ValueError(f"未登録のゲームです: {name} (登録済み: {sorted(REGISTRY)})") from e
