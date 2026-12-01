# Campaign 10 — results (committed after the run; the pre-registration in `../` is unchanged)

Run: 2026-12-01 13:00–14:26 (UTC+3), 81/81 records accepted, no warning, no hang, no exclusion.
`verdicts.jsonl` md5 `ddf7829cf1c987acd67f0b8f3399c956`; `order.txt` md5 `13fae8419090db974b09ea8e5cecdfcf`.
`ozet.txt` is the output of the pre-registered `../k10_analiz.py` (sha256 `b6e4b540…`) on these records.

## Pre-registered primary criterion: SUPPORTED (DESTEKLENDİ)

Equal-message arm (60 boots): order-balanced fraction of pairs with more misses on the counterfactual run
= 0.5150, 95% interval [0.4889, 0.5410] — contains 0.5, excludes 0.458. Untied pairs 705:668 (two-sided p = 0.33);
order-controlled sharp-null test p = 0.27; sign rule fired in 0 of 60 boots.

## Secondary (not a criterion) and what the result does not show

- Same-session arm with the unchanged campaign-9 symmetric-null image (20 boots): 0.4882 [0.4434, 0.5330].
  The interval contains both 0.458 and 0.5: the campaign-9 lean did not clearly replicate in this session.
- Difference equal-message − unchanged = 0.027 [−0.025, 0.079], which includes zero. The within-session contrast
  therefore does not by itself confirm that the message difference caused the campaign-9 lean; the arm has 20 boots.
- The order effect persists in both arms (first run of a pair misses more: 798 of 1373 untied pairs, p = 1.9e-9).
