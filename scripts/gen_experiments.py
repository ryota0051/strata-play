"""experiments/EXP-*.md の frontmatter と実行ログから experiments/experiments.json を生成する。

数値の正はログ、条件と状態の正は frontmatter。json は手で編集しない。
説明: docs/harness/experiments-dashboard.md

使い方:
  uv run python scripts/gen_experiments.py          # 生成
  uv run python scripts/gen_experiments.py --check  # 最新でなければ終了コード 1
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_index import read_meta  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "experiments"
OUTPUT = EXP_DIR / "experiments.json"
STATUSES = ("planned", "running", "done")
# Strata が推論を打ち切るときに足す一文(docs/llm/decisions/llm-0002)
CUT_MARKER = "I have thought about this long enough"


def r3(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


def reasoning_cut(reasoning: str | None) -> bool | None:
    return None if reasoning is None else CUT_MARKER in reasoning


def load_events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def summarize_run(log_rel: str, events: list[dict[str, Any]]) -> dict[str, Any]:
    meta = next((e for e in events if e["event"] == "meta"), {})
    reset = next((e for e in events if e["event"] == "reset"), None)
    summary = next((e for e in events if e["event"] == "summary"), {})
    turns: dict[int, dict[str, Any]] = {}

    for e in events:
        if e["event"] == "llm":
            usage = e.get("usage") or {}
            details = usage.get("completion_tokens_details") or {}
            prompt_details = usage.get("prompt_tokens_details") or {}
            turns[e["turn"]] = {
                "turn": e["turn"],
                "latency_s": r3(e.get("latency_s")),
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "reasoning_tokens": details.get("reasoning_tokens"),
                "cached_tokens": prompt_details.get("cached_tokens"),
                "content": e.get("content"),
                "reasoning": e.get("reasoning"),
                # 推論が打ち切られたか(締めの一文の有無)。推論を記録していないログは None
                "reasoning_cut": reasoning_cut(e.get("reasoning")),
                "actions": [],
            }
        elif e["event"] == "step" and e["turn"] in turns:
            turns[e["turn"]]["actions"].append(
                {
                    "action": e.get("action"),
                    "args": e.get("args"),
                    "error": (e.get("info") or {}).get("error"),
                    "reward": e.get("reward"),
                    "observation": e.get("observation"),
                }
            )

    turn_list = [turns[k] for k in sorted(turns)]
    latencies = [t["latency_s"] for t in turn_list if t["latency_s"] is not None]

    def total(key: str) -> int:
        return sum(t[key] or 0 for t in turn_list)

    return {
        "log": log_rel,
        "meta": {
            k: meta.get(k)
            for k in (
                "game",
                "game_options",
                "model",
                "temperature",
                "max_tokens",
                "max_turns",
                "started_at",
            )
        },
        "has_observations": reset is not None,
        "initial_observation": reset["observation"] if reset else None,
        "result": {
            "cleared": (summary.get("total_reward") or 0) > 0,
            "turns": summary.get("turns", len(turn_list)),
            "tool_errors": summary.get("tool_errors"),
            "total_reward": summary.get("total_reward"),
            "latency_mean_s": r3(statistics.mean(latencies)) if latencies else None,
            "latency_max_s": r3(max(latencies)) if latencies else None,
            "latency_total_s": r3(sum(latencies)),
            "prompt_tokens": total("prompt_tokens"),
            "completion_tokens": total("completion_tokens"),
            "reasoning_tokens": total("reasoning_tokens"),
        },
        "turns": turn_list,
    }


def aggregate(runs: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not runs:
        return None
    res = [r["result"] for r in runs]

    def mean(key: str) -> float | None:
        vals = [x[key] for x in res if x[key] is not None]
        return r3(statistics.mean(vals)) if vals else None

    return {
        "runs": len(runs),
        "clear_rate": r3(sum(x["cleared"] for x in res) / len(res)),
        "turns_mean": mean("turns"),
        "tool_errors_mean": mean("tool_errors"),
        "latency_mean_s": mean("latency_mean_s"),
    }


def build() -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    experiments = []
    for md in sorted(EXP_DIR.glob("EXP-*.md")):
        fm = read_meta(md)
        name = md.name
        status = fm.get("status")
        if status not in STATUSES:
            errors.append(f"{name}: status は {STATUSES} のどれかにしてください(今: {status!r})")
        for key in ("id", "game", "model"):
            if not fm.get(key):
                errors.append(f"{name}: frontmatter に {key} がありません")
        logs = fm.get("logs") or []
        if status == "done" and not logs:
            errors.append(f"{name}: status が done なのに logs がありません")

        runs = []
        for log_rel in logs:
            path = EXP_DIR / log_rel
            if not path.exists():
                errors.append(f"{name}: ログがありません: {log_rel}")
                continue
            run = summarize_run(log_rel, load_events(path))
            for key in ("game", "model"):
                if fm.get(key) and run["meta"][key] != fm[key]:
                    errors.append(
                        f"{name}: {key} が frontmatter({fm[key]})と"
                        f"ログ({run['meta'][key]})で違います: {log_rel}"
                    )
            runs.append(run)

        experiments.append(
            {
                "id": fm.get("id"),
                "title": fm.get("title"),
                "summary": fm.get("summary"),
                "date": str(fm.get("date")) if fm.get("date") else None,
                "status": status,
                "game": fm.get("game"),
                "model": fm.get("model"),
                "conditions": fm.get("conditions") or {},
                "note": name,
                "aggregate": aggregate(runs),
                "runs": runs,
            }
        )
    data = {
        "_generated_by": "scripts/gen_experiments.py。手で編集しない",
        "experiments": experiments,
    }
    return data, errors


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    data, errors = build()
    for e in errors:
        print(f"[NG] {e}")
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
    stale = text != current
    if stale and not args.check:
        OUTPUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"更新しました: {OUTPUT.relative_to(ROOT)}")
    if args.check and stale:
        print(
            "experiments.json が古くなっています。"
            "uv run python scripts/gen_experiments.py を実行してください"
        )
    return 1 if errors or (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
