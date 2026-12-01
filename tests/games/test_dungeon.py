from collections import deque

import pytest

from strata_play.games.dungeon import DungeonGame
from strata_play.games.dungeon.maps import MAPS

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


# ---------- マップ ----------


def shortest_moves(map_text: str) -> tuple[int | None, int | None]:
    """幅優先探索で (開始→鍵, 鍵→扉) の最短手数を求める。届かなければ None。"""
    grid = map_text.splitlines()
    find = lambda ch: next((r, row.index(ch)) for r, row in enumerate(grid) if ch in row)  # noqa: E731

    def bfs(start, goal, blocked):
        queue, seen = deque([(start, 0)]), {start}
        while queue:
            (r, c), d = queue.popleft()
            if (r, c) == goal:
                return d
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (r + dr, c + dc)
                if nxt not in seen and grid[nxt[0]][nxt[1]] not in blocked:
                    seen.add(nxt)
                    queue.append((nxt, d + 1))
        return None

    return bfs(find("@"), find("k"), "#D"), bfs(find("k"), find("D"), "#")


# マップごとの最短手数(開始→鍵, 鍵→扉)。マップを変えたらここと spec.md を更新する
EXPECTED = {"default": (12, 3), "maze1": (36, 17)}


@pytest.mark.parametrize("name", sorted(MAPS))
def test_map_is_solvable_with_expected_length(name):
    assert name in EXPECTED, f"{name} の最短手数を EXPECTED に足してください"
    assert shortest_moves(MAPS[name]) == EXPECTED[name]
    rows = MAPS[name].splitlines()
    assert len({len(r) for r in rows}) == 1, "行の長さがそろっていません"
    text = MAPS[name]
    assert all(text.count(ch) == 1 for ch in "@kD")


def test_unknown_map_raises():
    with pytest.raises(ValueError):
        DungeonGame(map="nope")


# ---------- 視界 ----------


def test_vision_hides_far_cells():
    game = DungeonGame(map="maze1", vision=1)
    obs = game.reset()
    rows = obs.splitlines()[:11]
    # 自分は (1,1)。上下左右1マスの3×3だけが見え、ほかは ?
    assert rows[0][:3] == "###" and rows[0][3] == "?"
    assert rows[1][:3] == "#@." and rows[1][3] == "?"
    assert rows[2][:3] == "#.#"
    assert set(rows[5]) == {"?"}
    board = "".join(rows)
    assert "k" not in board and "D" not in board
    assert "?=見えない" in obs


def test_vision_moves_with_player():
    game = DungeonGame(map="maze1", vision=2)
    game.step("move", {"direction": "south"})
    rows = game.observe().splitlines()[:11]
    assert rows[2][1] == "@"
    assert rows[4][1] == "." and rows[5][1] == "?"


def test_full_view_when_vision_is_none():
    board = "".join(DungeonGame(map="maze1").reset().splitlines()[:11])
    assert "?" not in board and "k" in board and "D" in board
