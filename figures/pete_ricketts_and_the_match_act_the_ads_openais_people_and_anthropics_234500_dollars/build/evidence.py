"""Extract names, dates and the marked passage from the supplied papers."""
from pathlib import Path
import csv, re, html, sys, hashlib
import xml.etree.ElementTree as ET
from datetime import datetime
from subprocess import check_output

BUILD=Path(__file__).resolve().parent
ROOT=BUILD.parent
T=ROOT/'tables'

def table(name):
    with (T/(name+'.tsv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def need(condition,label):
    if not condition:
        raise ValueError(label)

def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>', '',s)).replace('\u200b','').split())

def extract(folder):
    read=lambda f:(folder/f).read_text()
    bill=ET.fromstring(read('s4281_text.txt'))
    def status(n):
        return ET.fromstring(read('BILLSTATUS-119s'+str(n)+'.xml')).find('bill')
    match,safe,dec=map(status,(4281,3374,6088))
    sponsor=match.find('sponsors/item')
    name=' '.join(sponsor.findtext(k) for k in ('firstName','lastName'))
    date=match.findtext('introducedDate')
    need(date.replace('-','')==bill.find('form/action/action-date').get('date') and name=='Pete Ricketts','sponsor or date')
    need(safe.findtext('sponsors/item/bioguideId')==sponsor.findtext('bioguideId'),'SAFE sponsor')
    need(dec.findtext('cosponsors/item/bioguideId')==sponsor.findtext('bioguideId'),'December cosponsor')
    actions=' '.join(dec.itertext())
    for word in ['331 - 0','Unanimous Consent','Presented to President','Cotton']:
        need(word in actions,word)
    release=read('match_release_20260403.html')
    notice=re.search('<meta name="date" content="(.*?)"',release)[1]
    essay=read('amodei_part2.html')
    day=re.search('<time dateTime="(.*?)"',essay)[1]
    sentence=re.search('I urge Congress to pass the bipartisan MATCH.*?National Defense Authorization Act, which would strengthen chip and semiconductor equipment controls',clean(essay))[0]
    filing=read('anthropic_ld2_q3.html')
    need('S.4281' in filing and 'Anthropic' in filing and 'Q3 (7/1 - 9/30) <input type="checkbox" disabled checked' in filing,'quarterly filing')
    letter=clean(read('aipn_match_letter.txt'))
    pdf=clean(check_output(['pdftotext',str(folder/'aipn_match_letter.pdf'),'-']).decode())
    network=re.search('The AI Policy Network',letter)[0]
    for term in (network,'in support of S.4281','June 11, 2026','Senator Ricketts'):
        need(term in letter and term in pdf,'letter '+term)
    reports=table('reports')
    iso=lambda s:datetime.strptime(s,'%Y%m%d').date().isoformat()
    info=dict(senator=name,number=bill.findtext('form/legis-num'),bill=re.search('MATCH',match.findtext('title'))[0]+' Act',
              start=iso(min(r['start'] for r in reports)),end=iso(max(r['end'] for r in reports)),
              release=notice,introduction=date,earlier=safe.findtext('title').split(' of ')[0],
              earlier_day=safe.findtext('introducedDate'),letter=network[4:],essay=day,
              quote=sentence.split(', which')[0])
    return 'field\tvalue\n'+''.join(k+'\t'+v+'\n' for k,v in info.items())

if __name__=='__main__':
    text=extract(Path(sys.argv[1]))
    if '--write' in sys.argv:
        (T/'senate_and_dates.tsv').write_text(text)
    need(text==(T/'senate_and_dates.tsv').read_text(),'extraction')
