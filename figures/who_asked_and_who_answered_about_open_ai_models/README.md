# An adviser of Anthropic asked a U.S. commission's witness about open AI models, and Anthropic's head of national security answered. The record of the hearing does not have the company's name

![Who asked, and who answered, at the U.S.-China Commission's hearing on India of February 17, 2026. Mike Kuiken asks, vice chair of the commission, lines 9 to 11 of page 158 of the record, one sentence marked: how to think about open source AI. In orange beside the name: on Anthropic's advisory council, not in the record of the hearing. Tarun Chhabra answers, introduced as a fellow of the Hoover Institution, lines 5 to 7 of page 159, one sentence marked: the risks of using China's AI models. In orange: then Anthropic's head of national security, not in the record of the hearing. Below, the paragraph from page 685 of the commission's report, two sentences marked: who has to recuse, and that nobody did.](CARD.png)

**A second card, one point only:**

![An Anthropic official warned of China's AI. The hearing never named Anthropic.](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

On February 17, 2026 the U.S.-China Economic and Security Review Commission heard witnesses on India. Its vice chair, Mike Kuiken, asked about open AI models from China. Kuiken is on Anthropic's advisory council. Tarun Chhabra answered, who was Anthropic's head of national security then. Nobody in [the 173 pages of the transcript](https://www.uscc.gov/sites/default/files/2026-03/February_17_2026_Hearing_Transcript.pdf) says the word Anthropic. In November the commission asked Congress to restrict such models, and on page 685 of [its report](https://www.uscc.gov/sites/default/files/2026-11/2026_Annual_Report_to_Congress.pdf) it writes that no member stepped aside.

- **The tables:** [the exchange](tables/the_exchange.tsv), [every passage quoted, with its page](tables/quotations.tsv), [the word counts](tables/word_counts.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** [LIMITS.md](LIMITS.md).
- **The older page:** [two of the members also advise Anthropic](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/anthropic_advisers_on_the_us_china_commission), with all twelve members and the report's part on open models.

## The question and the answer

Chhabra was introduced as "Tarun Chhabra, a distinguished visiting fellow at the Hoover Institution. Previously he served as deputy assistant to the president and coordinator for technology and national security at the National Security Council." (page 95 of the transcript).

**Mike Kuiken, page 158:** "One of the areas that the Commission's research working group is looking at right now is the open source ecosystem, and how, if you look at something like hugging face, 17 of the top 20 open source models are currently Chinese models." "How should we think about the open source ecosystem as we look at it through sort of India and the frugal AI approach?"

**Soumya Bhowmick, Observer Research Foundation, page 158:** "I wouldn't have a specific answer to that".

**Tarun Chhabra, page 159:** "I think, though, it's important to be very clear about what some of the risks are of using China's AI models." "They include what some researchers have called sleeper agents, where you could kind of activate it -- activate certain behaviors in the models that you don't want to see". Also "using models where the product has actually been built from what's called distillation, which is essentially kind of industrial espionage as well." And then: "That, that actually has nothing to do whether, whether -- with whether a model is open or proprietary. It's really about whether you trust the vendor."

**Tarun Chhabra, page 160:** "And we need to have a framework for trust there as well, independent of the question of whether models are open or proprietary."

## Who the two are

- **Mike Kuiken** is on [Anthropic's National Security and Public Sector Advisory Council](https://www.anthropic.com/news/introducing-the-anthropic-national-security-and-public-sector-advisory-council), since the first list of August 27, 2025. Anthropic writes there: "He also serves on the U.S.-China Economic and Security Review Commission". The council is there to "help Anthropic support the U.S. government and closely allied democracies". Kuiken is on [the list of today](https://www.anthropic.com/national-security-and-public-sector-advisory-council), too. The commission's report has it in the biography: "a member of Anthropic's National Security and Public Sector Advisory Council" (page 670).
- **Tarun Chhabra** spoke for Anthropic in [the Senate](https://www.foreign.senate.gov/imo/media/doc/5c78c941-bd21-2468-1d2c-957537481348/120225_Chhabra_Testimony.pdf) on December 2, 2025, as "Head of National Security, Anthropic". The [biography on the commission's website](https://www.uscc.gov/sites/default/files/2026-02/Tarun_Chhabra_Bio.pdf), put online on February 13, 2026, says "the head of national security policy at Anthropic". The [written testimony](https://www.uscc.gov/sites/default/files/2026-02/Tarun_Chhabra_Testimony.pdf) for the hearing says "Distinguished Visiting Fellow, Hoover Institution, Stanford University". Chhabra had the job on the day of the hearing and gave it up six months later. In August 2026 The Information reported, by [a summary](https://vff.ai/article/2026/08/14/anthropic-policy-leader-and-biden-alum-transition-out-of-role): "He will move into a new advisory position at the AI company focused on geopolitics and national security policy."

"Sleeper Agents" is the name of [a study by Anthropic](https://www.anthropic.com/research/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training) of January 14, 2024. Chhabra named no study. One day before the hearing [Anthropic had written](https://www.anthropic.com/news/bengaluru-office-partnerships-across-india): "India is the second-largest market for Claude.ai", and "Today, as we officially open our Bengaluru office".

## Page 685

On November 18, 2026 the commission sent its report to Congress, "with all 10 members (two appointments remain vacant) voting unanimously to approve and submit it to Congress" (page iii). For open models from China it wants this (page 519): "Restrict deployment in sensitive applications unless safeguards are demonstrated." And: "Direct the Secretary to restrict or prohibit the commercial provision or deployment of designated models where identified risks cannot be adequately mitigated."

Appendix V is one page, page 685. "The Commission seeks to hold itself to the highest standards of transparency in carrying out its mission." "Commissioners who believe they have an actual or perceived conflict of interest must recuse themselves from the source or subject matter of the conflict." "There were no recusals by Commissioners from any portions of the 2026 Report cycle."

## What Anthropic says

Dario Amodei, the head of Anthropic, wrote on July 27, 2026 [about open models](https://www.anthropic.com/news/position-open-weights-models): "Anthropic has never advocated for a ban on open-weights models."

## Check it

`python3 -IB build/count.py --check` holds this page against its tables. With `--web` it also asks Anthropic's five pages. The last line is `count: PASS`.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The three prints in `page/` are blocks of two PDFs of the commission, pages 158 and 159 of the record of the hearing and page 685 of the report, rendered from the PDF at 864 dots an inch, nothing set anew. Address and hash are in the `.json` beside each. The yellow under the words is ours. The words are the rows of `tables/the_exchange.tsv`.
