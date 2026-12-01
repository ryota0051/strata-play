from strata_play.games.dungeon import DungeonGame

# 鍵 → 扉までの最短手順(DEFAULT_MAP 用)
SOLUTION = (
    ["east", "east", "south", "south", "east", "east", "north", "north", "east", "east"]
    + ["south", "south"]  # 鍵
    + ["south", "south", "east"]  # 扉
)


def test_reset_shows_player():
    game = DungeonGame()
    assert "@" in game.reset()


def test_wall_blocks_movement():
    game = DungeonGame()
    result = game.step("move", {"direction": "north"})
    assert result.info["error"] == "wall"


def test_door_locked_without_key():
    game = DungeonGame(map_text="#####\n#@D.#\n#####")
    result = game.step("move", {"direction": "east"})
    assert result.info["error"] == "locked"


def test_invalid_action_does_not_raise():
    game = DungeonGame()
    assert game.step("jump", {}).info["error"] == "unknown_action"
    assert game.step("move", {"direction": "up"}).info["error"] == "invalid_direction"


def test_solution_escapes():
    game = DungeonGame()
    for d in SOLUTION:
        result = game.step("move", {"direction": d})
        assert "error" not in result.info, (d, result.observation)
    assert game.escaped and result.done and result.reward == 1.0
