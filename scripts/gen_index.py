"""各ディレクトリの README.md に目次を生成する。

frontmatter(title, summary)を目次の元にし、README.md の
<!-- index:start --> と <!-- index:end --> の間を書き換える。

使い方:
  uv run python scripts/gen_index.py          # 生成
  uv run python scripts/gen_index.py --check  # 最新でなければ終了コード 1
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
INDEX_ROOTS = [ROOT / "docs", ROOT / "experiments"]
START, END = "<!-- index:start -->", "<!-- index:end -->"
BLOCK = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
REQUIRED = ("title", "summary")


def read_meta(path: Path) -> dict:
    m = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def validate(roots: list[Path]) -> list[str]:
    errors = []
    for root in roots:
        for path in sorted(root.rglob("*.md")):
            meta = read_meta(path)
            missing = [k for k in REQUIRED if not meta.get(k)]
            if missing:
                errors.append(f"{path.relative_to(ROOT)}: frontmatter に {missing} がありません")
    return errors


def render(directory: Path) -> str:
    lines = []
    subdirs = sorted(d for d in directory.iterdir() if (d / "README.md").exists())
    files = sorted(p for p in directory.glob("*.md") if p.name != "README.md")
    if subdirs:
        lines.append("| 領域 | 内容 |")
        lines.append("|---|---|")
        for d in subdirs:
            meta = read_meta(d / "README.md")
            lines.append(
                f"| [{meta.get('title', d.name)}]({d.name}/README.md) | {meta.get('summary', '')} |"
            )
    if files:
        if lines:
            lines.append("")
        has_status = any(read_meta(p).get("status") for p in files)
        lines.append("| ファイル | 内容 |" + (" 状態 |" if has_status else ""))
        lines.append("|---|---|" + ("---|" if has_status else ""))
        for p in files:
            meta = read_meta(p)
            row = f"| [{meta.get('title', p.stem)}]({p.name}) | {meta.get('summary', '')} |"
            if has_status:
                row += f" {meta.get('status', '')} |"
            lines.append(row)
    if not lines:
        lines.append("(まだありません)")
    return "\n".join(
        [START, "<!-- 自動生成: scripts/gen_index.py。手で編集しない -->", *lines, END]
    )


def update(roots: list[Path], check: bool) -> list[Path]:
    stale = []
    for root in roots:
        for readme in sorted(root.rglob("README.md")):
            text = readme.read_text(encoding="utf-8")
            if START not in text:
                continue
            new = BLOCK.sub(lambda _m, d=readme.parent: render(d), text)
            if new != text:
                stale.append(readme)
                if not check:
                    readme.write_text(new, encoding="utf-8", newline="\n")
    return stale


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    errors = validate(INDEX_ROOTS)
    for e in errors:
        print(f"[NG] {e}")
    stale = update(INDEX_ROOTS, args.check)
    for p in stale:
        verb = "目次が古くなっています" if args.check else "目次を更新しました"
        print(f"{verb}: {p.relative_to(ROOT)}")
    if args.check and stale:
        print("uv run python scripts/gen_index.py を実行してください")
    return 1 if errors or (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
