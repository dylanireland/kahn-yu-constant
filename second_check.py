"""Second check, with no code from verify.py.

    python3 second_check.py        (Python 3.8 or later, no other packages; the last line has to be CONFIRMED)

Part 1 reads the relations of the poset R from poset.json and knows nothing else about it. It builds all order ideals, which are the
sets that contain with every element all smaller ones. A linear extension is a way to add the elements one at a time so that the set
is always an order ideal. The number of linear extensions in which u comes before v is the sum over the order ideals without u and v
to which u can be added next: (ways to reach the ideal) times (ways to finish after u is added). All numbers are whole numbers.

Part 2 is an illustration of Section 3 of the paper in floating-point numbers. It computes the three probabilities for posets that
are disjoint unions of T(k,r,s), of an upside-down T(k,r,s) and of U_N by numerical integration over the heights. For small sizes it
compares them with the count of Part 1, and for the posets P_K with growing K with the limits in Proposition 3.2.
"""
import json
import math
import pathlib


# ---- Part 1

def count(relations, questions):
    """Number of linear extensions, number of order ideals, and for each pair (u, v) in questions the number with u before v."""
    names = []
    for pair in relations:
        for name in pair:
            if name not in names:
                names.append(name)
    bit = {name: 1 << i for i, name in enumerate(names)}
    needs = {name: 0 for name in names}
    for small, large in relations:
        needs[large] |= bit[small]
    full = sum(bit.values())

    level = {0: 1}                          # order ideal -> number of ways to reach it
    reach, moves = {0: 1}, {}
    while level:
        following = {}
        for ideal, ways in level.items():
            moves[ideal] = [v for v in names if not ideal & bit[v] and needs[v] & ideal == needs[v]]
            for v in moves[ideal]:
                following[ideal | bit[v]] = following.get(ideal | bit[v], 0) + ways
        reach.update(following)
        level = following
    finish = {full: 1}                      # order ideal -> number of ways to complete it
    for ideal in sorted(reach, key=lambda s: -bin(s).count("1")):
        if ideal != full:
            finish[ideal] = sum(finish[ideal | bit[v]] for v in moves[ideal])
    assert finish[0] == reach[full]
    answers = []
    for u, v in questions:
        answers.append(sum(ways * finish[ideal | bit[u]] for ideal, ways in reach.items()
                           if u in moves[ideal] and not ideal & bit[v]))
    return finish[0], len(reach), answers


