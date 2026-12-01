#!/usr/bin/env python3
"""Kampanya-10 analizi. Kosumdan ONCE yazildi (1 Ara 2026).
Hipotez: K9'un simetrik null'unda kalan kucuk kosul etkisi (sira dengeli theta = 0.458) iki kosulun kosu
oncesinde farkli konsol mesaji basmasindan geliyor. Kollar (81 boot: isinma + 20 blok x [3 k10eq, 1 k10sym]): k10eq (simetrik yol + ayni mesaj; yeni imaj,
v4 bayraklari 0x33), k10sym (K9 simetrik null imaji, degismeden; bayraklar 0x13).
Birincil olcut: k10eq'da sira dengeli theta ve %95 araligi (normal yaklasim):
  DESTEKLENDI  aralik 0.5'i icerir ve 0.458'i icermez
  CURUTULDU    aralik 0.458'i icerir ve 0.5'i icermez
  BELIRSIZ     diger durumlar
Gecerlilik: her kayit tutarli ve dogru imajdan (olcut e); tutarsiz kayit varsa sinif "GECERSIZ".
kullanim: python3 k10_analiz.py verdicts.jsonl"""
import json
import sys
from math import comb, sqrt

r = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
NP = 23
FL = {"warmup": 0x33, "k10eq": 0x33, "k10sym": 0x13}
REF = 0.458
popc = lambda v: bin(v).count("1")


def fisher2(a, b, c, d):
    n = a + b + c + d; r1 = a + b; c1 = a + c
    p = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))


def binom2(k, n):
    if n == 0:
        return 1.0
    m = min(k, n - k)
    return min(1.0, 2 * sum(comb(n, x) for x in range(m + 1)) / 2 ** n)


def consistent(x):
    L = x.get("arm_label")
    if L not in FL:
        return False
    if not (x.get("accepted") and x.get("verdict_rule") == "sign" and x.get("layout") == 3 and x.get("n") == NP
            and x.get("k6_pairs") == NP and x.get("diag_mode") == 85 and x.get("k6_dose") == 0
            and x.get("k6_lf_decided") and x.get("pmu_live")):
        return False
    if not (x.get("k9_ok") and x.get("k9_np") == NP and x.get("k9_flags") == FL[L] and x.get("k9_dose_log2") == 0):
        return False
    pf, qf = x["k6_pos_f"], x["k6_neg_f"]
    sg, ti = x["k9_sgn_f"], x["k9_tie_f"]
    if sg & ti or popc(sg) != pf or popc(ti) != NP - pf - qf or popc(x["k9_sgn_t"]) != x["k6_pos_t"]:
        return False
    return (bool(x["lf_fired"]) == (max(pf, qf) >= 20) == bool(x["k6_lf_sign"])
            and bool(x["fire_cmd"]) == ((not x["soe_fired"]) and (not x["timing_fired"]) and bool(x["lf_fired"])))


def table(a):
    """n11: Tc once & Tc>To; n10: Tc once & Tc<To; n01: To once & Tc>To; n00: To once & Tc<To (esitsiz ciftler)."""
    n11 = n10 = n01 = n00 = 0
    for x in a:
        for k in range(NP):
            if (x["k9_tie_f"] >> k) & 1:
                continue
            s = (x["k9_sgn_f"] >> k) & 1; o = (x["k9_ord"] >> k) & 1
            if o and s: n11 += 1
            elif o: n10 += 1
            elif s: n01 += 1
            else: n00 += 1
    return n11, n10, n01, n00


def theta(a):
    n11, n10, n01, n00 = table(a)
    m1, m0 = n11 + n10, n01 + n00
    p1, p0 = n11 / m1, n01 / m0
    th = (p1 + p0) / 2
    se = sqrt(p1 * (1 - p1) / m1 + p0 * (1 - p0) / m0) / 2
    return th, se, (n11, n10, n01, n00)


print("kayit: %d | kabul: %d | kural=sign: %d | k9_ok: %d | pstate 16: %d" % (
    len(r), sum(bool(x.get("accepted")) for x in r), sum(x.get("verdict_rule") == "sign" for x in r),
    sum(bool(x.get("k9_ok")) for x in r), sum(x.get("pstate_ratio") == 16 for x in r)))
bad = [i for i, x in enumerate(r) if not consistent(x)]
excl = [i for i, x in enumerate(r) if x.get("arm_label") != "warmup" and x.get("pstate_ratio") != 16]
print("olcut (e) tutarsiz / yanlis imaj idx: %s | cikarilan (pstate != 16): %s" % (bad, excl))
A = {L: [x for i, x in enumerate(r) if x.get("arm_label") == L and i not in bad and i not in excl] for L in ("k10eq", "k10sym")}

for L, a in A.items():
    if not a:
        continue
    th, se, t = theta(a)
    P = sum(x["k6_pos_f"] for x in a); Q = sum(x["k6_neg_f"] for x in a)
    first = t[0] + t[3]; tot = sum(t)
    print("%-7s %2d boot | lf %d FIRE %d | p:q %d:%d (iki yonlu p = %.3g) | sira dengeli theta = %.4f [%.4f, %.4f] | tablo %s | once kosan daha cok %d/%d (p = %.2g)" % (
        L, len(a), sum(bool(x["lf_fired"]) for x in a), sum(bool(x["fire_cmd"]) for x in a), P, Q, binom2(P, P + Q),
        th, th - 1.96 * se, th + 1.96 * se, t, first, tot, binom2(first, tot)))

E, S = A["k10eq"], A["k10sym"]
if E:
    th, se, _ = theta(E)
    lo, hi = th - 1.96 * se, th + 1.96 * se
    inc5, incR = lo <= 0.5 <= hi, lo <= REF <= hi
    if bad:
        cls = "GECERSIZ (tutarsiz kayit var)"
    elif inc5 and not incR:
        cls = "DESTEKLENDI"
    elif incR and not inc5:
        cls = "CURUTULDU"
    else:
        cls = "BELIRSIZ"
    print("\n== ON-KAYITLI BIRINCIL OLCUT ==")
    print("  k10eq sira dengeli theta = %.4f, %%95 [%.4f, %.4f]; 0.5 icinde: %s, 0.458 icinde: %s -> %s" % (th, lo, hi, inc5, incR, cls))
    if S:
        ts, ss, _ = theta(S)
        d, sd = th - ts, sqrt(se ** 2 + ss ** 2)
        print("\n== IKINCIL (olcut degil) ==")
        print("  k10sym (ayni oturum) theta = %.4f [%.4f, %.4f]; fark eq - sym = %.4f [%.4f, %.4f]" % (
            ts, ts - 1.96 * ss, ts + 1.96 * ss, d, d - 1.96 * sd, d + 1.96 * sd))
        e11, e10, e01, e00 = table(E)
        print("  keskin null testi (sira kontrollu, k10eq): Fisher p = %.3g" % fisher2(e11, e10, e00, e01))
    w = r[0]
    print("  isinma: kol=%s k9_flags=%s lf=%s p/q=%s/%s pstate=%s" % (w.get("arm_label"), w.get("k9_flags"), w.get("lf_fired"),
          w.get("k6_pos_f"), w.get("k6_neg_f"), w.get("pstate_ratio")))
