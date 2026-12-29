"""Make the date and quotation table and the unmarked strip of amendment 471."""
import csv
import hashlib
import io
import re
import subprocess
import sys
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path
from PIL import Image

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
T = ROOT / 'tables'
STRIP = BUILD / 'amendment.png'
DETAIL = T / 'senate_and_dates.tsv'
PDF = 'rush_amendment_471_s3224.pdf'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def table(name):
    return rows(T / (name + '.tsv'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(s):
    return ' '.join(unescape(re.sub('<[^>]*>', ' ', s)).split())


def evidence(folder):
    def read(name):
        return (folder / name).read_text(encoding='utf-8')
    history = clean(read('h5576_history.html'))
    senate = clean(read('s3228_history.html'))
    chapter = read('s3228_text.txt')
    line = {int(n): s.strip() for n, s in re.findall(r'^\s*(\d+) +([^\n]+)', chapter, re.M)}
    globe = clean(read('globe_20260828.html'))
    leadership = clean(read('ma_leadership.html'))
    for phrase in ['Spilka', 'President of the Senate', 'Mariano', 'Speaker of the House']:
        require(phrase in leadership, 'Leadership')
    for phrase in ['closed-door negotiations', 'are personal and not company-directed',
                   'almost $123,000', '$63,428', 'California, New York, and Illinois',
                   'tighten safety measures', 'competitive primaries',
                   'Finegold and Michlewitz are among the negotiators']:
        require(phrase in globe, 'Globe: ' + phrase)
    require('201 Individual Contribution' in clean(read('ocpf_notes.txt')), 'Record type')
    for r in rows(folder/'the_negotiators.tsv'):
        first, *_, last = r['negotiator'].split()
        chamber = r['chamber']
        roster = re.findall(r'<tr\b.*?</tr>', read('ma'+chamber+'.html'), re.S)
        require(any(all(s in clean(tr) for s in (first, last, r['party'])) for tr in roster),
                'Party or chamber')
        require(re.search(chamber + r' Committee of conference appointed[^)]*'+last, history),
                'Conference')
    def event(pattern):
        return datetime.strptime(re.search(r'(\d+/\d+/\d+) '+pattern, history)[1], '%m/%d/%Y').date()
    passed = event('Senate Read third and passed to be engrossed')
    appointed = event('House House NON-concurred')
    for chamber in ['House', 'Senate']:
        require(appointed == event(chamber + ' Committee of conference appointed'), 'Appointment')
    bill = re.search(r'Amendment S\.\d+', senate)[0].split()[-1]
    require(bill.replace('.', '') in history and 'reprinted as amended' in senate, 'Reprint')
    doc = folder/PDF
    pdf = subprocess.check_output(['pdftotext', '-layout', str(doc), '-']).decode()
    amendment = re.search(r'(July \d+, \d+) -- Text of amendment \((\d+)\)', pdf)
    strip = re.search(r'^(\d+)\s+(in any event shall conduct an independent evaluation .*?days\.)', pdf, re.M)
    require(strip[2] == line[3461], 'Evaluation wording')
    page = pdf[:strip.start()].count('\f') + 1
    require(page == 4, 'Crop location')
    audit = ' '.join(line[n] for n in range(3422, 3428))
    risk = ' '.join(line[n] for n in range(3457, 3462))
    funding = line[3531].split('(v) ')[1] + ' ' + line[3532]
    roster = clean(read('maSenate.html'))
    candidate, = [r['receiver'] for r in rows(folder/'who_got_it.tsv')
                  if r['who']=='state Senate' and r['receiver'].split()[-1] not in roster]
    publication = datetime.strptime(re.search(r'2026/08/28', read('globe_20260828.html'))[0], '%Y/%m/%d')
    through = publication - timedelta(days=(publication.weekday()-2)%7)
    original = {int(n): s.strip() for n, s in re.findall(r'^\s*(\d+) +([^\n]+)', pdf, re.M)}
    require('offered by Senator Rush' in pdf, 'Amendment credit')
    require(' '.join(original[n] for n in range(33,39)).lstrip('“') == audit, 'Audit text')
    require(' '.join(original[n] for n in range(68,73)) == risk, 'Risk text')
    result = [
        ('candidate', candidate, 'Senate filing, absent from Senate roster'),
        ('through', through.day, 'Wednesday before Boston Globe publication'),
        ('senate', passed, 'H.5576 history'), ('conference', appointed, 'H.5576 history'),
        ('start', appointed+timedelta(days=1), 'Day after appointment'),
        ('end', '2026-12-28', 'OCPF reporting cutoff for this count'),
        ('bill', bill, 'Senate reprint'), ('amendment', amendment[2], PDF),
        ('offered', amendment[1], PDF), ('page', page, PDF), ('line', strip[1], PDF),
        ('audit', audit, bill+' lines 3422–3427'), ('risk', risk, bill+' lines 3457–3461'),
        ('funding', funding, bill+' lines 3531–3532'),
        ('statement', re.search('are personal and not company-directed', globe)[0], 'Boston Globe'),
        ('window', re.search('Between Aug. 7 and Wednesday', globe)[0], 'Boston Globe, August 28, 2026')]
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['field','value','source'])
    w.writerows(result)
    # Six pixels per point. Keep the whole printed line, including the margin number.
    raw = subprocess.check_output(['pdftoppm', '-f', str(page), '-l', str(page), '-singlefile',
        '-r','432','-x','222','-y','3204','-W','2778','-H','108','-gray',str(doc)])
    return buf.getvalue(), Image.open(io.BytesIO(raw)).copy()


if __name__ == '__main__':
    require(sys.argv[2:] == ['--write'], 'Use evidence.py PAPERS --write')
    text, image = evidence(Path(sys.argv[1]))
    DETAIL.write_text(text, encoding='utf-8')
    image.save(STRIP)
