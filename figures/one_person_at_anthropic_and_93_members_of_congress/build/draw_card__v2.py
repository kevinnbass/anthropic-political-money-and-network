#!/usr/bin/env python3
"""Draw CARD__v2.png and ALT__v2.txt of this folder again from its tables and compare them with this folder's files.

    python3 -IB build/draw_card__v2.py [--out NEW_FOLDER]

build/card_settings__v2.json says what the card says. The drawing itself is that of draw_card.py."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_card

FOLDER = HERE.parent
SQUARES = "One square for each of the 533 members of Congress"


def made():
    settings = json.loads((HERE / "card_settings__v2.json").read_text(encoding="utf-8"))
    tables = {n: (FOLDER / f"tables/{n}.tsv").read_bytes() for n in draw_card.claim_tables(settings)}
    out = draw_card.outputs(settings, tables, {})
    alt = out["ALT.txt"].decode()
    if alt.count(SQUARES + ":") != 1:
        raise SystemExit("the description has other words")
    return {"CARD__v2.png": out["CARD.png"], "ALT__v2.txt": alt.replace(SQUARES, SQUARES + " in November 2026").encode()}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    files = made()
    if a.out:
        if a.out.resolve().is_relative_to(FOLDER):
            raise SystemExit("use a new folder outside this one")
        a.out.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            (a.out / name).write_bytes(data)
    wrong = [n for n, data in files.items() if not (FOLDER / n).is_file() or (FOLDER / n).read_bytes() != data]
    if wrong:
        raise SystemExit("card: DIFFERENT " + ", ".join(wrong))
    print("card: PASS")


if __name__ == "__main__":
    main()
