"""実験管理画面のスクショを撮る(記事用)。

Edge(Windows に標準で入っている)のヘッドレスモードで撮る。experiments/ をこのスクリプトが
一時的に配信するので、別にサーバを立てる必要はない。Edge は一時プロファイルで起動する。

使い方: uv run python scripts/shoot_dashboard.py            # SHOTS をすべて撮る
        uv run python scripts/shoot_dashboard.py exp004-misread
出力先: article/images/<名前>.png
"""

from __future__ import annotations

import functools
import http.server
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "article" / "images"
EDGE_CANDIDATES = [
    os.environ.get("EDGE_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

# 名前: (URL の # 以降, 幅, 高さ)。# の書き方は dashboard.html の load() を参照
SHOTS: dict[str, tuple[str, int, int]] = {
    "dashboard-list": ("EXP-004&view=list", 1400, 330),
    "exp003-run5-charts": ("EXP-003&run=5&view=charts", 1280, 420),
    "exp004-run1-charts": ("EXP-004&run=1&view=charts", 1280, 420),
    # 推論の "k is at (5,7)" から "Wait let me recount row 5 ... Yes k at (5,9)" までが入る高さ
    "exp003-run1-plan": ("EXP-003&run=1&turn=1&view=replay&reasoning=open", 1280, 1330),
    "exp004-run7-misread": ("EXP-004&run=7&turn=8&view=replay&reasoning=open", 1280, 900),
    "exp004-run4-notool": ("EXP-004&run=4&turn=5&view=replay", 1280, 520),
}
COMMON = "&theme=light"  # 記事(Qiita)は明るい背景なのでライトモードで撮る


def serve(directory: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    handler.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    edge = next((p for p in EDGE_CANDIDATES if p and Path(p).exists()), None)
    if not edge:
        print("Edge が見つかりません。EDGE_PATH で場所を指定してください")
        return 1
    names = sys.argv[1:] or list(SHOTS)
    OUT.mkdir(parents=True, exist_ok=True)
    server, port = serve(ROOT / "experiments")
    try:
        with tempfile.TemporaryDirectory() as profile:
            for name in names:
                fragment, width, height = SHOTS[name]
                out = OUT / f"{name}.png"
                url = f"http://127.0.0.1:{port}/dashboard.html#{fragment}{COMMON}"
                subprocess.run(
                    [
                        edge,
                        "--headless=new",
                        "--disable-gpu",
                        "--hide-scrollbars",
                        "--no-first-run",
                        f"--user-data-dir={profile}",
                        f"--window-size={width},{height}",
                        "--force-device-scale-factor=2",
                        "--virtual-time-budget=5000",
                        f"--screenshot={out}",
                        url,
                    ],
                    check=True,
                    capture_output=True,
                    timeout=120,
                )
                print(f"撮影しました: {out.relative_to(ROOT)}")
    finally:
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
