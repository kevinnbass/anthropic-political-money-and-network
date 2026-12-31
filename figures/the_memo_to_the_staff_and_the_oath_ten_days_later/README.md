# Anthropic's CEO told the staff why the Trump administration doesn't like the company, and called some people on Twitter "morons". Ten days later the company told a court under penalty of perjury how it supports the administration

![Three prints from two court papers. On February 27, 2026 the memo tells the staff about some people on Twitter, with the insult marked, and why the Trump administration does not like the company, no gifts to Trump and support for AI rules that go against its agenda. Ten days later the company tells the court under penalty of perjury of its public support for the administration's efforts. Both can be true, and Dario Amodei apologized for the tone](CARD.png)

On February 27, 2026 the Pentagon said that it would sever ties with Anthropic, and hours later OpenAI announced a deal with the Pentagon. Dario Amodei, Anthropic's CEO, wrote a memo of 1,600 words to the staff. It leaked, and today it is part of a court record: the government put it into its file in Anthropic's own lawsuit. This page has the sentences of the memo beside the sentences that Anthropic's Head of Policy declared under penalty of perjury in the same lawsuit, with the days and with the apology.

**Both can be true, and nothing here says that the declaration is false.** A company can support one plan of an administration and work against another. Amodei apologized for the tone a day after the leak and wrote that the memo "does not reflect my careful or considered views".

- **The tables:** [every passage quoted](tables/quotations.tsv), [the days](tables/the_days.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who read it.** The two court papers were read by Claude, which is made by Anthropic, the company in this story. So please open them yourself: [the government's record, the memo is on pages 205 to 208](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.232.0.pdf), [the declaration](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.6.2.pdf), [the apology](https://www.anthropic.com/news/where-stand-department-war).

## To the staff, February 27

On why they are not liked:

> The real reasons DoW and the Trump admin do not like us is that we haven't donated to Trump (while OpenAI/Greg [Brockman, OpenAI's president] have donated a lot), we haven't given dictator-style praise to Trump (while Sam has), we have supported AI regulation which is against their agenda, we've told the truth about a number of AI policy issues (like job displacement), and we've actually held our red lines with integrity rather than colluding with them to produce "safety theater" for the benefit of employees (which, I absolutely swear to you, is what literally everyone at DoW, Palantir, our political consultants, etc, assumed was the problem we were trying to solve).

That is the whole sentence. It begins on page 207 of the file and ends on page 208.

On who believes OpenAI, page 208: "I think this attempted spin/gaslighting is not working very well on the general public or the media, where people mostly see OpenAI's deal with DoW as sketchy or suspicious, and see us as the heroes" And then:

> It is working on some Twitter morons, which doesn't matter, but my main worry is how to make sure it doesn't work on OpenAI employees.

The next sentence is on the employees of OpenAI: "Due to selection effects, they're sort of a gullible bunch, but it seems important to push back on these narratives which Sam is peddling to his employees."

The words in square brackets are those of The Information, which printed the memo. Above it stands: "Anthropic CEO Dario Amodei sent a 1,600-word memo to employees Friday as OpenAI announced a deal to provide AI to the Pentagon. The OpenAI move came hours after the Pentagon said it would sever ties with Anthropic".

## To the court, March 9

From [the declaration](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.6.2.pdf) of Sarah Heck, Anthropic's Head of Policy, signed under penalty of perjury ([a copy](pages/dkt_6_2_declaration_of_sarah_heck_march_9_2026.pdf)):

> Anthropic publicly supported the Trump administration's efforts to promote AI adoption throughout the federal government as part of its AI Action Plan for America.

> Importantly, in developing its relationship with the government, Anthropic has strived to build a reputation as a nonpartisan advocate dedicated to building a safer AI ecosystem.

And on money: "Anthropic recently donated over $20 million to Public First Action, a bipartisan nonprofit co-founded and co-led by Republican and Democratic former lawmakers, which supports public education about AI, promotes safeguards, and works to ensure America leads in the AI race."

## What stands in one and not in the other

| | To the staff | To the court |
|---|---|---|
| Support for AI laws that the administration doesn't want | yes, "against their agenda" | no word that they are against its agenda |
| Support for the administration's AI Action Plan | no | yes |
| Money for politics | that the company hasn't donated to Trump | over $20 million for Public First Action |

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. The [first](https://web.archive.org/web/20260212225202/https://www.anthropic.com/news/donate-public-first-action) was 15 days before the memo, and the memo doesn't mention it. The [second](https://www.anthropic.com/news/donation-public-first-action) came later.

## The days

| Day | What | Paper |
|---|---|---|
| February 12 | Anthropic announces $20 million for Public First Action | [S4](https://web.archive.org/web/20260212225202/https://www.anthropic.com/news/donate-public-first-action) |
| February 27 | The Pentagon says that it will sever ties with Anthropic, OpenAI announces its deal, Dario Amodei writes the memo to the staff | [S1](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.232.0.pdf) |
| March 4 | The memo is in the press | [S3](https://www.anthropic.com/news/where-stand-department-war) |
| March 5 | Amodei apologizes for the tone of it | [S3](https://www.anthropic.com/news/where-stand-department-war) |
| March 9 | Anthropic sues. Its Head of Policy signs the declaration | [S2](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.6.2.pdf) |
| June 30 | The government files its record in the case, with the memo in it | [S1](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.232.0.pdf) |
| July 21 | Anthropic announces another $20 million for Public First Action | [S5](https://www.anthropic.com/news/donation-public-first-action) |

The apology of March 5: "I also want to apologize directly for a post internal to the company that was leaked to the press yesterday." And: "It was a difficult day for the company, and I apologize for the tone of the post. It does not reflect my careful or considered views. It was also written six days ago, and is an out-of-date assessment of the current situation."

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Three prints from two court papers, in the order of the days. The first two are the memo in [the government's record](https://storage.courtlistener.com/recap/gov.uscourts.cand.465515/gov.uscourts.cand.465515.232.0.pdf), pages 208 and 207, the third is [the declaration](pages/dkt_6_2_declaration_of_sarah_heck_march_9_2026.pdf), page 2, lines 23 to 25. The words stand at their places in the line. In the second print the dashed line stands for the one more reason, on praise for Trump, and the sentence goes on after the last line, it stands above on this page. The square brackets stand on the paper, too. The yellow is ours, and the two large lines repeat words of the print under them. Address and hash are in the `.json` beside each cut.

Corrected on Dec. 24, 2026: the memo's sentence on why the administration doesn't like the company now stands whole on the page. Until then "(like job displacement)" and its end, from "rather than colluding with them" on, were missing, though the card says that the page has all of it. The card is as it was.
