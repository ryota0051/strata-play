"""PreToolUse(Bash / PowerShell): 危険なコマンドを止める。

止めるときは終了コード 2 で、理由を stderr に出す(Claude に伝わる)。
説明: docs/harness/hooks.md
"""

from __future__ import annotations

import json
import re
import sys

# 書き込みを止めるログのディレクトリ(パスの一部として現れる runs/ と experiments/logs/)
LOG_DIRS = r"(?<![\w-])(runs|experiments[\\/]logs)[\\/]"

RULES: list[tuple[str, str]] = [
    # (正規表現, 止める理由)
    (r"\brm\s+(-\w*r\w*f|-\w*f\w*r)\b", "rm -rf は使えません。消す対象を個別に指定してください。"),
    (
        r"Remove-Item\b.*-Recurse",
        "Remove-Item -Recurse は使えません。消す対象を個別に指定してください。",
    ),
    (r"\bgit\s+push\b.*(--force|-f\b)", "force push は禁止です。"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard は禁止です。変更を残す方法を使ってください。"),
    (r"\bgit\s+clean\s+-\w*f", "git clean -f は禁止です。"),
    (r"\bgit\s+checkout\s+--\s", "git checkout -- は変更を消すため禁止です。"),
    (
        r"\b(pip|pip3)\s+install\b|python\s+-m\s+pip\s+install",
        "pip は使いません。uv add / uv run を使ってください。",
    ),
    (
        r"\buv\s+pip\s+install\s+--system\b",
        "グローバルへのインストールは禁止です。uv add を使ってください。",
    ),
    (
        r"(curl|wget|iwr|Invoke-WebRequest|irm|Invoke-RestMethod)\b[^|]*\|\s*(sh|bash|iex|Invoke-Expression)\b",
        "ダウンロードしたスクリプトの直接実行は禁止です。内容を確認してから実行してください。",
    ),
    (
        r"(cat|type|Get-Content|gc|less|more|head|tail)\s+[^|;&]*\.env(?!\.example\b)(\.[\w-]+)?(\s|$|[\"'])",
        ".env の中身は読みません。必要な変数名は .env.example を見てください。",
    ),
    # 実行ログへの書き込み。書き込み先がログのパスのときだけ止める(読むだけのコマンドは通す)
    (
        r">{1,2}\s*[\"']?[^\s|;&<>\"']*" + LOG_DIRS,
        "実行ログ(runs/、experiments/logs/)へのリダイレクトは禁止です。",
    ),
    (
        r"\b(Set-Content|Add-Content|Out-File|Clear-Content|tee)\b[^|;&]*?" + LOG_DIRS,
        "実行ログ(runs/、experiments/logs/)は編集しません。",
    ),
    (
        r"\bsed\s+(-\w*\s+)*-i[^|;&]*?" + LOG_DIRS,
        "実行ログ(runs/、experiments/logs/)は編集しません。",
    ),
]


def main() -> int:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    command = data.get("tool_input", {}).get("command", "")
    for pattern, reason in RULES:
        if re.search(pattern, command, re.IGNORECASE):
            sys.stderr.reconfigure(encoding="utf-8")
            print(f"[guard_command] {reason}\n  コマンド: {command}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
