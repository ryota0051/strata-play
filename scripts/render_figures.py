"""記事用の図(article/materials/figures/*.html)を PNG にする。

Edge のヘッドレスモードで撮る(scripts/shoot_dashboard.py と同じ方式)。
使い方: uv run python scripts/render_figures.py [名前 ...]
出力先: article/images/<名前>.png
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

from shoot_dashboard import EDGE_CANDIDATES

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "article" / "materials" / "figures"
OUT = ROOT / "article" / "images"

# 名前: (幅, 高さ)。図を足したらここにも足す
FIGURES: dict[str, tuple[int, int]] = {
    "token-budget": (960, 620),
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    edge = next((p for p in EDGE_CANDIDATES if p and Path(p).exists()), None)
    if not edge:
        print("Edge が見つかりません。EDGE_PATH で場所を指定してください")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        for name in sys.argv[1:] or list(FIGURES):
            width, height = FIGURES[name]
            out = OUT / f"{name}.png"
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
                    f"--screenshot={out}",
                    (SRC / f"{name}.html").as_uri(),
                ],
                check=True,
                capture_output=True,
                timeout=120,
            )
            print(f"作成しました: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
