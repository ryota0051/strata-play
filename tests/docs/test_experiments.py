"""experiments.json の生成と集計を確かめる。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from gen_experiments import aggregate, summarize_run  # noqa: E402

EVENTS = [
    {"event": "meta", "game": "dungeon", "model": "m", "temperature": 0.2, "max_turns": 5},
    {"event": "reset", "observation": "#@#"},
    {
        "event": "llm",
        "turn": 1,
        "content": "北へ",
        "latency_s": 2.0,
        "usage": {
            "prompt_tokens": 100,
            "completion_tokens": 30,
            "completion_tokens_details": {"reasoning_tokens": 20},
        },
    },
    {
        "event": "step",
        "turn": 1,
        "action": "move",
        "args": {"direction": "north"},
        "reward": 0.0,
        "info": {"error": "wall"},
        "observation": "壁",
    },
    {
        "event": "llm",
        "turn": 2,
        "content": None,
        "latency_s": 1.0,
        "usage": {"prompt_tokens": 150, "completion_tokens": 10},
    },
    {
        "event": "step",
        "turn": 2,
        "action": "move",
        "args": {"direction": "east"},
        "reward": 1.0,
        "info": {},
        "observation": "脱出",
    },
    {"event": "summary", "turns": 2, "done": True, "total_reward": 1.0, "tool_errors": 1},
]


def test_summarize_run():
    run = summarize_run("logs/x.jsonl", EVENTS)
    assert run["has_observations"] and run["initial_observation"] == "#@#"
    r = run["result"]
    assert r["cleared"] and r["turns"] == 2 and r["tool_errors"] == 1
    assert r["latency_mean_s"] == 1.5 and r["latency_max_s"] == 2.0
    assert r["prompt_tokens"] == 250 and r["reasoning_tokens"] == 20
    assert run["turns"][0]["actions"][0]["error"] == "wall"


def test_reasoning_cut():
    from gen_experiments import reasoning_cut

    assert reasoning_cut(None) is None
    assert reasoning_cut("経路を考える ... I have thought about this long enough; time to") is True
    assert reasoning_cut("経路を考えた。南へ進む。") is False


def test_old_log_without_observations():
    old = [e for e in EVENTS if e["event"] != "reset"]
    assert summarize_run("logs/x.jsonl", old)["has_observations"] is False


def test_aggregate():
    run = summarize_run("logs/x.jsonl", EVENTS)
    agg = aggregate([run, run])
    assert agg["runs"] == 2 and agg["clear_rate"] == 1.0
    assert aggregate([]) is None


def test_experiments_json_is_up_to_date():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "gen_experiments.py"), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
