"""Independent finite tests for paper.tex. Run with Python 3.10+."""

from collections import Counter
from functools import lru_cache
from itertools import accumulate, product

from trees import rank_trees


def old_trees(n):
    """Choose one or no edge of each length, rejecting cycles."""
    for x in range(n):
        yield 1 << x, 0, 0
    links = list(range(n))

    def root(x):
        while links[x] != x:
            x = links[x]
        return x

    def dfs(d, vertices, edges, lengths):
        if not d:
            if vertices and vertices.bit_count() == lengths.bit_count() + 1:
                yield vertices, edges, lengths
            return
        yield from dfs(d - 1, vertices, edges, lengths)
        for x in range(n - d):
            y = x + d
            a, b = root(x), root(y)
            if a != b:
                links[a] = b
                yield from dfs(
                    d - 1,
                    vertices | 1 << x | 1 << y,
                    edges | 1 << (x * n + y),
                    lengths | 1 << d,
                )
                links[a] = a

    yield from dfs(n - 1, 0, 0, 0)


def boundaries(n, vertices, lengths):
    for s in range(1, n // 2 + 1):
        block = ((1 << s) - 1) * (1 + (1 << (n - s)))
        if (block & vertices).bit_count() - (lengths >> (n - s)).bit_count() > s:
            return False
    return True


def sorted_parents(m, vacancies, missing):
    X = sorted(vacancies, key=lambda x: min(x, m - x))
    if any(d > max(x, m - x) for x, d in zip(X, missing)):
        return None
    return {x: (x + d if 2 * x <= m else x - d) for x, d in zip(X, missing)}


def verify_parent_map(n, vertices, missing, parents):
    assert set(parents) == {x for x in range(n) if not vertices >> x & 1}
    assert sorted((abs(x - y) for x, y in parents.items()), reverse=True) == missing
    for x in parents:
        path = set()
        while x in parents:
            assert x not in path
            path.add(x)
            x = parents[x]
        assert 0 <= x < n and vertices >> x & 1


def square_optimal(n, parents):
    m = n - 1
    radii = [abs(2 * x - m) for x in parents]
    lengths = [abs(x - y) for x, y in parents.items()]
    return all((m - 2 * x) * (y - x) >= 0 for x, y in parents.items()) and sorted(
        zip(radii, lengths)
    ) == list(zip(sorted(radii), sorted(lengths)))


def shorter_orders(m, a, b, alternate=False, last=None):
    if a + b == m + 1:
        yield ()
        return
    if a < b or a == b and (not alternate or last != 0):
        for rest in shorter_orders(m, a + 1, b, alternate, 0):
            yield (a,) + rest
    if b < a or a == b and (not alternate or last != 1):
        for rest in shorter_orders(m, a, b + 1, alternate, 1):
            yield (m - b,) + rest


def test_prescription(n, order, missing):
    # Compute actual parent choices from the earlier vertices. Enumerate
    # every partial assignment, then compare the block test with all total
    # assignments by projecting away arbitrary subsets of their edges.
    earlier = set(range(n)) - set(order)
    real = []
    allowed = {d: [] for d in missing}
    for j, x in enumerate(order):
        t = len(earlier)
        i = min(x, n - 1 - x)
        assert {abs(x - y) for y in earlier} == set(range(1, i + 1)) | set(
            range(n - t, n - i)
        )
        real.append([y for y in earlier if abs(x - y) in allowed])
        for d in missing:
            if d <= i or n - t <= d < n - i:
                allowed[d].append(j)
        earlier.add(x)
    for indices in allowed.values():
        assert not indices or indices == list(range(indices[0], indices[-1] + 1))

    seen = set()
    for parents in product(*real):
        if len({abs(x - y) for x, y in zip(order, parents)}) == len(order):
            seen.update(product(*[(None, y) for y in parents]))
    total = 0
    choices = [[None] + row for row in real]
    for parents in product(*choices):
        free = [j for j, y in enumerate(parents) if y is None]
        used = {abs(x - y) for x, y in zip(order, parents) if y is not None}
        if len(free) + len(used) != len(order):
            continue
        intervals = [
            set(free).intersection(allowed[d]) for d in allowed if d not in used
        ]
        feasible = all(intervals) and all(
            sum(s <= set(free[j:k]) for s in intervals) <= k - j
            for j in range(len(free))
            for k in range(j + 1, len(free) + 1)
        )
        assert feasible == (parents in seen)
        total += 1
    return total


def interval_test(n, vertices, missing, X):
    m = n - 1
    a, b = min(X), m - max(X)
    assert max(missing) <= m - min(a, b)
    for order in shorter_orders(m, a, b, True):
        parent = {}
        previous = -1
        for x, d in zip(order, missing):
            # At the midpoint branch towards the end containing more
            # ranks. When equal, the last child may use either end.
            lo, hi = min(set(X) - parent.keys()), max(set(X) - parent.keys())
            direction = 1 if lo < m - hi or lo == m - hi and x == lo else -1
            if lo == hi == m - hi:
                direction = -previous
            previous = direction
            y = x + direction * d
            assert y in parent or vertices >> y & 1
            parent[x] = y
        verify_parent_map(n, vertices, missing, parent)
        counts = Counter(parent.values())
        assert all(counts[x] <= 1 for x in X)
        if a == b:
            assert max(counts.values()) == 1
    if n <= 7:
        return sum(
            test_prescription(n, order, missing) for order in shorter_orders(m, a, b)
        )
    return 0


def verify(n):
    m = n - 1
    stats = Counter()

    @lru_cache(None)
    def analyze(vertices, lengths):
        X = [x for x in range(n) if not vertices >> x & 1]
        D = [d for d in range(m, 0, -1) if not lengths >> d & 1]
        parent = sorted_parents(m, X, D)
        assert (parent is not None) == boundaries(n, vertices, lengths)
        if X and len(X) == max(X) - min(X) + 1:
            assert (parent is not None) == (D[0] <= m - min(min(X), m - max(X)))
            if parent is not None:
                stats["fixed"] += interval_test(n, vertices, D, X)
        if parent is None:
            return None
        verify_parent_map(n, vertices, D, parent)
        return tuple(sorted((abs(2 * y - m) for y in parent.values()), reverse=True))

    possible = set()
    for adj in rank_trees(n):
        stats["full"] += 1
        edges = [
            (x, y, 1 << x | 1 << y, 1 << (n * x + y), 1 << (y - x))
            for x in range(n)
            for y in adj[x]
            if y > x
        ]
        for vertices in range(1, 1 << n):
            old = lengths = 0
            for _, _, pair, edge, d in edges:
                if pair & vertices == pair:
                    old |= edge
                    lengths |= d
            if vertices.bit_count() != old.bit_count() + 1:
                continue
            possible.add((vertices, old))
            parents = {}
            stack = [x for x in range(n) if vertices >> x & 1]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not vertices >> y & 1 and y not in parents:
                        parents[y] = x
                        stack.append(y)
            best = analyze(vertices, lengths)
            found = sorted((abs(2 * y - m) for y in parents.values()), reverse=True)
            assert all(a <= b for a, b in zip(accumulate(best), accumulate(found)))
            same = sum(x * x for x in best) == sum(x * x for x in found)
            assert square_optimal(n, parents) == same
            stats["comparisons"] += 1
    for vertices, old, lengths in old_trees(n):
        stats["partial"] += 1
        yes = analyze(vertices, lengths) is not None
        assert yes == ((vertices, old) in possible)
        if yes:
            stats["possible"] += 1
    assert len(possible) == stats["possible"]
    return stats


if __name__ == "__main__":
    total = Counter()
    for n in range(1, 10):
        row = verify(n)
        total.update(row)
        print(n, dict(row), flush=True)
    print("Total", dict(total))
