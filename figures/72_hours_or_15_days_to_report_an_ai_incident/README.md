# New York and Illinois want to hear about a serious AI incident within 72 hours. Anthropic's own draft of a bill for Congress says 15 days, and it would end such state rules

![The title says, An AI gets out of control and hurts somebody. How fast does the company have to tell the government? Below it are three rows of numbered squares, one square for each day. The two states have three squares. The House bill, from both parties, has three squares, too. Anthropic's own draft, in orange, has a row across the whole card, five times as long. Below the rows is a print of section 7(c) of the draft, with its deadline marked in yellow. The small print says when the two state laws start, that the draft would end such state rules, that California's time is as long as the draft's, and that it's one day in all of them when lives are at risk](CARD.png)

**A second card: six deadlines, drawn to one scale.**

![New York’s law: 72 hours. Anthropic’s draft bill: 15 days. How long an AI company has to report a serious AI incident to the government. One bar for each law, bill or draft: New York’s law, since January 1, 2027: 3 days (72 hours); Illinois’s law, since January 1, 2027: 3 days (72 hours); House draft, June 2026: 15 days; House bill H.R. 9925, July 2026: 3 days (72 hours); California’s law, signed in September 2025: 15 days; Anthropic’s own draft of a bill for Congress, September 2026: 15 days. If lives are at risk, it’s 24 hours in all six. The clocks start at different moments: in Anthropic’s draft, after the company’s own inquiry.](CARD__v2.png)

New York, Illinois and the House bill have 72 hours. California, the House draft of June 2026 and Anthropic's draft have 15 days. If lives are at risk, it's 24 hours in all six. [That card in words](ALT__v2.txt) · [the six deadlines as a table, with the words of each paper](tables/six_deadlines.tsv) · [what this page does not show](LIMITS.md).

