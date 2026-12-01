"""LLM をモックにしてエージェントループを検証する(Strata 不要)。"""

import json
from types import SimpleNamespace

from strata_play.agent.loop import run_episode
from strata_play.games.dungeon import DungeonGame
from tests.games.test_dungeon import SOLUTION


class ScriptedLLM:
    """決められた方向を順に move する偽の LLM。"""

    def __init__(self, directions):
        self.directions = list(directions)

    def chat(self, messages, tools):
        d = self.directions.pop(0)
        call = SimpleNamespace(
            id=f"call_{len(self.directions)}",
            function=SimpleNamespace(name="move", arguments=json.dumps({"direction": d})),
        )
        msg = SimpleNamespace(
            content=None,
            tool_calls=[call],
            model_dump=lambda **_: {"role": "assistant", "content": None},
        )
        return SimpleNamespace(message=msg, latency_s=0.0, usage=None)


def test_scripted_llm_clears_dungeon():
    events = []
    summary = run_episode(DungeonGame(), ScriptedLLM(SOLUTION), "sys", 50, events.append)
    assert summary.done and summary.total_reward == 1.0
    assert summary.tool_errors == 0
    assert events[-1]["event"] == "summary"
    # 再生用に、初期状態と各ステップの観測が記録される
    assert events[0]["event"] == "reset" and "@" in events[0]["observation"]
    steps = [e for e in events if e["event"] == "step"]
    assert all("observation" in e for e in steps)
