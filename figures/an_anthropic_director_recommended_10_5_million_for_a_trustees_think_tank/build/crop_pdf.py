"""Photographs a passage of a PDF, from one word to another, and marks words in it.
python crop_pdf.py PAPER.pdf PAGE OUT.png 'first words' 'last words' 'words to mark' ...    needs pdftoppm, pdftotext and Pillow
The words and the type are the paper's own; only the marker is added."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

pdf, page, out, first, last, *marks = sys.argv[1:]
DPI = 400
tmp = Path(tempfile.mkdtemp())
subprocess.run(['pdftoppm', '-r', str(DPI), '-f', page, '-l', page, '-png', pdf, str(tmp / 'p')], check=True)
im = Image.open(next(tmp.glob('p*.png'))).convert('RGB')
x = subprocess.run(['pdftotext', '-bbox', '-f', page, '-l', page, pdf, '-'], capture_output=True, check=True, text=True).stdout
W = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', x)]
k = DPI / 72


def find(words, start=0):
    q = words.split()
    for i in range(start, len(W) - len(q) + 1):
        if [w[4].replace('&apos;', "'").replace('’', "'") for w in W[i:i + len(q)]] == q:
            return i, i + len(q)
    sys.exit('not found: ' + words)


a, _ = find(first)
_, z = find(last, a)
L = Image.new('RGB', im.size, 'white')
D = ImageDraw.Draw(L)
for m in marks:
    i, j = find(m, a)
    rows = {}
    for w in W[i:j]:
        r = rows.setdefault(round(w[1]), [w[0], w[1], w[2], w[3]])
        r[0], r[2] = min(r[0], w[0]), max(r[2], w[2])
    for r in rows.values():
        D.rectangle((r[0] * k - 6, (r[1] + 2.2) * k, r[2] * k + 6, (r[3] - 1.6) * k), fill='#ffe694')
im = ImageChops.multiply(im, L)
B = W[a:z]
# only these lines: what stands above, below and beside them is left out
box = [round(min(w[0] for w in B) * k) - 14, round((min(w[1] for w in B) + 2.2) * k), round(max(w[2] for w in B) * k) + 14, round((max(w[3] for w in B) - 1.6) * k)]
P = im.crop(box)
C = Image.new('RGB', (P.size[0], P.size[1] + 40), 'white')
C.paste(P, (0, 20))
C.save(out)
print(out, Image.open(out).size)
