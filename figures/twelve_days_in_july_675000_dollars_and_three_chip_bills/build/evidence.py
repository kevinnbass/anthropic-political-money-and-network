"""Read the table extracts and render the two marked passages with Poppler."""
import argparse
import csv
from datetime import date
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
from PIL import Image, ImageChops, ImageDraw

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
T = ROOT / 'tables'
PDF = 'record_20260714_PgS3947.pdf'

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def table(prefix):
    path, = T.glob(prefix+'*.tsv')
    return rows(path)

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def sources():
    return {r['file']: r for r in rows(ROOT / 'sources.tsv')}

def render(papers, write=False):
    pdf = papers / PDF
    require(digest(pdf) == sources()[PDF]['sha256'], 'Record PDF changed')
    # Printed page, PDF leaf, rectangle in points and marker strokes in page coordinates.
    crops = [('S3961',15,(220,288,392,318),[(229,290,391,299),(221,299,391,308),(221,308,318,317)]),
             ('S3994',48,(43,36,215,47),[(73,38,185,46)])]
    entries=[]
    for page, leaf, bounds, strokes in crops:
        x,y,r,b = bounds
        def read(cmd):
            return subprocess.check_output([str(a) for a in cmd])
        raw = read(['pdftotext','-f',leaf,'-l',leaf,pdf,'-']).decode()
        require(page in raw and ('SA 6691.' if leaf==15 else 'Chip Security Act') in raw, page)
        entries.append(dict(day=sources()[PDF]['day'],paper='Congressional Record',page=re.search(r'\bS\d{4}\b',raw).group(),leaf=str(leaf),passage=re.search(r'SA 6691\.|Subtitle K.Chip Security Act',raw).group()))
        k = 12
        data = read(['pdftoppm','-f',leaf,'-l',leaf,'-singlefile','-r',72*k,
                     '-x',k*x,'-y',k*y,'-W',k*(r-x),'-H',k*(b-y),'-png',pdf])
        pic = Image.open(BytesIO(data)).convert('RGB')
        film = Image.new('RGB',pic.size,'white')
        for a,t,c,d in strokes:
            ImageDraw.Draw(film).rectangle(((a-x)*k,(t-y)*k,(c-x)*k,(d-y)*k),'#ffe87c')
        marked = ImageChops.multiply(pic,film)
        path = BUILD / (page+'.png')
        if write:
            marked.save(path)
        with Image.open(path) as old:
            require(old.size==marked.size and ImageChops.difference(old,marked).getbbox() is None,page+' crop')
    table_path = T/'record.tsv'
    if write:
        with table_path.open('w',newline='') as f:
            w = csv.DictWriter(f,fieldnames=entries[0],delimiter='\t',lineterminator='\n')
            w.writeheader()
            w.writerows(entries)
    require(rows(table_path)==entries, 'Record table')
    print('Both Congressional Record excerpts match the PDF.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('papers',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    render(args.papers,args.write)
