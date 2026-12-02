# CMD campaign pre-registrations

Timestamped pre-registrations for the measurement campaigns of CMD (a fail-closed, machine-checked verdict for silent microarchitectural divergence in counterfactual replay on seL4).
Each folder is committed **before the campaign's first boot**; the commit time is the external timestamp.
Files are not edited after the first boot. Corrections, if any, are new commits that say so.

| Folder | Content |
|---|---|
| `campaign-12/` | `preregistration-kampanya-12.md` (question, criteria, image md5s, script hashes; Turkish), `k12_analiz.py`, `k12-source.patch` (layout variants of the null image: padding in .text and .data, variant id in the record), `image-md5sums.txt`, `script-sha256sums.txt`; `results/` (added after the run: three sessions' records, order files and watcher logs, `ozet.txt`, `RESULTS.md`) |
| `campaign-11/` | `preregistration-kampanya-11.md` (question, criteria, image md5s, script hashes; Turkish), `k11_analiz.py`, `k11-source.patch` (eviction arms with equal console output; exit-count check in `soe`), `image-md5sums.txt`, `script-sha256sums.txt` |
| `campaign-10/` | `preregistration-kampanya-10.md` (hypothesis, criterion, image md5s, script hashes; Turkish), `k10_analiz.py`, `k10-source.patch` (the source change tested), `image-md5sums.txt`, `script-sha256sums.txt` |
| `campaign-9/` | `preregistration-kampanya-9.md` (criteria, layout, image md5s, script hashes; Turkish), `design-kampanya-9.md` (design; Turkish), `k9_analiz.py` (analysis script written before the run), `image-md5sums.txt`, `script-sha256sums.txt` |

Earlier campaigns (1–8) were pre-registered only in a local development log; this repository starts with campaign 9.
