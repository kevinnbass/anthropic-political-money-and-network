# Anthropic is hiring "rapid-response" for "right-of-center critics".

![Two lines cut out of a job ad of Anthropic’s. The first: manage a rapid-response prep process for politics, White House and administration issues, and right-of-center critics. The second: a repeatable surrogate program, third-party voices to carry Anthropic's message. Below, 736 dots for the ads on Anthropic’s job board, one of them red, the only one with the word critics. Beside it five ads read together: critics, polls, the House, the states, the bill.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

[The ad](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) is for a Policy Communications Manager in Washington, $265,000 to $295,000 a year. Anthropic posted it on December 4, 2026. It was open on December 29, 2026 at 6:44 PM Central. Two of the tasks, word for word:

> Manage an issue-tracking and rapid-response prep process for politics, White House and administration issues, and right-of-center critics

> Develop a repeatable surrogate program workflow, identifying and preparing credible third-party voices to carry Anthropic's message

## The whole job board, searched

Anthropic's board had 736 ads on that evening. [All of them, with title, place, day and address](tables/all_736_ads.tsv). In how many the words stand:

| Words | Ads | Which |
| --- | ---: | --- |
| critics | 1 | Policy Communications Manager, DC |
| right-of-center | 1 | Policy Communications Manager, DC |
| left-of-center | 0 | – |
| White House | 1 | Policy Communications Manager, DC |
| surrogate program | 1 | Policy Communications Manager, DC |
| third-party voices | 2 | Community Engagement Manager, Data Centres (Canada); Policy Communications Manager, DC |
| rapid-response or rapid response | 5 | Insider Risk Investigator; Policy Advocacy - Political Research; Policy Communications Manager, DC; Policy Design Lead, Health; Policy Design Manager, Conventional Weapons |

## Five ads, read together

| | Job | Words of the ad | Pay a year | Posted |
| --- | --- | --- | --- | --- |
| the critics | [Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "Manage an issue-tracking and rapid-response prep process for politics, White House and administration issues, and right-of-center critics" | $265,000 to $295,000 | 2026-12-04 |
| the voices | [Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "Develop a repeatable surrogate program workflow, identifying and preparing credible third-party voices to carry Anthropic's message" | $265,000 to $295,000 | 2026-12-04 |
| the experience | [Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "Rapid-response or war-room experience from a campaign, administration, or fast-moving corporate environment" | $265,000 to $295,000 | 2026-12-04 |
| the press | [Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "Credibility and relationships with right-of-center media, audiences, or institutions" | $265,000 to $295,000 | 2026-12-04 |
| its own aim | [Policy Communications Manager, DC](https://job-boards.greenhouse.io/anthropic/jobs/5499471008) | "with a particular focus on building credibility across the political spectrum" | $265,000 to $295,000 | 2026-12-04 |
| the polls | [Policy Advocacy - Political Research](https://job-boards.greenhouse.io/anthropic/jobs/5435471008) | "Conduct detailed, proactive research to test core messages, policy proposals, and campaign themes" | $230,000 to $265,000 | 2026-09-29 |
| the polls | [Policy Advocacy - Political Research](https://job-boards.greenhouse.io/anthropic/jobs/5435471008) | "Execute rapid-response polling to quickly assess Anthropic's messaging strategy in response to external events, policymaker actions, competitive developments, or emerging opportunities" | $230,000 to $265,000 | 2026-09-29 |
| the House | [External Affairs, US Federal](https://job-boards.greenhouse.io/anthropic/jobs/5498556008) | "run campaigns across issue areas using communications, third-party groups, political engagement, and internal and external resources" | $265,000 to $295,000 | 2026-12-02 |
| the states | [State and Local Affairs Lead, Midwest](https://job-boards.greenhouse.io/anthropic/jobs/5435343008) | "engagement with state legislatures, governors' offices, attorneys general, state agencies, and local governments" | $230,000 to $265,000 | 2026-09-28 |
| the bill | [Policy Development, Safety Practices & Standards](https://job-boards.greenhouse.io/anthropic/jobs/5511630008) | "On a given day, you might go from talking with a researcher about how loss of control monitoring works to talking with legislative staff about how to write it into a bill." | $265,000 to $295,000 | 2026-12-15 |
| the bill | [Policy Development, Safety Practices & Standards](https://job-boards.greenhouse.io/anthropic/jobs/5511630008) | "Review and redline state, federal, and international AI safety bills, with a focus on their technical provisions" | $265,000 to $295,000 | 2026-12-15 |

"It's a campaign" is our word for the five together. The ads use the word themselves: "campaign themes", "run campaigns", "from a campaign".

## What speaks against a big reading

1. **Other companies do this, too.** [OpenAI's ad](https://jobs.ashbyhq.com/openai/544af761-e37a-450c-884b-b96506c1b883) for a US External Affairs Manager speaks of "identifying credible third-party voices". Google advertises for people to "mobilize credible messengers and allies".
2. **The ad wants more than one side.** The job has "a particular focus on building credibility across the political spectrum", and the ad speaks of "a responsibility to engage openly and credibly".
3. **The government is on the right.** So it's no surprise that a job in Washington looks there. And "politics" can mean the left, too.
4. **An ad is a wish list.** No paper here shows a voice that was found, prepared or paid.
5. **The safety rules would bind Anthropic, too.** The person who talks about bills works on rules for the makers of the most advanced AI, and Anthropic is one of them.

## How to check it

Open the ad. If it's gone, the words above are what it said on December 29, 2026.

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` counts the words again in the full text of all 736 ads and finds every quotation. [Addresses, days and file hashes](sources.tsv). The two lines on the card are cut out of a print of the page; the marks are ours.
