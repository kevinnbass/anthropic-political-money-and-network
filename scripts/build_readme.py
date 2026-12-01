"""Write README.md from docs/templates/README.md, filling every number from the tables (scripts/build_docs.py fill()).

python3 scripts/build_readme.py          write README.md
python3 scripts/build_readme.py --check  exit 1 if README.md is stale"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_docs import fill  # noqa: E402

text = fill((ROOT / 'docs/templates/README.md').read_text(encoding='utf-8'))
p = ROOT / 'README.md'
if '--check' in sys.argv[1:]:
    ok = p.exists() and p.read_text(encoding='utf-8') == text
    print('README current' if ok else 'README stale: run python3 scripts/build_readme.py')
    sys.exit(0 if ok else 1)
p.write_text(text, encoding='utf-8')
print('wrote README.md')
