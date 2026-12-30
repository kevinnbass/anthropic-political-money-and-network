# One interview: an AI jobs warning and a 3% AI tax idea.

## The card with the post, Dec. 30, 2026

![One interview: an AI jobs warning and a 3% AI tax idea](card_dec30/CARD.png)

In May 2025 Dario Amodei, the CEO of Anthropic, told Axios that unemployment could reach 10 to 20 percent in one to five years. The rate was 4.3 percent then and 4.0 percent in November 2026. Eight members of Congress have used the warning at least 15 times since. The same interview has the idea of a "token tax", perhaps 3 percent of revenue. A bill of Aug. 6, 2026 has a tax of 3 percent.

- [card_dec30/EVIDENCE.tsv](card_dec30/EVIDENCE.tsv): every word and number on this card, the exact words of its source, the address and the place.
- [card_dec30/tables/the_15_uses.tsv](card_dec30/tables/the_15_uses.tsv): the 15 uses by members of Congress, with day, paper and exact words
- [card_dec30/tables/unemployment_monthly.tsv](card_dec30/tables/unemployment_monthly.tsv): the unemployment rate, month by month, as Congress's own monthly prints it
- [card_dec30/tables/unemployment_forecast_and_now.tsv](card_dec30/tables/unemployment_forecast_and_now.tsv): the warning beside the rate
- [card_dec30/tables/the_words.tsv](card_dec30/tables/the_words.tsv): the words of the interview, the bill and Anthropic's economists
- [card_dec30/tables/musk_and_gates_in_hearings_speeches_and_bills.tsv](card_dec30/tables/musk_and_gates_in_hearings_speeches_and_bills.tsv): the forecasts of Musk and Gates in the same kinds of papers, for comparison

**What stands against it**

- The warning is for May 2026 to May 2030. A low rate now doesn't disprove it.
- No paper says that the bill's 3 percent comes from Amodei. Bill Gates called for a token tax, too.
- The tax would cost Anthropic money, and Amodei said so in the interview.
- Anthropic's economists can't measure first-time workers, and junior jobs fell more where AI is used most.
- 15 is a floor: it counts hearings, speeches, bills, letters, releases, a report and op-eds. Hearings, speeches and bills have the forecasts of Musk and Gates about as often.
- The bill's rate is the higher of 3 percent of AI revenue and 2 percent of the tokens' value, and it rises when unemployment by the wider U-4 measure is above 5 percent.

**Sources of this card**

- The interview as printed in the House record, hearing 119-60730, pages 160 to 169: https://www.govinfo.gov/content/pkg/CHRG-119hhrg60730/pdf/CHRG-119hhrg60730.pdf
- Economic Indicators, May and November 2026, page 12: https://www.govinfo.gov/content/pkg/ECONI-2026-05/pdf/ECONI-2026-05.pdf
- The 15 uses, the bill and the economists' page: in the column "address" of the tables

**Make it again.** `make_table.py`, `draw.py` and `check.py` in card_dec30/code, with the papers named in the tables saved into a folder `papers/`.

The earlier card of this page stays below as `CARD.png`.

