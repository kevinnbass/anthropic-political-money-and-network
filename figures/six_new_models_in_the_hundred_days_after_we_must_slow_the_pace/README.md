# Anthropic's CEO wrote in September 2026: "We must slow the pace". In the hundred days after that Anthropic launched six new AI models. Its release notes show no busier hundred days

![The title says, In September Anthropic's CEO called for a slower pace. In the hundred days after that his company put out six new AI models. Its release notes show no busier hundred days. Below it are three rows of equal tiles, one for each new model, with its name and its day. Three in the same hundred days a year earlier, Sonnet 4.5, Haiku 4.5 and Opus 4.5. Four in the hundred days before the essay, Fable 5 with Mythos 5, Sonnet 5, Opus 5 and Fable 5.1 with Mythos 5.1. Then a sentence of Dario Amodei's essay of September 12, 2026 as a print, on slowing the pace at which AI models get better. Under it are the six in the hundred days after it, Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.2 with Mythos 5.2, Opus 5.6 and Sonnet 5.6](CARD.png)

On September 12, 2026, Dario Amodei, the CEO of Anthropic, put out an essay, [We Must Pace the Frontier](https://darioamodei.com/post/we-must-pace-the-frontier). It says: "We must slow the pace at which we improve the capabilities of AI models. Progress will still seem fast, and we must make wise use of the time we gain."

We counted Anthropic's new models in its own [release notes](https://platform.claude.com/docs/en/release-notes/overview).

| A hundred days | New models | Which |
|---|---|---|
| September 13 to December 21, 2025 | **3** | Sonnet 4.5 (September 29), Haiku 4.5 (October 15), Opus 4.5 (November 24) |
| June 5 to September 12, 2026 | **4** | Fable 5 and Mythos 5 (June 9), Sonnet 5 (June 30), Opus 5 (July 24), Fable 5.1 and Mythos 5.1 (September 1) |
| September 13 to December 21, 2026, after the essay | **6** | Opus 5.5 (September 22), Sonnet 5.5 (September 28), Haiku 5.5 (October 7), Fable 5.2 and Mythos 5.2 (November 9), Opus 5.6 (December 21), Sonnet 5.6 (December 21) |

## How we counted

- **A new model** is one that the release notes announce under a new name or number. A new price, a new cloud or a faster mode isn't one.
- **Fable and Mythos count as one.** Anthropic launches them on the same day and says so itself: "Claude Fable and Claude Mythos are the same underlying model." ([November 9](https://www.anthropic.com/claude-fable-and-mythos-5-2)). It wrote the same of [Fable 5](https://www.anthropic.com/news/claude-fable-5-mythos-5) ("It's the same underlying model as Fable 5, but with the safeguards lifted in some areas.") and of [Fable 5.1](https://www.anthropic.com/claude-fable-and-mythos-5-1) ("Claude Fable 5.1 and Claude Mythos 5.1 are the same underlying model"). What's different is who gets Mythos: "Claude Mythos 5.2 is available only to organizations verified through Anthropic's verification programs" ([release notes](https://platform.claude.com/docs/en/release-notes/overview)). By name the three numbers are 3, 6 and 7.
- **No busier hundred days:** we looked at all 857 stretches of a hundred days since May 10, 2024, the first day in these release notes. None has more than six new models, and none that ended by the day of the essay has more than five. So every stretch with six ends after the essay. By name there were seven in a hundred days before that, too. The stronger Claude Sonnet 3.5 of October 22, 2024 kept its name, so it has no line of its own here. With it the answer is the same.
- **A new model isn't always a stronger one.** Anthropic wrote of one of the six: "Sonnet 5.5 doesn't advance the frontier of our models' capabilities" ([September 28](https://www.anthropic.com/claude-sonnet-5-5)).

## What speaks for Anthropic

- **He never said that he'd stop.** The same essay: "To be clear, pacing does not mean halting model training or technical progress, but ensuring companies take adequate time to align and safeguard their models, and for third party evaluators to confirm this." The next day CBS News asked him if Anthropic was going to stop releasing more advanced models. "It doesn't mean that. What it means is that we need to make sure that every generation of models that we release is properly tested." ([CBS News](https://www.cbsnews.com/news/anthropic-ceo-dario-amodei-on-ai-risks/))
- **It says that it did slow down.** On [November 30](https://darioamodei.com/post/we-must-pace-the-frontier-part-2) he wrote: "We therefore delayed the pretraining of our next model by at least six weeks, from November to January, primarily in order to give us time to improve the security guarding its model weights and the quality of its alignment." In a footnote: "We have not paused smaller-scale internal R&D, which will allow us to make up some (but far from all) of the delay."
- **Launches were held back.** The same essay: "we recently paused the general release of new frontier models (pushing back some model launches) until we can improve our misuse classifiers". And on the day when Opus 5.6 came out: "we held back the general release of Opus 5.6 to strengthen some of these protections in light of its capabilities" ([December 21](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)).
- **It waited 14 days by itself.** One new model was kept out of research on stronger models for two weeks, almost entirely: "Our preliminary results suggest that 0.3% of the new model's usage went directly to the types of capabilities research we set out to pause, compared with roughly 12% for our previous frontier model in the first 14 days of its use." And: "This was a small first test, covering one model for 14 days under rules we wrote and interpreted ourselves." ([December 21](https://www.anthropic.com/news/piloting-a-speed-limit)) We have [a page of its own](https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/anthropics_own_14_day_wait_and_the_60_to_90_days_it_wants_by_law) on that.
- **It has its models tested.** On Opus 5.5: "Claude Opus 5.5 is our first release since we called for pacing the frontier." Outside testers looked at it before the launch ([September 22](https://www.anthropic.com/claude-opus-5-5)).

## Who is slowed down

- **The customers.** "We're launching Opus 5.6 with a new classifier that blocks research on pretraining large language models." ([December 21](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)) Pretraining is the first stage of building a large AI model. "Any blocks will be visible to the user, and when they're applied, users can continue blocked work on an earlier Claude model." That hand-over isn't the same everywhere: "Blocked work will fall back to an earlier Claude model automatically in our apps, and API developers can opt in." ([December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research))
- **Not Anthropic's own researchers.** Sam McCandlish, one of the founders, writes: "Our internal research models do not have these limits" ([December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research)) He takes up the objection himself: "But our research models don't have the limits described above, so people might reasonably object that we're keeping a capability for ourselves." And why Anthropic does it all the same: "The difference between released and internal models is what we can do about the risks. When our models help us find a compute multiplier, we can guard it, test the models we build with it, and slow down if we need to. When a released model helps someone else find one, we can't do any of that."
- **By law, everybody at the front.** "we support laws that would apply to every frontier developer, including us, with waiting periods of perhaps 60–90 days and government power to block training runs or model releases." ([December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research)) The waiting period is a time "during which a frontier AI model with significantly greater capabilities cannot be used to enhance the capabilities of future frontier AI models" ([November 30](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)). The waiting period alone wouldn't forbid the launch of a model. But the laws that Anthropic supports would also give the government the power to block one.
- **Not China.** He says so himself: "If we slow down by more than this amount, then (unpaced) CCP-associated projects will pull ahead, creating significant national security risk." ([September 12](https://darioamodei.com/post/we-must-pace-the-frontier)) "This amount" is the lead of the American companies. That's why his plan has this in it, too: "Do not sell powerful AI chips or semiconductor manufacturing equipment to China"

## OpenAI

Sam Altman, the CEO of OpenAI, wrote on the day of the essay: "I agree with Dario that we need to pace the frontier." ([Digit](https://www.digit.in/news/general/dario-amodei-urges-ai-industry-to-slow-down-musk-and-altman-agree.html)) In the hundred days before that OpenAI launched four new language models, and in the hundred days after it eight.

| Day | Model |
|---|---|
| June 26, 2026 | [GPT-5.6 Sol](https://en.wikipedia.org/wiki/GPT-5.6) |
| June 26, 2026 | [GPT-5.6 Terra](https://en.wikipedia.org/wiki/GPT-5.6) |
| June 26, 2026 | [GPT-5.6 Luna](https://en.wikipedia.org/wiki/GPT-5.6) |
| September 3, 2026 | [GPT-6 Astra](https://en.wikipedia.org/wiki/GPT-6) |
| September 22, 2026 | [GPT-6 Sol](https://en.wikipedia.org/wiki/GPT-6) |
| September 22, 2026 | [GPT-6 Luna](https://en.wikipedia.org/wiki/GPT-6) |
| September 29, 2026 | [GPT-6.1 Sol](https://en.wikipedia.org/wiki/GPT-6.1) |
| October 26, 2026 | [GPT-6.1 Terra](https://en.wikipedia.org/wiki/GPT-6.1) |
| November 17, 2026 | [GPT-6.2 Astra](https://en.wikipedia.org/wiki/GPT-6.2) |
| November 17, 2026 | [GPT-6.2 Sol](https://en.wikipedia.org/wiki/GPT-6.2) |
| December 11, 2026 | [GPT-6.3 Astra](https://en.wikipedia.org/wiki/GPT-6.3) |
| December 21, 2026 | [GPT-Ada](https://github.blog/changelog/2026-12-21-gpt-ada-is-now-in-private-preview-for-github-copilot/) |

OpenAI's own site is closed to programs like us, so these days are from Wikipedia and GitHub. These are names. We can't say which of them are the same model underneath, as with Fable and Mythos. Some of them came as previews for few customers at first, GPT-Ada, too. Models only for cybersecurity, biology or writing code aren't in this table. With them there are more in both stretches, and still more after the essay than before it.

- **The tables:** [all launches of Anthropic since June 2024](tables/launches.tsv), [OpenAI](tables/openai.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. The page is about Anthropic and its CEO. Please read the papers yourself, every address is here.

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the three stretches and all others again and holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks for every launch in your own copy of the release notes, checks that none is missing, and looks up every quotation.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. Each tile is one line of [launches.tsv](tables/launches.tsv), and the program refuses if a stretch isn't a hundred days long or has another number of launches. Fable and Mythos are one tile with two names, because they're one model underneath. All tiles have the same size, so they say nothing about how strong a model is. The print is the whole sentence as a browser shows the saved page. The `.json` beside it has its source, its hash and its place.
