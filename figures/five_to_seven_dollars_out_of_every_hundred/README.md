# Out of every $100 of Anthropic's revenue this year, $5 to $7 came from customers who broke its rules. That's its own estimate, for its investors, and it covers January to September 2026

![The title says, This is how much of Anthropic's revenue came from customers who broke its rules, by its own estimate. Below it, very large, a range out of every hundred dollars, for the first nine months of the year. Under that stand a hundred equal fields in five rows. Five are full, two more are hatched, and the others are gray. Below them is the sentence with the estimate as a print of the prospectus, with the share marked in yellow. The small print says that it counts all the revenue from these customers, that Anthropic found out afterward, that it calls this common in its industry, and that it expects the share to go down](CARD.png)

Anthropic, the company that makes the AI Claude, went public in November 2026. The estimate stands in its prospectus.

## The sentences

- **Page 150:** "our revenue has included, and we expect will continue to include, amounts from customers that we subsequently determine are using our models, platform, and applications in violation of our usage policy or commercial terms." And then the share: "Based on our detection and review process, we estimate that revenue from such customers represented approximately 5% to 7% of our revenue for the nine months ended September 30, 2026." ([prospectus](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm))
- **When it finds out,** page 150: "Because detection, investigation, and enforcement take time, we recognize revenue from such customers when the related services are provided, before restricting or terminating their access."
- **It may be more or less,** page 150: "This estimate requires judgment and may change as our detection methodologies evolve and we identify previously undetected usage."
- **It may not find them,** page 69: "we cannot assure you that we will identify such usage, or restrict or terminate a customer’s access, on a timely basis or at all. Customers may evade our controls, and customers whose access is restricted or terminated may re-register under new accounts."

## In dollars

Anthropic's revenue in these nine months was $33.2 billion (page 66).

| Share | Out of $100 | Out of $33.2 billion |
|---|---|---|
| 5 percent | $5 | $1.66 billion |
| 7 percent | $7 | $2.32 billion |

The multiplication is ours. Anthropic only gives the share.

## What the rules are

The prospectus doesn't say which rules were broken. Today's [Usage Policy](https://www.anthropic.com/legal/aup), in force since December 8, 2026, goes from weapons to spam. In the months of the estimate an earlier version was in force. The commercial terms forbid customers to "access the Services to build a competing product or service, including to train competing AI models or resell the Services except as expressly approved by Anthropic" ([Commercial Terms](https://www.anthropic.com/legal/commercial-terms)). So it can be a hacker, and it can be a small shop that sells access to Claude.

## The check that its CEO asked for, on chips

Dario Amodei, the CEO of Anthropic, in November 2026: "I urge Congress to pass the bipartisan MATCH, AI OVERWATCH, and Chip Security acts as part of the National Defense Authorization Act" ([essay](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)) Congress has put the text on chip security into the chip bill S. 6088, section 4. A big AI chip that is sold abroad would have to have "a chip security mechanism that enables reliable verification of whether the product has been illegally diverted to destinations of concern" ([the bill](https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm)).

That law would be about chips and not about AI models. For the customers of its AI, the prospectus speaks of "our detection and review process", so of Anthropic's own check. Whether somebody else looks, too, isn't in it.

## What speaks for Anthropic

- **It says so itself,** and it says: "We believe this dynamic is common in our industry."
- **It expects the share** "to decline in future periods as we have enhanced our detection and enforcement efforts, in particular in August and September 2026" (page 150).
- **It bans accounts.** Its own count: "11.4 million Banned Accounts January - June 2026" ([Transparency Hub](https://www.anthropic.com/transparency/system-trust-reporting)). In the same half-year some bans were taken back after an appeal: "42k Appeal Overturns January - June 2026". We have [a page on these counts](https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SF8-anthropics-own-count-of-banned-accounts), half-year by half-year. These are accounts and not customers, and the time is another one, so it can't be laid on top of the 5 to 7 percent.
- **It's all the revenue from these customers,** not only what came from the forbidden use.

## It isn't new

The share stood already in the first version of the filing. Fortune wrote in October that "it estimated 5% to 7% of its revenue this year came from customers it later found were violating its usage policies" ([Fortune](https://fortune.com/2026/10/26/anthropics-s-1/)).

- **The tables:** [the share](tables/the_share.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the prospectus and wrote this page. Please read page 150 yourself, the address is here.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, the prospectus by its page.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The hundred fields stand for $100 of revenue. The program fills as many as the lower number in [the_share.tsv](tables/the_share.tsv) says, and hatches the ones up to the higher number. The print is one sentence of page 150 of the filing, in the three lines in which a browser shows the saved page. What stands before and after it in those lines is left out. The filing asks for the type Georgia, and the print has Gelasio in its place, which has the same widths. The yellow is ours. The `.json` beside the print has its source, its hash and its places.
