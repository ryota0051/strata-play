"""全ゲーム共通のインターフェース。

ゲームは LLM のことを知らない。行動はツール仕様(ToolSpec)として公開し、
LLM 向けの形式への変換は agent 層が行う。
仕様の説明: docs/games/interface.md
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ToolSpec:
    """ゲームが受け付ける行動の定義。parameters は JSON Schema。"""

    name: str
    description: str
    parameters: dict[str, Any]


@dataclass
class StepResult:
    """1回の行動の結果。"""

    observation: str
    reward: float = 0.0
    done: bool = False
    info: dict[str, Any] = field(default_factory=dict)


class Game(ABC):
    """ゲームの基底クラス。"""

    name: str = "base"

    @abstractmethod
    def reset(self, seed: int | None = None) -> str:
        """初期状態に戻し、最初の観測を返す。"""

    @abstractmethod
    def observe(self) -> str:
        """現在の観測をテキストで返す。"""

    @abstractmethod
    def tools(self) -> list[ToolSpec]:
        """受け付ける行動の一覧を返す。"""

    @abstractmethod
    def step(self, action: str, args: dict[str, Any]) -> StepResult:
        """行動を1つ実行する。不正な行動は例外にせず、観測で理由を返す。"""

    @property
    @abstractmethod
    def is_over(self) -> bool:
        """ゲームが終了したか。"""
