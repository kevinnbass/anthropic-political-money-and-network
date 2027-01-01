# Twelve people. Three states. Five don't list Anthropic.

![Twelve people. Three states. Five don't list Anthropic. One row a politician, one letter a person, one dot a gift, by day.](CARD.png)

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

From April 28 to May 3, 2026 twelve people gave to the same three candidates in three states: Will Dreher for Washington's State House, David Siffert for New York's Assembly and Amish Shah for Congress in Arizona. Seven of the twelve list Anthropic, five don't. Fifteen more people of the same circle gave to one or two of the three in those days.

**On the map: 27 people, 11 of them list Anthropic, 53 gifts, $141,200.** Each letter is one person with that person's own money. An employer line says where a person works, not who paid.

## Who got it

| Who | What matters | From these people | Gifts | People | Days | Everybody else on the map, from the first to the last of these days | Everybody else, first to last day |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Will Dreher | ran for Washington's State House | $61,200 | 27 | 27 | April 28 to May 2, 2026 | 20 people, $16,545 | not counted |
| David Siffert | won New York Assembly seat | $33,500 | 12 | 12 | April 29 to May 3, 2026 | 5 people, $2,968 | not counted |
| Amish Shah | won Arizona seat in Congress | $46,500 | 14 | 14 | April 29 to May 1, 2026 | 30 people, $7,598 | at least 31 people, $7,575 |

The map counts everybody else from the first to the last of these days. For Shah the last column counts these days a second time, out of the Federal Election Commission's file, which drops some small givers. It has no state races.

## Where they work

The employer on each person's gifts of these days. What every single gift prints stands in [the table of the gifts](tables/every_gift_on_the_map.tsv).

| Group | People |
| --- | --- |
| Anthropic | A: Anthropic, B: Anthropic, C: Anthropic, D: Anthropic, E: Anthropic, F: Anthropic, G: Anthropic, M: Anthropic (Facebook on the gift to Shah), Q: Anthropic PBC, R: Anthropic, PBC, T: Anthropic |
| AI company | H: Google, N: OpenAI, X: DeepMind |
| other or none | I: own name, O: Self, P: another employer, S: Academia.edu, W: own name, Z: Not Employed, AA: Not Employed |
| AI safety group | J: AI Futures Project, L: an AI safety group, V: METR, Y: Redwood |
| grant giver | K: Coefficient Giving, U: Coefficient Giving |

## What stands out

- **Five of the twelve list somebody else:** Google, the AI Futures Project, Coefficient Giving, an AI safety group, and one is self-employed.
- **Of the 50 people named as giving Dreher in those days, 11 list Anthropic** and at least nine more list other AI companies, AI safety groups or a grant giver.
- **Ten of the twelve gave the PAC of Manny Rutinel, who ran for Congress in Colorado, $5,000 each by the end of June,** two of them by April 29. On that day, the first day of these gifts to Shah, the PAC gave Shah $3,500, too. [The PAC's givers by day and letter](tables/rutinels_pac_by_letter.tsv).

## What happened when

- **2026-06-23** [Siffert wins the primary by 15 votes](https://vote.nyc/sites/default/files/pdf/election_results/2026/20260623Primary%20Election/Democratic%20-Assembly%2066-For%20Website.pdf)

## What speaks against a big reading

1. **For Dreher it is known how it began.** [A Seattle news site](https://www.postalley.org/2026/06/26/the-battle-over-ai-comes-to-a-north-seattle-legislature-race/) tells of a researcher who writes about AI safety, gave the maximum and was followed by about 50 donations within a week.
2. **People who list no job do the same often**, so a shared donation page can be enough.
3. **No record shows that the gifts decided a race.** Siffert won a primary by 15 votes. Siffert and Shah won in November, and Dreher lost.
4. **It is legal, and it is their own money.**

## The tables and the reports

- [Every gift on the map](tables/every_gift_on_the_map.tsv) · [The people, by letter](tables/the_people.tsv) · [Who got it](tables/who_got_it.tsv) · [What happened when](tables/what_happened_when.tsv)
- [Manny Rutinel's PAC, American Dream for All PAC: its givers of April to June 2026 by day and letter, and its gift to Amish Shah](tables/rutinels_pac_by_letter.tsv)
- Report [WA 110354284](https://data.wa.gov/resource/kv7h-kjye) to the Washington Public Disclosure Commission: Will Dreher
- Report [WA 110354285](https://data.wa.gov/resource/kv7h-kjye) to the Washington Public Disclosure Commission: Will Dreher
- Report [WA 110386810](https://data.wa.gov/resource/kv7h-kjye) to the Washington Public Disclosure Commission: Will Dreher
- Report NY 32-Day Pre-Primary, amended to the New York State Board of Elections: David Siffert
- Report [1989705](https://docquery.fec.gov/dcdev/posted/1989705.fec) to the Federal Election Commission: Amish Shah
- Report [1978041](https://docquery.fec.gov/dcdev/posted/1978041.fec) to the Federal Election Commission: American Dream for All PAC, the PAC of Manny Rutinel, with its gift to Shah
- Report [1985889](https://docquery.fec.gov/dcdev/posted/1985889.fec) to the Federal Election Commission: American Dream for All PAC, the PAC of Manny Rutinel
- Report [1999844](https://docquery.fec.gov/dcdev/posted/1999844.fec) to the Federal Election Commission: American Dream for All PAC, the PAC of Manny Rutinel

The count was made in the registers of Washington and New York and in the raw reports to the Federal Election Commission. The reports print the givers' names and addresses. This page doesn't: it shows letters.

## How to check it

Python 3.11 or later with [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up every dot, compares the sums with the tables and this page, and draws the picture again. To check a gift, open the report by its number and look for the receiver, the day and the sum.
