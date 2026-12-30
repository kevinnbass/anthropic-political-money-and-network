"""Make the chart data from the two rosters, source index and saved HTML and House disclosure.
Use --papers DIR to check and --write to regenerate. No network access.
"""
from pathlib import Path
import subprocess, csv, io, hashlib, re, argparse
from functools import lru_cache
from collections import Counter
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'tables'
def read(p):
    return list(csv.DictReader(p.open(encoding='utf8'), delimiter='\t', quotechar=None,quoting=csv.QUOTE_NONE))
def formatted(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,delimiter='\t',fieldnames=rows[0],lineterminator='\n',quotechar=None,quoting=csv.QUOTE_NONE)
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()

# Editorial abbreviations, each matched to a phrase in government_post_as_printed.
# Use the first named federal institution in that field, not the first in a CV.
WH='White House'
DI='Defense & intelligence'
RULES = [
 ('Deputy White House','Deputy White House staff chief',WH),
 ('roles at the National Security Council','National Security Council',WH),
 ('Chair of the Federal Reserve','Federal Reserve chair','Federal Reserve'),
 ('U.S. Senator','U.S. senator from Missouri','Congress'),
 ('Deputy Director of CIA','CIA deputy director',DI),
 ('Special Operations Command','Special Operations commander',DI),
 ('General Counsel of ODNI','ODNI general counsel',DI),
 ('Deputy Director of National Intelligence','Deputy director, U.S. intelligence',DI),
 ('National Nuclear Security Administration','U.S. nuclear security chief','Energy'),
 ('Western Hemisphere Affairs','NSC senior director',WH),
 ('Cybersecurity at the National Security Agency','NSA cybersecurity director',DI),
 ('Forces–Afghanistan','Led U.S. forces in Afghanistan',DI),
 ('Acting Secretary of Defense','Acting defense secretary',DI),
 ('Advisers from','Council of Economic Advisers',WH),
 ('Acting Chairman','Acting head, White House CEA',WH),
 ('Antitrust Division','DOJ principal economist','Justice'),
 ('Special Adviser on AI','Presidential AI adviser',WH),
 ('Comptroller','Acting comptroller of the currency','Treasury'),
 ('Deputy Cabinet Secretary','Deputy cabinet secretary',WH),
 ('Senior Advisor to the NSA','Special assistant to the president',WH),
 ('OAS Ambassador','U.S. ambassador to OAS','State'),
 ('Department of Treasury','Senior Treasury adviser','Treasury'),
 ('NSC-Staff Officer','NSC deputy executive secretary',WH),
 ('Public Liaison','Special assistant to the president',WH),
 ('General Counsel at the U.S. Department of Health','Special assistant, HHS','Health & Human Services'),
 ('Congresswoman','Congresswoman from Illinois','Congress'),
 ('President for Operations','Special assistant to the president',WH),
 ('House Liaison','President’s House liaison',WH),
 ('Liaison-HHS','HHS deputy assistant secretary','Health & Human Services'),
 ('Legislative Affairs, White House','Deputy assistant to the president',WH),
 ('USCYBERCOM','NSA director',DI),
 ('Senior Tech Advisor','NIST senior tech adviser','Commerce'),
 ('Director of Cybersecurity','NSA cybersecurity director',DI),
 ('Acting Deputy Attorney General','Acting deputy attorney general','Justice'),
 ('Sen Liaison','President’s Senate liaison',WH),
 ('Secretary of Commerce','Commerce deputy assistant secretary','Commerce'),
 ('Office of the Vice President','VP’s legislative affairs director',WH)
]
def derive():
    raw=read(TABLE/'around_the_company.tsv')
    lookup={s['address']:s['source_id'] for s in read(ROOT/'sources.tsv')}
    roster=[]
    for r in raw:
        job=r['government_post_as_printed']
        phrase,label,agency=next(x for x in RULES if x[0] in job)
        assert len(label.split())<=5,(label,r['person'])
        roster.append(dict(company=r['company'],group=r['group'],person=r['person'],
                     post=label,employer=agency,matched_text=phrase,
                     post_source=lookup[r['paper_with_the_post']],role_source=lookup[r['paper_with_the_role_today']]))
    companies=list(dict.fromkeys(r['company'] for r in raw))
    freq=Counter((r['employer'],r['company']) for r in roster)
    counts=Counter(r['employer'] for r in roster)
    employers=[dict(employer=a,**{c:freq[a,c] for c in companies},total=counts[a])
               for a in sorted(counts,key=lambda a:(-counts[a],-freq[a,companies[0]],a))]
    rules={
        WH:'President, vice president, White House staff, National Security Council or Council of Economic Advisers',
        DI:'Defense, military commands and intelligence agencies including CIA, ODNI and NSA',
        'Treasury':'Department of the Treasury including the Office of the Comptroller of the Currency',
        'State':'Diplomatic service including the U.S. ambassador to the Organization of American States',
        'Energy':'Department of Energy including the National Nuclear Security Administration',
        'Health & Human Services':'HHS post',
        'Commerce':'Commerce including NIST and its Center for AI Standards and Innovation',
        'Congress':'Elected member of Congress',
        'Federal Reserve':'Federal Reserve chair',
        'Justice':'Department of Justice including the Antitrust Division and deputy attorney general’s office'
    }
    for r in employers:r['rule']=rules[r['employer']]
    buckets = [(WH,[WH]), ('Defense and intelligence',[DI]), ('Justice',['Justice']),
               ('Energy and Treasury',['Energy','Treasury'])]
    assigned = {v for _,members in buckets for v in members}
    buckets.append(('All others',sorted(set(counts)-assigned)))
    panel=[]
    for name,members in buckets:
        sides={c:sum(freq[m,c] for m in members) for c in companies}
        panel.append(dict(employer=name,**sides,total=sum(sides.values()),includes=' / '.join(members)))
    assert sum(r['total'] for r in panel)==len(roster)
    return {'people.tsv':roster,'employers.tsv':employers,'employer_groups.tsv':panel}

