#!/usr/bin/env python3
"""Draw CARD.png alone: two pairs of quotation marks of one size, one full, one empty.

    python3 -IB draw_card.py [--out FILE]

Needs pillow 12.1.1 and the two fonts in fonts/ beside this file. All words stand here."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PAPER, INK, ACCENT, GRAY = "#faf9f5", "#141413", "#9a3e20", "#5f5b53"
W, H, M = 3200, 3400, 140

TITLE = ("The burgers got a disclosure.", "Anthropic didn’t.")
UNDER = "Facebook co-founder Dustin Moskovitz vouched for Anthropic on a podcast in 2023."
ROWS = (("On his foundation’s money in a veggie burger company, he said:", ("the foundation", "has actually taken", "an investment"), INK),
        ("On his own money in Anthropic, he said:", (), ACCENT))
FOOT = "Of Anthropic he did say “closely involved with them”. His stake was public since 2021. The Tim Ferriss Show, Aug. 10, 2023, tim.blog/podcast"


def serif(px, weight):
    f = ImageFont.truetype(str(HERE / "fonts/newsreader.woff2"), px)
    f.set_variation_by_axes([weight, 72])
    return f


def sans(px, weight):
    f = ImageFont.truetype(str(HERE / "fonts/inter.woff2"), px)
    f.set_variation_by_axes([32 if px > 32 else px, weight])
    return f


def ink(words, face):
    """The box of the ink itself for text drawn with its baseline start at (0, 0)."""
    size = face.size
    im = Image.new("L", (round(face.getlength(words)) + 2 * size, 3 * size), 0)
    ImageDraw.Draw(im).text((size, 2 * size), words, font=face, fill=255, anchor="ls")
    l, t, r, b = im.getbbox()
    return l - size, t - 2 * size, r - size, b - 2 * size


def draw():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    boxes = []

    def put(x, base, words, face, color, right=False):
        """Ink edge exactly at x (left edge, or right edge), baseline at base."""
        l, t, r, b = ink(words, face)
        x0 = x - r if right else x - l
        d.text((x0, base), words, font=face, fill=color, anchor="ls")
        boxes.append((words, (x0 + l, base + t, x0 + r, base + b)))

    def top(x, y, words, face, color, right=False):
        """The same with the ink's top at y (for the large marks)."""
        put(x, y - ink(words, face)[1], words, face, color, right)

    head = serif(216, 600)
    put(M, 320, TITLE[0], head, INK)
    put(M, 554, TITLE[1], head, ACCENT)
    put(M, 745, UNDER, sans(74, 400), GRAY)

    mark, words, label, step = serif(900, 600), serif(230, 500), sans(88, 600), 262
    tall = -ink("the foundation", words)[1]                                    # from the top of the letters to their line
    high = ink("”", mark)[3] - ink("”", mark)[1]
    for y, (say, lines, color) in zip((1070, 2190), ROWS):                     # the two pairs of marks stand alike, to the pixel
        put(M, y, say, label, INK)
        first = y + 112 + tall
        last = first + 2 * step
        top(M, y + 112, "“", mark, color)
        for i, line in enumerate(lines):
            put(M + 480, first + i * step, line, words, INK)
        top(W - M, last - high, "”", mark, color, right=True)
    put(M, H - 120, FOOT, sans(47, 400), GRAY)
    for name, (l, t, r, b) in boxes:
        if l < M - 2 or r > W - M + 2 or t < 0 or b > H:
            raise SystemExit(f"outside the margins: {name} {l, t, r, b}")
    return im, boxes


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE / "CARD.png")
    a = cli.parse_args()
    image, placed = draw()
    image.save(a.out, optimize=True)
    for name, box in placed:
        print(tuple(round(v) for v in box), name)
