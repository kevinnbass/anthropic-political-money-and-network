"""Render the card pages to PNG with Chromium (Playwright). Adapted from the congress project's
scripts/alt_member_dossier_x_capture.py (same capture: one browser, measured height, clip to the page).

argv[1] is build/jobs.json: a list of {"id", "html", "png", "width", "height", "scale"}, paths relative to the output folder
(CARDS_OUT, default the repository). A null height means: measure the page and capture all of it. A set height means: the page
must fit. A page wider than its width, or taller than a set height, stops the run. Prints the capture record (JSON)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import OUT  # noqa: E402


def main(argv: list[str]) -> int:
    jobs = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    out = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for job in jobs:
            width, height, scale = int(job["width"]), job.get("height"), float(job.get("scale", 3))
            page = browser.new_page(viewport={"width": width, "height": int(height or 900)}, device_scale_factor=scale)
            page.goto((OUT / job["html"]).resolve().as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            m = page.evaluate(
                "({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight,"
                " bh: Math.ceil(document.body.getBoundingClientRect().height)})"
            )
            # v8: no text of a figure may run past its own SVG's edge (a bar label was cut off: "parties, PA")
            clipped = page.evaluate(
                "[...document.querySelectorAll('svg')].flatMap(sv => { const R = sv.getBoundingClientRect(); if (R.width < 20) return [];"
                " return [...sv.querySelectorAll('text')].filter(t => { const r = t.getBoundingClientRect(); return r.width > 0 && (r.right > R.right + 0.5 || r.left < R.left - 0.5); })"
                ".map(t => t.textContent.slice(0, 40)); })")
            if clipped:
                raise RuntimeError(f"{job['html']}: text cut off at a figure's edge: {clipped[:5]}")
            if m["w"] > width:
                raise RuntimeError(f"{job['html']}: sideways overflow {m} width={width}")
            if height:
                if m["h"] > int(height):
                    raise RuntimeError(f"{job['html']}: content {m} taller than fixed height {height}")
                final_h = int(height)
            else:
                final_h = int(m["bh"])
            page.set_viewport_size({"width": width, "height": final_h})
            png = OUT / job["png"]
            png.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": width, "height": final_h})
            page.close()
            out.append({"id": job["id"], "png": job["png"], "css_w": width, "css_h": final_h, "px_w": round(width * scale), "px_h": round(final_h * scale)})
        browser.close()
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
