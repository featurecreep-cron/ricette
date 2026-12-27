# 1. Business goals
> What the product is to achieve: a few short goals everyone involved can agree on, each with its advantage and the metric that shows it is reached. For the owner, and anyone deciding whether something belongs in the product. (req42 1, Business Goals)

The goals decide what is worked on next; the principles decide how it is done. Work is chosen in this order:
1. A fault that loses a household's data, or shows it to another household, comes before every goal.
2. Any other confirmed security fault comes next, within the 14 days G3 allows.
3. After that, work goes to the highest goal whose count it would change. Where it would hardly change that count, a large gain on a lower goal goes first.
4. A request that changes no count waits, however many people ask for it. Any new feature meets the last count of G3, so that count alone is no reason to choose one.

The project does not pursue:
- growth paid for with advertising;
- income from showing advertising, or from passing on what households keep in ricette;
- custom from restaurants or commercial kitchens;
- an audience for recipes made public.

## G1. Households the project does not know use ricette
Advantage: ricette spreads by word of mouth. Each household that uses it is how the next one hears of it, and shows the project what to build.

Metric: by 31 December 2027, 20 such households have told the project how they use ricette, twice and at least a month apart.
- The project keeps one public discussion open for this and asks in it at every release. The count is taken there and in the issues.
- A fault report counts only if it also says what the household planned, cooked or shopped for with ricette.
- Two members of one household count as one household.
- A household is one the project does not know when nobody who works on ricette invited it or knew it before.

## G2. Households that start with ricette stay
Advantage: a household that leaves takes with it the work of winning it, and tells others why.

Metric: by 30 June 2028, at least 6 in 10 of the households counted for G1 say that they planned, cooked or shopped with ricette in the past week. Each is asked six months after it first wrote. One that does not answer within two weeks counts as gone. With fewer than 10 households to ask, the goal is not reached.

## G3. One maintainer can keep ricette safe and still move it forward
Advantage: once upkeep fills the maintainer's time, nothing else on this page can be reached.

Metric: all three of these hold over the twelve months to 31 December 2027, or since the first release if that is shorter. With no release by then, the goal is not reached. They are counted from the releases, the issue tracker and the security reports made in private.
- Every release upgraded a test installation from the release before it, with nothing done by hand but replacing the version and starting it.
- Every confirmed security fault was fixed in a release within 14 days of being reported. This needs no second person, because the maintainer can make a release from anywhere.
- No three months passed without a release that lets a person do something new.