Anthropic makes the AI Claude. It says that it "worked with lawmakers to strengthen and pass California’s SB 53, New York’s RAISE Act, and Illinois’s SB 315." ([its report for 2026, PDF page 9](https://assets.claude.com/a9ceec76a54d28d27affffcdab6faf7c142cd587.pdf)) Its draft for Congress has 37 pages and was last edited on September 29, 2026. It's a draft and no bill in Congress. We have [a page on the whole draft](https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_the_37_pages_of_anthropics_own_ai_bill_say).

## Three laws, a bill and the draft

| | New York | Illinois | California | H.R. 9925, a House bill | Anthropic's draft |
|---|---|---|---|---|---|
| **How long the company has** | **72 hours** | **72 hours** | **15 days** | **72 hours** | **15 days** |
| **The clock starts** | when the company has determined that it happened, or knows enough to believe it | when the company knows enough to believe that it happened | when the company discovers it | when the company knows enough to believe that it happened | when the company has determined, after an inquiry of its own, that it happened |
| **When lives are at risk** | 24 hours | 24 hours | 24 hours | 24 hours | 24 hours |
| **Who gets the report** | a new office in the Department of Financial Services | the emergency agency and the attorney general | the Office of Emergency Services | the Commerce Department, and each state whose attorney general signs up | the Commerce Department |
| **Where it stands** | law, from January 1, 2027 | law, from January 1, 2027 | law, signed in September 2025 | a House bill of July 2026, not passed | a draft of September 2026, no bill in Congress |

California has 15 days, too. And the draft's clock starts only after the company's own inquiry.

## The sentences

- **[New York](https://legislation.nysenate.gov/pdf/bills/2025/S8828),** section 1422, page 6: "a frontier developer shall report any critical safety incident pertaining to one or more of its frontier models to the office within seventy-two hours from a determination that a critical safety incident has occurred or within seventy-two hours of the frontier developer learning facts sufficient to establish a reasonable belief that a critical safety incident has occurred." With danger to life: "If a frontier developer discovers that a critical safety incident poses an imminent risk of death or serious physical injury, the frontier developer shall disclose that incident within twenty-four hours to an authority, including any law enforcement agency or public safety agency with jurisdiction"
- **[Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf),** section 15(c), pages 12 and 13: "A frontier developer shall report any critical safety incident pertaining to one or more of its frontier models to the Agency and the Attorney General within 72 hours of the frontier developer learning facts sufficient to establish a reasonable belief that a critical safety incident has occurred."
- **[California](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/texts_of_the_bills/CA-SB53-2025-CHP.txt),** section 22757.13(c): "a frontier developer shall report any critical safety incident pertaining to one or more of its frontier models to the Office of Emergency Services within 15 days of discovering the critical safety incident."
- **[H.R. 9925](https://www.govinfo.gov/content/pkg/BILLS-119hr9925ih/html/BILLS-119hr9925ih.htm),** section 4(h)(1): "not later than 72 hours after a frontier developer learns facts sufficient to establish a reasonable belief that a critical safety incident has occurred with respect to a frontier model of such developer, such developer shall submit through the mechanism established under subsection (g)(1) a report on such incident."
- **[Anthropic's draft](https://drive.google.com/file/d/1lJLyXL_2T6yc4rlKPqi6niMpfGucZ-oR/view),** section 7(c), page 11: "A frontier developer shall submit a report of a critical safety incident no later than 15 days after the frontier developer determines, following a reasonable and good faith inquiry and without unreasonable delay, that a critical safety incident has occurred." With danger to life, section 7(d): "not later than 24 hours after the discovery, report the incident to the Agency and to any law enforcement or public safety agency with jurisdiction over the incident"

## What has to be reported

Not every bug. All five call it a "critical safety incident". In New York that is, for example, "loss of control of a frontier model causing death or bodily injury" (page 3). The draft counts more cases than New York does: "The unauthorized exfiltration of the model weights of a frontier model" (page 3), also when nobody is hurt, and an AI that breaks out of its limits and into somebody else's computer. For such a breakout the 15 days hold "only if it is reasonably expected to result in more than $250,000 in damage or loss incurred by a person other than the frontier developer, or in death or serious physical injury." (page 11)

## What would happen to the state laws

- **They would end on this point.** The draft, page 35: "no State or political subdivision of a State may adopt, maintain, or enforce a law, regulation, order, or other requirement that imposes an obligation on an artificial intelligence developer with respect to a covered function". One of these functions, page 34: "INCIDENT REPORTING.—The reporting by an artificial intelligence developer to a State, agency, regulator, or other governmental entity, of an incident of the kind required to be reported by section 7."
- **The states wouldn't get the reports.** The draft, page 11: "The Agency may share a report submitted by a frontier developer with another Federal agency or a federally funded research and development center", and only if they need it for their work. When lives are at risk, the police hear it, too. And once a year there would be a public report, page 12: "a report containing anonymized and aggregated information concerning the critical safety incidents".
- **The House bill stops new state rules, too,** section 9(b): "no State or political subdivision of a State may adopt or enforce any law, regulation, order, or other requirement that imposes new substantive obligations on artificial intelligence developers with respect to any Covered Subject Area." But section 4(i) says: "State Attorneys General may opt in to receive reports submitted to the Under Secretary".
- **Both states leave a door open for one federal rule.** It has to be "substantially equivalent to, or stricter than, those required by subdivision three of this section" ([New York](https://legislation.nysenate.gov/pdf/bills/2025/S8828), page 7), "substantially equivalent to, or stricter than, those required by this Act" ([Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf), page 15).

## What Anthropic has said about it

- **June 13, 2025,** the day after New York's lawmakers passed their law. Jack Clark, a co-founder, on X: "Definition of ‘safety incident’ is extremely broad/unclear and the turnaround time is v short (72 hours!). This could make for lots of unnecessary over-reporting that distracts you from actual big issues" ([thread](https://x.com/jackclarkSF/status/1933614175881981993)) And: "We @anthropicai haven’t taken a position on this bill." We have [a page on that law](https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_anthropic_said_about_new_yorks_ai_law_before_and_after_it_was_changed).
- **September 8, 2025.** Anthropic backs California's bill and lists what is in it: "Report critical safety incidents to the state within 15 days" ([its page](https://www.anthropic.com/news/anthropic-is-endorsing-sb-53)).
- **October 18, 2026.** Anthony Cimino, who leads its work with the federal government, on the draft: "This is why we believe common federal standards make sense in areas like public disclosure of testing and incident reporting." And: "We plan to update our discussion language on preemption to better match the intentions of our AAIF framework." ([the whole answer](https://www.lesswrong.com/posts/qxAroimgs4BvBHz2i/anthropic-does-not-understand-why-its-draft-bill-was))
- **December 7, 2026.** Dario Amodei, its CEO, on the draft: "the text was too broad on preemption. I didn’t actually read it myself, precisely because this wasn’t a major effort to pass an actual bill." In the same post Amodei says what Anthropic will support, with "preemption primarily a floor rather than a ceiling" ([post](https://x.com/DarioAmodei/status/2129813875638100084), online on December 25, 2026). Preemption is when a federal law overrides the states. A floor means that a state may ask for more.

## What speaks for Anthropic

- **The 15 days aren't its invention.** California has them. And a House draft of June 2, 2026 had them, too, by the same two members who then brought in the bill, Jay Obernolte, a Republican, and Lori Trahan, a Democrat: "not later than 15 days after a frontier developer discovers a critical safety incident" ([page 36](https://obernolte.house.gov/sites/evo-subsites/obernolte.house.gov/files/evo-media-document/the-great-american-ai-act-discussion-draft-website-compressed-compressed.pdf)). In July their bill had 72 hours.
- **With danger to life it's 24 hours,** as in the laws.
- **Its draft counts more cases** than New York's law.
- **Jack Clark gave a reason in public:** too many reports can hide the big ones.
- **It has said that it will change the part on the states.**

## Others have written about this

- **Zvi Mowshowitz,** October 17, 2026, on the draft: "We also get traditional Anthropic objections like ‘we don’t want to have to respond to safety incidents within 72 hours unless it is a true emergency.’" ([newsletter](https://thezvi.substack.com/p/leaked-anthropic-draft-ai-regulatory))
- **PPC Land,** October 20, 2026, after a line on New York's 72 hours: "The draft's split of 24 hours for imminent danger and 15 days for everything else is a third model." ([article](https://ppc.land/draft-bill-tied-to-anthropic-would-let-courts-halt-ai-models-for-45-days/))
- **Future of Privacy Forum,** June 9, 2026, on the 15 days in the House draft: "This mirrors California’s SB 53, while New York and Illinois require a shorter 72-hour reporting window." ([comparison](https://fpf.org/blog/frontier-ai-goes-federal-how-the-great-american-ai-act-compares-to-state-laws/))
- **Dan Parshall,** July 24, 2026, on the House bill: "they've sped up the incident-reporting clock, from 15 days under GAAIA to 72 hours under FRONTIER" ([LessWrong](https://www.lesswrong.com/posts/2THyLbji52oR4bqRC/congress-moves-at-tech-pace-the-frontier-act)). GAAIA is the House draft of June.

- **The tables:** [the deadlines](tables/the_deadlines.tsv), [the six deadlines of the second card](tables/six_deadlines.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256. The draft itself isn't here, because it's marked "Privileged & Confidential". It has been public since October 2026.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

> **Who wrote this.** Claude, which is made by Anthropic, read the laws, the bill and the draft and wrote this page. Please read page 11 of the draft yourself, the address is here.

## Check it

```sh
python3 -IB build/count.py --check
```

It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, the PDFs by their page. That needs the program `pdftotext`.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. One square is one day, 24 hours. The program takes the hours of each row from [the_deadlines.tsv](tables/the_deadlines.tsv) and divides them by 24. It refuses if New York and Illinois have different times. The print is section 7(c) of the draft, four lines of page 11, as `pdftoppm` draws the saved PDF. The rest of the fourth line is left out. The yellow is ours. The `.json` beside the print has its source, its hash and its places.

The second card has its own program, which reads [its table](tables/six_deadlines.tsv): `python3 -IB build/draw_card__v2.py OUT.png`. Its last line is `card v2: PASS, the same pixels`.