class Page(HTMLParser):
    """Only visible text and line 18 rows in the print versions of LD-2."""
    def __init__(self,raw):
        super().__init__()
        self.hide=0
        self.parts=[]
        self.trs=[]
        self.names=[]
        self.quarters=[]
        self.feed(raw.decode('utf-8',errors='replace'))
        self.body=' '.join(' '.join(self.parts).replace('\u200b','').split())
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style','noscript']: self.hide+=1
        if tag=='tr':self.trs.append([])
        if tag=='td' and self.trs:self.trs[-1].append('')
        if tag=='input' and 'checked' in dict(attrs) and self.parts:
            cell=self.parts[-1].strip()
            if re.match(r'^Q[1-4] ',cell):self.quarters.append(cell[:2])
    def handle_endtag(self,tag):
        if tag in ['script','style','noscript']:self.hide-=1
        if tag=='tr' and self.trs:
            cells=[' '.join(t.replace('\u200b','').split()) for t in self.trs.pop()]
            if len(cells)==5 and cells[0] and cells[1] and not cells[4] and self.parts:
                if 'Covered Official Position' in ' '.join(self.parts[-120:]) or self.names:
                    if cells[0] not in ('First','First Name'):
                        self.names.append(tuple(cells[:3]))
    def handle_data(self,data):
        if self.hide:return
        self.parts.append(data)
        if self.trs and self.trs[-1]:self.trs[-1][-1]+=data

# Test phrases in the page body, independent of the token matches in the roster.
ANCHORS={
 'S1':'Members of the Council',
 'S2':'The Economic Advisory Council members',
 'S3':'Chris Liddell has been appointed to Anthropic’s Board of Directors.',
 'S5':'joins Shah, national security expert Richard Fontaine, and former Federal Reserve Chair Ben Bernanke.',
 'S28':'appointment of Paul Christiano to the OpenAI Foundation Board',
 'S31':'Tarun Chhabra is a special advisor at Anthropic.',
 'S33':'I am an outside advisor to Anthropic',
 'S35':'policy advisor to Stripe and Anthropic',
 'S36':'Paul M. Nakasone has joined our Board of Directors.',
 'S37':'Safety and Security Committee of OpenAI',
 'S39':'OpenAI will retain and consult with other safety, security, and technical experts to support this work, including former cybersecurity officials, Rob Joyce, who advises OpenAI on security, and John Carlin.'
}
ALSO=()  # links on the page that are not papers of the count
def norm(t):
    return re.sub('[^a-z0-9]','',t.lower())

