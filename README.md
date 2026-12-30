# The optimal constant in a theorem of Kahn and Yu on linear extensions is smaller than 1/e

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.11876](https://hexagonmath.org/2612.11876).

Take a list of tasks and some rules of the form "this one has to be done before that one". Put the tasks into
a random order that obeys all rules, where every such order has the same chance. Suppose that x comes before y
more than half of the time, and y comes before z more than half of the time. How rarely can x come before z?

J. Kahn and Y. Yu proved in 1998 that x comes before z more than 1/4 of the time [1]. How far can the number
1/4 be raised? P. C. Fishburn had shown in 1986 that it cannot be raised to 1/e = 0.36787... [2]. S. H. Chan
and I. Pak ask in a survey for the best possible number, and report that Kahn and Yu wrote that 1/e is "likely
to be the correct value" [3].

The paper in this repository, [paper.tex](paper.tex), shows that the best possible number is smaller. It is at
most (4 sin 10 degrees)^3 = 0.33511... The exact value stays open.

Mathematicians call the list of tasks with its rules a partially ordered set, or poset, and an order that
obeys the rules a linear extension.

## An explicit example

These are 316 tasks with 315 rules. Here u < v means that u has to come before v.

    c1 < c2 < ... < c296               z is c167
    a1 < a2 < ... < a15 < x            and x < c178
    y < b1 < b2 < b3                   and c144 < y

There are 2401624630481930445587569692300 orders that obey the rules. In a random one of them:

| Event | Probability |
| --- | --- |
| x comes before y | 0.500172... |
| y comes before z | 0.500167... |
| x comes before z | 0.367668... |

The last number is smaller than 1/e = 0.367879... The exact fractions are in the paper and in
[poset.json](poset.json), together with the list of the rules.

## The idea

Think of the long chain c1, c2, ... as a clock. The task x has to come before c178, and 15 other tasks have to
come before x. They push x towards its limit, so x usually stands a little before c178. In the same way y
stands a little after c144, but only 3 tasks push it, so its distance from c144 is usually longer. The task z
stands at a fixed place between the two limits.

For larger and larger lists of a similar kind the three places behave like a constant and two random
distances with an exponential distribution. For these the three probabilities have short formulas, and the
sine of 10 degrees comes from the equation 3w - w^3 = 1, which has the solution w = 2 sin 10 degrees. The
paper proves that the lists come as close to these formulas as one likes.

## Check it

    python3 verify.py

This needs Python 3.8 or later, no other packages and about a second. The last line has to be CONFIRMED. The
program counts the orders for the example with two formulas, in whole numbers, without rounding. Before that it
tests the formulas on 84 small lists of the same form, with at most 8 tasks, by going through all orders.

    python3 second_check.py

This takes about a second as well. It shares no code with the first program and counts the orders from the
list of rules in poset.json alone. Then it computes the three probabilities for the lists from the proof, with
up to 28 billion tasks, by numerical integration, and prints them next to their limits.

The bound 0.33511... rests on the proof in the paper, which uses no computation.

## What was known, and what is open

- The bound 1/4 is due to Kahn and Yu [1], and the bound 1/e to Fishburn [2]. Fishburn proves it for a
  version with "at least 1/2" and calls it the best bound known then. Kahn and Yu write that 1/e "seems likely to
  be the correct value".
- After this page had been made public on 25 December 2026, the author was told that bounds better than the one
  given here had been found in September 2026. They are not published.
- Kahn and Yu proved their theorem for random points of arbitrary convex bodies, and there 1/4 is the best
  possible number [4]. For lists of tasks the best possible number is somewhere from 1/4 to 0.33511...
- Floating-point experiments with other models give numbers near 0.315. This is not proved.

How the work was made is stated in the Acknowledgments of the paper.

1. J. Kahn and Y. Yu, [Log-concave functions and poset probabilities](https://doi.org/10.1007/PL00009812),
   *Combinatorica* 18 (1998), 85-99.
2. P. C. Fishburn, [Proportional transitivity in linear extensions of ordered
   sets](https://doi.org/10.1016/0095-8956(86)90027-4), *Journal of Combinatorial Theory, Series B* 41 (1986),
   48-60.
3. S. H. Chan and I. Pak, [Linear extensions of finite posets](https://arxiv.org/abs/2311.02743), *EMS Surveys
   in Mathematical Sciences* (2025), Theorem 13.7 and Question 13.8.
4. K. De Loof, B. De Baets and H. De Meyer, [Cycle-free cuts of mutual rank probability
   relations](https://doi.org/10.14736/kyb-2014-5-0814), *Kybernetika* 50 (2014), 814-837, Section 3.

The paper has the full list of references.

## License and citation

Programs and data: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
