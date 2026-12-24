"""Checks the explicit poset R of the paper with 316 elements, in whole numbers, without rounding.

    python3 verify.py        (Python 3.8 or later, no other packages; the last line has to be CONFIRMED)

A linear extension of a poset is a way to put its elements in a row so that all its relations are obeyed. In a random one, chosen
with equal chances, let P(u<v) be the probability that u stands before v. The paper claims that in R

    P(x<y) > 1/2,   P(y<z) > 1/2,   but   P(x<z) < 1/e.

R consists of a long chain c1 < c2 < ... < c296 with z = c167, a chain a1 < ... < a15 < x with x < c178, and a chain
y < b1 < b2 < b3 with c144 < y.

What the program does:
 1. It counts the linear extensions with the formulas (4.2) and (4.3) of the paper.
 2. It compares these formulas with a count over all permutations, for all posets of the same form with at most 8 elements.
 3. It checks that the file poset.json lists exactly the relations of R, and that the counts are those of the theorem.
 4. It tests the numbers of Section 2 of the paper with fractions.
"""
import json
import os
from fractions import Fraction
from itertools import permutations, product
from math import comb, factorial

HALF = Fraction(1, 2)


def one_over_e():
    """Two fractions with low < 1/e < high: partial sums of 1 - 1 + 1/2 - 1/6 + ... are too large and too small in turn."""
    low = sum(Fraction((-1) ** i, factorial(i)) for i in range(20))      # the last term is negative
    return low, low + Fraction(1, factorial(20))


class Shape:
    """A long chain of N elements, z = its element number zz. A chain of k elements below x, and x < element number tt.
    A chain of l elements above y, and element number ss < y. Elements of the long chain are numbered from 1."""

    def __init__(self, N, ss, zz, tt, k, l):
        self.N, self.ss, self.zz, self.tt, self.k, self.l = N, ss, zz, tt, k, l
        self.n = N + k + l + 2

    def x_first(self, i, j):
        """Number of linear extensions with x before y, i elements of the long chain before x and j before y (4.2)."""
        return comb(i + self.k, self.k) * comb(self.N - j + self.l, self.l)

    def y_first(self, i, j):
        """The same with y before x (4.3): g elements of the first light chain are before y, h of the second one before x."""
        total = 0
        for g in range(self.k + 1):
            for h in range(self.l + 1):
                between = factorial(i - j + self.k - g + h) // (factorial(i - j) * factorial(self.k - g) * factorial(h))
                total += comb(j + g, g) * between * comb(self.N - i + self.l - h, self.l - h)
        return total

    def counts(self):
        """All linear extensions, those with x before y, y before z, x before z."""
        total = xy = yz = xz = 0
        for i in range(self.tt):                       # x stands before element number tt
            for j in range(self.ss, self.N + 1):       # y stands after element number ss
                a = self.x_first(i, j) if i <= j else 0
                b = self.y_first(i, j) if j <= i else 0
                total += a + b
                xy += a
                if j < self.zz:
                    yz += a + b
                if i < self.zz:
                    xz += a + b
        return total, xy, yz, xz

    def relations(self):
        """The covering relations as pairs of names (smaller, larger)."""
        long = ["c%d" % i for i in range(1, self.N + 1)]
        under = ["a%d" % i for i in range(1, self.k + 1)] + ["x"]
        over = ["y"] + ["b%d" % i for i in range(1, self.l + 1)]
        rel = [(chain[i], chain[i + 1]) for chain in (long, under, over) for i in range(len(chain) - 1)]
        return rel + [("x", "c%d" % self.tt), ("c%d" % self.ss, "y")]