def part1():
    data = json.loads((pathlib.Path(__file__).resolve().parent / "poset.json").read_text())
    x, y, z = data["x"], data["y"], data["z"]
    total, ideals, (xy, yz, xz) = count(data["relations"], [(x, y), (y, z), (x, z)])
    print("R: %d relations, %d order ideals, %d linear extensions" % (len(data["relations"]), ideals, total))
    assert str(total) == data["linear_extensions"]
    for key, c in (("P(x<y)", xy), ("P(y<z)", yz), ("P(x<z)", xz)):
        top, bottom = map(int, data[key].split("/"))
        assert c * bottom == top * total and math.gcd(top, bottom) == 1
        print("  %s = %d/%d, digits 0.%012d..." % (key, top, bottom, 10 ** 12 * c // total))
    assert 2 * xy > total and 2 * yz > total
    # e < 2.71829 because e < 1 + 1 + 1/2! + ... + 1/9! + 1/(9! * 9); so 1/e > 100000/271829
    f = math.factorial
    assert 100000 * (9 * sum(f(9) // f(i) for i in range(10)) + 1) < 271829 * 9 * f(9)
    assert xz * 271829 < 100000 * total
    print("  2 P(x<y) > 1, 2 P(y<z) > 1, and P(x<z) < 1/2.71829 < 1/e")


# ---- Part 2

def height_x(k, r, s, nodes):
    """Distribution function of the height of x in T(k,r,s) at the nodes. The height of t has the density t^(k+s+1) (1-t)^r."""
    cells = len(nodes) - 1
    middle = [(nodes[i] + nodes[i + 1]) / 2 for i in range(cells)]
    p, q = k + s + 1, r
    top = p / (p + q) if q else 1 - 1e-12
    weight = [math.exp(p * math.log(m / top) + (q * math.log((1 - m) / (1 - top)) if q else 0)) for m in middle]
    scale = sum(weight)
    result, above, tail = [0.0] * (cells + 1), 0.0, 0.0
    for i in range(cells, -1, -1):          # tail = integral over t above node i of density times (node / t)^(k+1)
        if i < cells:
            w = weight[i] / scale
            above += w
            tail = tail * (nodes[i] / nodes[i + 1]) ** (k + 1) + w * (nodes[i] / middle[i]) ** (k + 1)
        result[i] = 1 - above + tail
    return result


def height_z(N, nodes):
    cells = len(nodes) - 1
    middle = [(nodes[i] + nodes[i + 1]) / 2 for i in range(cells)]
    weight = [math.exp(N * math.log(4 * m * (1 - m))) for m in middle]
    scale, result, below = sum(weight), [0.0], 0.0
    for w in weight:
        below += w / scale
        result.append(below)
    return result


def less(F, G):
    """P(V < W) for independent V, W with distribution functions F, G at the same nodes."""
    return sum((G[i + 1] - G[i]) * (F[i] + F[i + 1]) / 2 for i in range(len(F) - 1)) + (1 - G[-1]) + G[0] * F[0]


def three(first, second, N, nodes):
    """The three probabilities in the disjoint union of T(first) with x, of the upside-down T(second) with y, and of U_N with z."""
    Fx = height_x(*first, nodes)
    Fy = [1 - w for w in reversed(height_x(*second, nodes))]        # the nodes are symmetric about 1/2
    Fz = height_z(N, nodes)
    return less(Fx, Fy), less(Fy, Fz), less(Fx, Fz)


def union(first, second, N):
    """Relations of this disjoint union. Elements below or above another one are drawn as chains, which changes all counts by the same factor."""
    rel = []

    def chain(*names):
        rel.extend(zip(names, names[1:]))
    k, r, s = first
    chain(*["p%d" % i for i in range(k)], "x", "t", *["q%d" % i for i in range(r)])
    chain(*["o%d" % i for i in range(s)], "t")
    k, r, s = second
    chain(*["P%d" % i for i in range(r)], "T", "y", *["Q%d" % i for i in range(k)])
    chain("T", *["O%d" % i for i in range(s)])
    chain(*["u%d" % i for i in range(N)], "z", *["v%d" % i for i in range(N)])
    return rel


def part2():
    nodes = [i / 4000 for i in range(4001)]
    worst = 0.0
    for first, second, N in (((1, 1, 1), (1, 1, 1), 1), ((2, 3, 1), (1, 2, 3), 2), ((3, 4, 2), (1, 3, 5), 4), ((0, 5, 4), (2, 2, 2), 3)):
        total, _, answers = count(union(first, second, N), [("x", "y"), ("y", "z"), ("x", "z")])
        worst = max([worst] + [abs(a / total - b) for a, b in zip(answers, three(first, second, N, nodes))])
    print("small disjoint unions: integration and counting agree up to %.1e" % worst)
    assert worst < 1e-5

    alpha, beta = 0.7, 0.499
    m, d, w = -3 * math.log(alpha), -3 * math.log(beta), alpha * beta
    limit = ((3 * w - w ** 3) / 2, 1 - beta, alpha ** 3)
    print("P_K for alpha = 0.7, beta = 0.499:   K    elements   P(x<y)   P(y<z)   P(x<z)")
    for K in (30, 120, 480, 1920):
        def shape(c, shift):
            k, A = K // c, math.floor(K ** 3 / 2 + shift * K * K / 2)
            return k, K ** 3 - A - 1, A - k - 2
        reach = min(K, 60)
        cells = 2 * int(reach * 12 * math.sqrt(K))
        nodes = [0.5 + reach * (2 * i / cells - 1) / (2 * K) for i in range(cells + 1)]
        got = three(shape(1, m), shape(3, d), K ** 3, nodes)
        print("%38d %11d  %.5f  %.5f  %.5f" % (K, 4 * K ** 3 - 1, *got))
    print("%38s %11s  %.5f  %.5f  %.5f" % ("limit", "", *limit))
    assert max(abs(a - b) for a, b in zip(got, limit)) < 0.001


if __name__ == "__main__":
    part1()
    part2()
    print("CONFIRMED")
