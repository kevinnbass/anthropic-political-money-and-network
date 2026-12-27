"""Makes FIGURE.png (whole size) and FIGURE_4096.png (for a post) out of figure.html.  needs playwright with chromium"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent; O=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,k in (('FIGURE.png',2),('FIGURE_4096.png',4096/3660)):
        pg=b.new_page(viewport={'width':3660,'height':1200},device_scale_factor=k); pg.goto((D/'figure.html').as_uri()); pg.wait_for_timeout(400)
        h=pg.evaluate('document.body.scrollHeight')
        over=pg.evaluate("()=>[...document.querySelectorAll('foreignObject.b')].map(f=>[f.textContent.slice(0,34),Math.round(f.firstElementChild.getBoundingClientRect().height),+f.getAttribute('height')]).filter(x=>x[1]>x[2]+3)")
        pg.set_viewport_size({'width':3660,'height':h}); pg.screenshot(path=str(O/name)); print(name,'height',h,'text outside its box:',over)
    b.close()
