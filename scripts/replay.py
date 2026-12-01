"""runs/ の JSONL ログをターミナルで再生する。

使い方: uv run python scripts/replay.py runs/<file>.jsonl
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from rich.console import Console


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    console = Console()
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        match e["event"]:
            case "meta":
                console.rule(f"{e['game']} / {e['model']}")
            case "llm":
                console.print(
                    f"[bold cyan]T{e['turn']}[/] ({e['latency_s']:.2f}s) {e['content'] or ''}"
                )
                for c in e["tool_calls"]:
                    console.print(f"  -> {c['name']}({c['args']})")
            case "step":
                mark = "[red]x[/]" if "error" in e["info"] else "[green]o[/]"
                console.print(f"  {mark} {e['action']} {e['args']} {e['info']}")
            case "summary":
                console.rule(f"turns={e['turns']} done={e['done']} errors={e['tool_errors']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
