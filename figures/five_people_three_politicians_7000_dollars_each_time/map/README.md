# Five people. Three politicians. $7,000 each time.

![Five people. Three politicians. $7,000 each time. One row a politician, one letter a person, one dot a gift, by day.](CARD.png)

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The picture and the tables are of December 30, 2026. The rank that they give Pallone on the committee is the one of 2025, when the gifts came.

In 16 days of October 2025 the same five people gave $7,000 each to Frank Pallone, Alex Bores and Scott Wiener. Three of the five list Anthropic, one lists Academia.edu, and one is self-employed.

**On the map: 5 people, 3 of them list Anthropic, 15 gifts, $105,000.** Each letter is one person with that person's own money. A company may not give to a campaign for Congress, and an employer line says where a person works, not who paid.

## Who got it

| Who | What matters | From these people | Gifts | People | Days | Everybody else, on the days named in each row, as on the map | Everybody else, first to last day |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Frank Pallone | in 2025 top Democrat, House Energy and Commerce | $35,000 | 5 | 5 | October 8 to October 13, 2025 | Oct. 8 to 13: 2 people, $750 | at least 2 people, $750 |
| Alex Bores | sponsored New York's AI bill | $35,000 | 5 | 5 | October 20, 2025 | that day: 386 people, $1,435,472 | at least 388 people, $1,443,472 |
| Scott Wiener | wrote California's AI law | $35,000 | 5 | 5 | October 21 to October 23, 2025 | on these 3 days: 281 people, $737,222 | at least 273 people, $769,397 |

## Where they work

The employer on each person's latest gifts. What every single gift prints stands in [the table of the gifts](tables/every_gift_on_the_map.tsv).

| Group | People |
| --- | --- |
| other or none | A: Academia.edu, C: Self (own name at Bores and Wiener) |
| Anthropic | B: Anthropic PBC, D: Anthropic PBC, E: Anthropic PBC |

## What stands out

- **Nobody else gave Pallone's campaign $7,000 from October to December 2025.**
- **From October 8 to 23 about 70 people gave both Bores and Wiener $7,000.** Only these five gave it to Pallone, too.

## What happened when

- **2025-06-04** [Pallone speaks against a 10-year stop to state AI laws](https://democrats-energycommerce.house.gov/media/press-releases/pallone-ai-republicans-are-only-serious-about-helping-big-tech)
- **2025-09-29** [California's AI law is signed](https://sd11.senate.ca.gov/news/governor-newsom-signs-senator-wieners-landmark-ai-law-set-commonsense-guardrails-boost)
- **2025-10-20** [Bores announces for Congress. A blog asks readers for $7,000 each](https://ericneyman.blog/2025/10/20/consider-donating-to-alex-bores-author-of-the-raise-act/)
- **2025-10-22** [Wiener announces. The same blogger asks again](https://www.lesswrong.com/posts/n6Rsb2jDpYSfzsbns/consider-donating-to-ai-safety-champion-scott-wiener)

## What speaks against a big reading

1. **For Bores and Wiener somebody had asked in public for $7,000.**
2. **$7,000 was the most the law allowed** for a primary and a general election in 2025 and 2026.
3. **It is legal, and it is their own money.**

## The tables and the reports

- [Every gift on the map](tables/every_gift_on_the_map.tsv) · [The people, by letter](tables/the_people.tsv) · [Who got it](tables/who_got_it.tsv) · [What happened when](tables/what_happened_when.tsv)
- Report [1940119](https://docquery.fec.gov/dcdev/posted/1940119.fec) to the Federal Election Commission: Frank Pallone
- Report [1958064](https://docquery.fec.gov/dcdev/posted/1958064.fec) to the Federal Election Commission: Alex Bores
- Report [2045906](https://docquery.fec.gov/dcdev/posted/2045906.fec) to the Federal Election Commission: Scott Wiener

The count was made in the raw reports to the Federal Election Commission. The reports print the givers' names and addresses. This page doesn't: it shows letters.

## How to check it

Python 3.11 or later with [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up every dot, compares the sums with the tables and this page, and draws the picture again. To check a gift, open the report by its number and look for the receiver, the day and the sum.
