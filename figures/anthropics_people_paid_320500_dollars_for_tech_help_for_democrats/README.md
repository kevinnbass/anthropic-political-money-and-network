# Anthropic’s people paid $320,500 for tech help for Democrats.

![Nine rows, one for each Democrat, with one lettered dot for each gift. Roy Cooper and James Talarico have the same 12 dots, August 7 to 17, 2026. Mark Kelly, Annie Andrews, Rebecca Cooke, Maxwell Frost, Steven Horsford, Kristen McDonald Rivet and Gabe Vasquez have the same nine dots, August 28 to September 19. Below: of 95 givers named in the PAC’s reports since January 2025, only these nine gave to all seven. The PAC’s reports book the money as technology services.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Zinc Collective is a Democratic group from West Hollywood. It says that its talent helps ["deliver persistent Democratic majorities"](https://www.zinccollective.com). Its program DigiDems puts ["social & digital communications experts directly onto campaigns"](https://www.zinccollective.com/our-work). Until May 2026 its PAC was called DigiDems PAC. [Allen Blue](https://www.zinccollective.com/our-team) is the group’s co-founder and chairman, and [a co-founder of LinkedIn](https://www.influencewatch.org/organization/zinc-collective/).

Before August 7, 2026 the PAC’s reports, read from January 2025 on, show no gift from anybody who lists Anthropic. By September 29 there were 77, from 11 people, $360,500 together. Most of these gifts carry the name of a candidate or a party committee, and the PAC booked the same sums as payments to DigiDems LLC for "Technology Services". **[$320,500 was booked that way with gifts from Anthropic’s people.](tables/technology_services_paid_with_gifts_from_Anthropics_people.tsv)** $171,500 of it went to the nine candidates below, $49,000 to Chris Pappas, Manny Rutinel and Jon Ossoff, and $100,000 to three party committees.

The PAC’s reports print the same address for DigiDems LLC as for the PAC itself.

**Nothing here says who picked the names. It can be the PAC, and it can be Oath.**

## Oath

The same reports name a second service. Since July 24, 2026 the PAC has paid Oath.Vote, each time for a ["Credit Card Processing Fee"](tables/oath_in_the_reports.tsv). Oath is "a political advising platform that empowers Democratic donors to maximize their impact" ([Higher Ground Labs](https://highergroundlabs.com/meet-oath/)). It ["recommends the best candidates to support at any given time"](https://grassrootsconnector.substack.com/p/take-the-oath).

On four days the fee fits gifts of our 15 people to the PAC itself, at 3.7 percent and one cent a gift:

| Day of the fee, 2026 | Fee | It fits |
| --- | ---: | --- |
| August 7 | $185.01 | $5,000 from A |
| August 17 | $370.02 | $5,000 each from K and L |
| September 25 | $185.01 | $5,000 from M |
| October 2 | $74.01 | $2,000 from O |

The fees fit only gifts to the PAC itself. No such fee in these reports fits the gifts marked for candidates. The largest one, $1,449.36 on August 13, doesn’t come out for the gifts of those days. So these reports don’t show that the two lists came through Oath.

## The two lists, as the reports print them

| | List 1 | List 2 |
| --- | --- | --- |
| Names | Roy Cooper, James Talarico | Mark Kelly, Annie Andrews, Rebecca Cooke, Maxwell Frost, Steven Horsford, Kristen McDonald Rivet, Gabe Vasquez |
| Days, 2026 | August 7 to 17 | August 28 to September 19 |
| People | 12 | 9 |
| They list Anthropic | 7 | 5 |
| For each name | $41,167 | $30,000 |
| Together | $82,333 | $210,000 |

[Every gift by day](tables/the_two_lists.tsv), the givers by letter and without names. Each of the 12 gave the same sum to both names of list 1. Each of the nine gave the same sum to all seven names of list 2, on one day, and that day to no other candidate through this PAC. One of them added the party’s House campaign committee. Two of the nine gave to others that day in another way: on September 3 A gave $3,500 each to Adam Schiff, Josh Turek and Troy Jackson through ActBlue, and on September 11 N gave to the same three and to Peggy Flanagan. Six people stand on both lists.

The employers, as printed: Anthropic for eight of the 15. Adobe, Google, Jane Street Capital, OpenAI, Rethink Priorities and Trajectory Labs stand for one person each. One lists no job.

## Everybody else

The reports since January 2025, under the PAC’s two names, [name 95 givers](tables/how_many_of_the_seven_names.tsv).

| How many of the seven names | People |
| --- | ---: |
| all seven | 9 |
| four | 2 |
| three | 0 |
| two | 3 |
| one | 5 |
| none | 76 |

**Nobody else whom the reports name gave to Cooper, Talarico, Kelly, Andrews or Frost through this PAC,** from January 2025 to November 23, 2026.

Kelly wasn’t on the ballot in 2026. The PAC’s reports [book the gifts for the primary of 2028](tables/the_two_lists.tsv).

The other gifts of the 15 follow the same calendar. Three gave to Manny Rutinel between August 17 and 20, five to Jon Ossoff between September 18 and 20. [All their gifts through this PAC](tables/every_gift_of_the_15.tsv).

## What speaks against a big reading

1. **The PAC or Oath may have picked the names.** The PAC’s group says that it works "closely with Democratic Party leadership and operatives to identify key races". A donor who is asked to help seven campaigns gives to seven campaigns.
2. **Other donors marked lists, too,** two of them 55 names each.
3. **[$3,500 is the most that one person may give a candidate for one election.](https://www.fec.gov/help-candidates-and-committees/candidate-taking-receipts/contribution-limits/)** So the sums look alike.
4. **People who work together talk to each other.** That needs no organizer.
5. **The first list isn’t closed.** On the same days six of the 12 also gave to Chris Pappas in New Hampshire, and four of them to a party committee.
6. **It is their own money,** and such gifts are legal.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The [27 reports](tables/the_reports.tsv) hold names and home addresses and aren’t copied here. Success ends with `count: PASS`. [Addresses, dates and file hashes](sources.tsv).
