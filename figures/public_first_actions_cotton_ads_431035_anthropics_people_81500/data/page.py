"""Format the reader's page from the public tables. No network or file writes."""
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def rows(name):
    with (ROOT / (name+'.tsv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def table(name):
    return rows('tables/'+name)

def usd(n):
    return f'${int(n):,}'

def stamp(s):
    d = date.fromisoformat(s)
    months = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
    return f'{months[d.month-1]} {d.day}, {d.year}'

def total(group, field='dollars'):
    return sum(int(r[field]) for r in group)

def page():
    u = {r['id']:r['address'] for r in rows('sources')}
    def ref(key, label=None):
        n,line = key.split(':')
        return f"[{label or ('line '+line)}]({u['F'+n]})"
    def row(*cols):
        return '| '+' | '.join(map(str,cols))+' |'
    invoices=table('tv')
    spots=total(invoices,'spots')
    gross=total(invoices,'gross')
    tv='\n'.join(row(t['station'],t['spots'],usd(t['gross']),
        f"[{t['locator'].split(' / ')[2]}-1]({t['address']})") for t in invoices)
    excluded=table('excluded')
    old=gross+total(excluded,'gross')
    gifts=[r for r in table('days') if r['dollars']]
    direct=[r for r in gifts if r['link']=='personal']
    joint=[r for r in gifts if r['link']=='joint']
    head,=table('people')
    distinct=int(head['direct'])+int(head['joint'])-int(head['both'])
    shares=table('shares')
    def split(group):
        c=Counter()
        for r in group:c[r['shares_to']]+=int(r['gross_share_usd'])
        return c
    staff=split(r for r in shares if r['group']=='staff')
    campaign=total(direct)+staff['campaign']
    cotton=campaign+staff['leadership']
    other=staff['America One']+staff['NRSC']
    drows=[]
    for day in sorted({r['date'] for r in direct}):
        batch=[r for r in direct if r['date']==day]
        drows.append(row(stamp(day),len(batch),usd(total(batch)),', '.join(ref(r['locator']) for r in batch)))
    jrows=[]
    start=min(r['first'] for r in invoices)
    end=max(r['last'] for r in invoices)
    during=[]
    for r in joint:
        k=r['locator']
        if start<=r['date']<=end:during.append(k)
        def amounts(place):
            entries=[s for s in shares if s['gift']==k and s['shares_to']==place]
            return ' + '.join(ref(s['share_ref'],usd(s['gross_share_usd'])) for s in entries) or '—'
        jrows.append(row(stamp(r['date']),ref(k,usd(r['dollars'])),*(amounts(p) for p in ('campaign','leadership','America One','NRSC'))))
    window=split(r for r in shares if r['gift'] in during)
    allshares=split(shares)
    pacrows=[]
    receipts={r['locator']:r for r in gifts}
    for r in table('pacs'):
        pacrows.append(row(r['pac'],usd(r['dollars']),ref(r['disbursement'],stamp(r['sent'])),
            receipts[r['receipt']]['committee'],ref(r['receipt'],stamp(r['received']))))
    lobbyrows=[]
    for r in table('lobbyists'):
        lobbyrows.append(row(stamp(r['day']),ref(r['receipt'],usd(r['dollars'])),
            receipts[r['receipt']]['committee'],f"[Activity 1]({r['LD2']})",f"[Item {r['item']}]({r['LD203']})"))
    lobby=split(r for r in shares if r['group']=='lobby')
    reports=table('campaign')
    raised=sum(Decimal(r['receipts']) for r in reports)
    pct=Decimal(total(direct))/raised
    nl='\n'
    return f"""# Public First Action's Cotton ads: {usd(gross)}. Anthropic's people: {usd(cotton)}.

![Nine TV invoices and two routes for gifts to Sen. Tom Cotton. Of {usd(total(direct+joint))} from {distinct} people listing Anthropic, {usd(campaign)} went to Cotton’s campaign and {usd(staff['leadership'])} to Cotton’s leadership PAC. No paper connects the gifts and the ads.](CARD.png)

[Read the whole map in words](ALT.txt)

In July 2026 nine TV invoices billed {usd(gross)} for spots, with Cotton’s name and Public First Action’s on them. From October 2025 to October 2026, {distinct} people who list Anthropic as their employer gave Cotton’s committees {usd(total(direct+joint))} of their own money, and {usd(cotton)} of it was credited to Cotton’s campaign and leadership PAC. No paper we reviewed ties the gifts to the ads or to a vote.

Four gifts came in while the TV spots ran. On July 17 and July 18, 2026, the [Cotton Majority Committee]({u['F2022366']}) recorded the same amount each day, $13,500. Of the first gift, [$3,500]({u['F2025400']}) went to the campaign and [$5,000]({u['F2030243']}) to the leadership PAC. **None of the second went to either.** [America One]({u['F2021271']}) and the [NRSC]({u['F2032982']}) split it.

The [TV invoices](tables/tv.tsv) and [campaign filings](tables/days.tsv) tell us when these things happened.

## What the stations billed

“CALL TOM COTTON” and “THANK HIM FOR SPONSORING S. 1705, THE CHIP SECURITY ACT” appear at the end of [Public First Action’s online ad]({u['AD']}). The nine invoices below name both Public First Action and Cotton, the [Republican senator from Arkansas]({u['S1']}). They cover [July 11 through July 24, 2026](tables/airings.tsv). They give no script. We can’t tell whether the TV spots used those words.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that the money can't be used to influence elections. No filing says whose money paid for the ads.

Read the [February announcement]({u['P1']}) and the [July announcement]({u['P2']}). The July statement applies the condition to both gifts. Neither statement assigns funds to the Cotton ads.

| Station | Spots | Gross charge | FCC invoice |
| --- | ---: | ---: | --- |
{tv}
| **Total** | **{spots}** | **{usd(gross)}** | [Dates and totals pages](tables/tv.tsv) |

**A broader count comes to {usd(old)}.** It includes two KATV invoices for [46 spots totaling $67,000]({u['TV03']}) and [36 totaling $54,500]({u['TV04']}). Both name Public First Action and carry the same spot code, PFAARTV01H. Neither names Cotton. Leaving out those [{total(excluded,'spots')} spots](tables/excluded.tsv) lowers the bill by {usd(total(excluded,'gross'))}.

## Where the {usd(total(direct+joint))} went

The [receipts](tables/days.tsv) list Anthropic as the employer of {distinct} people. Eleven gave {usd(total(direct))} directly to Cotton for Senate. Six gave {usd(total(joint))} through the [Cotton Majority Committee]({u['F2009895']}), which raises money for five committees. [One person gave both ways](tables/people.tsv).

The campaign got credit for {usd(campaign)}, counting the direct gifts and [{usd(staff['campaign'])} through the joint fund](tables/shares.tsv). The [Republican Majority Fund]({u['PAC']}), [Cotton’s leadership PAC]({u['F1883591']}), got credit for {usd(staff['leadership'])}. That makes **{usd(cotton)} for the two Cotton committees**. The other {usd(other)} went to [America One]({u['F2021271']}) and the [NRSC’s legal proceedings account]({u['F2032982']}). These are gross shares before fundraising costs.

### Eleven direct gifts of $3,500 each

Six came in [the nine days from May 12 through May 20]({u['F1995683']}). The two entries for May 18 are separate gifts.

| Campaign receipt date | Gifts | Amount | Filing |
| --- | ---: | ---: | --- |
{nl.join(drows)}
| **Total** | **{len(direct)}** | **{usd(total(direct))}** | |

### Seven joint gifts and how the committees divided them

Each amount links to the filing that reports it. Read across from the original gift to its shares. The [line numbers](tables/shares.tsv) let you match each share to the transfer. A dash means the committee got no share.

| Receipt date | Joint gift | Campaign | Leadership PAC | America One | NRSC |
| --- | ---: | ---: | ---: | ---: | ---: |
{nl.join(jrows)}
| **Total** | **{usd(total(joint))}** | **{usd(staff['campaign'])}** | **{usd(staff['leadership'])}** | **{usd(staff['America One'])}** | **{usd(staff['NRSC'])}** |

**During the TV run**, the [July 17, 18, 22 and 24 gifts]({u['F2022366']}) totaled {usd(sum(window.values()))}. On three of those days the campaign and leadership PAC together got $8,500 per gift. That makes [{usd(window['campaign']+window['leadership'])} for Cotton’s two committees](tables/shares.tsv). The table dates each gift by its original receipt. Transfers can come later.

## Three PACs and three lobbyists

The map uses receipt dates. [The PACs’ own reports](tables/pacs.tsv) give earlier payment dates. ARI stands for [Americans for Responsible Innovation]({u['F1940636']}).

| PAC | Gift | PAC reported sending | Recipient | Recipient recorded |
| --- | ---: | --- | --- | --- |
{nl.join(pacrows)}

[Three lobbyists](tables/lobbyists.tsv) made five personal gifts totaling {usd(total(table('lobbyists')))} in quarters when their firms listed them as working for Anthropic. The receipts show {usd(total([r for r in gifts if r['link']=='ld']))} directly to the campaign and {usd(sum(lobby.values()))} through the joint fund. The links pair each firm’s lobbying report with the individual’s contribution report.

| Receipt date | Gift | Recipient | LD-2 | LD-203 |
| --- | ---: | --- | --- | --- |
{nl.join(lobbyrows)}

**Why the map shows {usd(sum(allshares.values()))} at the joint fund.** Add the {usd(total(joint))} from people listing Anthropic, the {usd(sum(lobby.values()))} from lobbyists and the $1,500 from ARI PAC. Of the lobbyists’ share, {usd(lobby['campaign'])} went to the campaign and {usd(lobby['leadership'])} to the leadership PAC. [The campaign also got ARI’s $1,500]({u['F1942040']}). That brings the [joint fund amounts shown](tables/shares.tsv) to {usd(allshares['campaign'])} for the campaign and {usd(allshares['leadership'])} for the leadership PAC. The {usd(cotton)} in the headline counts only the {distinct} people.

## The Chip Security Act

Cotton [introduced S. 1705 on May 8, 2025]({u['S1']}). [Section 4(a)(1)]({u['S2']}) would require a way to check the location of certain advanced chips and products before export, reexport or transfer within a foreign country, using feasible and appropriate techniques. The [November 17, 2026 Senate record]({u['S1']}) lists [{len(table('cosponsors'))} cosponsors from both parties](tables/cosponsors.tsv).

The [AI Policy Network]({u['N1']}) urged Congress to pass the bill on January 13, 2026. Its [lobbying report]({u['B3']}) lists S. 1705. So do reports from [Anthropic]({u['B1']}), the [Center for AI Safety Action Fund]({u['B2']}), [Nvidia]({u['B4']}) and [AMD]({u['B5']}). A bill number on a report alone tells us neither which side the client took nor whether anyone spoke to Cotton.

[Horizon Institute for Public Service]({u['H2']}) placed an [AI fellow]({u['H1']}) in Cotton’s office in 2024. The [Senate payroll for April through September 2026]({u['H3']}) lists the same person as policy advisor and deputy legislative director. Neither record says the fellow worked on the bill.

[Cotton said on December 20, 2026]({u['S5']}) that the Senate had passed a version in a larger bill. The [House passed S. 6088 on December 21]({u['S7']}). The [revised text on pages 15–16]({u['S6']}) calls for a way to check for illegal diversion to destinations of concern, subject to an assessment and technical limits. The map quotes the original bill.

## What weighs against reading more into it

- **Cotton’s position came first.** On [April 15, 2021]({u['S4']}), Cotton and Rep. Michael McCaul urged tighter limits on sales of chip design software to China. In [May 2025]({u['S3']}), Cotton’s office said the bill aimed to keep advanced American chips from reaching China. Cotton introduced it before any of the [16 people’s gifts](tables/days.tsv) shown here.
- **The direct gifts were {pct:.2%} of campaign receipts.** [Ten reports](tables/campaign.tsv) show ${raised:,.2f} from January 1, 2025 through November 23, 2026. We divided the {usd(total(direct))} in direct gifts by that total. With the shares of the joint gifts it’s {usd(campaign)}, or {Decimal(campaign)/raised:.2%}.
- **The records have limits.** The filings identify individual givers and their reported employers. They don’t trace the original source of every dollar. The [station bills](tables/tv.tsv) are separate from the [campaign receipts](tables/campaign.tsv). No paper reviewed connects the ads, gifts or a vote.

## How to check it

Open the [source index](sources.tsv) for addresses, dates checked and SHA-256 hashes. On each [invoice](tables/tv.tsv), check the advertiser and product on page one, then the gross total on the page listed. Compare the [daily counts](tables/airings.tsv). Pause the [online video]({u['AD']}) at 29.5 seconds.

In the Federal Election Commission files, count the header as line 1. For example, [filing 2022366]({u['F2022366']}) has the four gifts on lines 51, 56, 64 and 67. Match each [receipt](tables/days.tsv) to its [shares](tables/shares.tsv). A memo marked X explains a transfer. Adding it as a new gift would count money twice.

**What this page does not show:** [LIMITS.md](LIMITS.md)

From the entry folder, run

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

The [check](build/count.py) adds the tables, compares the [page](data/page.py), redraws the [map](build/draw_map.py) in memory and checks the [manifest](MANIFEST.sha256). It ends with `count: PASS`. Run `python3 -IB build/draw_map.py replay.png` to save a separate rendering.
"""
if __name__=='__main__':
    print(page(),end='')
