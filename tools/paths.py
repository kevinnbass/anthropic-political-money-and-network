"""Every path the build uses, relative to this repository. Nothing outside the repository is read.

Inputs are a frozen snapshot under data/inputs/, laid out as in the project they came from (data/inputs/MANIFEST.tsv):
  data/inputs/congress/...                       the congress pack (its research tables, computed objects, figure pages)
  data/inputs/congress/research/money-trace-20261126/...   the money trace (the money card's tables)
  data/inputs/huang-three-chairmen-ties/data/... two tables of the three-chairmen repository
  data/inputs/lake/...                           two query results from the project's PostgreSQL lake (Senate LDA filings)
Saved source pages are under sources/ (government records whole; news and company pages as excerpts).
Outputs go under CARDS_OUT (default: the repository itself): tables/, build/, figures/."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
INP = ROOT / 'data' / 'inputs'
PACK = INP / 'congress'                                    # was: <project>/congress
M = PACK / 'research' / 'money-trace-20261126'             # was: <project>/congress/research/money-trace-20261126
REPO = INP / 'huang-three-chairmen-ties' / 'data'          # was: the three-chairmen repository's data/ (two files copied)
LAKE = INP / 'lake'
SRC = ROOT / 'sources'
PAGES = SRC / 'pages'
LDA = SRC / 'lda'
FONTS = ROOT / 'fonts'
OUT = Path(os.environ.get('CARDS_OUT') or ROOT).resolve()
T = OUT / 'tables'
B = OUT / 'build'
FIG = OUT / 'figures'
PUBLIC = {'card-1': 'figures/anthropic-political-money-tall.png', 'card-1-short': 'figures/variants/anthropic-political-money-tall-short.png',
          'card-1-square': 'figures/variants/anthropic-political-money-square.png', 'card-2': 'figures/anthropic-network-and-congress-tall.png',
          'card-2-short': 'figures/variants/anthropic-network-and-congress-tall-short.png', 'card-2-square': 'figures/variants/anthropic-network-and-congress-square.png'}