def audit(people,aliases,open_page):
    refs={r['person']:r['as_printed'] for r in aliases}
    rows=[]
    for line,(r,raw) in enumerate(zip(people,read(TABLE/'around_the_company.tsv'),strict=True),2):
        name=refs.get(r['person'],r['person'])
        last=name.split()[-1]
        old=r['post_source']
        role=r['role_source']
        used=role
        page=open_page(old)
        job=raw['government_post_as_printed']
        postbody=norm(page.body)
        assert norm(job) in postbody and norm(last) in postbody,(name,old)
        # For shared sources, check the job near this surname, not just somewhere on the page.
        if old in {'S1','S2','S11','S22','S18','S24','S25','S26','S27','S109'}:
            nearby=postbody.split(norm(last))[1:]
            assert any(norm(job) in s[:360] for s in nearby),(name,old)
        other=open_page(used)
        assert norm(last) in norm(other.body) and norm(r['company']) in norm(other.body),(name,used)
        caveat=''
        if r['group']=='outside lobbyists':
            assert any(norm(' '.join(n))==norm(name) for n in other.names),name
            evidence='LD-2 line 18, '+name
            if used=='S109':
                assert 'Client Name Self Check if client is a state or local government or instrumentality Open AI' in other.body
                assert 'representing Illinois’ 17th Congressional District' in open_page('S111').body
                caveat='Client printed as Open AI. S111 names the Illinois district.'
            if old=='S110':
                caveat='The report leaves the old post empty. S110 is the page of the lobbying firm.'
        else:
            evidence=ANCHORS[used]
            assert evidence in other.body,(used,evidence)
            if used in ('S1','S2'):assert norm(name) in norm(other.body.split(evidence)[1]),name
        if used=='S33':
            assert 'Ben Buchanan' in page.body and 'Witness Name: Ben Buchanan' in other.body
            assert 'Truth in Testimony Disclosure Form' in other.body and 'Hearing Date: 7/21/2026' in other.body
            evidence='Page 1, “'+evidence+'”'
            caveat='House Intelligence Committee disclosure for July 21, 2026.'
        elif used=='S28':
            assert 'where he is a Senior Tech Advisor' in page.body
            assert 'will recuse himself from all OpenAI-related matters as well as all model evaluations' in page.body
            caveat='Federal job still held when the Foundation seat was announced.'
        elif used=='S39':
            assert 'Acting Deputy Attorney General' in page.body
            caveat='Planned consultation in 2024. The post is on both papers.'
        elif used=='S37':
            assert ANCHORS['S39'] in open_page('S39').body
            caveat='S39 also explicitly describes advising OpenAI.'
        elif used=='S2':
            caveat='April 2025 announcement, before the May addition.'
            assert norm(name) in norm(other.body.split('Update on Friday')[0])
        elif used=='S3':
            caveat='Paper prints Chris.'
        elif old=='S22' and name in refs.values():
            caveat='Both filings print Jake.'
        if 'also a lobbyist' in raw['note']:
            assert any(norm(' '.join(n))==norm(name) for n in open_page('S9').names)
            caveat='Also on S9 line 18. Counts as adviser only.'
        if old=='S4':
            assert 'Richard Fontaine' in open_page('S1').body
            caveat='Also on S1. Counts as trustee only.'
        rows.append(dict(line=line,person=r['person'],card_name=name,post_source=old,
                         post_text=job,role_source=role,checked_role_source=used,
                         role_locator=evidence,qualification=caveat or '—'))
    return rows

def paper_path(folder,s):
    if s['source_id']=='S108':
        return ROOT/'build'/s['saved_file']
    return folder/s['saved_file']

