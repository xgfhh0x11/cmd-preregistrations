#!/usr/bin/env python3
"""Kampanya-11 analizi. Kosumdan ONCE yazildi (1 Ara 2026).
Soru: esit-mesajli simetrik aracta (son arac) isaret kurali null'da susuyor ve tahliyeyi goruyor mu;
soe'nun cikis sayisi denetimi acikken hic soe cikiyor mu.
Kollar (51 boot: isinma + 10 blok x [2 k11null, 1 k11ev64, 1 k11ev256, 1 k11ev1024]); hepsi K11 agacindan:
  k11null   simetrik yol + ayni mesaj + soe cikis sayisi denetimi; v4 bayraklari 0x73
  k11ev64 / k11ev256 / k11ev1024   ayni arac + tahliye; bayraklar 0x75, doz log2 6 / 8 / 10
On-kayitli olcutler (birincil kume: tutarli kayitlar, pstate 16):
  (a) null:    isaret kurali k11null boot'larinin HICBIRINDE atesleme yapmaz
  (b) tespit:  isaret kurali k11ev256 boot'larinin en az 9/10'unda VE k11ev1024 boot'larinin en az 9/10'unda ateslenir
               (kol 10 boot'tan az kaldiysa: en fazla bir boot haric hepsi)
  (c) soe:     hicbir kolda hicbir boot'ta soe = 1 cikmaz
  (e) gecerlilik: her kayit tutarli ve dogru imajdan
Sinif: GECERSIZ ((e) tutmuyorsa) | DESTEKLENDI (a, b, c) | KISMI (a, b, c'den en az biri tutmuyor; hangisi yazilir).
k11ev64 olcut tasimaz (K9'da isaretleri kaydirdi, atesleme yapmadi); ikincil olarak raporlanir.
kullanim: python3 k11_analiz.py verdicts.jsonl"""
import json
import sys
from math import comb, sqrt

r = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
NP = 23
ARMS = ("k11null", "k11ev64", "k11ev256", "k11ev1024")
FL = {"warmup": 0x73, "k11null": 0x73, "k11ev64": 0x75, "k11ev256": 0x75, "k11ev1024": 0x75}
MODE = {"warmup": 85, "k11null": 85, "k11ev64": 89, "k11ev256": 89, "k11ev1024": 89}
K6D = {"warmup": 0, "k11null": 0, "k11ev64": 3, "k11ev256": 3, "k11ev1024": 1}
DL = {"warmup": 0, "k11null": 0, "k11ev64": 6, "k11ev256": 8, "k11ev1024": 10}
popc = lambda v: bin(v).count("1")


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
            and x.get("k6_pairs") == NP and x.get("diag_mode") == MODE[L] and x.get("k6_dose") == K6D[L]
            and x.get("k6_lf_decided") and x.get("pmu_live")):
        return False
    if not (x.get("k9_ok") and x.get("k9_np") == NP and x.get("k9_flags") == FL[L] and x.get("k9_dose_log2") == DL[L]):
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
    if m1 == 0 or m0 == 0:
        return None, None, (n11, n10, n01, n00)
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
A = {L: [x for i, x in enumerate(r) if x.get("arm_label") == L and i not in bad and i not in excl] for L in ARMS}

S = {}
for L in ARMS:
    a = A[L]
    lf = sum(bool(x["lf_fired"]) for x in a); fire = sum(bool(x["fire_cmd"]) for x in a)
    soe = sum(bool(x["soe_fired"]) for x in a); mi = sum(bool(x["timing_fired"]) for x in a)
    S[L] = (len(a), lf, fire, soe, mi)
    if not a:
        print("%-9s  0 boot" % L)
        continue
    th, se, t = theta(a)
    P = sum(x["k6_pos_f"] for x in a); Q = sum(x["k6_neg_f"] for x in a)
    first = t[0] + t[3]; tot = sum(t)
    ths = "sira dengeli theta = %.4f [%.4f, %.4f]" % (th, th - 1.96 * se, th + 1.96 * se) if th is not None else "sira dengeli theta = -"
    print("%-9s %2d boot | lf %d FIRE %d soe %d mi %d | p:q %d:%d (iki yonlu p = %.3g) | %s | tablo %s | once kosan daha cok %d/%d (p = %.2g)" % (
        L, len(a), lf, fire, soe, mi, P, Q, binom2(P, P + Q), ths, t, first, tot, binom2(first, tot)))

n0, lf0 = S["k11null"][0], S["k11null"][1]
ca = n0 > 0 and lf0 == 0
need = lambda n: max(n - 1, 1)
cb = all(S[L][0] > 0 and S[L][1] >= need(S[L][0]) for L in ("k11ev256", "k11ev1024"))
cc = all(S[L][0] > 0 for L in ARMS) and sum(S[L][3] for L in ARMS) == 0
if bad:
    cls = "GECERSIZ (tutarsiz kayit var)"
elif ca and cb and cc:
    cls = "DESTEKLENDI"
else:
    cls = "KISMI (tutmayan: %s)" % ", ".join(n for n, ok in (("a null", ca), ("b tespit", cb), ("c soe", cc)) if not ok)
print("\n== ON-KAYITLI OLCUTLER ==")
print("  (a) null:   lf %d/%d -> %s" % (lf0, n0, ca))
print("  (b) tespit: ev256 lf %d/%d, ev1024 lf %d/%d -> %s" % (S["k11ev256"][1], S["k11ev256"][0], S["k11ev1024"][1], S["k11ev1024"][0], cb))
print("  (c) soe:    %d boot (tum kollar) -> %s" % (sum(S[L][3] for L in ARMS), cc))
print("  SINIF: %s" % cls)
print("\n== IKINCIL (olcut degil) ==")
if n0:
    print("  null icin lf oraninin tek yonlu %%95 ust siniri (0 gozlem varsayimiyla): %.1f%%" % (100 * (1 - 0.05 ** (1 / n0))))
print("  hukum (FIRE) / tutulan (lf var, FIRE yok): " + ", ".join("%s %d/%d" % (L, S[L][2], S[L][1] - S[L][2]) for L in ARMS))
w = r[0]
print("  isinma: kol=%s k9_flags=%s lf=%s p/q=%s/%s pstate=%s" % (w.get("arm_label"), w.get("k9_flags"), w.get("lf_fired"),
      w.get("k6_pos_f"), w.get("k6_neg_f"), w.get("pstate_ratio")))
