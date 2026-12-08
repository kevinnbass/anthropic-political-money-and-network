# Confirm-only check of v11 (network card) and v12 (money card), 2026-12-08

**What it is.** An AI model (Claude Opus, run headless; it built neither card) was given 24 claims: every number and sentence that moved on the two cards in v11 and v12, a few unchanged sentences that rest on replaced inputs, and the documents. With its own script it recomputed each claim from the snapshot (`data/inputs/`), from FEC report files as the project saved them and from the congress pack's release files; it read the six pages; and it returned one verdict per claim. 3 of the claims carried a dollar figure changed on purpose (`controls.tsv`); it was not told which or how many. Not checked by a person.

**Result.** All 3 changed claims were refused, each with the repository's own figure. Of the other 21: 17 confirmed, 3 confirmed with a wording point, 1 not confirmed. No number and no picture changed. `dispositions.tsv` gives one disposition per finding and per thing the check said it could not see.

**Files.**
- `claims.tsv`: the claims as given (the 3 changed lines as given).
- `controls.tsv`: the 3 changed claims: the repository's value and the value written into the claim.
- `confirm.tsv`, `REPORT.md`, `check.txt`: the check's own files, byte for byte (`SHA256SUMS`).
- `tools/`: the check's scripts. `recompute.py` recomputes each claim; `check.py` tests `confirm.tsv` and has a control. They expect the check's layout: `repo/` (this repository at commit dafaabb) beside `sources/`.
- `sources.tsv`: every file the check had beside the repository, with its sha256 and origin: FEC report files (AnthroPAC's own and those of the seven committees that report money from Public First Action), files of the congress pack's public copy at commit c8b3e2b, the pack's grants measure, and the project's three money tables. They are not copied here.
- `dispositions.tsv`: the builder's dispositions.
- `followup/`: three checks the builder ran on the project's own files to close what the check could not decide from its folder, each with its output.

**Limits.** The check read the pages the pictures are rendered from, not the pictures; the builder looked at each picture in rounds 12 and 13. Five of the seven parts of the money total did not move in v12 and were not recomputed from their inputs. The pairing of the 95 recommendation rows set aside in v11 with ledger payments was read in the congress project before v11, not here.