def count_permutations(shape):
    """The four counts of a small poset, from the definition: try every order of the elements."""
    rel = shape.relations()
    names = sorted({v for r in rel for v in r})
    assert len(names) == shape.n
    number = {v: i for i, v in enumerate(names)}
    pairs = [(number[u], number[v]) for u, v in rel]
    x, y, z = number["x"], number["y"], number["c%d" % shape.zz]
    total = xy = yz = xz = 0
    for place in permutations(range(shape.n)):
        if all(place[u] < place[v] for u, v in pairs):
            total += 1
            xy += place[x] < place[y]
            yz += place[y] < place[z]
            xz += place[x] < place[z]
    return total, xy, yz, xz


def test_formulas():
    """All shapes with ss < zz < tt and n <= 8 elements: M0, M1, M2, M3 are the numbers of elements in the gaps of the long chain."""
    done = 0
    for M0, M1, M2, M3, k, l in product(range(4), repeat=6):
        if M0 + M1 + M2 + M3 + k + l <= 3:
            shape = Shape(M0 + M1 + M2 + M3 + 3, M0 + 1, M0 + M1 + 2, M0 + M1 + M2 + 3, k, l)
            assert shape.counts() == count_permutations(shape), "the formulas are wrong for %s" % ((M0, M1, M2, M3, k, l),)
            done += 1
    print("formulas (4.2) and (4.3): right for all %d posets of this form with at most 8 elements" % done)


def test_theorem():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poset.json")) as file:
        data = json.load(file)
    shape = Shape(296, 144, 167, 178, 15, 3)
    assert shape.n == data["elements"] == 316
    listed = [tuple(r) for r in data["relations"]]
    assert len(listed) == len(set(listed)) == 315
    assert set(listed) == set(shape.relations())
    assert (data["x"], data["y"], data["z"]) == ("x", "y", "c167")
    total, xy, yz, xz = shape.counts()
    assert total == int(data["linear_extensions"]) == 2401624630481930445587569692300
    result = [Fraction(xy, total), Fraction(yz, total), Fraction(xz, total)]
    assert result == [Fraction(data[key]) for key in ("P(x<y)", "P(y<z)", "P(x<z)")]
    assert result == [Fraction(4155859852242564280697069, 8308854812699555934693575),
                      Fraction(5293076382526, 10582601503175),
                      Fraction(15888484195835828531151723, 43214118407232216744715604)]
    low, high = one_over_e()
    print("the poset R has %d elements and %d linear extensions" % (shape.n, total))
    for name, p in zip(("P(x<y)", "P(y<z)", "P(x<z)"), result):
        print("  %s = %s = %.12f" % (name, p, p))
    print("  1/e    = %.12f" % low)
    assert result[0] > HALF and result[1] > HALF
    assert result[2] < Fraction(36787, 100000) < low < high
    print("P(x<y) > 1/2, P(y<z) > 1/2 and P(x<z) < 0.36787 < 1/e")


def test_model():
    """Section 2: phi(w) = (3w - w^3)/2 passes 1/2 between two fractions w1 < w2, so (2 w1)^3 < (4 sin 10 degrees)^3 < (2 w2)^3."""
    def phi(w):
        return (3 * w - w ** 3) / 2
    w1, w2 = Fraction(3472963, 10 ** 7), Fraction(3472964, 10 ** 7)
    assert phi(w1) < HALF < phi(w2)
    bound1, bound2 = (2 * w1) ** 3, (2 * w2) ** 3
    assert Fraction(33511, 10 ** 5) < bound1 < bound2 < Fraction(33512, 10 ** 5)
    alpha, beta = Fraction(7, 10), Fraction(499, 1000)
    assert phi(alpha * beta) > HALF and 1 - beta > HALF and alpha ** 3 < one_over_e()[0]
    print("Section 2: 2 sin 10 degrees is between %s and %s, and the bound is between %.7f and %.7f"
          % (float(w1), float(w2), bound1, bound2))
    print("  example: alpha = 7/10, beta = 499/1000 gives %.5f, %.3f and %.3f" % (phi(alpha * beta), 1 - beta, alpha ** 3))


if __name__ == "__main__":
    test_formulas()
    test_theorem()
    test_model()
    print("CONFIRMED")
