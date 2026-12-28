"""Renders a saved copy of a web page offline, marks words in it and photographs the lines from one word to another.
python crop_passages.py SAVED_PAGE STYLE_SHEET_OR_- WIDTH OUT.png 'first words' 'last words' 'words to mark' ...   needs playwright
The program of the Internet Archive's own frame, scripts and pictures are left out, the words and the type stay as they were saved."""
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

page, css, width, out, first, last, *marks = sys.argv[1:]
h = Path(page).read_text(errors='replace')
h = re.sub(r'(?is)<script\b.*?</script>', '', h)
h = re.sub(r'<link[^>]*>', '', h)
if css != '-':
    h = h.replace('</head>', '<style>' + Path(css).read_text(errors='replace') + '</style></head>', 1)
JS = """([first, last, marks]) => {
  const n = s => s.replace(/[\\u2018\\u2019]/g, "'").replace(/[\\u00a0\\n\\t]/g, ' ');
  const N = [], it = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let x;
  while (x = it.nextNode()) if (x.parentElement.getClientRects().length) N.push(x);
  let all = '', pos = []; for (const t of N) for (let i = 0; i < t.data.length; i++) { all += n(t.data[i]); pos.push([t, i]); }
  const range = (a, b) => { const r = document.createRange(); r.setStart(...pos[a]); r.setEnd(pos[b][0], pos[b][1] + 1); return r; };
  const a = all.indexOf(first), z = all.indexOf(last, a) + last.length - 1; if (a < 0 || z < a) return null;
  const done = [];
  for (const m of marks) { const i = all.indexOf(m, a); if (i < 0 || i > z) { done.push(null); continue; }
    for (const q of range(i, i + m.length - 1).getClientRects()) { if (q.width < 2) continue; const d = document.createElement('div');
      d.style.cssText = `position:absolute;left:${q.x + scrollX - 1}px;top:${q.y + scrollY - 1}px;width:${q.width + 2}px;height:${q.height + 2}px;background:#ffe694;mix-blend-mode:multiply;pointer-events:none;z-index:9`; document.body.appendChild(d); }
    done.push(m.length); }
  const R = [...range(a, z).getClientRects()].filter(q => q.width > 2), x0 = Math.min(...R.map(q => q.x)), y0 = Math.min(...R.map(q => q.y)), x1 = Math.max(...R.map(q => q.right)), y1 = Math.max(...R.map(q => q.bottom));
  return [x0 + scrollX, y0 + scrollY, x1 - x0, y1 - y0, done]; }"""
pad = 5 if css != '-' else 0
with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_context(viewport={'width': int(width), 'height': 1400}, device_scale_factor=4).new_page()
    g.route('**/*', lambda r: r.abort())
    g.set_content(h, wait_until='domcontentloaded')
    g.wait_for_timeout(500)
    r = g.evaluate(JS, [first, last, marks])
    print(out, r)
    g.screenshot(path=out, full_page=True, clip={'x': max(r[0] - 6, 0), 'y': r[1] - pad, 'width': r[2] + 12, 'height': r[3] + 2 * pad})
    b.close()
