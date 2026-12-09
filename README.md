# shortest-path-blitz-01

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/xantuyz/shortest-path-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/xantuyz/shortest-path-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Solver jarak terpendek (graf berarah, bobot non-negatif) untuk make.fun
"Shortest Path Blitz: Fastest Solver Wins". Python 3.13, stdlib only.

## Cara jalan

Program membaca **satu case dari file** dan menulis jawaban ke file
(stdin/stdout tidak dipakai):

```
# Grading: baca /input/<id>.in, tulis /output/<id>.out
python3 main.py

# Lokal: arahkan lewat environment
MAKEFUN_INPUT_DIR=/path/ke/dir-berisi-1-file-.in \
MAKEFUN_OUTPUT_DIR=/path/ke/dir-out \
python3 main.py
```

Format input: `N M Q`, lalu M baris `u v w` (edge berarah u -> v bobot w),
lalu Q baris `s t` (query). Output: Q baris, jarak minimum exact integer
atau `-1` bila tak terjangkau, sesuai urutan query. `s == t` -> `0`.

## Pendekatan kecepatan

1. **Parse C-level** — `list(map(int, data.split()))`, lalu akses index
   (tanpa `next()` per angka dan tanpa array edge sementara).
2. **Adjacency CSR flat** — `to[]`, `w[]`, `off[]` dibangun sekali dalam
   O(N+M); inner loop Dijkstra cache-friendly.
3. **Satu Dijkstra per source unik** — query dikelompokkan per source;
   target di-dedup per source (`target -> [indeks jawaban]`), jadi 50.000
   query atas 25 pasangan hanya menjalankan 6 Dijkstra.
4. **Early exit** — pencarian berhenti begitu semua target source itu
   settled (pop dari heap = jarak final).
5. **dist + stamp array** — tanpa reset O(N) per source; penting untuk
   kasus many-sources (ratusan source). Cek stale-entry di pop cukup
   `dist[u] != du` karena hanya node yang pernah di-relax yang masuk heap.
6. **Exact int** — tanpa float; jawaban bisa > 2^53 (sampai ~10^16).
7. Output ditulis via `os.open` + `os.fchmod(fd, 0o644)` (mode 0644
   dijamin apa pun umask).

## Pengujian

- 4 contoh kit cocok byte-per-byte dengan `examples/reference/*.out`
  (ex1-brief, ex2-edges, ex3-single, p1-practice).
- `tests/test_solver.py` — 9 kasus buatan vs oracle Dijkstra-per-query
  independen: graf tak terhubung, bobot 0 + siklus 0, paralel edge,
  s=t, M=0, rantai bobot 10^12 (jawaban > 2^53), 50.000 query berulang,
  291 source kecil, ties acak bobot 0/1/2. Semua lolos.

Jalankan tes: `python3 tests/test_solver.py`

---

<sub>Entered on [make.fun](https://make.fun/?ref=xantuyz&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
