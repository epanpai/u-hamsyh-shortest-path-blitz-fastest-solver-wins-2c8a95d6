# BUILD LOG — Shortest Path Blitz: Fastest Solver Wins
Slug: `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6` · Pot $2 · Gratis (entryFeeUsd None, entryFeesUsd 0.00) · Escrow terdanai held 2000000 · program/v1
Buka: 2026-12-09T07:27:01Z · Deadline: 2026-12-12T23:00:00Z (13 Des 06:00 WIB) · Akun @epan-pai
Builder: subagent sesi 08c6294d-d08b-4579-be1e-8fbc965c5ddb (cron makefun-bounty-screening, auto-eksekusi)

## Aturan (RULES.txt kit, dibaca seluruhnya)
Entry membaca file tunggal /input/<id>.in, menulis /output/<id>.out (BUKAN stdin/stdout).
10 tes tersembunyi: maks 25.000 node, 60.000 edge, 50.000 query, reach maks 160.000;
bobot 0..10^12, jawaban eksak (bisa >2^53, maks ~1,09e16); cap 1,65 dtk (8 tes),
1,2 dtk (edge graphs), 0,6 dtk (tanpa edge). Skor = CPU time terkecil di antara yang lolos semua.
Komposisi tes tersembunyi dirinci di RULES (sparse, chain, fan-out, repeated pairs,
many ties bobot 0/1/2 + shortcut ≤64, grid jalan, many sources, mixed, edge graphs, no edges).

## Solver: main.py (Python 3.13, stdlib only)
- Query dikelompokkan per source, pasangan (s,t) berulang di-dedup; satu Dijkstra
  per source unik, early-stop saat semua target source itu settled.
- Edge ter-encode satu int (w<<15|v), entri heap (d<<15|v); dist array bersama
  di-reset via daftar touched (bukan list baru per source).
- Bobot maks ≤64 → Dial bucket per jarak (heap hanya memegang kunci bucket),
  untuk tes many-ties.
- Parse: format input tetap, pemisah diganti koma lalu dibaca sebagai array JSON
  oleh scanner C `_json` (~2x lebih cepat dari split+int, tanpa import json);
  fallback split+int bila gagal. M=0 dijawab langsung (hanya s==t → 0).

## Verifikasi lokal
- 4 contoh publik kit (ex1, ex2, ex3, p1-practice): semua cocok persis.
- Brute force Floyd-Warshall: 800 graf acak kecil 4 rezim (bobot 0/1/2; 0..64;
  0/10^12/2^31/10^9+1; 0..999), self-loop + edge paralel termasuk: cocok semua.
- Benchmark 10 beban sintetis mirip komposisi tes tersembunyi (median 5 run,
  lokal Python 3.12): total 626ms vs 807ms baseline gaya-reference
  (Dijkstra heap tuple per source, parse split+int) — ~22% lebih cepat;
  per kasus: practice 71 vs 90, sparse 75 vs 92, chain 81 vs 81,
  fanout 83 vs 114, repeated 96 vs 133, ties 45 vs 60, grid 81 vs 90,
  many-sources 76 vs 117, small 18 vs 28, no-edges 0,2 vs 1,5 ms.
- Varian yang ditolak dari benchmark: adjacency tuple (v,w)/(w,v), heap tuple,
  grouping sort/key-dict, parse regex, import json penuh (biaya import ~8,5ms/run
  menggerus keuntungan parse), Dial untuk bobot besar.
