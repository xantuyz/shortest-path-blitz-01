"""Tes main.py vs oracle Dijkstra-per-query independen.

Jalankan dari build dir:  python3 tests/test_solver.py
Oracle HANYA untuk tes (bukan bagian main.py): Dijkstra heapq per query
dengan adjacency list biasa + dist list fresh per query.
"""
import heapq
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
MAIN = os.path.join(BUILD, "main.py")
INF = 10 ** 18


def oracle(n, edges, queries):
    """Dijkstra per pasangan (s, t) unik, independen dari main.py.
    Memo per pasangan hanya menghindari pengulangan kerja yang sama;
    algoritmanya tetap Dijkstra-per-query tanpa reuse antar source."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    memo = {}
    out = []
    for s, t in queries:
        key = (s, t)
        if key in memo:
            out.append(memo[key])
            continue
        if s == t:
            memo[key] = 0
            out.append(0)
            continue
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        ans = -1
        while heap:
            du, u = heapq.heappop(heap)
            if du != dist[u]:
                continue
            if u == t:
                ans = du
                break
            for v, w in adj[u]:
                nd = du + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        memo[key] = ans
        out.append(ans)
    return out


def run_main(n, edges, queries, case_id="case"):
    """Tulis .in, jalankan main.py via env, baca .out."""
    text = [f"{n} {len(edges)} {len(queries)}"]
    text += [f"{u} {v} {w}" for u, v, w in edges]
    text += [f"{s} {t}" for s, t in queries]
    with tempfile.TemporaryDirectory() as tmp:
        in_dir = os.path.join(tmp, "in")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(in_dir)
        with open(os.path.join(in_dir, case_id + ".in"), "w") as f:
            f.write("\n".join(text) + "\n")
        env = dict(os.environ)
        env["MAKEFUN_INPUT_DIR"] = in_dir
        env["MAKEFUN_OUTPUT_DIR"] = out_dir
        r = subprocess.run([sys.executable, MAIN], env=env,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, f"main.py gagal: {r.stderr}"
        out_path = os.path.join(out_dir, case_id + ".out")
        assert os.path.exists(out_path), "file .out tidak dibuat"
        mode = os.stat(out_path).st_mode & 0o777
        assert mode == 0o644, f"mode .out {oct(mode)}, bukan 0644"
        with open(out_path) as f:
            got = [int(x) for x in f.read().split()]
    return got


def check(name, n, edges, queries):
    expected = oracle(n, edges, queries)
    got = run_main(n, edges, queries, case_id=name)
    assert got == expected, (
        f"{name}: BEDA\n  expected {expected[:10]}...\n  got      {got[:10]}...")
    print(f"PASS {name} (n={n}, m={len(edges)}, q={len(queries)})")


def main():
    rng = random.Random(20261209)

    # 1. Graf tak terhubung (komponen terpisah, jawaban -1).
    check("disconnected", 6,
          [(0, 1, 5), (1, 2, 3), (3, 4, 1)],
          [(0, 2), (0, 3), (3, 4), (4, 3), (5, 5), (2, 0)])

    # 2. Bobot 0 + siklus 0 + self-loop 0.
    check("zero-weight-cycle", 5,
          [(0, 1, 0), (1, 2, 0), (2, 1, 0), (2, 3, 7), (3, 3, 0),
           (0, 3, 100), (4, 4, 0)],
          [(0, 3), (0, 2), (1, 1), (4, 4), (4, 0), (0, 4)])

    # 3. Paralel edge (termurah di tengah/terakhir) + self-loop mahal.
    check("parallel-edges", 4,
          [(0, 1, 9), (0, 1, 2), (0, 1, 5), (1, 2, 4), (1, 1, 1),
           (2, 3, 0), (0, 3, 50)],
          [(0, 3), (0, 1), (0, 2), (1, 1), (3, 0)])

    # 4. s = t di mana-mana + M = 0.
    check("m-zero", 1000, [], [(i, i) for i in range(0, 1000, 7)]
          + [(i, (i + 1) % 1000) for i in range(200)])

    # 5. Rantai bobot 10^12 -> jawaban > 2^53 (~1,09e16).
    n = 20000
    edges = [(i, i + 1, 10 ** 12) for i in range(n - 1)]
    edges += [(0, n - 1, 10 ** 18 - 1)]  # shortcut mahal, bukan jawaban
    edges += [(5000, 4999, 10 ** 11)]    # edge balik
    queries = [(0, n - 1), (0, 12345), (3, 19999), (19999, 0),
               (5000, 5001), (0, 0)]
    check("big-answer-chain", n, edges, queries)

    # 6. Q besar, pasangan berulang (50.000 query / 25 pasangan).
    n = 7500
    edges = []
    for _ in range(17500):
        edges.append((rng.randrange(n), rng.randrange(n),
                      rng.choice([0, 1, 2, 100, 10 ** 9])))
    pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(25)]
    queries = [pairs[i % 25] for i in range(50000)]
    check("repeated-pairs", n, edges, queries)

    # 7. Banyak source kecil (150 graf disjoin, 291 source).
    edges, queries = [], []
    offset = 0
    sources = []
    for g in range(150):
        gn = rng.randint(40, 200)
        for _ in range(rng.randint(gn, 2 * gn)):
            edges.append((offset + rng.randrange(gn),
                          offset + rng.randrange(gn),
                          rng.choice([0, 1, 5, 10 ** 6])))
        for _ in range(rng.randint(1, 4)):
            s = offset + rng.randrange(gn)
            sources.append(s)
            queries.append((s, offset + rng.randrange(gn)))
        offset += gn
    assert len(sources) >= 291, len(sources)
    check("many-sources", offset, edges, queries)

    # 8. Graf acak kecil vs oracle, banyak ties bobot 0/1/2.
    n = 300
    edges = [(rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 2]))
             for _ in range(1200)]
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(2000)]
    check("ties-random", n, edges, queries)

    # 9. Satu node, self-loop, s=t.
    check("single-node", 1, [(0, 0, 7)], [(0, 0), (0, 0)])

    print("SEMUA TES LOLOS")


if __name__ == "__main__":
    main()
