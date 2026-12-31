# Anthropic gives charities a worker and $10,000, and prints their praise

![Title: Anthropic gives charities a worker and $10,000, and prints their praise. Left, a sentence of a Texas food bank cut out of Anthropic's page of June 11, 2026: Claude Corps applies AI talent where it makes an immediate difference. Below it, $85,000 a year for each worker, which that page says. Right, three sentences of Anthropic's page for charities that apply: every one receives a one-time $10,000 grant, each must be a customer, and Anthropic looks above all for genuine enthusiasm. A count: the page with the praise has "$10,000" 0 times and "customer" 0 times. Below, all 16 charities with words of theirs. The foot: the page says that Anthropic funds the program and links to the rules, the grant is for the costs of hosting, what the worker builds belongs to the charity, and no document here shows a payment for praise.](CARD.png)

**A second card, one point only:**

![Anthropic gives charities a worker and $10,000, and prints their praise](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

Anthropic pays for a program called Claude Corps. It places a worker in a charity for a year. [The page that announced it](https://www.anthropic.com/news/claude-corps), on June 11, 2026, prints praise from 16 charities. It says that Anthropic funds the program and that each worker gets $85,000 a year. It doesn't say that every charity in the program gets a $10,000 grant, or that a charity has to be Anthropic's customer to get in.

Both are on [another page, for charities that want to apply](https://www.anthropic.com/claude-corps/host):

> Host organizations must be a Claude for Nonprofits Team or Enterprise customer

> Every host organization receives a one-time $10,000 Host Implementation Grant, administered through Social Finance, to cover the operational and administrative costs of hosting

**The order in time:** the praise was printed on June 11, 2026. The first workers were due on October 19, 2026. So the 16 charities speak about what they expect.

## The 16 charities

A few words from each one. [The table with address and day](tables/the_16_charities.tsv).

| Charity | Place, where the page gives one | Its words |
| --- | --- | --- |
| StriveTogether | Cincinnati, Ohio | "This sort of dedicated technical talent enables us to move faster" |
| Goodwill Industries International | – | "gaining insights that will drive meaningful impact across our work" |
| Team Red, White & Blue | Floyds Knobs, Indiana | "Claude Corps fellows will help us scale it with data" |
| Montgomery County Food Bank | Conroe, Texas | "Claude Corps applies AI talent where it makes an immediate difference" |
| Heartland Forward | Bentonville, Arkansas | "setting the pace in harnessing the transformative power of AI for good" |
| RAINN | – | "will help us expand our secure, private tools for survivors faster" |
| REEF | Key Largo, Florida | "build tools and workflows that would otherwise be out of reach" |
| MyFriendBen | – | "gives us the chance to build real AI capacity within our organization" |
| Braven | Chicago, Illinois | "proud to join Claude Corps’ inaugural cohort" |
| Code the Dream | Durham, North Carolina | "will make a real difference in the lives of people served" |
| Year Up United | – | "will strengthen operations, enhance the student journey" |
| Code for America | – | "We’re excited to welcome Claude Corps fellows" |
| YMCA of Greater Cincinnati | – | "Claude Corps matters because the YMCA serves millions of people" |
| Pacific Community Ventures | – | "will help strengthen our predictive underwriting models" |
| International Rescue Committee | – | "can help us rethink how humanitarian organizations deliver impact" |
| Sound Off | San Antonio, Texas | "is a tremendous opportunity for us to impact veterans’ mental health" |

## What each page says

How often the words are in the visible text. [The table with the rule](tables/words_counted.tsv).

| Words | Page with the praise | Page for charities that apply |
| --- | ---: | ---: |
| $85,000 | 1 | 0 |
| $10,000 | 0 | 4 |
| grant | 0 | 8 |
| customer | 0 | 3 |
| enthusiasm | 0 | 1 |
| $2,500 | 0 | 2 |

"$85,000" is the control: the page with the praise has it, so the search could find a sum there.

A charity can have up to four workers. Four salaries of $85,000 are $340,000 a year.

## The sentences behind it

[The table with every address](tables/quotations.tsv).

| About | Who says it | Exact words |
| --- | --- | --- |
| who pays | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "Anthropic will fund the program" |
| the pay | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "a full-time salary of $85,000 and benefits" |
| Claude for the workers | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "an expansive Claude token budget" |
| the 16 are hosts | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "You can hear more from our hosts below" |
| where the rules are | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "For more information about criteria for hosting and what’s involved, see the Claude Corps website." |
| the same day | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "alongside our policy framework for addressing AI's impact on work" |
| the start | [Anthropic, "Introducing Claude Corps"](https://www.anthropic.com/news/claude-corps) | "the first cohort of 100, which begins in October 2026" |
| the customers | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Host organizations must be a Claude for Nonprofits Team or Enterprise customer" |
| the grant | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Every host organization receives a one-time $10,000 Host Implementation Grant, administered through Social Finance, to cover the operational and administrative costs of hosting" |
| the credits | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "up to $2,500 in Claude licenses and API credits" |
| how many | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "up to four fellows, with salary and benefits fully covered" |
| the choice | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Above all, we look for genuine enthusiasm to participate. Beyond that, we consider a mix of factors" |
| the training | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Every fellow completes a base camp training covering prompt design, building with Claude and the API" |
| who owns it | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Tools, products, and code the fellow builds during the fellowship belong to the host organization" |
| who chooses the work | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "You define the project." |
| afterwards | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "Ongoing maintenance is the host’s responsibility once the fellowship ends" |
| a job afterwards | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "We encourage host organizations to hire their fellows directly on a full-time basis if feasible" |
| when hosts are told | [Anthropic, Claude Corps, page for host organizations](https://www.anthropic.com/claude-corps/host) | "We’ll notify host organizations in late August if they have been selected as a host for Cohort 1 (October 19, 2026)" |
| the voices | [Anthropic, job ad, Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "identifying and preparing credible third-party voices to carry Anthropic's message" |
| the grant, in June | [The NonProfit Times](https://thenonprofittimes.com/npt_articles/anthropic-launches-claude-corps-with-150m-pledge/) | "The organizations will receive a $10,000 implementation grant." |

## What speaks against a big reading

1. **The page with the praise says that Anthropic pays for the program.** It gives the salary, it mentions "an expansive Claude token budget", and it links to the Claude Corps website for "criteria for hosting and what’s involved".
2. **What the worker builds belongs to the charity.** So do the tools after the year is over.
3. **The charities choose the work themselves.** "You define the project", the page for charities says.
4. **The praise came before the workers and the grant.** It was printed on June 11, 2026, and the first workers were due on October 19.
5. **The grant has a purpose.** It is there "to cover the operational and administrative costs of hosting", such as a laptop. A nonprofit called Social Finance administers it.
6. **We show a rule, not a payment.** The page says that every host gets the grant, and Anthropic calls the 16 "our hosts". Whether one of the 16 has received it isn't on record here.
7. **The $10,000 was no secret.** [The NonProfit Times](https://thenonprofittimes.com/npt_articles/anthropic-launches-claude-corps-with-150m-pledge/) reported it on June 15, 2026.
8. **Enthusiasm isn't the only test.** Anthropic also looks at place, field, a clear plan and readiness for AI. And the 16 were on the page on the day when applications opened. How they were chosen isn't on record here.
9. **The worker may stay.** Anthropic encourages the charities to hire their workers after the year.
10. **The job ad is half a year younger.** [Anthropic's ad](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) for somebody to find "credible third-party voices" is of December 4, 2026. Nothing ties the 16 charities to it.

[What this page does not show](LIMITS.md)

## Check it

Open the two pages of Anthropic's and search them for "10,000" and "customer". The page for charities is updated from time to time; the words above are what it said on December 30, 2026.

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved pages, `--papers FOLDER` finds every quotation and counts the words again. [Addresses, days and file hashes](sources.tsv). The four sentences on the card are the pages' own text, drawn in a plain typeface because the pages' style sheets weren't saved. The marks are ours.
