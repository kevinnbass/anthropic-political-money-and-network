# Reproducibility

## What `python build.py --check` proves

It rebuilds, from `data/inputs/` alone, every table in `tables/`, every file in `build/` (the six card pages, the number registry, the render record, the check results) and the six PNGs in `figures/`, into a scratch folder. It then fails unless:

- each rebuilt table and build file equals the committed one byte for byte;
- each rebuilt PNG equals the committed one pixel for pixel (tolerance 0: no pixel may differ). On the author's machine the PNGs are also byte-identical;
- every check in `tools/checks.py` passes and every check's planted fault (its control) is caught;
- `README.md` and the generated documents (`docs/NUMBER_SOURCES.tsv`, `docs/DATA.md`, `docs/CHECKS.md`, `docs/METHOD.md`, `AGENTS.md`, `CHANGES.md`) are current.

`docs/CLEAN_CLONE_CHECK.txt` is the transcript of this check run on a fresh clone in a sandbox where only the clone could be written, the projects the inputs came from could not be read, and there was no network; with a control (one input byte changed) that made it fail.

## The figures and the v5 cards

When this repository was made, its two tall PNGs were byte-identical to the v5 cards delivered on 2026-11-30. The money card changed in v6 to v10, in v12 and in v13, and the network card in v11 (`CHANGES.md`); until v11 the network card was v5's. `docs/CLEAN_CLONE_CHECK.txt` is the transcript of the clean-clone check of v10; it has not been run again for v11, v12 or v13. The table and page builders are the v5 builders with their paths moved into the repository (`tools/paths.py`) and these changes, none of which changes a printed character or a pixel:

- The fonts are loaded from `fonts/` instead of the system's font folders, and a comment naming a local file was removed from the style sheet.
- The network table builder reads the pack's rows from extracts (`tools/pack.py`) instead of importing the pack's figure script; the two lake queries and the Senate LDA responses are read from saved files; the duplicate rules are a verbatim copy (`tools/donor_full_rules.py`).
- `tables/inputs.tsv` and `tables/c2_inputs.tsv` give repository-relative paths, and one fact's "how" text names where the member table's file time comes from.

## Inputs that changed after v5

The congress project rewrites its tables often. `data/inputs/MANIFEST.tsv` gives every input's status:

- "replaced for v11": the network card's pack objects whose bytes changed, taken from the project as it stood after its release of 2026-12-08 (`scripts/refresh_network_inputs.py`): `story/data.json` whole, as the project wrote it (the pack's working file; it is not part of the pack's public copy); the member table (the pack's working file; the public copy holds the same rows in a later build of the same day, so its build stamp differs: `audit/confirm-v12/`, finding N10); two figure pages (the public copy's bytes); the grants extract and the role extract (95 rows fewer); the README excerpt; and one new extract, `grants_dba_names.csv`. Inputs of the network card whose bytes did not change keep their earlier status.
- "recomputed for v11": `effect.json`, the grants total with and without the recommendation rows that have no payment record. The project's own file is of 2026-11-28; its script was run again on a copy, on the project as it stood on 2026-12-08 (`docs/ROUNDS.md`, round 12).
- "replaced for v12": three of the money card's tables (`network/anthropac_gifts.tsv`, `network/members_summary.tsv`, `network/receipts.tsv`), as the project read them again on 2026-12-06 (`scripts/refresh_money_network_tables.py`).
- "replaced for v13": `donor_other_federal.tsv`, without the gifts that two campaigns paid back by their own reports.
- "new in v13": `refunds_own_reports.tsv`, the refund lines of those two reports; check X19 compares the giver table with it.

The statuses below are those of the inputs that did not change:

- "same bytes as v5 read": the sha256 equals the one v5 recorded.
- "changed after v5 ... gives the same tables": the bytes v5 read were not kept; the later file gives tables identical to v5's (shown by `build.py --check`, since the committed tables are v5's except as listed above).
- "reconstructed" (v5 to v10 only; replaced in v11 by the whole file): `data/inputs/congress/story/data.json`. The file v5 read (built 2026-11-30T23:26:15Z) was overwritten by the project a few hours later and no copy was kept. The repository holds the later file with the four values that differ (its build time and the three record counts) set back to what v5 read, as v5's own table recorded them; the manifest gives both sets of values. Every other value the build reads gives v5's tables.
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
