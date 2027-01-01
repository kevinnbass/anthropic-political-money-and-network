# 43 politicians got waves of gifts. Two were asked for on LessWrong.

![43 politicians got waves of gifts. Two were asked for on LessWrong. Above, what was said in public on the forum LessWrong, below, 55 waves of gifts by month, one dot a wave.](CARD.png)

[The second card](CARD__v2.png) ([in words](ALT__v2.txt)) left out two words, "by name". The third card, below, has them. A post of September 24, 2024 passed on a donation page, and the article it links names two of the other 41 (see [LIMITS.md](LIMITS.md)).

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

**The question:** who tells donors at Anthropic and in the AI safety world around it which politicians to give to?

**The test:** we counted the waves of gifts from these people to one federal politician since January 2025. Then we searched all 207,864 public posts and comments on LessWrong, the forum where that world talks, for a request to give to the same politician.

**The answer:** 43 politicians got 55 waves. Money was asked for by name on LessWrong for two of them, Alex Bores in New York and Scott Wiener in California. For the other 41 the search shows no request by name there, and 24 of the 41 weren't even named there before their first wave. An adviser wrote on LessWrong that for most recommendations "we only need to tell a small set of donors".

**A new card with one point only:** [AI donors backed 43 politicians. Their forum asked for two by name](CARD__v3.png). [That card in words](ALT__v3.txt). Draw it again: `python build/bigcard.py build/card_v3.json CARD__v3.png`.

## The picture in words

Above stands what was said in public on LessWrong, by day: blue where somebody asks for money, rust where an adviser says how it works. Below stand the 55 waves by month. One dot is one wave, the number in it is the number of people. Blue dots are the waves to Bores and Wiener, rust dots all others.

| | Waves | Politicians | Dollars | People in a wave |
| --- | ---: | ---: | ---: | --- |
| Asked for on LessWrong | 7 | 2 | $1,270,370 | 8 to 112 |
| Not asked for there | 48 | 41 | $1,571,003 | 4 to 23 |

38 of the 43 are Democrats, five are Republicans: Chuck Grassley, Shelley Moore Capito, Celeste Maloy, Brett Guthrie and Roger Marshall.

## What a wave is

- **Who:** people who list Anthropic, and people of the AI world around it: another AI company, an AI safety group, a grant giver of that field, or the trading firm Jane Street. What counts is the employer on this gift or on another gift of the same person since 2025.
- **How many:** at least three at Anthropic and three others gave $500 or more each to one politician within a week. Waves of two and two stand here only when the week was unusual for that politician. So the smallest wave has four people.
- **To whom:** a politician's campaign, joint fund or own PAC.

[The table](tables/waves.tsv) says for each wave which rule it met and how unusual it was. All 865 gift lines were looked up again in the campaigns' reports: 820 in the 55 waves, 37 in five waves to parties and other PACs, 8 in one wave that is left out (see [the limits](LIMITS.md)).

## What stands out

