# Reproducibility

## What `python build.py --check` proves

It rebuilds, from `data/inputs/` alone, every table in `tables/`, every file in `build/` (the six card pages, the number registry, the render record, the check results) and the six PNGs in `figures/`, into a scratch folder. It then fails unless:

- each rebuilt table and build file equals the committed one byte for byte;
- each rebuilt PNG equals the committed one pixel for pixel (tolerance 0: no pixel may differ). On the author's machine the PNGs are also byte-identical;
- every check in `tools/checks.py` passes and every check's planted fault (its control) is caught;
- `README.md` and the generated documents (`docs/NUMBER_SOURCES.tsv`, `docs/DATA.md`, `docs/CHECKS.md`, `docs/METHOD.md`, `AGENTS.md`, `CHANGES.md`) are current.

`docs/CLEAN_CLONE_CHECK.txt` is the transcript of this check run on a fresh clone in a sandbox where only the clone could be written, the projects the inputs came from could not be read, and there was no network; with a control (one input byte changed) that made it fail.

## The figures are the v5 cards

The two tall PNGs in `figures/` are byte-identical to the v5 cards delivered on 2026-11-30 (sha256 in `docs/CLEAN_CLONE_CHECK.txt`). The table and page builders are the v5 builders with their paths moved into the repository (`tools/paths.py`) and these changes, none of which changes a printed character or a pixel:

- The fonts are loaded from `fonts/` instead of the system's font folders, and a comment naming a local file was removed from the style sheet.
- The network table builder reads the pack's rows from extracts (`tools/pack.py`) instead of importing the pack's figure script; the two lake queries and the Senate LDA responses are read from saved files; the duplicate rules are a verbatim copy (`tools/donor_full_rules.py`).
- `tables/inputs.tsv` and `tables/c2_inputs.tsv` give repository-relative paths, and one fact's "how" text names where the member table's file time comes from.

## Inputs that changed after v5

The congress project rewrites its tables often. `data/inputs/MANIFEST.tsv` gives every input's status:

- "same bytes as v5 read": the sha256 equals the one v5 recorded.
- "changed after v5 ... gives the same tables": the bytes v5 read were not kept; the later file gives tables identical to v5's (shown by `build.py --check`, since the committed tables are v5's except as listed above).
- "reconstructed": `data/inputs/congress/story/data.json`. The file v5 read (built 2026-11-30T23:26:15Z) was overwritten by the project a few hours later and no copy was kept. The repository holds the later file with the four values that differ (its build time and the three record counts) set back to what v5 read, as v5's own table recorded them; the manifest gives both sets of values. Every other value the build reads gives v5's tables.
- "extract" and "excerpt": only the rows, columns or passages the build and the checks read.

## Software

- CPython 3.14 (built with 3.14.4). The builders use only the standard library.
- Playwright 1.62.0 for Python, with its Chromium headless shell 151.0.7922.34 (Playwright build 1234): `python -m playwright install chromium`.
- Pillow 12.3.0 for the pixel comparison. `requirements.txt` pins these and their dependencies.
- Linux (the figures were made on Ubuntu).

## Fonts

`fonts/` holds the six font files the pages use: Inter 4.1 (Regular, Medium, SemiBold, Bold) and Noto Serif (Regular, Bold), both under the SIL Open Font License 1.1, which allows them to be redistributed with their licence (`fonts/COPYRIGHT-*.txt`). The pages load them by relative path. The clean-clone transcript (section 3) records a run in which fontconfig was shown only this repository's `fonts/` folder and none of the system's fonts: the PNGs were pixel-identical, so the figures need no system font. (With fontconfig shown no folder at all, Chromium drew no text: it needs a working font configuration.)

## What may differ elsewhere

Another operating system, another Chromium build or other font-rendering settings can move text by a pixel. Then the PNG comparison fails while the tables and pages still match byte for byte, and the checks still pass. That is the expected way for a rebuild elsewhere to differ; the numbers cannot differ without a table differing.
