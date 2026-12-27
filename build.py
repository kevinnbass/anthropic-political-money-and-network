#!/usr/bin/env python3
"""Rebuild the two figures from the inputs in this repository.

    python3 build.py           tables (tables/), then the card pages (build/), then the PNGs (figures/), then the checks
    python3 build.py --check   the same into a scratch folder; fails unless every rebuilt table and page equals the committed one
                               byte for byte, every PNG equals the committed one pixel for pixel (tolerance 0), the checks pass
                               (FAIL 0, every control caught) and the README and docs/NUMBER_SOURCES.tsv are current
    python3 build.py --check --out DIR   use DIR (must be empty or absent) as the scratch folder

Needs Python 3.14 with the packages in requirements.txt and Playwright's Chromium (see README, "Reproduce it"). Reads nothing
outside this repository and uses no network."""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = ['build_tables.py', 'crosscheck_527.py', 'build_tables2.py', 'build_tables2_v3.py', 'build_cards.py', 'RENDER', 'number_sources.py', 'checks.py']
COMPARED = ['tables', 'build']
EXPECT_CHECKS = 81


def run(out, log):
    env = dict(os.environ, CARDS_OUT=str(out), PYTHONHASHSEED='0')
    for s in STEPS:
        t0 = time.time()
        if s == 'RENDER':
            r = subprocess.run([sys.executable, str(ROOT / 'tools/render.py'), str(out / 'build/jobs.json')], env=env, capture_output=True, text=True)
            if r.returncode == 0:
                (out / 'build/capture.json').write_text(r.stdout, encoding='utf-8')
        else:
            r = subprocess.run([sys.executable, str(ROOT / 'tools' / s)], env=env, capture_output=True, text=True)
        log(f'{s:22s} exit {r.returncode}  {time.time() - t0:5.1f} s')
        if r.returncode != 0:
            log(r.stdout[-3000:] + r.stderr[-3000:])
            return False, ''
        if s == 'checks.py':
            return True, r.stdout.strip().splitlines()[-1]
    return False, ''


def same_png(a, b):
    from PIL import Image, ImageChops
    x, y = Image.open(a), Image.open(b)
    if x.size != y.size or x.mode != y.mode:
        return False, f'size/mode {x.size} {x.mode} vs {y.size} {y.mode}'
    box = ImageChops.difference(x.convert('RGBA'), y.convert('RGBA')).getbbox()
    return box is None, 'identical pixels' if box is None else f'pixels differ in {box}'


def main(argv):
    check = '--check' in argv
    out = ROOT
    if check:
        if '--out' in argv:
            out = Path(argv[argv.index('--out') + 1]).resolve()
            if out.exists() and any(out.iterdir()):
                print(f'--out {out} is not empty'); return 2
            out.mkdir(parents=True, exist_ok=True)
        else:
            out = Path(tempfile.mkdtemp(prefix='cards-check-'))
        shutil.copytree(ROOT / 'fonts', out / 'fonts')     # the pages load ../fonts/ next to build/
    t0 = time.time()
    print(f'output folder: {"the repository" if out == ROOT else out}')
    ok, line = run(out, print)
    if not ok:
        print('BUILD FAILED'); return 1
    print(line)
    bad = []
    n_checks = int(line.split('PASS ')[1].split()[0]) if 'PASS ' in line else 0
    if ' FAIL 0 ' not in line + ' ' or n_checks != EXPECT_CHECKS or f'controls caught {EXPECT_CHECKS} of {EXPECT_CHECKS}' not in line:
        bad.append(f'checks: expected PASS {EXPECT_CHECKS} FAIL 0 with every control caught; got: {line}')
    if check:
        n_same = n_png = 0
        for d in COMPARED:
            a = sorted(p.relative_to(ROOT / d) for p in (ROOT / d).rglob('*') if p.is_file())
            b = sorted(p.relative_to(out / d) for p in (out / d).rglob('*') if p.is_file())
            for p in sorted(set(a) ^ set(b)):
                bad.append(f'{d}/{p}: only in {"the repository" if p in a else "the rebuild"}')
            for p in sorted(set(a) & set(b)):
                if (ROOT / d / p).read_bytes() != (out / d / p).read_bytes():
                    bad.append(f'{d}/{p}: bytes differ')
                else:
                    n_same += 1
        # the pictures of the two cards: figures/ itself and figures/variants/. Not built here: figures/v5, v6, v10, v12 (kept) and the folders of the
        # single findings, each with its own build and its own MANIFEST.sha256
        a = sorted(p.relative_to(ROOT) for p in [*(ROOT / 'figures').glob('*.png'), *(ROOT / 'figures/variants').glob('*.png')])
        b = sorted(p.relative_to(out) for p in (out / 'figures').rglob('*.png'))
        for p in sorted(set(a) ^ set(b)):
            bad.append(f'{p}: only in {"the repository" if p in a else "the rebuild"}')
        for p in sorted(set(a) & set(b)):
            same, why = same_png(ROOT / p, out / p)
            byte = (ROOT / p).read_bytes() == (out / p).read_bytes()
            print(f'{p}: {why}{" (bytes identical too)" if byte else ""}')
            if same:
                n_png += 1
            else:
                bad.append(f'{p}: {why}')
        print(f'compared: {n_same} table and page files byte for byte, {n_png} PNGs pixel for pixel (tolerance 0)')
        for s in ('scripts/build_readme.py', 'scripts/build_docs.py'):
            r = subprocess.run([sys.executable, str(ROOT / s), '--check'], capture_output=True, text=True)
            print(f'{s} --check: exit {r.returncode} {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""}')
            if r.returncode != 0:
                bad.append(f'{s} --check failed: {r.stdout[-500:]}{r.stderr[-500:]}')
    for b_ in bad:
        print('DIFFERENCE', b_)
    print(f'{"CHECK" if check else "BUILD"} {"FAILED" if bad else "PASSED"} in {time.time() - t0:.0f} s')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