- **The two public requests drew the two largest waves.** Around the days of the posts 112 people gave to Bores and 64 to Wiener. Both were also the first days of the campaigns.
- **In 2026, 45 of 48 waves went to politicians nobody asked for there by name.**
- **In small races it is nearly everybody.** Celeste Maloy, a Republican in Utah, is one: the campaign booked $37,000 from 12 of these people on June 18, 2026, and its report names 15 people for that day.
- **The advisers say how it works.** Zach Stein-Perlman, March 28, 2026: "usually we have a fundraising target after which we no longer recommend it". Eric Neyman, October 20, 2025, on other chances to give: "most of those opportunities are sensitive".
- **A group stands behind some of the advice.** The blogger Jeff Kaufman [writes](https://www.jefftk.com/p/coming-around-to-political-donations) that Neyman in the fall of 2025 was putting together a group "to identify and rank political donation opportunities". Neyman's new group, Citizens for Safe AI, "advises its members on political giving".
- **Much of the talk is elsewhere.** Politico writes that the AI safety world "does much of its thinking and operating via group chats on the messaging app Signal". The San Francisco Standard names happy hours and conferences in Berkeley.
- **For two of the 41 the press has reported who helped.** [Politico](https://www.yahoo.com/news/politics/articles/ai-doomers-won-2026-100000274.html) writes that Jay Shooster gathered donations for Manny Rutinel, and that Shooster and Neyman organized many of Mallory McMorrow's meetings in San Francisco. For the other 39 it's open who recommended them to people in AI.
- **At least three of the 39 had been recommended to everybody.** The columnist Matthew Yglesias [asked readers in July 2026](https://www.slowboring.com/p/the-midterm-candidates-who-deserve) to give to Mary Peltola and Josh Turek, and in November 2025 to Turek and Rebecca Cooke, all before their waves. The reasons given are winning seats, not AI. Yglesias also wrote of "raising money for Wiener & Bores & Rutinel".

## What was said on LessWrong, day by day

- **July 14, 2024**, Michael Cohn, asks for money: links the donation pages of two Democrats running for the Senate, in Montana and Ohio; not over AI ([address](https://www.lesswrong.com/posts/arRgR2WiLM2eL3vxu/donating-to-help-democrats-win-in-the-2024-elections))
- **September 24, 2024**, Hauke Hillebrandt, asks for money: passes on a columnist's donation page for Democrats, up to $63,700; not over AI, and the post prints no candidate for the House by name ([address](https://www.lesswrong.com/posts/kiCQJmouX8ZD96AAF/how-to-give-effectively-to-us-dems))
- **December 2, 2024**, a LessWrong author, offers advice: talks about political campaigns "privately", for people who plan to give about $25,000 or more ([address](https://www.lesswrong.com/posts/HT6H3h5Htq93aZFCk/a-case-for-donating-to-ai-risk-reduction-including-if-you))
- **October 20, 2025**, Eric Neyman, asks for money: Alex Bores: "My donation suggestion is $7,000" ([address](https://www.lesswrong.com/posts/TbsdA7wG9TvMQYMZj/consider-donating-to-alex-bores-author-of-the-raise-act-1))
- **October 20, 2025**, Eric Neyman, adviser's words: of the other chances to give: "most of those opportunities are sensitive" ([address](https://www.lesswrong.com/posts/TbsdA7wG9TvMQYMZj/consider-donating-to-alex-bores-author-of-the-raise-act-1))
- **October 22, 2025**, Eric Neyman, asks for money: Scott Wiener: "My donation suggestion is $7,000" ([address](https://www.lesswrong.com/posts/n6Rsb2jDpYSfzsbns/consider-donating-to-ai-safety-champion-scott-wiener))
- **October 23, 2025**, Zvi, asks for money: passes on the links for Alex Bores and Scott Wiener ([address](https://www.lesswrong.com/posts/qC3M3x2FwiG2Qm7Jj/ai-139-the-overreach-machines))
- **November 6, 2025**, Eric Neyman, asks for money: "consider donating to Scott Wiener" ([address](https://www.lesswrong.com/posts/prHnjtXAKrPPZt8eB/eric-neyman-s-shortform?commentId=ysJkwbkmv2yEgEq4b))
- **November 27, 2025**, Zvi, asks for money: Alex Bores, said with irony: "It would be a real shame if you donated" ([address](https://www.lesswrong.com/posts/o7gQJyGeeAGKK6bRx/ai-144-thanks-for-the-models))
- **December 17, 2025**, Raemon, a pen name, on how it works: "some waves of effort to coordinate ~hundreds of people to donate to political candidates"; names no organizer and no candidate ([address](https://www.lesswrong.com/posts/2pB3KAuZtkkqvTsKv/a-high-integrity-epistemics-political-coalition?commentId=cHyHtW7LGwhp3ZajT))
- **February 27, 2026**, Kabir Kumar, asks for money: Alex Bores, "the number one place to donate to rn" ([address](https://www.lesswrong.com/posts/zC3Rtrj6RXwEde9h6/ai-157-burn-the-boats?commentId=ZptSDQ99Ewmnyiam3))
- **March 28, 2026**, Zach Stein-Perlman, adviser's words: of most recommendations: "we only need to tell a small set of donors" ([address](https://www.lesswrong.com/posts/8fKcCLbKa3J4PmaZ4/stop-asking-how-good-is-this-to-decide-between-donation?commentId=mB8mTdfemLJES8BGE))
- **March 29, 2026**, Eric Neyman, adviser's words: "For almost all fundraisers, there's a target amount we're trying to hit." ([address](https://www.lesswrong.com/posts/8fKcCLbKa3J4PmaZ4/stop-asking-how-good-is-this-to-decide-between-donation?commentId=Ww4iEJkceGJ8q9aQC))
- **March 30, 2026**, Eric Neyman, asks for money: Alex Bores is the first choice, Scott Wiener the second ([address](https://www.lesswrong.com/posts/8fKcCLbKa3J4PmaZ4/stop-asking-how-good-is-this-to-decide-between-donation?commentId=zD59kGGmPL6RxEY8j))
- **April 27, 2026**, Eric Neyman, asks for money: Alex Bores, $3,500; a form for more recommendations ([address](https://www.lesswrong.com/posts/pjSKdcBjfvjGexr6A/update-on-the-alex-bores-campaign))
- **April 30, 2026**, Zvi, asks for money: passes on the request for Alex Bores ([address](https://www.lesswrong.com/posts/zGyzyJJkTxbhReZP7/ai-166-google-sells-out))
- **May 21, 2026**, Eric Neyman, asks for money: Will Dreher, a candidate for the state House in Washington ([address](https://www.lesswrong.com/posts/prHnjtXAKrPPZt8eB/eric-neyman-s-shortform?commentId=PueG4aFDFkaAGoxoL))
- **June 7, 2026**, Eric Neyman, offers advice: a form for "political donation recommendations" ([address](https://www.lesswrong.com/posts/5CNEgYtqqY44ZNkT7/coming-around-to-political-donations?commentId=bGJ2WLnM2LXEQhtbE))
- **June 18, 2026**, NunoSempere, asks for money: makes the case for Jamie Joyce, a candidate for the House in California ([address](https://www.lesswrong.com/posts/RPsgjBsAbAuRQegjm/nunosempere-s-shortform?commentId=XyrDGDefBuicHqq47))
- **June 25, 2026**, Zach Stein-Perlman, adviser's words: a good candidate will likely get donations, "even in the absence of a public blogpost" ([address](https://www.lesswrong.com/posts/PtavXeTFek2nyDM6r/dynomight-s-shortform?commentId=b45XwX4xnLspt877z))
- **August 12, 2026**, Zvi, asks for money: Ed Case, a member of the House from Hawaii, in jest, over a shipping law; not over AI ([address](https://www.lesswrong.com/posts/iQCNuQXQQakKnidmA/monthly-roundup-45-august-2026))
- **September 3, 2026**, Zvi, a mention: passes on a columnist's words, "raising money for Wiener & Bores & Rutinel"; asks readers for nothing ([address](https://www.lesswrong.com/posts/W4zWCphxQftwum5kc/ai-184-post-post-mortem))
- **December 23, 2026**, Eric Neyman, adviser's words: Neyman's new group, Citizens for Safe AI, "advises its members on political giving" ([address](https://www.lesswrong.com/posts/5Z5TeCBkaxeAa2p3v/for-most-us-ai-safety-donors-i-recommend-political-giving))

The same lines stand in [a table](tables/what_was_said_on_lesswrong.tsv). A request that was repeated in the same days stands once.

## What speaks against a big reading

1. **LessWrong is one place.** The search doesn't cover the Effective Altruism Forum, X and private messages. The [San Francisco Standard](https://sfstandard.com/2026/09/24/ai-safety-movement-campaign-donations/) reports that posts on the Effective Altruism Forum urged members to support Wiener, Bores and Rutinel.
2. **In the big Senate races the waves are a handful among thousands.** Abdul El-Sayed: 8 of 13,114 people named for those days. Mark Kelly: 5 of 2,568. Chris Pappas: 7 of 2,032.
3. **A wave needs no adviser.** Colleagues talk, a politician is in the news, a quarter ends. It's open who recommended the 39 to people in AI, and nothing here says that Neyman, Stein-Perlman or Shooster did.
4. **For eight of the 39 a PAC stands in between.** In August and early September 2026, 43 of the 45 gifts in the waves to Roy Cooper, Mark Kelly, Annie Andrews, Rebecca Cooke, Maxwell Frost, Steven Horsford, Kristen McDonald Rivet and Gabe Vasquez went through one PAC, [Zinc Collective](../anthropics_people_paid_320500_dollars_for_tech_help_for_democrats/), as technology services. Who picked the names isn't on record. It can be that PAC.
5. **Some waves can be chance.** Seven of the 55 aren't unusual for the politician in question, among them the only waves of Pappas and El-Sayed.
6. **Not every wave is about AI.** When 12 of these people gave to Angie Craig, people from animal welfare groups gave in the same days.
7. **It is legal, and it is their own money.** Asking and advising in public or in private is legal, too. An employer line says where a person works, not who paid.

## The 43 politicians

| Politician | Party | Waves | First wave | People in each | Dollars | Money asked for on LessWrong | Posts and comments naming them before the first wave |
| --- | --- | ---: | --- | --- | ---: | --- | ---: |
| Manny Rutinel | D | 4 | January 27, 2025 | 22, 11, 23, 8 | $289,518 | no | 0 |
| Chuck Grassley | R | 1 | July 11, 2025 | 5 | $25,000 | no | 2 |
| Alex Bores | D | 4 | October 19, 2025 | 112, 8, 9, 9 | $768,740 | yes | 4 |
| Scott Wiener | D | 3 | October 21, 2025 | 64, 8, 12 | $501,630 | yes | 48 |
| Tom Perriello | D | 1 | February 23, 2026 | 6 | $33,570 | no | 0 |
| Raja Krishnamoorthi | D | 1 | March 11, 2026 | 8 | $28,000 | no | 5 |
| Zach Wahls | D | 1 | March 20, 2026 | 8 | $28,000 | no | 0 |
| Shelley Moore Capito | R | 1 | April 13, 2026 | 6 | $38,500 | no | 1 |
| Amish Shah | D | 1 | April 29, 2026 | 14 | $46,500 | no | 0 |
| Jon Ossoff | D | 2 | May 15, 2026 | 9, 9 | $177,999 | no | 1 |
| Brad Lander | D | 2 | May 22, 2026 | 9, 7 | $56,000 | no | 1 |
| Mallory McMorrow | D | 1 | June 2, 2026 | 6 | $42,000 | no | 0 |
| Mark Warner | D | 1 | June 4, 2026 | 4 | $16,000 | no | 6 |
| Celeste Maloy | R | 1 | June 18, 2026 | 12 | $37,000 | no | 0 |
| Angie Craig | D | 1 | June 30, 2026 | 12 | $68,500 | no | 0 |
| Eric Chung | D | 1 | July 22, 2026 | 9 | $28,000 | no | 0 |
| Peggy Flanagan | D | 2 | July 30, 2026 | 5, 7 | $42,000 | no | 0 |
| Roy Cooper | D | 1 | August 8, 2026 | 7 | $23,666 | no | 1 |
| Mary Peltola | D | 1 | August 10, 2026 | 5 | $35,000 | no | 0 |
| Daniel Biss | D | 1 | August 14, 2026 | 5 | $17,500 | no | 0 |
| Greg Casar | D | 1 | August 17, 2026 | 12 | $42,000 | no | 7 |
| Brett Guthrie | R | 1 | August 19, 2026 | 4 | $14,000 | no | 1 |
| Patrick Roath | D | 1 | August 25, 2026 | 6 | $31,500 | no | 0 |
| Rebecca Cooke | D | 1 | August 27, 2026 | 6 | $19,500 | no | 0 |
| Maxwell Frost | D | 1 | August 28, 2026 | 6 | $19,500 | no | 0 |
| Kristen McDonald Rivet | D | 1 | August 28, 2026 | 5 | $16,000 | no | 0 |
| Gabe Vasquez | D | 1 | August 28, 2026 | 5 | $16,000 | no | 0 |
| Steven Horsford | D | 2 | August 28, 2026 | 5, 4 | $30,000 | no | 0 |
| Mark Kelly | D | 1 | August 28, 2026 | 5 | $16,000 | no | 5 |
| Adam Schiff | D | 1 | September 1, 2026 | 9 | $31,500 | no | 11 |
| Josh Turek | D | 1 | September 1, 2026 | 8 | $28,000 | no | 1 |
| Troy Jackson | D | 1 | September 1, 2026 | 8 | $28,000 | no | 0 |
| Annie Andrews | D | 1 | September 3, 2026 | 6 | $19,500 | no | 0 |
| Seth Magaziner | D | 1 | September 9, 2026 | 4 | $24,500 | no | 1 |
| Chris Pappas | D | 1 | September 21, 2026 | 7 | $24,500 | no | 0 |
| Cory Booker | D | 1 | October 15, 2026 | 5 | $12,500 | no | 11 |
| Abdul El-Sayed | D | 1 | October 16, 2026 | 8 | $18,250 | no | 3 |
| Jim Clyburn | D | 1 | October 18, 2026 | 8 | $26,500 | no | 0 |
| Ben Ray Luján | D | 1 | October 20, 2026 | 8 | $28,000 | no | 2 |
| Jamie Raskin | D | 1 | October 21, 2026 | 5 | $42,500 | no | 0 |
| Yassamin Ansari | D | 1 | October 21, 2026 | 5 | $17,500 | no | 4 |
| Roger Marshall | R | 1 | October 26, 2026 | 6 | $18,500 | no | 0 |
| Melat Kiros | D | 1 | October 26, 2026 | 4 | $14,000 | no | 0 |

## The tables

- [The 55 waves: days, people, dollars, reports, what LessWrong said](tables/waves.tsv)
- [What was said on LessWrong](tables/what_was_said_on_lesswrong.tsv) · [How much was searched](tables/what_was_searched.tsv)
- [Waves to parties and other PACs](tables/waves_to_parties_and_other_PACs.tsv) · [Waves in state races](tables/waves_in_state_races.tsv), found by another rule and not in the 43
- [What the columns mean](tables/README.txt) · [Sources](sources.tsv)

The reports print the givers' names and addresses. This page doesn't. Neyman, Stein-Perlman, Kaufman and Shooster are named for what they wrote or did in public.

## Pages on some of these politicians

- [Maloy, one day](../money_of_fifteen_people_for_maloy_in_one_day_twelve_from_ai_safety/) · [Greg Casar, one week](../casar_wanted_anthropic_investigated_14_people_maxed_out_in_one_week/) · [Manny Rutinel, one week](../21_people_at_14_employers_gave_manny_rutinel_money_in_one_week/) · [Scott Wiener's first day](../scott_wieners_first_day_by_employer/) · [Jim Clyburn and five others in October 2026](../18_people_sent_234500_dollars_to_six_democratic_names_in_october/)

These pages count by rules of their own, so their numbers can differ from the ones here. Clyburn has 8 people here and nine there: the ninth lists Salesforce, which meets no rule of this page.

## How to check it

Python 3.11 or later with [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up the waves by politician and by asked and not asked, compares the sums with this page and the card, and draws the card again. To check a gift, open the wave's report from the table and look for the days. To check LessWrong, open the addresses above, or search the site for a politician's name.
