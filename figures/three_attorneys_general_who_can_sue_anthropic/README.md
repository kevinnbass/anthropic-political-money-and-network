# Anthropic says it helped pass three AI safety laws. Each of them names one person who can sue the company for breaking the safety rules, the state's attorney general. All three got campaign money from people at Anthropic in 2026

![Three rows. Rob Bonta, California, $58,800 from three researchers at Anthropic, and the law: brought only by the Attorney General. Letitia James, New York, $32,000 from four people at Anthropic, and the law: The attorney general may bring a civil action. Kwame Raoul, Illinois, $56,100, of it $14,600 from Anthropic itself, and the law: brought exclusively by the Attorney General. Accident reports go to another office in California and New York and to the attorney general, too, in Illinois](CARD.png)

The three states are California, New York and Illinois. In its [report for 2026](https://assets.claude.com/a9ceec76a54d28d27affffcdab6faf7c142cd587.pdf) Anthropic writes: "In 2025 and 2026, we worked with lawmakers to strengthen and pass California's SB 53, New York's RAISE Act, and Illinois's SB 315." The page has the sentence of each law that says who can sue, every gift with its day and its line in the state's file, and who gets to hear about an accident: in California and New York that report goes to another office and not to the attorney general, and in all three states it is kept from public records requests.

**The states' files show who gave what and when, not that the money had to do with a decision.** Gifts of employees are their own gifts and not the company's. What speaks against a big reading comes [right after the table of the money](#what-speaks-against-a-big-reading).

- **The tables:** [every gift](tables/gifts.tsv), [the three laws](tables/the_three_laws.tsv), [every quotation](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What this page does not show:** [LIMITS.md](LIMITS.md).

**Who read it.** The three laws, the gifts and this page were read and counted by Claude, which is made by Anthropic, the company in question. So please open the laws yourself: [California](https://california.public.law/codes/business_and_professions_code_section_22757.15), [New York](https://newyork.public.law/laws/n.y._general_business_law_section_1427), [Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf). The sentence to look for stands under [Who can sue](#who-can-sue).

## The money

| Attorney general | From people at Anthropic, 2026 | From the company | Days |
|---|---:|---:|---|
| Rob Bonta, California | $61,300 (4 people) | $9,800 came and went back | May 24 to October 21 |
| Letitia James, New York | $32,000 (4 people) | nothing found | October 10 to October 15 |
| Kwame Raoul, Illinois | $41,500 (3 people) | $14,600 | July 22 to October 20 |

Three of the four people who gave to Rob Bonta gave $58,800 of it, Steven Bills, William Saunders and Jan Leike, $19,600 each. That is the most the law allows ([the state's table](https://www.fppc.ca.gov/learn/campaign-rules/state-contribution-limits.html)). Together with the company Kwame Raoul got $56,100. The gifts to Letitia James all came within six days.

**One person gave to all three:** William Saunders, an AI researcher at Anthropic, $19,600 to Rob Bonta in May, $9,000 to Letitia James and $16,500 to Kwame Raoul in October, $45,100 together. Jan Leike gave to two of them, and so did Steven Bills.

**Nobody who gave to these three campaigns lists OpenAI** as an employer, and OpenAI itself isn't in the three files. California was searched since July 2025, New York since January 2023, Illinois over the whole file.

## What speaks against a big reading

- **It's a small part of the whole.** Rob Bonta's campaign took in $2,315,257 since July 2025, and Letitia James' got $10,827,181 in gifts since January 2023, before $797,470 of refunds. For Kwame Raoul it's more: of all the people by name who gave to that campaign in 2026, the two biggest givers are Daniel Ziegler with $22,500 and William Saunders with $16,500, both researchers at Anthropic ([all nine people with $7,300 and more](tables/people_to_raoul_2026.tsv)). Unions, firms and other committees gave far more.
- **One answer is on record.** A spokesman for Kwame Raoul's campaign told the [Chicago Sun-Times](https://chicago.suntimes.com/the-watchdogs/2026/12/11/anthropic-artificial-intelligence-claude-illinois-legislators-don-harmon-chris-welch-kwame-raoul-campaign-contributions-regulation): "Our campaign did not solicit those contributions and we do not believe they constitute a conflict of interest with the office"
- **Letitia James has built a unit to enforce New York's law.** Her office wrote on [November 17, 2026](https://ag.ny.gov/press-release/2026/attorney-general-james-announces-creation-ai-safety-standards-enforcement-and): "The ASSET Unit will lead OAG's enforcement of the RAISE Act and other AI safety laws"
- **The money is public.** The three states print every gift, and that's where it's from.
- **The company's own check to Rob Bonta came back,** $9,800, after 17 days.

## Who can sue

| State | The law's own words |
|---|---|
| California, [section 22757.15(b)](https://california.public.law/codes/business_and_professions_code_section_22757.15) | "A civil penalty described in this section shall be recovered in a civil action brought only by the Attorney General." |
| New York, [section 1427](https://newyork.public.law/laws/n.y._general_business_law_section_1427) | "The attorney general may bring a civil action to recover a civil penalty", and: "Nothing in this article shall be construed to establish, authorize or create a private right of action associated with violations of this article." |
| Illinois, [Public Act 104-0538](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf), Section 25 | "A civil penalty described in this Section shall be recovered in a civil action brought exclusively by the Attorney General.", and: "Nothing in this Act shall be construed to establish a private right of action associated with violations of this Act." |

California's law is in force since January 1, 2026. New York's and Illinois' begin on January 1, 2027.

## Who hears about an accident

A company has to report four kinds of what the laws call a critical safety incident, and the list is nearly the same in all three. Two of them, in the words of [California's law](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/texts_of_the_bills/CA-SB53-2025-CHP.txt):

> Loss of control of a frontier model causing death or bodily injury.

> A frontier model that uses deceptive techniques against the frontier developer to subvert the controls or monitoring of its frontier developer outside of the context of an evaluation designed to elicit this behavior and in a manner that demonstrates materially increased catastrophic risk.

| State | Who gets the report | How fast | Kept from records requests | The first summary without names |
|---|---|---|---|---|
| California | the Office of Emergency Services | 15 days | yes | from January 1, 2027 |
| New York | a new office in the Department of Financial Services | 72 hours | yes | from January 1, 2028 |
| Illinois | the state's emergency agency and the attorney general | 72 hours | yes | by January 1, 2029 |

**If somebody's life is in danger, it goes faster.** In all three states the company then has 24 hours to tell an authority that fits, police and public safety agencies included. In California's words: "If a frontier developer discovers that a critical safety incident poses an imminent risk of death or serious physical injury, the frontier developer shall disclose that incident within 24 hours to an authority, including any law enforcement agency or public safety agency with jurisdiction, that is appropriate based on the nature of that incident and as required by law."

**In California and New York the report goes to an office that is not the attorney general's,** and nobody has to tell the attorney general. In [California](https://california.public.law/codes/business_and_professions_code_section_22757.13) "The Attorney General or the Office of Emergency Services may transmit reports of critical safety incidents", and no line of the law that we found says that this office has to tell the attorney general. An employee who works on such risks may go there directly, and the law protects that ([section 1107.1 of the Labor Code, in the same bill](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/texts_of_the_bills/CA-SB53-2025-CHP.txt)). In [New York](https://newyork.public.law/laws/n.y._general_business_law_section_1422) "The office shall consider transmitting such reports or summaries to the office of the attorney general, as appropriate." In [Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf) the company reports to "the Agency and the Attorney General within 72 hours of the frontier developer learning facts sufficient to establish a reasonable belief that a critical safety incident has occurred".

The words that keep the reports closed: in [California](https://california.public.law/codes/business_and_professions_code_section_22757.13) they "are exempt from the California Public Records Act", in [New York](https://newyork.public.law/laws/n.y._general_business_law_section_1422) they "are exempt from disclosure under article six of the public officers law.", and [Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf) writes: "The following records are exempt from disclosure under the Freedom of Information Act: (1) any report of a critical safety incident submitted to the Agency or the Attorney General;"

California gives a [reason](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/texts_of_the_bills/CA-SB53-2025-CHP.txt): "Information in critical safety incident reports, assessments of risks from internal use, and reports from covered employees may contain information that could threaten public safety or compromise the response to an incident if disclosed to the public."

What the public gets is a summary: in California "a report with anonymized and aggregated information about critical safety incidents", in New York "anonymized and aggregated information about critical safety incidents that have been reviewed by the office since the preceding report", in Illinois "anonymized and aggregated information about critical safety incidents that have been reviewed by the Agency or the Attorney General since the preceding report".

## Check it

```sh
python3 -IB build/count.py --check
```

It adds up the gifts, holds every sum and every quotation of this page against the tables, and its last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The card has three bars and three prints, their numbers and words are in [a table of their own](tables/the_card.tsv). The bars are on one scale, $58,800 are the longest one. The prints are the sentences of the three laws that name who can sue: [California](https://california.public.law/codes/business_and_professions_code_section_22757.15) and [New York](https://newyork.public.law/laws/n.y._general_business_law_section_1427) as the pages show them in a narrow window, New York's first two lines, its sentence goes on, and [Illinois](https://github.com/kevinnbass/nvidia-doj-letter-network/blob/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills/pages/illinois/public_act_104-0538.pdf) from page 22 of the act. The yellow is ours. Address and hash are in the `.json` beside each cut.
