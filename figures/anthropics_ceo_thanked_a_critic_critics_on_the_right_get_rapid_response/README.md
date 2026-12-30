# Anthropic’s CEO thanked a critic. Critics on the right get "rapid-response".

![Two sentences from Anthropic with a line of 45 days between them. October 20, 2026: Dario Amodei writes that something would be wrong if companies of the size of Anthropic didn’t get harshly criticized basically every day. November 18: a statement with 89 names at the start says that Anthropic is not a safe AI company. December 4: a line cut out of a job ad, a rapid-response prep process for politics, White House and administration issues, and right-of-center critics. Below, Chris Olah in May: we need informed critics who will tell the labs when we are failing.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On October 20, 2026 Dario Amodei, the CEO of Anthropic, [answered a critic on X](https://x.com/DarioAmodei/status/2112732230124818891):

> I think something would be wrong if companies of the size of Anthropic didn’t get harshly criticized basically every day; strong antibodies against corporate power are a healthy feature of a free society, and especially so when issues of the gravity of the one we’re facing are at play.

The critic was Nathan Calvin, chief strategy officer of the AI safety advocacy group Encode AI, as [Fortune](https://fortune.com/2026/11/28/anthropic-ipo-culture-clash-ai-safety-effective-altruism/) puts it. The answer begins "Thank you for this". Amodei writes that he does "believe your comments are coming from a constructive, honest place". And: "I also do agree that some of the examples you cite were mistakes by Anthropic." The next paragraph begins: "That said, I disagree with the thrust of your post."

45 days later, on December 4, Anthropic published [an ad for a job in Washington](https://job-boards.greenhouse.io/anthropic/jobs/5499471008), Policy Communications Manager. One of the tasks:

> Manage an issue-tracking and rapid-response prep process for politics, White House and administration issues, and right-of-center critics

The ad says it a second time, under "About the role": "issue tracking and rapid-response preparation across politics, White House and administration issues, and critics on the right". The word critics stands in it only these two times.

**The word critics is in 1 of the 736 ads that were open on Anthropic’s job board on December 29, 2026.** [All 736, with title, place, day and address](tables/all_736_ads.tsv). It is in none of [47 older policy ads](tables/older_policy_ads.tsv) from 2024 to 2026, by an earlier count that wasn’t repeated for this page.

## The days between

| Day, 2026 | What | Days |
| --- | --- | ---: |
| October 20 | Amodei’s answer on X | 0 |
| November 18 | [The MisAnthropic Statement](https://safe.ai/news/anthropic-is-not-a-safe-ai-company): "Anthropic is not a safe AI company" | 29 days |
| December 4 | The ad | 45 days |

The statement "launched with 89 signatories", [says Fortune](https://fortune.com/2026/11/28/anthropic-ipo-culture-clash-ai-safety-effective-altruism/), so 89 names at the start. The Center for AI Safety, which signed it, says that they are "AI safety researchers, open-source advocates, AI ethicists, and accelerationists". The ad came 16 days after it. That is an order of days and not a cause.

## Another sentence of its own

Chris Olah, co-founder of Anthropic, [at the Vatican on May 25, 2026](https://www.anthropic.com/news/chris-olah-pope-leo-encyclical):

> We need informed critics who will tell the labs when we are failing.

[Every quotation with its day, its address and its paper](tables/the_words.tsv).

## What speaks against a big reading

1. **Having answers ready isn’t the opposite of welcoming criticism.** Amodei answered the critic from the safety side, too, at length, and disagreed.
2. **The ad asks for true answers.** It wants somebody to "help prepare timely, accurate responses", and it speaks of "building credibility across the political spectrum".
3. **The task is wider than critics.** It names politics, the White House and the administration first. "Politics" can mean any side.
4. **Amodei has had hard words for the safety side.** In [an essay of January 2026](https://www.darioamodei.com/essay/the-adolescence-of-technology) he calls it critical to avoid "thinking about AI risks in a quasi-religious way".
5. **He has thanked a skeptic of AI rules, too.** On August 15, 2026 he answered the investor Gavin Baker, who had argued against his way of talking about AI: "[Thanks Gavin for an especially thoughtful exchange.](https://x.com/DarioAmodei/status/2088758816376807762)"
6. **The two sentences come from different hands.** One is the CEO’s. The other is from a job ad that doesn’t name him.
7. **It is one answer to one critic.** We don’t compare it with every answer that he ever gave.

## How to check it

Open the post and the ad. If the ad is gone, the words above are what it said on December 29, 2026. Days are in Central time. The post is of October 21, 02:26 UTC, so by that clock it’s 44 days.

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` finds every quotation and searches all 736 ads again. [Addresses, days and file hashes](sources.tsv). The line of the ad is cut out of a print of the page. The sentences of Amodei and Olah are set in type. The marks are ours.
