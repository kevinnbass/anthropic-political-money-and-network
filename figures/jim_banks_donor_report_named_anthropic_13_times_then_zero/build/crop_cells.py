"""Photographs out of an FEC report, without a donor's name or address.
python3 -IB build/crop_cells.py PDF PAGE NTH OUT     the cells "Name of Employer" and "Occupation" of the NTH block of the page (1, 2 or 3)
python3 -IB build/crop_cells.py PDF PAGE head OUT    the name of the committee at the top of the page
It needs pdftotext, pdftoppm and pillow. The employer is marked."""
import html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
pdf, page, nth, out = sys.argv[1:5]
t = subprocess.run(['pdftotext', '-bbox', '-f', page, '-l', page, pdf, '-'], capture_output=True, text=True, check=True).stdout
words = [(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', t)]
Z = 8
with tempfile.TemporaryDirectory() as f:
    subprocess.run(['pdftoppm', '-r', str(72 * Z), '-f', page, '-l', page, '-png', '-singlefile', pdf, f + '/p'], check=True)
    im = Image.open(f + '/p.png').convert('RGB')
if nth == 'head':
    y = next(w[1] for w in words if w[4] == 'COMMITTEE')
    box, mark = (49, y - 1, 396, y + 24), None
else:
    E = sorted(w for w in words if w[4] == 'Employer')
    E.sort(key=lambda w: w[1])
    top = E[int(nth) - 1][1]
    val = [w for w in words if top + 10 < w[1] < top + 20 and w[0] < 220]
    print('employer:', ' '.join(w[4] for w in sorted(val)), '| job:', ' '.join(w[4] for w in sorted(w for w in words if top + 10 < w[1] < top + 20 and 220 < w[0] < 396)))
    box, mark = (48, top - 1, 396, top + 24), (min(w[0] for w in val) - 2, min(w[1] for w in val) - 1.5, max(w[2] for w in val) + 2, max(w[3] for w in val) + .5)
if mark:
    a = Image.new('RGB', im.size, 'white')
    a.paste((255, 214, 190), tuple(round(v * Z) for v in mark))
    im = ImageChops.multiply(im, a)
im.crop(tuple(round(v * Z) for v in box)).save(out)
