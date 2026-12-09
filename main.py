#!/usr/bin/env python3
"""Shortest Path Blitz — solver tercepat (Python 3.13, stdlib only).

Membaca satu case dari /input/<id>.in (atau $MAKEFUN_INPUT_DIR) dan menulis
jawaban ke /output/<id>.out (atau $MAKEFUN_OUTPUT_DIR).

Pendekatan kecepatan:
  * Parse C-level: map(int, data.split()).
  * Adjacency CSR flat (to[], w[], off[]) — cache-friendly di inner loop.
  * Query dikelompokkan per source; Dijkstra heapq sekali per source unik.
  * Dedup target per source (target -> daftar indeks jawaban).
  * Early exit: berhenti begitu semua target source itu settled.
  * dist + stamp array (tanpa reset O(N) per source).
  * Exact int (tanpa float) — jawaban bisa > 2**53.
"""

import os
from heapq import heappop, heappush

INF = 10 ** 18


def find_case(input_dir: str) -> str:
    """Satu-satunya file *.in di input_dir."""
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            return os.path.join(input_dir, name)
    raise FileNotFoundError("no .in file in %s" % input_dir)


def solve() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    if os.path.isdir(input_dir):
        in_path = find_case(input_dir)
        with open(in_path, "rb") as f:
            data = f.read()
        case_id = os.path.basename(in_path)[:-3]  # buang ".in"
    else:
        # Fallback tes lokal saja; di grading /input selalu ada.
        import sys
        data = sys.stdin.buffer.read()
        case_id = "stdin"

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- CSR: hitung out-degree, prefix-sum offset, isi to[]/w[] ----
    # Dua pass atas nums (tanpa array edge sementara).
    deg = [0] * n
    idx = 3
    for _ in range(m):
        deg[nums[idx]] += 1
        idx += 3

    off = [0] * (n + 1)
    acc = 0
    for i in range(n):
        acc += deg[i]
        off[i + 1] = acc
    to = [0] * m
    wgt = [0] * m
    cur = off[:n]  # posisi tulis per node (salinan offset awal)
    idx = 3
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        p = cur[u]
        cur[u] = p + 1
        to[p] = v
        wgt[p] = w

    # ---- Kelompokkan query per source; dedup target per source ----
    answers = [-1] * q
    # source -> {target: [indeks jawaban, ...]}
    by_source: dict[int, dict[int, list[int]]] = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        if s == t:
            answers[qi] = 0
            continue
        d = by_source.get(s)
        if d is None:
            by_source[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    # ---- Dijkstra sekali per source unik ----
    dist = [0] * n
    seen = [0] * n
    stamp = 0
    heappush_local = heappush
    heappop_local = heappop
    # Lokalisasi: hindari attribute/global lookup di inner loop.
    to_l = to
    wgt_l = wgt
    off_l = off
    dist_l = dist
    seen_l = seen

    for s, targets in by_source.items():
        stamp += 1
        remaining = len(targets)
        dist_l[s] = 0
        seen_l[s] = stamp
        heap = [(0, s)]
        while heap and remaining:
            du, u = heappop_local(heap)
            # Setiap node di heap pasti seen == stamp (hanya node yang
            # pernah di-relax yang masuk heap), jadi cukup cek dist.
            if dist_l[u] != du:
                continue
            lst = targets.get(u)
            if lst is not None:
                for qi in lst:
                    answers[qi] = du
                remaining -= 1
                if not remaining:
                    break
            start = off_l[u]
            end = off_l[u + 1]
            for e in range(start, end):
                v = to_l[e]
                nd = du + wgt_l[e]
                if seen_l[v] != stamp or nd < dist_l[v]:
                    dist_l[v] = nd
                    seen_l[v] = stamp
                    heappush_local(heap, (nd, v))

    # ---- Tulis output (mode 0644 dijamin via fchmod) ----
    out = "\n".join(map(str, answers))
    if out:
        out += "\n"
    out_path = os.path.join(output_dir, case_id + ".out")
    os.makedirs(output_dir, exist_ok=True)
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        os.write(fd, out.encode())
    finally:
        os.close(fd)


if __name__ == "__main__":
    solve()
