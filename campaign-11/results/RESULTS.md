# Campaign 11 — results (committed after the run; the pre-registration in `../` is unchanged)

Run: 2026-12-01 18:49–19:44 (UTC+3), 51/51 records accepted, no warning, no hang, no exclusion.
`verdicts.jsonl` md5 `ce7b70a28a55fbde130980d872d47008`; `order.txt` md5 `3be5329010533c58f961b40a643d2202`.
`ozet.txt` is the output of the pre-registered `../k11_analiz.py` (sha256 `3ac2489e…`) on these records.

## Pre-registered class: SUPPORTED (DESTEKLENDİ)

| arm | boots | sign rule | verdict | `soe` | untied pairs (cf more : fewer) | order-balanced fraction |
|---|---|---|---|---|---|---|
| null | 20 | 0 | 0 | 0 | 226:234 | 0.492 [0.447, 0.538] |
| evict 64 lines | 10 | 1 | 1 | 0 | 163:67 | 0.702 [0.643, 0.762] |
| evict 256 lines | 10 | 10 | 10 | 0 | 225:5 | 0.977 [0.957, 0.997] |
| evict 1 024 lines | 10 | 10 | 8 | 0 | 230:0 | 1.000 |

- (a) null: sign rule fired in 0 of 20 null boots — holds.
- (b) detection: 10/10 at 256 lines and 10/10 at 1 024 lines — holds.
- (c) `soe`: set in 0 of 51 boots with the exit-count comparison active — holds.
- (e) validity: every record consistent and from the image of its arm.

## Secondary (not a criterion) and what the result does not show

- The 64-line arm carried no criterion. Its signs shifted (163:67) and the rule fired in one boot of ten (20:3).
- At 1 024 lines two fires were withheld from the verdict by the coarse MI clause; the MI clause fired in 1 of 20 null boots.
- Twenty null boots bound the per-boot false-fire rate of the sign rule only below 13.9 % (one-sided 95 %).
  This null image is a different binary from campaign 10's; the two nulls are not pooled.
- The order effect is present in the null arm (first run of a pair misses more: 260 of 460 untied pairs, p = 0.0059).
- Order bits: 604 of 1 150 over the 50 measured boots (two-sided p = 0.09); 619 of 1 173 with the warm-up boot,
  the basis used for campaigns 9 and 10 (p = 0.06). The order words differ in every boot.
- The eviction is constructed by the VMM. The result says that the final instrument sees a constructed
  divergence and is silent without one; it is not a channel finding.