def papers(folder):
    library={s['source_id']:s for s in read(ROOT/'sources.tsv')}
    @lru_cache(None)
    def open_page(sid):
        s=library[sid]
        raw=paper_path(folder,s).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==s['sha256'],sid
        if sid=='S33':
            raw=subprocess.run(['pdftotext','-f','1','-l','1','-layout','-','-'],
                               input=raw,stdout=subprocess.PIPE,check=True).stdout
        return Page(raw)
    assert 'head of national security policy at Anthropic' in open_page('S30').body
    senate=open_page('S108').body
    assert 'Tuesday, December 2nd, 2025' in senate and 'Tarun Chhabra' in senate
    assert 'Head of National Security Policy, Anthropic' in senate
    assert ANCHORS['S31'] in open_page('S31').body
    now=open_page('S112').body
    assert re.search('Board of Directors Dario Amodei .*Chris Liddell .*LTBT Trustees Dr. Ben Bernanke Richard Fontaine',now)
    assert 'long advocated for thoughtful AI regulation' in open_page('S7').body
    assert 'its Board is elected by stockholders and the Long-Term Benefit Trust' in open_page('S3').body
    people=derive()['people.tsv']
    a,b=dict.fromkeys(r['company'] for r in people)
    reports=[]
    pooled={a:set(),b:set()}
    for sid in ['S'+str(i) for i in range(8,21)]+['S109','S21']:
        p=open_page(sid)
        assert p.quarters==['Q3'] and 'LD-2' in p.body,sid
        client,year=re.search(r'7\. Client Name (.+?) 6\. House ID# .*?8\. Year (\d{4})',p.body).groups()
        assert year==library[sid]['read_on_or_dated'][:4]
        co=next(c for c in pooled if norm(c) in norm(client))  # one report prints Open AI in two words
        unique=set(p.names)
        assert not pooled[co]&unique and unique
        pooled[co]|=unique
        role='in-house' if library[sid]['title'].startswith(co+',') else 'outside'
        credited=[r for r in people if r['role_source']==sid and r['group']=='outside lobbyists']
        for r in credited:
            assert any(n[1]==r['person'].split()[-1] for n in unique),r
        reports.append(dict(company=co,source=sid,registrant=library[sid]['title'].split(',')[0],
                        period=p.quarters[0]+' '+year,kind=role,
                        appearances=len(p.names),people=len(unique),in_outside_group=len(credited)))
    council=open_page('S1').body
    quote=re.search('The Advisory Council includes former elected officials .*? Congressional leaders[.]',council)[0]
    excluded=re.search(r'(Tarun Chhabra) is head of national security policy at Anthropic',open_page('S30').body)[1]
    info=dict(excluded=excluded,quote=quote,source='S1',publisher=a,title=library['S1']['title'].split(', ',1)[1],
              as_of=library['S1']['read_on_or_dated'],quarter=library['S18']['title'].rsplit(', ',1)[1],
              economy=re.search(r'Published (Apr \d+, \d+)',open_page('S2').body)[1],
              consultation=re.search(r'May \d+, (\d+) Security',open_page('S39').body)[1],
              announcement=re.search(r'September \d+, \d+',open_page('S28').body)[0])
    # S3 and the filings use short forms. Retain the original row keys.
    aliases=[]
    for sid,role in [('S3','S3'),('S22','S12')]:
        r=next(r for r in people if r['post_source']==sid)
        last=r['person'].split()[-1]
        body=open_page(sid).body
        short=re.search(r'([A-Z][a-z]+) '+last+r'\b',body)[0]
        assert short in open_page(role).body
        aliases.append(dict(person=r['person'],as_printed=short,post_source=sid,role_source=role))
    return {'reports.tsv':reports,'evidence.tsv':[info],'printed_names.tsv':aliases,
            'paper_checks.tsv':audit(people,aliases,open_page)}
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--papers',type=Path,required=True)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    for name,rows in {**derive(),**papers(args.papers)}.items():
        result=formatted(rows)
        if args.write:(TABLE/name).write_text(result,encoding='utf8')
        assert result==(TABLE/name).read_text(encoding='utf8'),name
        print(name,len(rows))
