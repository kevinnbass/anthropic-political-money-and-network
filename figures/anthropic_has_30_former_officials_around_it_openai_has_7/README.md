# Anthropic has 30 former federal officials around it. OpenAI has 7.

![Anthropic has 30 former federal officials around it. OpenAI has 7: every one of the 37 by name and old post, with the count by department and the count of employees](CARD.png)

**Correction, December 29, 2026:** OpenAI has at least 8, not 7. One of its lobbying firms, Mercury, was missing here. Its lobbying report for July to September 2026 (no. 62cac228-b504-4184-94fd-bffbb3e0cb0e at lda.gov) names two lobbyists for OpenAI, and one of them is a former member of Congress. The card, the title and the tables still have the old count and are being made again.

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

| | Anthropic | OpenAI |
| --- | ---: | ---: |
| Advisers | 16 | 2 |
| Outside lobbyists | 11 | 3 |
| Directors and trustees | 3 | 2 |
| **Around the company, not employees** | **30** | **7** |
| **Employees, at least** | **25** | **30** |

## Reading the card

The two vertical bars use the same scale. Each branch ends beside one name and one federal post. The widest gap is among advisers, 16 at Anthropic and 2 at OpenAI. The [roster with short labels](tables/people.tsv) gives the two source IDs for each row. [Names as printed](tables/printed_names.tsv) links Chris Liddell and Jake Vreeburg to the longer names in the original table.

