# A candidate's AI plan changed. Super PAC ads came two days later.

![The changed paragraph of Colin Allred's AI plan, in the file dated February 18, 2026 and in the file dated February 24, 2026, and below it the day the ads of Jobs and Democracy PAC began, February 26, 2026](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Colin Allred, a Democrat, ran for Congress in Dallas (Texas 33) in 2026 and won. The campaign's website has two files of the same plan, "A Roadmap for AI and Emerging Technologies". One paragraph is different. It is the one on the AI laws of the states.

No document shows that anybody asked for the change.

## The paragraph

**The file is dated February 18, 2026** ([PDF](https://colinallred.com/wp-content/uploads/2026/02/Allred-Policy-Statement-on-AI-and-Emerging-Technologies-2.pdf), page 1):

> In the absence of federal standards, state legislatures have introduced over 1,000 bills, creating confusion for companies and leaving the public unevenly protected. American tech leadership is forged by the tireless dedication of workers and flourishes when we hold companies accountable to uniform and fair standards.

**The file is dated February 24, 2026** ([PDF](https://colinallred.com/wp-content/uploads/2026/02/Allred-Policy-Statement-on-AI-and-Emerging-Technologies-3.pdf), page 1):

> In the absence of federal standards, many state legislatures have already taken action by passing laws to protect against harmful AI products. Any federal framework should add to these measures, not pre-empt them.

Put the second paragraph in the place of the first, and the words of the two files are the same from beginning to end. [The two paragraphs as a table](tables/the_paragraph.tsv).

## The days

| Day in 2026 | What | Where it is written |
| --- | --- | --- |
| January 28 | A blank questionnaire for candidates, by the group Public First Action | the time in the [file's](https://publicfirstaction.us/s/Candidate-Questionnaire-Public-First-Action.pdf) address on its server |
| Wednesday, February 18 | The first file of the plan | the server's date of the file, 19:38 UTC |
| Tuesday, February 24 | The second file of the plan | the server's date of the file, 22:06 UTC |
| Wednesday, February 25 | Jobs and Democracy PAC spends $149,926 on ads for Allred | [FEC](https://www.fec.gov/files/bulk-downloads/2026/independent_expenditure_2026.csv), report 1950951 |
| Thursday, February 26 | The ads begin | the same report, and [Google's record of the ad](https://adstransparency.google.com/advertiser/AR05748421895829585921/creative/CR04269630983273185281?region=US) |
| Tuesday, March 3 | The Democratic primary | [results](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/public_first_ads_16_candidates) |
| Saturday, May 16 | The PAC's second round of ads begins, $249,750 | FEC, report 1975684 |
| Tuesday, May 26 | The runoff, which Allred wins | [results](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/public_first_ads_16_candidates) |

Both rounds together are $399,676. [Every line of the reports](tables/the_ads.tsv).

## Who paid for the ads

Jobs and Democracy PAC is a super PAC for Democrats. It "fights to elect Democrats who will stand up to Big Tech companies trying to buy their way out of sensible AI regulation" ([its website](https://www.jobsanddemocracy.us)). It is one of the super PACs of the group Public First Action. The group's [release of November 4, 2026](https://publicfirstaction.us/news/pro-safeguards-candidates-win-in-both-parties-as-voters-reject-big-techs-bid-to-buy-congress) says: "Jobs and Democracy PAC supported Allred in his primary race."

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections ([July 21, 2026](https://www.anthropic.com/news/donation-public-first-action)). No filing says whose money paid for the ads. [Where the super PAC got its money](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/where_jobs_and_democracy_pac_got_its_money).

## What the group says about state laws

- **In the questionnaire**, page 2, candidates agree or disagree with this: "States have an important role to play in governing AI, and the federal government should not preempt state AI laws in the absence of strong federal guardrails."
- **On its [issues page](https://publicfirstaction.us/issues)**, under "Don't Block State AI Laws": "state AI laws should be preempted only if Congress passes strong nationwide rules covering those specific areas of AI policy, meeting or exceeding the state standards."

The questionnaire on the website is blank. There is no answer from Allred on it.

## What came later

- **March 6, 2026:** [Transformer](https://www.transformernews.ai/p/what-the-first-ai-elections-tell-texas-north-carolina-leading-future-public-first), a newsletter on AI, wrote that Allred and another candidate "don't have much of a public track record either way on artificial intelligence". A representative for Public First told it that both had expressed "strong views" on AI privately. Which views, and when, it doesn't say.
- **April 1, 2026:** [The Texas Tribune](https://www.texastribune.org/2026/04/01/texas-congress-ai-super-pacs-artificial-intelligence-regulation-2026-midterms/) asked the chatbot on the campaign's website about the plans for AI. The answer had "a federal framework for AI that doesn't preempt state regulations". Allred told the paper that representatives should "embrace its good sides, but also then put some rules that are relevant in place".
- **December 28, 2026:** the campaign's address for the plan, colinallred.com/ai/, led to the second file.

## What speaks against a big reading

1. **Order in time is all there is.** Nothing here shows why the paragraph was changed, or that the super PAC had seen either file.
2. **The ads came in the last week before the primary** of March 3. Ads close to an election are nothing unusual.
3. **The first file didn't ask Washington to override the states.** It named the confusion and wanted "uniform and fair standards". The second file rules an override out.
4. **The first file also said that the public was left "unevenly protected".** Companies weren't its only worry.
5. **The rest was there before.** Both files ask for "transparency, third-party testing, and accountability", for safeguards for children and for export controls on chips. The group wants those, too.
6. **The ad doesn't mention AI.** The film of February speaks of deportations and ICE ([its words](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/the_same_ad_overhaul_ice_and_abolish_ice)).
7. **An ad takes time to make.** The money was booked one day after the second file. The decision to spend it can be older than both files.

## How to check it

```sh
python3 -IB build/count.py --check
python3 -IB build/count.py --check --papers FOLDER
```

The first one adds up the ads, holds this page against the tables and draws the card again. The second one also compares the two PDFs word for word and finds every quotation in its document. FOLDER holds the documents under the names in [sources.tsv](sources.tsv). It needs Python 3, [Pillow](build/requirements.txt) and, for the second one, pdftotext. Success ends with `count: PASS`.
