"""テキストのグリッド型ダンジョン。仕様: docs/games/dungeon/spec.md"""

from __future__ import annotations

from typing import Any

from strata_play.games.base import Game, StepResult, ToolSpec
from strata_play.games.dungeon.maps import MAPS

DEFAULT_MAP = MAPS["default"]

DIRECTIONS = {"north": (-1, 0), "south": (1, 0), "west": (0, -1), "east": (0, 1)}

LEGEND = "記号: @=自分, #=壁, .=床, k=鍵, D=扉(鍵があれば通れる)"
HIDDEN = "?"


class DungeonGame(Game):
    """鍵を拾って扉から脱出する。

    map: MAPS のキー。map_text を渡すとそちらを使う(テスト用)
    vision: 見える範囲(自分を中心に上下左右 vision マス)。None なら全体が見える
    max_steps: この手数に達したら終了
    """

    name = "dungeon"

    def __init__(
        self,
        map: str = "default",  # noqa: A002 (設定ファイルの項目名に合わせる)
        vision: int | None = None,
        max_steps: int = 100,
        map_text: str | None = None,
    ) -> None:
        if map_text is None:
            if map not in MAPS:
                raise ValueError(f"未登録のマップです: {map} (登録済み: {sorted(MAPS)})")
            map_text = MAPS[map]
        if vision is not None and vision < 1:
            raise ValueError("vision は 1 以上か None にしてください")
        self._map_text = map_text
        self.vision = vision
        self.max_steps = max_steps
        self.reset()

    def reset(self, seed: int | None = None) -> str:
        self.grid = [list(row) for row in self._map_text.splitlines()]
        self.pos = self._find("@")
        self.grid[self.pos[0]][self.pos[1]] = "."
        self.has_key = False
        self.escaped = False
        self.steps = 0
        return self.observe()

    def _find(self, ch: str) -> tuple[int, int]:
        for r, row in enumerate(self.grid):
            if ch in row:
                return r, row.index(ch)
        raise ValueError(f"マップに {ch} がありません")

    def _visible(self, r: int, c: int) -> bool:
        if self.vision is None:
            return True
        return abs(r - self.pos[0]) <= self.vision and abs(c - self.pos[1]) <= self.vision

    def observe(self) -> str:
        rows = []
        for r, row in enumerate(self.grid):
            line = "".join(
                "@" if (r, c) == self.pos else (ch if self._visible(r, c) else HIDDEN)
                for c, ch in enumerate(row)
            )
            rows.append(line)
        legend = LEGEND
        if self.vision is not None:
            legend += f", {HIDDEN}=見えない(自分から上下左右{self.vision}マスまでしか見えない)"
        status = f"鍵: {'持っている' if self.has_key else '持っていない'} / 手数: {self.steps}"
        return "\n".join(rows) + f"\n{legend}\n{status}"

    def tools(self) -> list[ToolSpec]:
        return [
            ToolSpec(
                name="move",
                description="指定した方向に1マス移動する。壁には進めない。鍵のマスに入ると鍵を拾う。",
                parameters={
                    "type": "object",
                    "properties": {
                        "direction": {"type": "string", "enum": list(DIRECTIONS)},
                    },
                    "required": ["direction"],
                },
            )
        ]

    def step(self, action: str, args: dict[str, Any]) -> StepResult:
        if self.is_over:
            return StepResult(self.observe(), done=True, info={"error": "game_over"})
        self.steps += 1
        if action != "move":
            return self._result(f"不明な行動です: {action}", error="unknown_action")
        direction = args.get("direction")
        if direction not in DIRECTIONS:
            return self._result(f"不正な方向です: {direction}", error="invalid_direction")

        dr, dc = DIRECTIONS[direction]
        r, c = self.pos[0] + dr, self.pos[1] + dc
        cell = self.grid[r][c]
        if cell == "#":
            return self._result("壁があって進めません。", error="wall")
        if cell == "D" and not self.has_key:
            return self._result("扉には鍵がかかっています。", error="locked")

        self.pos = (r, c)
        message = f"{direction} に移動しました。"
        if cell == "k":
            self.has_key = True
            self.grid[r][c] = "."
            message += " 鍵を拾いました。"
        if cell == "D":
            self.escaped = True
            message += " 扉を開けて脱出しました!"
            return self._result(message, reward=1.0)
        return self._result(message)

    def _result(self, message: str, reward: float = 0.0, error: str | None = None) -> StepResult:
        info: dict[str, Any] = {"steps": self.steps}
        if error:
            info["error"] = error
        return StepResult(f"{message}\n{self.observe()}", reward, self.is_over, info)

    @property
    def is_over(self) -> bool:
        return self.escaped or self.steps >= self.max_steps
