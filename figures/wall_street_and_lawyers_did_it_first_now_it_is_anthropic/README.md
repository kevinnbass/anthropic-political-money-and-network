# Wall Street and lawyers did it first. Now it's Anthropic.

![Wall Street and lawyers did it first. Now it is Anthropic. One row an election since 2000 with the company in first place, one dot a politician.](CARD.png)

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

**The question:** has any company's staff given to politicians in groups the way people at Anthropic do?

**The test:** five or more people with the same employer and five different last names give the same politician $1,000 or more each within three days. A politician's own campaign and own joint fund count as one. A fund that several politicians share counts once.

**The answer:** yes, in every election since 2000 somebody did. In first place stood trial lawyers, lobbyists, a law firm and Wall Street. In 2026 it's Anthropic.

## First place in each election

| Election | Employer | Trade | Politicians and shared funds | People | Dollars | In 2026 dollars | Second place |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 2000 | Baron & Budd | trial lawyers, Dallas | 13 | 22 | $115,000 | $222,431 | MBNA 11 |
| 2002 | Baron & Budd | trial lawyers, Dallas | 18 | 49 | $210,000 | $388,848 | Kreindler 10 |
| 2004 | Baron & Budd | trial lawyers, Dallas | 22 | 51 | $448,500 | $790,861 | Goldman Sachs 16 |
| 2006 | Baron & Budd | trial lawyers, Dallas | 29 | 55 | $481,200 | $795,031 | Blank Rome 16 |
| 2008 | PMA Group | lobbyists, Washington | 26 | 34 | $288,850 | $446,843 | Blackstone 18 |
| 2010 | Thornton & Naumes | trial lawyers, Boston | 12 | 15 | $236,850 | $361,774 | JPMorgan Chase 9 |
| 2012 | Thornton & Naumes | trial lawyers, Boston | 13 | 11 | $280,650 | $407,133 | Blackstone 11 |
| 2014 | Thornton & Naumes | trial lawyers, Boston | 16 | 13 | $320,400 | $450,774 | Elliott Management 10 |
| 2016 | Blackstone | Wall Street | 18 | 65 | $1,011,839 | $1,404,166 | Paul Weiss 14 |
| 2018 | Paul Weiss | law firm, New York | 19 | 123 | $619,400 | $821,569 | NextEra 12 |
| 2020 | Paul Weiss | law firm, New York | 24 | 158 | $1,130,900 | $1,455,367 | Google 18 |
| 2022 | Paul Weiss | law firm, New York | 18 | 115 | $459,100 | $522,496 | Blackstone 13 |
| 2024 | Apollo | Wall Street | 28 | 96 | $454,216 | $482,275 | Paul Weiss 14 |
| 2026 | Anthropic | artificial intelligence | 19 | 55 | $1,148,723 | $1,148,723 | BGR 11 |

## What stands out

- **It isn't a record.** Baron & Budd had **29** in 2006, the PMA Group **26** in 2008, Apollo **28** in 2024. Anthropic has **19** in 2026, 17 politicians and two shared funds.
- **It is the fastest start in the files.** From the first politician to the tenth it took Anthropic's people 297 days, from October 20, 2025 to August 13, 2026. Global Crossing, a telecom company, comes next with 482 days, in 1999 and 2000. The files begin in 1995, so the start of an older firm can't be seen.
- **The first group at Anthropic.** By October 21, 2025, 21 people who list Anthropic had given Alex Bores $129,000. On October 20 [Eric Neyman had asked readers in public](https://ericneyman.blog/2025/10/20/consider-donating-to-alex-bores-author-of-the-raise-act/) to give to Bores. The reports print no hour, so some may have given before the post.
- **In the 2024 election people at Anthropic did it for nobody.** Only 11 of them gave a politician or a joint fund $1,000 or more at once.
- **It is more dollars than most.** Only Blackstone in 2016 and Paul Weiss in 2020 are higher in 2026 dollars.

## What speaks against a big reading

1. The lead hangs on the floor of $1,000. From $500 up Brownstein Hyatt (30) and BGR (25) are ahead of Anthropic (19) in 2026.
2. The shape is old and 19 is an ordinary number for a first place: in five elections the first had more, in seven fewer.
3. Firms that had given for years reached ten politicians within a shorter stretch later. "Fastest" is about the start.
4. Five colleagues in three days can be a dinner, an email or the day a campaign begins.
5. Three campaigns later paid $108,500 back to people at Anthropic. The count and the dollars here are before that. Cory Booker's campaign returned one gift of $3,500 the next day, and without it only four people are left there.

## The same test on another page

[Who gives like Anthropic's people](../who_gives_like_anthropics_people/README.md) has every company of 2025 and 2026 and the same 19 and $1,148,723 for Anthropic. Google has 11 there and 9 here, because more ways of writing an employer were joined there. Brownstein Hyatt has 30 and BGR 11 on both.

**[What this page does not show](LIMITS.md)**

## How to check it

From this folder, with [these packages](build/requirements.txt):

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up every gift behind every dot, holds it against the rows and draws the picture a second time.

- [leaders.tsv](tables/leaders.tsv): the rows of the picture
- [dots.tsv](tables/dots.tsv): every politician or fund behind a dot
- [gifts.tsv](tables/gifts.tsv): every gift behind every dot, a number stands for a person inside one group
- [first_five_each_election.tsv](tables/first_five_each_election.tsv): the first five of each election
- [speed.tsv](tables/speed.tsv): from the first politician to the tenth, every employer that got there
- [to_2026_dollars.json](tables/to_2026_dollars.json): the factors for prices, from the Bureau of Labor Statistics
- [sources.tsv](sources.tsv): the papers
