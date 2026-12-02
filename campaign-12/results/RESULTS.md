# Campaign 12 — results (committed after the run; the pre-registration in `../` is unchanged)

Three sessions of 71 boots on two calendar days (UTC+3), the laptop fully powered off between sessions:

| session | run | power-off before it | seed | `verdicts.jsonl` md5 | `order.txt` md5 |
|---|---|---|---|---|---|
| s1 | 2026-12-01 22:36–23:52 | — | 6071027243935259720 | `91c17656f44817b338796b5375b131f6` | `7ad745d20047148a7b4de9904a026158` |
| s2 | 2026-12-02 14:15–15:30 | 12:16–14:14 | 6808757896661723411 | `0c5e70cc2ff0aa29713f5fea772c9522` | `d433bc7080cbd6b8703ed43d45a0239c` |
| s3 | 2026-12-02 18:34–19:51 | 17:19–18:32 | 7823055328502402529 | `94e286526fc44ed54b773d08206c8b7e` | `832e17e27ad8522e408ab99948372b4f` |

213/213 records accepted, no warning, no hang, no exclusion. `ozet.txt` is the output of the pre-registered
`../k12_analiz.py` (sha256 `523a3e86…`) on the three `verdicts.jsonl` files. No outcome analysis was run
before the third session ended; after sessions 1 and 2 only record integrity was checked (acceptance, image
identity, power state, `soe`, and whether the sign rule fired).

## Pre-registered class: SUPPORTED (DESTEKLENDİ)

| image | boots | sign rule | verdict | `soe` | untied pairs (cf more : fewer) | order-balanced fraction |
|---|---|---|---|---|---|---|
| campaign-11 null (unchanged) | 90 | 0 | 0 | 0 | 994:1069 | 0.481 [0.460, 0.502] |
| layout 1 | 30 | 0 | 0 | 0 | 354:335 | 0.513 [0.476, 0.550] |
| layout 2 | 30 | 0 | 0 | 0 | 335:352 | 0.487 [0.450, 0.525] |
| layout 3 | 30 | 0 | 0 | 0 | 315:373 | 0.460 [0.422, 0.497] |
| layout 4 | 30 | 0 | 0 | 0 | 339:351 | 0.489 [0.452, 0.526] |
| five images | 210 | 0 | 0 | 0 | 2337:2480 | 0.485 [0.471, 0.499] |

- (a) same image: sign rule fired in 0 of 90 boots — holds.
- (b) layouts: sign rule fired in 0 of 120 boots — holds.
- (c) lean: Cochran Q = 4.180 (4 d.f., p = 0.382), and the five-image interval lies inside [0.46, 0.54] — holds.
- (d) `soe`: set in 0 of 213 boots — holds.
- (e) validity: every record consistent and from the image of its arm; three complete sessions.

## Secondary (not a criterion) and what the result does not show

- The five-image interval does **not** contain 0.5 (upper end 0.4987; with boots resampled, [0.4703, 0.4996]).
  There is a small lean towards more misses on the reference run. It is inside the pre-registered margin; if
  pairs lean independently at the interval's far end, the per-boot level is about 7.4 × 10⁻⁴, 1.5 times nominal.
- Layout 3 alone: 315:373, two-sided p = 0.030, uncorrected, one of five images.
- The campaign-11 image by session: 0.493, 0.458, 0.492; Cochran Q = 2.240 (2 d.f., p = 0.326).
- The order effect is present: the first run of a pair misses more in 2 587 of 4 817 untied pairs (p = 2.9 × 10⁻⁷).
- Thresholded fine clause (reported bit, not part of the verdict), fires per image: 30/90, 12/30, 2/30, 8/30, 7/30;
  permutation test of homogeneity p = 0.032. The four variants differ from one another in padding and the
  identity byte only. MI clause: 6/90, 4/30, 3/30, 6/30, 3/30; p = 0.355.
- One-sided 95 % upper bounds on the sign rule's per-boot false-fire rate, zero fires observed: the campaign-11
  image 3.3 % (90 boots), 2.7 % with campaign 11's 20 null boots (110); the five images together 1.4 % (210),
  which is a mean over these images and not the rate of any one of them.
- Highest sign count in any boot: 19 (sessions 1 and 2), 17 (session 3); the rule fires at 20.
- One machine, one guest, one counter event, one source tree. The padding moves the addresses of code and data;
  it does not change link order, alignment or compiler decisions. No eviction arm was run: this campaign says
  nothing about detection.