Of the 37 posts shown, 16 were in the White House group and 9 in defense or intelligence. The [five rows on the card](tables/employer_groups.tsv) combine Energy and Treasury and group the six remaining posts under “All others.” The [employer table](tables/employers.tsv) gives each side and the rule for each category. The next comparison is of employees. We found at least 30 such people among OpenAI’s employees and at least 25 among Anthropic’s. The last panel quotes [Anthropic’s advisory council page](https://www.anthropic.com/national-security-and-public-sector-advisory-council), read December 28, 2026. The yellow emphasis is ours. The [full sentence and dates](tables/evidence.tsv) come from the saved pages and source index.

## One rule for both companies

A federal post qualifies if it was a job in the U.S. executive branch or an independent federal agency, an elected seat in Congress or a command as a general. We exclude congressional staff work alone, internships, other military service, seats on public advisory committees alone, and state and foreign posts.

The outside count covers directors and trustees, publicly identified advisers, and outside lobbyists listed for July through September 2026. A person with several roles appears once. Richard Fontaine is a trustee and also appears on the national security council (S1, S4, S5). Amaryllis Fox Kennedy is an adviser and also appears on Ballard’s report (S1, S9). Thus 11 is the number assigned to Anthropic’s lobbying group. Counting the adviser again would give 12 qualifying outside lobbyists but would count one person twice across groups.

The count of employees includes in-house lobbyists. Both lists are minimum counts from public sources. Working for a company after government is legal. [Limits and unresolved cases](LIMITS.md) explain the dates and uncertainty about employment.

### Which federal post counts

Each person contributes the single post selected in the [outside table](tables/around_the_company.tsv). When that field names more than one institution, the first takes precedence. The script matches the job text, with the cited agency or office supplying the employer where the title alone omits it. For example, Fontaine’s first post is at the National Security Council, followed by State. The White House group includes the president’s and vice president’s offices and both the National Security Council and Council of Economic Advisers. Defense and intelligence includes military commands, CIA, NSA and the Office of the Director of National Intelligence. Each category counts selected posts, so it can understate how many people ever worked there. Carlin’s short label uses the acting post also printed in S38. Both of the cited Justice posts give the same classification.

### What the papers show

The [row checks](tables/paper_checks.tsv) cover all 37 people. Each row cites a federal post and a company role. One paper sometimes documents both. [Sources](sources.tsv) lists addresses, dates and file hashes. The 2025 economic council announcement (S2) includes List, Philipson and Marinescu before the May 9 addition. It does not establish current membership. The 2024 OpenAI page (S39) describes plans to consult John Carlin. The [Daily Beast article via Yahoo](https://www.yahoo.com/news/biden-staffers-powerful-home-keep-222139963.html) (S32) identifies Ben Buchanan as a former presidential AI adviser. On page 1 of the [House disclosure](https://docs.house.gov/meetings/IG/IG00/20260721/119472/HHRG-119-IG00-TTF-BuchananB-20260721.pdf) for July 21, 2026 (S33), Buchanan wrote “I am an outside advisor to Anthropic”.

Tarun Chhabra appears in neither count. The [Senate witness list](build/senate.txt) and Hoover give a policy leadership title. CGCI describes a special adviser. [LIMITS.md](LIMITS.md) links all three accounts.

The [lobbying recount](tables/reports.tsv) uses line 18 of each saved third-quarter LD-2, across all issue sections. Repeated appearances of the same first name, surname and suffix count once. The 14 saved reports contain 42 distinct names for Anthropic and 20 for OpenAI. One more report of OpenAI’s for that quarter, by the firm Mercury, isn’t among these 14: with it, it’s 22 names, counted later on a page of its own. For OpenAI, Akin Gump lists 8, Miller Strategies 4, DLA Piper 2 and the company itself 6. The first three firms account for 14 outside names. The three documented qualifying posts are linked below. Registration forms and earlier reports can establish a past job. They do not add names to the quarterly roster.

## The 30 around Anthropic

| Person | Federal post | Around the company as |
| --- | --- | --- |
| Christopher Liddell | [Deputy White House chief of staff](https://www.anthropic.com/news/chris-liddell-appointed-anthropic-board) | [director or trustee](https://www.anthropic.com/news/chris-liddell-appointed-anthropic-board) |
| Richard Fontaine | [National Security Council and State Department](https://www.anthropic.com/news/national-security-expert-richard-fontaine-appointed-to-anthropic-s-long-term-benefit-trust) | [director or trustee](https://www.anthropic.com/news/christopher-stubbs-joins-long-term-benefit-trust) |
| Ben Bernanke | [Chair of the Federal Reserve](https://www.anthropic.com/news/ben-bernanke) | [director or trustee](https://www.anthropic.com/news/christopher-stubbs-joins-long-term-benefit-trust) |
| Roy Blunt | [U.S. senator](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| David S. Cohen | [Deputy director of the CIA](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Bryan P. Fenton | [Commander, Special Operations Command](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Christopher Fonzone | [General counsel to the Director of National Intelligence](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Amaryllis Fox Kennedy | [Deputy director of national intelligence](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Lisa E. Gordon-Hagerty | [Head of the National Nuclear Security Administration](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Josh Hodges | [Senior director, National Security Council](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Jill M. Hruby | [Head of the National Nuclear Security Administration](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Dave Luber | [Cybersecurity director, National Security Agency](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Austin "Scott" Miller | [Commander of U.S. forces in Afghanistan](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Patrick M. Shanahan | [Acting secretary of defense](https://www.anthropic.com/national-security-and-public-sector-advisory-council) | [adviser](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| John List | [White House Council of Economic Advisers](https://www.anthropic.com/news/introducing-the-anthropic-economic-advisory-council) | [adviser](https://www.anthropic.com/news/introducing-the-anthropic-economic-advisory-council) |
| Tomas J. Philipson | [Acting chairman, White House Council of Economic Advisers](https://www.anthropic.com/news/introducing-the-anthropic-economic-advisory-council) | [adviser](https://www.anthropic.com/news/introducing-the-anthropic-economic-advisory-council) |
| Ioana Marinescu | [Principal economist, Justice Department Antitrust Division](https://kleinmanenergy.upenn.edu/people/ioana-marinescu/) | [adviser](https://www.anthropic.com/news/introducing-the-anthropic-economic-advisory-council) |
| Ben Buchanan | [White House special adviser on AI](https://www.yahoo.com/news/biden-staffers-powerful-home-keep-222139963.html) | [adviser](https://docs.house.gov/meetings/IG/IG00/20260721/119472/HHRG-119-IG00-TTF-BuchananB-20260721.pdf) |
| Michael Hsu | [Acting Comptroller of the Currency](https://occ.gov/about/who-we-are/history/previous-comptrollers/previous-acting-comptrollers/bio-michael-hsu.html) | [adviser](https://osfflondon2026.sched.com/speaker/mhsu2112) |
| Austin Agrella | [Special assistant to the president](https://lda.gov/filings/public/filing/7c921e66-2c9a-4838-afc6-82fc4633c673/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/7c921e66-2c9a-4838-afc6-82fc4633c673/print/) |
| Micah Ketchel | [Special assistant to the president](https://lda.gov/filings/public/filing/62079cf1-23ea-4988-918e-c690b0f61217/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/62079cf1-23ea-4988-918e-c690b0f61217/print/) |
| Carlos Trujillo | [Ambassador to the Organization of American States](https://lda.gov/filings/public/filing/abc974e3-a2b3-41a8-aa82-08e2fae4756c/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/abc974e3-a2b3-41a8-aa82-08e2fae4756c/print/) |
| Caroline Farr | [Senior adviser, Treasury Department](https://lda.gov/filings/public/filing/abc974e3-a2b3-41a8-aa82-08e2fae4756c/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/abc974e3-a2b3-41a8-aa82-08e2fae4756c/print/) |
| Jacobus Vreeburg | [Deputy executive secretary, National Security Council](https://lda.gov/filings/public/filing/172432ea-dba7-488d-a8de-b4744a91d884/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/) |
| Kirk Blalock | [Special assistant to the president](https://lda.gov/filings/public/filing/172432ea-dba7-488d-a8de-b4744a91d884/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/) |
| Kirsten Chadwick | [Special assistant to the president](https://lda.gov/filings/public/filing/172432ea-dba7-488d-a8de-b4744a91d884/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/) |
| Patrick Clifton | [Special assistant to the president](https://lda.gov/filings/public/filing/172432ea-dba7-488d-a8de-b4744a91d884/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/) |
| Lisa Kountoupes | [Deputy assistant to the president](https://lda.gov/filings/public/filing/7b519104-9f74-478d-93ee-b92e8cf0fb89/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/53c96e3d-6604-4e42-91bb-12f51686106c/print/) |
| Leslie Zelenko | [Deputy assistant secretary, Health and Human Services](https://lda.gov/filings/public/filing/2af89927-4a25-4f9b-86d4-d63de40bb85c/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/53c96e3d-6604-4e42-91bb-12f51686106c/print/) |
| Chris Cox | [Deputy assistant to the president](https://lda.gov/filings/public/filing/2797e93c-4d13-4570-aee7-d61488b3023e/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/7b077098-cf19-45e1-a46c-f609c31f41de/print/) |

## The 7 around OpenAI

| Person | Federal post | Around the company as |
| --- | --- | --- |
| Paul Nakasone | [Head of the National Security Agency and Cyber Command](https://openai.com/index/openai-appoints-retired-us-army-general/) | [director or trustee](https://openai.com/index/openai-appoints-retired-us-army-general/) |
| Paul Christiano | [U.S. AI Safety Institute and its successor](https://openai.com/index/paul-christiano-joins-openai-foundation-board/) | [director or trustee](https://openai.com/index/paul-christiano-joins-openai-foundation-board/) |
| Rob Joyce | [Cybersecurity director, National Security Agency](https://www.aspensecurityforum.org/joyce-rob/) | [adviser](https://www.aspensecurityforum.org/joyce-rob/) |
| John Carlin | [Acting deputy attorney general](https://www.paulweiss.com/professionals/partners-and-counsel/john-p-carlin) | [adviser](https://openai.com/index/openai-board-forms-safety-and-security-committee) |
| Ed Pagano | [Deputy assistant to the president](https://lda.gov/filings/public/filing/08ac6b59-7311-48c9-9663-396fac14423e/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/5134c182-7a89-41db-805e-afe6f927adbd/print/) |
| Josh Teitelbaum | [Deputy assistant secretary of commerce](https://lda.gov/filings/public/filing/5134c182-7a89-41db-805e-afe6f927adbd/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/5134c182-7a89-41db-805e-afe6f927adbd/print/) |
| Jonathan Hiler | [Director of legislative affairs, Office of the Vice President](https://lda.gov/filings/public/filing/f821e371-a1ce-48f8-bffb-b34a2c5d94d9/print/) | [outside lobbyist](https://lda.gov/filings/public/filing/dbf3bb9f-f2fe-4d67-b469-1acbb1ab41f4/print/) |

Paul Christiano still held a federal post when OpenAI announced the board seat on September 9, 2026. OpenAI says Christiano stays out of every OpenAI matter in that job, and out of model evaluations. The latest OpenAI mention of John Carlin we found was in 2024. Both are counted. Without Christiano the comparison is 30 to 6.

## The employees

[55 people](tables/employees.tsv), 25 at Anthropic and 30 at OpenAI. Senior people are named there. For the others the table gives the work and the old post. The table withholds 26 names. Seven rows omit one or both addresses to protect those identities. On the global affairs row for Chris Lehane, S73 documents the current title and S74 describes the earlier appointment.

## How to check it

The [outside roster](tables/around_the_company.tsv), [table of employees](tables/employees.tsv) and [source index](sources.tsv) supply the counts and citations. Python 3.11 or later and the two bundled variable fonts are used for rendering.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The check recounts both lists, recomputes the employer table and compares the card and both previews pixel by pixel. With the saved papers in a separate folder, run the commands below, replacing FOLDER with that directory. The check reads the House form (S33) with Poppler’s pdftotext and the Senate excerpt (S108) from build/. The other saved papers use the file names in the index. A passing count checks the stated classification and arithmetic. It cannot establish whether an adviser remains active or on staff.

```sh
python3 -IB build/derive.py --papers FOLDER --write
python3 -IB build/draw_card.py --write
python3 -IB build/count.py --papers FOLDER
```
