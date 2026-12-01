# Confirm-only check of the v9 money card (three files): what changed from v8

Files checked: ~/Downloads/anthropic-congress-one-card-v9/anthropic-political-money-{tall,tall-short,square}.png, byte-identical to the repository figures at HEAD ff6ac13. Read-only except this folder; scratch in <scratch>/congress/. This is the cards session's work on the two overview cards; the supervising run's pause (research/START-HERE.md, part 1) is noted.

Counts: 9 claims in confirm.tsv. 8 are confirmed and 1 is not.

## Not confirmed

1. **"10 states searchable in full by employer" (all three files): the word "in full" is not supported.** The count of 10 is right by the stated rule (50%), and every verdict holds. But in Pennsylvania and West Virginia about a quarter of the itemized individual lines of $200 or more since 2025 have no employer or occupation: WV is 72.9-75.3% filled, and PA 61.7-94.9% depending on which lines are counted (the table says 75.8%). "In full" reads as nothing missed. Suggested wording: "10 states read whole, employer on at least 75% of lines", or "10 states searchable by employer".

## Confirmed

- **Cervantes and the total:** Cervantes is counted once. The company has 109 new lines, $452,462.77. The grand total, recomputed independently, is **$76,762,399.07**, and all seven parts match. The split rule joined only the Cervantes group, and its near-misses were rightly not joined.
- **Fill rates:**
  - IL 24.3% reproduced exactly (21.0% if its superseded lines are left out); in part either way.
  - ND 19.5%.
  - GA 99.4-99.8%.
  - PA and WV above 50%.
  - The rule is stated fairly in METHOD, with each state's rate.
- **Counted-rule sentence:** the three files name the same set, and it is the giver table's set (124 people; candidates only Wiener and El-Sayed).
- **Not-counted line:** true for all 35, the returned gifts included.
- **Georgia note:** $16,600 is true and placed under the company in all three files. The Sam for Georgia pairing evidence holds ($3,300 less $122.33 on the same day).
- **Repository docs:** the README timeline line is fixed. METHOD's "no line counted from both" now holds. Nothing in README, METHOD or CHANGES is false about v9.
- **Nothing else changed from v8:** the text diff shows only the four intended changes. Nothing is cut off or crowded, and the three files agree.
- **Checks run:** the repository's `build.py --check` on a clean clone of HEAD ff6ac13 printed "PASS 79 FAIL 0 (controls caught 79 of 79) … CHECK PASSED". `donor_full.py --check` reported 0 problems.

ready to publish: no (1)

audit: complete
