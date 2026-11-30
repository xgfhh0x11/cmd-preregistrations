# Campaign 9 — results (committed after the run; the pre-registration in `../` is unchanged)

Run: 2026-12-01 00:05–01:47 (UTC+3), 91/91 records accepted, no warning, no hang, no exclusion.
`verdicts.jsonl` md5 `a869a5c9b759a970b0c3e39899c79c46`; `order.txt` md5 `bef58572a826e504595f8abee24add72`.
`ozet.txt` is the output of the pre-registered `../k9_analiz.py` (sha256 `937f41ad…`) on these records.

## Pre-registered class: PARTIAL (KISMİ)

| Criterion | Result |
|---|---|
| (a) symmetry under the symmetric null | **not met** — 417:499 untied pairs, two-sided p = 0.0074 |
| (b) sign rule in the verdict, symmetric null | met — 0 of 40 boots |
| (c) mechanism (one-sided path leans, symmetric does not) | met — 157:70 (one-sided p = 3.8e-9); Fisher vs symmetric p = 1.3e-10 |
| (d) independence | **not met** — lag-1 p = 0.18, runs p = 0.21, sign × order Fisher p = 6.1e-7 |
| (e) consistency | met — all 91 records |

Dose–response (sign rule): 16 lines 0/10, 64 lines 0/10, 256 lines 10/10, 1024 lines 10/10.

## Post-hoc (not pre-registered; does not change the class)

- A strong order effect: the run executed first in a pair misses more often (535 of 916 untied pairs under the symmetric null, p = 4e-7). The order is drawn by coin per pair, so the randomization argument for the sign rule's level is unaffected by it; the pre-registered sign × order test detects this order effect and was the wrong test for the premise.
- Controlling for order, a residual label effect remains under the symmetric null: P(first > second | counterfactual first) = 0.541 vs P(first > second | original first) = 0.624, Fisher p = 0.011; order-balanced P(T_c > T_o) = 0.458, the same as the pooled control lean of campaigns 6–8 (0.457). Its mechanism is untested.
- Order-balanced P(T_c > T_o): one-sided path 0.691; 16 lines 0.541 (no effect, p = 0.21); 64 lines 0.693.
