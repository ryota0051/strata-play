"""PostToolUse(Edit / Write): 編集したファイルに応じて自動で整える。

- .py: ruff format と ruff check --fix。直せない指摘は Claude に返す
- docs/ と experiments/ の .md: 目次を再生成し、frontmatter の不足を Claude に返す
- experiments/EXP-*.md: experiments.json を再生成する

説明: docs/harness/hooks.md
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def main() -> int:
    sys.stderr.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    project = Path(data.get("cwd", "."))
    path = Path(data.get("tool_input", {}).get("file_path", ""))
    try:
        rel = path.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        return 0

    if path.suffix == ".py":
        run([sys.executable, "-m", "ruff", "format", str(path)], project)
        r = run([sys.executable, "-m", "ruff", "check", "--fix", str(path)], project)
        if r.returncode != 0:
            print(f"[after_edit] ruff の指摘が残っています:\n{r.stdout}", file=sys.stderr)
            return 2

    if path.suffix == ".md" and rel.startswith(("docs/", "experiments/")):
        r = run([sys.executable, "scripts/gen_index.py"], project)
        if r.returncode != 0:
            print(f"[after_edit] 文書の確認で問題がありました:\n{r.stdout}", file=sys.stderr)
            return 2

    if path.suffix == ".md" and rel.startswith("experiments/EXP-"):
        r = run([sys.executable, "scripts/gen_experiments.py"], project)
        if r.returncode != 0:
            print(f"[after_edit] 実験ノートの確認で問題がありました:\n{r.stdout}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