![At the top the sentence of Axios of May 28, 2025 with the warning of Dario Amodei, the CEO of Anthropic, and a list of 15 uses of it by eight members of Congress, each with day, name, paper and words; four are yellow, because the wording moved. Below, the token tax out of the same interview beside a tax bill with 3 percent. At the bottom, what is behind the half, and what Anthropic’s own economists wrote in December 2026, with unemployment at 4.0 percent beside the warning of 10 to 20 percent.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

On May 28, 2025 Axios printed an interview with Dario Amodei, the CEO of Anthropic, the company behind Claude. It has a warning: AI could wipe out half of all entry-level white-collar jobs and push unemployment to 10 to 20 percent in one to five years. And it has an idea for a fix: a "token tax", "perhaps 3%" of the revenue that an AI company makes when somebody uses a model.

Since then eight members of Congress have used the warning at least 15 times: 12 times the half, 3 times only the unemployment. In August 2026 a bill with a tax of 3 percent on AI revenue was filed. **No paper says that the bill has its 3 percent from Amodei.** What follows is an order in time.

## The interview, page by page

[The article stands whole in the House's printed record](https://www.govinfo.gov/content/pkg/CHRG-119hhrg60730/pdf/CHRG-119hhrg60730.pdf), pages 160 to 169, because [Jennifer McClellan put it there on June 4, 2025](https://www.govinfo.gov/content/pkg/CHRG-119hhrg60730/html/CHRG-119hhrg60730.htm).

| Page | Words |
| --- | --- |
| 161 | AI could wipe out half of all entry-level white-collar jobs - and spike unemployment to 10-20% in the next one to five years, Amodei told us in an interview from his San Francisco office. |
| 162 | An irony: Amodei detailed these grave fears to us after spending the day onstage touting the astonishing capabilities of his own technology to code and power other human-replacing AI products. |
| 163 | Amodei acknowledges the contradiction but says workers are "already a little bit better off if we just managed to successfully warn people." |
| 168 | "The first step is warn," Amodei says. |
| 169 | A policy idea Amodei floated with us is a "token tax": Every time someone uses a model and the AI company makes money, perhaps 3% of that revenue "goes to the government and is redistributed in some way." |
| 169 | "Obviously, that's not in my economic interest," he added. "But I think that would be a reasonable solution to the problem." |

The sentence on the half is the reporters' own, not a quotation. [On CBS, on November 16, 2025](https://www.cbsnews.com/news/anthropic-ceo-dario-amodei-warning-of-ai-potential-dangers-60-minutes-transcript/), the interviewer read it out and Amodei answered "Yes."

The article gives no study for the half, no table and no calculation. It does have Anthropic's research on how AI is used, and names the company's Economic Index.

[Amodei's essay of January 2026](https://darioamodei.com/essay/the-adolescence-of-technology) gives reasons at length: the speed of AI, the wide range of what it can do, that it climbs from the bottom of the ability ladder to the top, and that it fills its own gaps. "So it is worth going through in detail why I am worried about labor displacement, to clear up these misunderstandings." It explains the years, too: slow adoption is real, and "That’s why my prediction for 50% of entry level white collar jobs being disrupted is 1–5 years". It has no calculation of the half.

## The warning from members of Congress: at least 15 uses, eight members

| Day | Who | Paper | What it uses | Words | What moved |
| --- | --- | --- | --- | --- | --- |
| [2025-06-04](https://www.govinfo.gov/content/pkg/CHRG-119hhrg60730/html/CHRG-119hhrg60730.htm) | Jennifer McClellan, Democrat | hearing | the half | could wipe out half | – |
| [2025-06-05](https://www.govinfo.gov/content/pkg/CHRG-119hhrg60818/html/CHRG-119hhrg60818.htm) | Eli Crane, Republican | hearing | the half | could wipe out half | – |
| [2025-09-08](https://www.hawley.senate.gov/icymi-senator-hawley-warns-ai-threatens-the-working-man-at-natcon5/) | Josh Hawley, Republican | speech | the half | One CEO recently predicted half | – |
| [2025-09-17](https://www.govinfo.gov/content/pkg/CHRG-119hhrg61734/html/CHRG-119hhrg61734.htm) | Eli Crane, Republican | hearing | the half | are going to be gone | no "could" |
| [2025-09-29](https://www.murphy.senate.gov/newsroom/press-releases/murphy-speaks-on-ais-impact-on-job-loss-purpose-social-connection-at-brookings-institution) | Chris Murphy, Democrat | speech | the half | within the next decade | more years |
| [2025-10-06](https://www.sanders.senate.gov/wp-content/uploads/10.6.2025-The-Big-Tech-Oligarchs-War-Against-Workers.pdf) | Bernie Sanders, independent | report | the half | could wipe out half | – |
| [2025-10-06](https://www.sanders.senate.gov/op-eds/ai-must-benefit-everyone-not-just-a-handful-of-billionaires/) | Bernie Sanders, independent | op-ed | the half | half of all white collar entry-level jobs | – |
| [2025-11-05](https://www.hawley.senate.gov/?p=6611) | Josh Hawley, Republican | release | only the unemployment | could drive unemployment up to 10-20% | – |
| [2025-12-02](https://www.sanders.senate.gov/op-eds/ai-poses-unprecedented-threats-congress-must-act-now/) | Bernie Sanders, independent | op-ed | the half | could lead to the loss of half | – |
| [2025-12-08](https://www.govinfo.gov/content/pkg/CREC-2025-12-08/html/CREC-2025-12-08-pt1-PgS8527-3.htm) | Bernie Sanders, independent | floor speech | the half | could lead to the loss of half | – |
| [2026-03-25](https://www.govinfo.gov/content/pkg/BILLS-119s4214is/html/BILLS-119s4214is.htm) | Bernie Sanders, independent | bill S. 4214 | the half | could displace half | – |
| [2026-05-28](https://casar.house.gov/media/press-releases/op-ed-american-prospect-tax-ai-create-jobs) | Greg Casar, Democrat | op-ed | only the unemployment | predicts Great Depression levels | no "could", and the Great Depression for the 10 to 20 percent |
| [2026-06-24](https://www.govinfo.gov/content/pkg/BILLS-119hr9442ih/html/BILLS-119hr9442ih.htm) | Alexandria Ocasio-Cortez, Democrat | bill H.R. 9442 | the half | could displace half | – |
| [2026-07-22](https://www.warren.senate.gov/wp-content/uploads/2026/07/Final-Letter-to-USTR-re-USMCA-Source-Code-Secrecy.pdf) | Elizabeth Warren, Democrat | letter | the half | half of all entry-level white-collar jobs | – |
| [2026-08-07](https://casar.house.gov/media/press-releases/news-casar-leads-introduction-new-bill-protect-workers-threat-ai-mass) | Greg Casar, Democrat | release | only the unemployment | not seen since the Great Depression | the Great Depression for the 10 to 20 percent |

Five Democrats, two Republicans and one independent, Bernie Sanders, who has five of the 15. Six of the 15 are hearings, a floor speech or bills. The other nine are speeches elsewhere, releases, op-eds, a report and a letter. The day of Josh Hawley's speech is the day of the release. [All 15 with the whole sentence](tables/the_15_uses.tsv).

"What moved" is our reading: "could" is gone, the years are more, or the 10 to 20 percent became the Great Depression. Where "one to five years" became "the next five years", as with Hawley, Warren and Casar, nothing is marked. Eli Crane in September was retelling what "one of the AI titans" said.

Two uses don't point to Amodei by themselves. Hawley's release of November 2025 has "experts" for the 10 to 20 percent. Warren's letter has "the CEO of one AI company", and [its footnote 15](https://www.warren.senate.gov/wp-content/uploads/2026/07/Final-Letter-to-USTR-re-USMCA-Source-Code-Secrecy.pdf) gives the Axios article.

**Not counted: Sam Liccardo.** [The release of June 24, 2026](https://liccardo.house.gov/media/press-releases/rep-liccardo-introduces-skill-act-prepare-workers-ai-driven-job-market-shifts) has the half, too, but sets itself against such forecasts: "Rather than attempting to turn back the clock on technological progress", it says, in the face of fear "driven by warnings by some of “doomsday” prognosticators that artificial intelligence could eliminate half of all entry-level white-collar jobs in the next five years".

Two witnesses answered Crane on September 17, 2025. Crane asked whether all those people would find new jobs. [Kinsey Fabrizio, president of the Consumer Technology Association](https://www.govinfo.gov/content/pkg/CHRG-119hhrg61734/html/CHRG-119hhrg61734.htm): "Well, I do not think those jobs will be gone. I think there will be different jobs". Then Crane said that many of them have an education that is "going to be worthless", and asked Nicol Turner Lee of Brookings to agree. The answer: "Oh, of course. I think what you are actually pointing out, Congressman, is that we need to do more research on this, and we need a little bit more data before we jump in here and start asserting what we think the workforce will look like."

## The two bills on data centers

[S. 4214](https://www.govinfo.gov/content/pkg/BILLS-119s4214is/html/BILLS-119s4214is.htm) and [H.R. 9442](https://www.govinfo.gov/content/pkg/BILLS-119hr9442ih/html/BILLS-119hr9442ih.htm) have one text. They would stop new AI data centers until Congress passes AI safety laws. Under "Congress finds" they list leaders who "have warned", with Elon Musk first and Amodei second.

They quote [Amodei's essay of January 2026](https://darioamodei.com/essay/the-adolescence-of-technology), which repeats the forecast. The same paragraph says that some people "thought I was claiming AI is displacing jobs right now (which I agree it is likely not)". It's there to clear up a misunderstanding about the years, not to take the forecast back. Further down the essay speaks of a backlash that "proposes solutions (like datacenter bans or poorly designed wealth taxes) that wouldn’t address the real concerns". Neither is in the bills.

## The tax bill

[H.R. 10044](https://www.govinfo.gov/content/pkg/BILLS-119hr10044ih/html/BILLS-119hr10044ih.htm), filed on August 6, 2026 by Greg Casar with Valerie Foushee and Sara Jacobs, would take 3 percent of a company's AI revenue or 2 percent of the value of its tokens, whichever is more. Those are the rates while unemployment is at 5 percent or less. Above that they rise, and above 7 percent they rise twice as fast. The money would pay for a jobs program.

[The release](https://casar.house.gov/media/press-releases/news-casar-leads-introduction-new-bill-protect-workers-threat-ai-mass) names the forecast: "Anthropic CEO Dario Amodei has predicted AI could lead to unemployment levels not seen since the Great Depression".

Amodei on such a tax, in the interview: "Obviously, that's not in my economic interest," he added. "But I think that would be a reasonable solution to the problem." Anthropic itself wrote [in October 2025](https://www.anthropic.com/research/economic-policy-responses) about taxes on tokens and compute: "We believe taxes in this broader category deserve serious study, even though they would directly impact Anthropic's revenue and profitability."

## The company's own numbers

[Anthropic's economists, December 15, 2026](https://www.anthropic.com/research/economic-index-december-2026-report), on the US: "AI has not visibly affected unemployment or wages. Differences in unemployment and pay between workers in more and less AI-exposed jobs have held steady since the end of the pandemic, despite heightened concern about job loss among workers in surveys." They give unemployment as 4.0 percent.

They also write that their approach "can’t measure unemployment impacts on first-time workers", and: "In the US, junior employment has fallen disproportionately in AI-exposed occupations". On young graduates they see "mixed signals from existing studies make it unclear how much of that weakness can be attributed to AI". [The two numbers](tables/unemployment_forecast_and_now.tsv). [Every quotation on this page and the card](tables/the_words.tsv).

## What speaks against a big reading

1. **No paper joins the interview and the tax bill.** The 3 percent stands in both. That's all. [Bill Gates called for a tax on AI tokens, too](https://fortune.com/2026/09/01/bill-tax-ai-tokens-fund-jobs-technology-unemployment/), and Bernie Sanders asked for a robot tax in October 2025.
2. **Amodei answered the irony.** Workers are "already a little bit better off if we just managed to successfully warn people", the article says right behind it.
3. **Amodei gave reasons.** The essay has them at length. What it lacks is a calculation of the half.
4. **The tax would cost Anthropic money,** and Amodei said so.
5. **The two data center bills go against what Amodei and Anthropic ask for.** Anthropic [wants faster permits](https://www.anthropic.com/research/economic-policy-responses) for data centers.
6. **The bills list a warning.** They don't say that it will come true. "Congress finds" is the opening of a bill that was filed, not a vote.
7. **Amodei isn't alone.** In hearings, floor speeches and bills the forecasts of Elon Musk and Bill Gates stand as often as this one, [in six papers each](tables/musk_and_gates_in_hearings_speeches_and_bills.tsv). Sanders quoted Amodei in two more floor speeches, with another sentence: AI is "a general labor substitute for humans". And [Sanders's report](https://www.sanders.senate.gov/wp-content/uploads/10.6.2025-The-Big-Tech-Oligarchs-War-Against-Workers.pdf) puts the CEO of Ford right behind Amodei, with "literally half of all white-collar jobs in the U.S."
8. **The warning can still come true.** Its five years run until May 2030, and junior jobs have fallen more where AI is used most.
9. **Members were careful, too.** Sanders's report of October 2025 says: "The reality is no one knows exactly what will happen."
10. **Eight people, and five of the 15 are Sanders.** An op-ed and a floor speech of December 2025 have the same sentence.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` finds every quotation in its paper and counts again. [Addresses, days and file hashes](sources.tsv). The cut-outs are lines of the printed record, enlarged; the marks are ours.
