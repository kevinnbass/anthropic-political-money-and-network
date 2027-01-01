# Eleven people in AI gave Darren Soto $44,000. Eight of them list Anthropic.

![Eleven people in AI gave Darren Soto $44,000. Eight of them list Anthropic. One row a politician, one letter a person, one dot a gift, by day.](CARD.png)

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

Rep. Darren Soto of Florida sits on the House committee that will question the heads of the big AI companies on February 9, 2027. From August 2 to October 20, 2026 eleven people who list an AI company or a group that tests AI gave Soto's campaign and PAC $44,000. Eight of them list Anthropic, and theirs is $38,500 of it.

**On the map: 11 people, 8 of them list Anthropic, 13 gifts, $44,000.** Each letter is one person with that person's own money. A company may not give to a campaign for Congress, and an employer line says where a person works, not who paid.

## Who got it

| Who | What matters | From these people | Gifts | People | Days | Everybody else, on the days named in each row, as on the map | Everybody else, first to last day |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Darren Soto | campaign for the House, Florida | $29,000 | 10 | 10 | August 2 to October 20, 2026 | on these 9 days: 108 people, $95,946 | not counted |
| Soto's PAC | the Sunshine Organization | $15,000 | 3 | 3 | September 13 to September 23, 2026 | Sept. 13 to 23: 0 people, $0 | none found |

## Where they work

The employer on each person's latest gifts. What every single gift prints stands in [the table of the gifts](tables/every_gift_on_the_map.tsv).

| Group | People |
| --- | --- |
| Anthropic | A: Anthropic, B: Anthropic, C: Anthropic, D: Anthropic, E: Anthropic, F: Anthropic, G: Anthropic, H: Anthropic |
| AI company | I: OpenAI, J: Google DeepMind |
| AI safety group | K: Trajectory Labs |

## What stands out

- **Before August 2026 it was $0.** From January 1, 2025 to August 1, 2026 no gift to Soto's campaign or PAC lists Anthropic, OpenAI, Google DeepMind or Trajectory Labs.
- **In September 2026 three people gave directly to Soto's PAC, $5,000 each, and all three list Anthropic.** From January 2025 to November 23, 2026 six people gave directly to that PAC, these three among them.
- **Two people gave to both on one day,** September 13, $8,500 each.

## What happened when

- **2026-11-03** [Soto is up for election](https://www.fec.gov/resources/cms-content/documents/2026pdates.pdf)
- **2026-12-29** [The House committee announces its AI hearing, Anthropic's CEO first](https://x.com/EnergyCommerce/status/2137934735750119669)

## What speaks against a big reading

1. **It is a small part of Soto's money.** From August 2 to November 23, 2026 people gave the campaign more than $900,000.
2. **It is legal, and it is their own money.** A company may not give to a campaign for Congress.
3. **Soto had been on that committee before the first of these gifts,** and the hearing was announced on December 29, ten weeks after the last one.
4. **People in AI give to many members of both parties.**

## The tables and the reports

- [Every gift on the map](tables/every_gift_on_the_map.tsv) · [The people, by letter](tables/the_people.tsv) · [Who got it](tables/who_got_it.tsv) · [What happened when](tables/what_happened_when.tsv)
- Report [2025419](https://docquery.fec.gov/dcdev/posted/2025419.fec) to the Federal Election Commission: Darren Soto for Congress, July 30 to September 30, 2026
- Report [2056704](https://docquery.fec.gov/dcdev/posted/2056704.fec) to the Federal Election Commission: Darren Soto for Congress, October 15 to November 23, 2026
- Report [2032776](https://docquery.fec.gov/dcdev/posted/2032776.fec) to the Federal Election Commission: Sunshine Organization for Tremendous Opportunities PAC, September 2026

The count was made in the raw reports to the Federal Election Commission. The reports print the givers' names and addresses. This page doesn't: it shows letters.

## How to check it

Python 3.11 or later with [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up every dot, compares the sums with the tables and this page, and draws the picture again. To check a gift, open the report by its number and look for the receiver, the day and the sum.
