"""PreToolUse(Edit / Write): 書いてはいけない場所と、公開物への個人情報の混入を止める。

説明: docs/harness/hooks.md
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import PurePath

# 編集を禁止するパス(プロジェクトからの相対パス、先頭一致)
PROTECTED = {
    "runs/": "runs/ の実行ログは実験の記録なので編集しません。",
    "experiments/logs/": "experiments/logs/ のログは実験ノートの根拠なので編集しません。",
    "experiments/experiments.json": (
        "experiments.json は自動生成です。実験ノートの frontmatter を直して "
        "uv run python scripts/gen_experiments.py を実行してください。"
    ),
    ".env": ".env は編集しません。変数を足すときは .env.example を更新してください。",
    "uv.lock": "uv.lock は手で編集しません。uv add / uv lock を使ってください。",
    ".venv/": ".venv は編集しません。",
}

# 公開する可能性のあるディレクトリ
PUBLIC_DIRS = ("article/", "public/", "docs/", "experiments/", "README.md")

# 公開物に入れてはいけないもの
SENSITIVE: list[tuple[str, str]] = [
    (r"[A-Za-z]:[\\/]+Users[\\/]+(?!<)[^\\/\s]+", "ユーザー名を含む絶対パス"),
    (r"/(home|Users)/(?!<)[a-z0-9_.-]+/", "ユーザー名を含む絶対パス"),
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "メールアドレス"),
    (r"\b(sk|hf|ghp|gho|github_pat)_[A-Za-z0-9_]{16,}", "API キーやトークン"),
]
ALLOWED_EMAILS = {"noreply@anthropic.com"}


def relative(path: str, project: str) -> str:
    p, root = PurePath(path), PurePath(project)
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        return p.as_posix()


def main() -> int:
    sys.stderr.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    tool_input = data.get("tool_input", {})
    rel = relative(tool_input.get("file_path", ""), data.get("cwd", ""))

    for prefix, reason in PROTECTED.items():
        if rel == ".env.example":
            break
        is_env_variant = prefix == ".env" and rel.startswith(".env.")
        if (
            rel == prefix.rstrip("/")
            or (prefix.endswith("/") and rel.startswith(prefix))
            or (is_env_variant)
        ):
            print(f"[guard_edit] {reason} ({rel})", file=sys.stderr)
            return 2

    if rel.startswith(PUBLIC_DIRS):
        text = tool_input.get("content") or tool_input.get("new_string") or ""
        for edit in tool_input.get("edits", []):
            text += "\n" + edit.get("new_string", "")
        for pattern, label in SENSITIVE:
            for m in re.finditer(pattern, text):
                if m.group(0) in ALLOWED_EMAILS:
                    continue
                print(
                    f"[guard_edit] 公開する可能性のあるファイルに{label}が含まれています: "
                    f"{m.group(0)!r} ({rel})。<ユーザー名> などに置き換えてください。",
                    file=sys.stderr,
                )
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
