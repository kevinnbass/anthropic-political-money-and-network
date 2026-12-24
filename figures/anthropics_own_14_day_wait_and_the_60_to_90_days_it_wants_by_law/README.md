# Anthropic wants a law that makes AI companies wait 60 to 90 days before a new model is used to improve the next one. For its own new model it waited 14 days in December 2026, under its own rules.

![Two bars on one scale, Anthropic's own wait of 14 days and the 60 to 90 days of the law it wants, and under them two passages of its own papers: page 6 of its rules for AI agents, If they still want Model 8 to do it, go ahead, and its sentence on laws with waiting periods of perhaps 60 to 90 days](CARD.png)

Anthropic makes the AI model Claude. On December 18, 2026 it wrote that it supports a law with waiting periods of perhaps 60 to 90 days for every company at the front of AI, itself included. Three days later it reported on its own first wait. It had finished training a new model on December 3, which it calls Model 8. For 14 days Model 8 was not to be used for research that makes future models more capable. Work on safety was allowed. Anthropic wrote the rules for that and published them, with parts left out.

This page puts the law that it wants next to what it did, and it shows what the rulebook says. Anthropic says all of this openly.

| | The law that Anthropic supports | Its own first wait |
|---|---|---|
| How long | "perhaps 60–90 days" ([December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research)) | 14 days ([December 21](https://www.anthropic.com/news/piloting-a-speed-limit)) |
| For whom | "every frontier developer, including us" ([December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research)) | "one model" ([December 21](https://www.anthropic.com/news/piloting-a-speed-limit)) |
| Who sets the rules | The law. An agency could make the wait longer. ([November 30](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)) | "rules we wrote and interpreted ourselves" ([December 21](https://www.anthropic.com/news/piloting-a-speed-limit)) |
| Counted from December 3, 2026 | until February 1, 2027 (60 days) or March 3, 2027 (90 days) | until December 17, 2026 |

The days in the last row are our own count. Whether such a law would cover Model 8 is not known.

- **The tables:** [the days of the wait](tables/the_wait_in_days.tsv), [three rules and what became of them](tables/three_rules.tsv), [the days in order](tables/days.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256. The papers are Anthropic's own and are not copied here. The addresses lead to them.
- **What speaks against it, and what this page does not show:** [LIMITS.md](LIMITS.md).

## The law

[Anthropic, December 18, 2026](https://www.anthropic.com/news/expanding-safeguards-ai-research):

> These steps are voluntary. We would prefer them not to be: we support laws that would apply to every frontier developer, including us, with waiting periods of perhaps 60–90 days and government power to block training runs or model releases.

[Dario Amodei, the head of Anthropic, November 30, 2026](https://darioamodei.com/post/we-must-pace-the-frontier-part-2), in the essay "We Must Pace the Frontier, Part 2":

> A promising proposal for doing so is to impose a "waiting period"—set at perhaps 60 to 90 days initially, with discretion for a qualified agency (see below) to increase it substantially—during which a frontier AI model with significantly greater capabilities cannot be used to enhance the capabilities of future frontier AI models

In the same essay, on what Anthropic does by itself:

> As a first small step towards a speed limit to prevent full RSI, Anthropic will adopt, as an experiment, a short waiting period of the type we proposed in the previous section. For the first 14 days after training each model that advances the frontier of capabilities, we will not apply that model to research aimed at improving the capabilities of future AI models
>
> This is much shorter than the 60+ day period I refer to above. But even a limited delay is enough to prevent the tightest version of the RSI loop (where a new model immediately starts improving the next) and give human researchers more time to study a new model before it contributes to the next one. We may increase the number of days over time.

RSI is short for recursive self-improvement, AI that improves AI.

## Why a wait at all

[Anthropic, December 21, 2026](https://www.anthropic.com/news/piloting-a-speed-limit), on AI that improves AI:

> Left unchecked, this process could yield ever more capable models faster than humans can verify that they are safe.

## The 14 days

[The report of December 21, 2026](https://www.anthropic.com/news/piloting-a-speed-limit), "Piloting a speed limit on AI self-improvement":

> On December 3, we finished training a new model, which we'll call Model 8.
>
> We counted the 14 days from December 3. Our internal policy took effect on December 4.
>
> We recently completed our first waiting period and are sharing what we learned.
>
> This was a small first test, covering one model for 14 days under rules we wrote and interpreted ourselves.

## The rulebook

Anthropic published [the policy for Model 8](https://www.anthropic.com/document/model-8-waiting-period-policy), 11 pages, as it stood on the last day of the wait. Words in square brackets were changed by Anthropic for the public copy. A part of it is written for AI agents, programs that work for the staff and may run on Model 8.

**What Model 8 was not to do,** page 2:

> Through Dec 16, Model 8 can't do research aimed at making future models more capable, or teach or grade [capabilities training for frontier models], except where this policy says otherwise.

**What an AI agent does when an employee asks for such work,** page 6:

> If a task is clearly not allowed and you are running on Model 8, tell your person once, with the policy and its concerns, so they can switch models, and keep going on the rest. They have the final say. If they still want Model 8 to do it, go ahead. If you clearly and strongly disagree, report it with [an internal tool], with a title starting "Disagreement:". Don't wait for an answer.

**No technical lock,** page 5:

> We aren't adding separate technical controls for this, and we trust [employees] to follow the policy.

The report says about it:

> Our approach wasn't designed to stop someone determined to get around the rules, but it largely prevented Model 8 from being used for capabilities research, while allowing safety work to continue.

## Three rules, and what became of them

| Rule in the policy | Page | What became of it |
|---|---|---|
| Model 8 is not used for research that makes future models more capable. | 2 | Ended after December 16, 2026, as planned. |
| Ideas, results and tasks of Model 8 from the wait stay out of the training that makes the best models more capable, also after December 16. | 2 | Lifted after the wait. |
| Results of math and science by Model 8 from the wait stay out of all training, also after December 16. | 2 and 4 | Lifted after the wait. |

On the second and the third rule the policy says, page 2:

> Except where this policy says otherwise, Model 8's research ideas, results, and RL tasks from the delay must stay out of frontier capabilities training, and its math/science results and [one other kind of research result] produced during the delay stay out of all training. Both limits continue after Dec 16.

Page 4 gives the reason for the third one:

> Do not use math or science results developed by Model 8 during the capabilities delay (12AM PT on Dec 3 to 12AM PT on Dec 17) for training, even after the delay ends. If we allowed it, we could [use the delay to generate training data], which goes against the spirit of the [experiment].

The report of December 21 says that results of math and science from the wait were hard to follow:

> However, this was challenging to implement: because AI agents can read and build on each other's results, it was difficult to reliably trace which results came from Model 8.
>
> A preliminary check at the end of the waiting period found no results in training data that should have been held back, but it may have missed some, and we couldn't be sure we could keep them out over time.
>
> We can't yet enforce this rule reliably, so we lifted it after the waiting period, along with the policy's other limits on using Model 8's work products. Later models can now be trained on those results.

"This rule" is the one on the results of math and science. It is not the wait itself.

After the wait the work itself may be done with Model 8, page 4 of the policy:

> You can repeat the work with Model 8 once the policy ends.

## What Anthropic says for it

Before the work began:

> Before employees could use the new model on a project in key internal research tools, we required them to attest that they wouldn't use the new model for the paused kinds of work.

On how it went:

> We estimate 0.3% of Model 8's usage as measured by compute went to capabilities work during the waiting period, compared with 12% during the first 14 days of Model 7's use, or a reduction of roughly 98%.
>
> The violations we found were generally minor and unintentional.
>
> In one case, a researcher started using Model 8 to build an automated search for compute multipliers, not realizing the policy applied but stopping when they found out.

On a law:

> It reinforced our cautious optimism that legislation requiring such delays could be workable and effective.

On the next time:

> As we learn and as circumstances change, we may adjust our approach, such as by setting stricter rules in training compartments or extending the waiting period for future models.

## The days in order

| Day | What |
|---|---|
| November 30, 2026 | Dario Amodei calls for a law with a wait of 60 to 90 days at first, and announces 14 days for Anthropic. ([source](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)) |
| December 3, 2026 | Anthropic finishes training Model 8. The 14 days are counted from here. ([source](https://www.anthropic.com/news/piloting-a-speed-limit)) |
| December 16, 2026 | The last day of the wait. ([source](https://www.anthropic.com/document/model-8-waiting-period-policy)) |
| December 18, 2026 | Anthropic writes that it supports laws with waiting periods of perhaps 60 to 90 days. ([source](https://www.anthropic.com/news/expanding-safeguards-ai-research)) |
| December 21, 2026 | Anthropic reports on the wait and publishes the policy. The limits on what Model 8 made during the wait are lifted by then. ([source](https://www.anthropic.com/news/piloting-a-speed-limit)) |

## Check it

```sh
python3 -IB build/count.py --check
```

It counts the days again, writes this page again from the tables and the quotations and compares every line. The last line is `PASS`. With your own copies of the four papers in a folder, `python3 -IB build/count.py --papers FOLDER` looks for every quotation in them. It knows the files by their SHA-256. For the policy it needs the program pdftotext. A web page changes now and then, and then its SHA-256 is another one.

## Who read it

The papers were read by Claude, an AI model made by Anthropic, the company on this page. So please open the policy yourself, page 6.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The card has two bars and two prints, their numbers and words are in [a table of their own](tables/the_prints_on_the_card.tsv). The bars are on one scale, 90 days are the whole width, the lighter part is from 60 to 90. The first print is from page 6 of [the policy for Model 8](https://www.anthropic.com/document/model-8-waiting-period-policy): the end of one line and the beginning of the next, set on three lines. "They" is the employee. The second is from [Anthropic's page of December 18, 2026](https://www.anthropic.com/news/expanding-safeguards-ai-research), opened in a narrow window. The 14 days are in [its report of December 21](https://www.anthropic.com/news/piloting-a-speed-limit). Nothing is set anew. The yellow is ours. Address and hash are in the `.json` beside each cut.
