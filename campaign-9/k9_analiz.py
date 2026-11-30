#!/usr/bin/env python3
"""Kampanya-9 analizi. Kosumdan ONCE yazildi (1 Ara 2026); on-kayittaki olcutleri ve siniflamayi hesaplar.
Tasarim: CMD-Teorem/docs/kampanya-9-tasarim-2026-11-30.md.
Hukum (verdict byte, magic C3 02): fire = not(soe or mi_R0) and lf_sign  (K8 ile ayni; degismedi).
Kollar: k9sym (SYM-NULL, simetrik yol, x' = x), k9asym (ASYM-ZERO, yol yalniz T_c'de, x' = x),
        k9ev16 / k9ev64 / k9ev256 / k9ev1024 (simetrik yol + evict d satir).
Cift duzeyi veriler: k6_pos_f / k6_neg_f (isaret sayilari) ve tani yerlesimi v4 (k9_ord, k9_sgn_f, k9_tie_f).
kullanim: python3 k9_analiz.py verdicts.jsonl"""
import json
import random
import statistics as st
import sys
from math import comb

r = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
NP = 23
ARMS = ["k9sym", "k9asym", "k9ev16", "k9ev64", "k9ev256", "k9ev1024"]
MODE = {"warmup": 85, "k9sym": 85, "k9asym": 85, "k9ev16": 89, "k9ev64": 89, "k9ev256": 89, "k9ev1024": 89}
K6DOSE = {"warmup": 0, "k9sym": 0, "k9asym": 0, "k9ev16": 3, "k9ev64": 3, "k9ev256": 3, "k9ev1024": 1}
K9FLAGS = {"warmup": 0x13, "k9sym": 0x13, "k9asym": 0x12, "k9ev16": 0x15, "k9ev64": 0x15, "k9ev256": 0x15, "k9ev1024": 0x15}
K9DOSE = {"warmup": 0, "k9sym": 0, "k9asym": 0, "k9ev16": 4, "k9ev64": 6, "k9ev256": 8, "k9ev1024": 10}
PERM = 20000
RNG = random.Random(20261201)


def fisher2(a, b, c, d):  # iki yonlu, [[a, b], [c, d]]
    n = a + b + c + d; r1 = a + b; c1 = a + c
    p = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))


def binom2(k, n):  # iki yonlu isaret testi, p = 1/2
    if n == 0:
        return 1.0
    m = min(k, n - k)
    return min(1.0, 2 * sum(comb(n, x) for x in range(m + 1)) / 2 ** n)


def binom1_upper(k, n):  # tek yonlu P(X >= k), p = 1/2
    return sum(comb(n, x) for x in range(k, n + 1)) / 2 ** n


def cp_upper(k, n, a=0.05):  # Clopper-Pearson iki yonlu %95 araligin ust ucu (ikiye bolme)
    if k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        tail = sum(comb(n, x) * mid ** x * (1 - mid) ** (n - x) for x in range(0, k + 1))
        lo, hi = (mid, hi) if tail > a / 2 else (lo, mid)
    return (lo + hi) / 2


def cp_lower(k, n, a=0.05):
    if k == 0:
        return 0.0
    return 1.0 - cp_upper(n - k, n, a)


popc = lambda v: bin(v).count("1")

print("kayit: %d | kabul: %d | kural=sign: %d | layout 3: %d | n = 23: %d | k9_ok: %d | pstate 16: %d | soe: %d | pmu_live: %d" % (
    len(r), sum(bool(x.get("accepted")) for x in r), sum(x.get("verdict_rule") == "sign" for x in r),
    sum(x.get("layout") == 3 for x in r), sum(x.get("n") == NP for x in r), sum(bool(x.get("k9_ok")) for x in r),
    sum(x.get("pstate_ratio") == 16 for x in r), sum(bool(x.get("soe_fired")) for x in r), sum(bool(x.get("pmu_live")) for x in r)))


def consistent(x):
    """Olcut (e): kayit kabul, dogru imaj, hukum iki yoldan ayni, v4 blogu sayaclarla birebir."""
    L = x.get("arm_label")
    if L not in MODE:
        return False
    if not (x.get("accepted") and x.get("verdict_rule") == "sign" and x.get("layout") == 3 and x.get("n") == NP
            and x.get("k6_pairs") == NP and x.get("diag_mode") == MODE[L] and x.get("k6_dose") == K6DOSE[L]
            and x.get("k6_lf_decided") and x.get("pmu_live")):
        return False
    if not (x.get("k9_ok") and x.get("k9_np") == NP and x.get("k9_flags") == K9FLAGS[L] and x.get("k9_dose_log2") == K9DOSE[L]):
        return False
    pf, qf = x["k6_pos_f"], x["k6_neg_f"]
    mask = (1 << NP) - 1
    sg, ti = x["k9_sgn_f"], x["k9_tie_f"]
    if (sg | ti | x["k9_ord"] | x["k9_sgn_t"]) & ~mask or sg & ti:
        return False
    if popc(sg) != pf or popc(ti) != NP - pf - qf or popc(x["k9_sgn_t"]) != x["k6_pos_t"]:
        return False
    return (bool(x["lf_fired"]) == (max(pf, qf) >= 20) == bool(x["k6_lf_sign"])
            and bool(x["fire_cmd"]) == ((not x["soe_fired"]) and (not x["timing_fired"]) and bool(x["lf_fired"])))


bad = [i for i, x in enumerate(r) if not consistent(x)]
print("olcut (e) -- tutarsiz / yanlis imaj / kabul edilmemis kayit idx: %s" % bad)
excl = [i for i, x in enumerate(r) if x.get("arm_label") != "warmup" and x.get("pstate_ratio") != 16]
print("birincil kumeden cikarilan idx (pstate != 16, on-kayitli): %s" % excl)
A = {L: [x for i, x in enumerate(r) if x.get("arm_label") == L and i not in excl and i not in bad] for L in ARMS}
c = lambda a, k: sum(bool(x[k]) for x in a)

print("\nkol        n | HUKUM soe mi(R0) lf(isaret) FIRE | p:q (cift, esitsiz) | p>q / q>p boot | kayma medyan [min..maks] | mu_fo medyan")
for L, a in A.items():
    if not a:
        continue
    P = sum(x["k6_pos_f"] for x in a); Q = sum(x["k6_neg_f"] for x in a)
    d = [x["mu_fc"] - x["mu_fo"] for x in a]
    print("%-9s %2d |   %2d   %2d      %2d      %2d  | %4d:%-4d          | %2d / %2d        | %d [%d..%d] | %d" % (
        L, len(a), c(a, "soe_fired"), c(a, "timing_fired"), c(a, "lf_fired"), c(a, "fire_cmd"), P, Q,
        sum(x["k6_pos_f"] > x["k6_neg_f"] for x in a), sum(x["k6_neg_f"] > x["k6_pos_f"] for x in a),
        st.median(d), min(d), max(d), st.median(x["mu_fo"] for x in a)))


def signs(x):
    """Analiz edilen ciftlerin isaret dizisi: +1 (T_c > T_o), -1 (T_c < T_o), 0 (esit); ve sira bitleri."""
    s = [(1 if (x["k9_sgn_f"] >> k) & 1 else (0 if (x["k9_tie_f"] >> k) & 1 else -1)) for k in range(NP)]
    o = [(x["k9_ord"] >> k) & 1 for k in range(NP)]
    return s, o


def lag1(seq_list):
    return sum(sum(s[k] * s[k + 1] for k in range(len(s) - 1)) for s in seq_list)


def runs(seq_list):
    tot = 0
    for s in seq_list:
        u = [v for v in s if v != 0]
        tot += (1 + sum(u[k] != u[k + 1] for k in range(len(u) - 1))) if u else 0
    return tot


def perm_test(seq_list, stat):
    """Boot ici permutasyon (esitlik konumlari sabit, esitsiz isaretler karistirilir); iki yonlu."""
    obs = stat(seq_list)
    def shuf(s):
        idx = [k for k, v in enumerate(s) if v != 0]
        vals = [s[k] for k in idx]
        RNG.shuffle(vals)
        t = list(s)
        for k, v in zip(idx, vals):
            t[k] = v
        return t
    null = [stat([shuf(s) for s in seq_list]) for _ in range(PERM)]
    mu = sum(null) / len(null)
    p = (1 + sum(abs(v - mu) >= abs(obs - mu) - 1e-12 for v in null)) / (1 + len(null))
    return obs, mu, p


S, Z = A["k9sym"], A["k9asym"]
if S and Z:
    Ps = sum(x["k6_pos_f"] for x in S); Qs = sum(x["k6_neg_f"] for x in S)
    Pz = sum(x["k6_pos_f"] for x in Z); Qz = sum(x["k6_neg_f"] for x in Z)
    lean_s = [x for x in S if x["k6_pos_f"] != x["k6_neg_f"]]
    up_s = sum(x["k6_pos_f"] > x["k6_neg_f"] for x in lean_s)
    pa1 = binom2(Ps, Ps + Qs)
    pa2 = binom2(up_s, len(lean_s))
    a_ok = pa1 >= 0.01 and pa2 >= 0.01
    lf_s = c(S, "lf_fired")
    b_ok = lf_s <= 1
    pc1 = binom1_upper(Pz, Pz + Qz)
    pc2 = fisher2(Pz, Qz, Ps, Qs)
    c_ok = pc1 < 0.001 and pc2 < 0.001
    seqS = [signs(x)[0] for x in S]
    t1 = perm_test(seqS, lag1)
    t2 = perm_test(seqS, runs)
    # isaret x sira biti (esitsiz ciftler, birlesik)
    n11 = n10 = n01 = n00 = 0
    for x in S:
        s, o = signs(x)
        for k in range(NP):
            if s[k] == 0:
                continue
            if s[k] > 0 and o[k]: n11 += 1
            elif s[k] > 0: n10 += 1
            elif o[k]: n01 += 1
            else: n00 += 1
    p3 = fisher2(n11, n10, n01, n00)
    d_ok = t1[2] >= 0.01 and t2[2] >= 0.01 and p3 >= 0.01
    e_ok = not bad
    print("\n== ON-KAYITLI OLCUTLER ==")
    print("  (a) SYM-NULL simetri: cift duzeyi %d:%d, iki yonlu isaret p = %.3g; egilimli boot %d/%d p>q, iki yonlu binom p = %.3g -> %s" % (
        Ps, Qs, pa1, up_s, len(lean_s), pa2, "SAGLANDI" if a_ok else "SAGLANMADI"))
    print("  (b) SYM-NULL hukumdeki isaret kurali (lf) <= 1/%d: %d -> %s  (hukum FIRE: %d)" % (len(S), lf_s, "SAGLANDI" if b_ok else "SAGLANMADI", c(S, "fire_cmd")))
    print("  (c) mekanizma: ASYM-ZERO %d:%d, tek yonlu p = %.3g; ASYM vs SYM cift duzeyi Fisher iki yonlu p = %.3g -> %s" % (
        Pz, Qz, pc1, pc2, "SAGLANDI" if c_ok else "SAGLANMADI"))
    print("  (d) bagimsizlik (SYM-NULL, %d permutasyon): lag-1 T = %d (null ort. %.1f) p = %.3g; runs = %d (null ort. %.1f) p = %.3g; isaret x sira Fisher p = %.3g [%d %d / %d %d] -> %s" % (
        PERM, t1[0], t1[1], t1[2], t2[0], t2[1], t2[2], p3, n11, n10, n01, n00, "SAGLANDI" if d_ok else "SAGLANMADI"))
    print("  (e) her kayit tutarli, dogru imaj, v4 blogu sayaclarla birebir: %s" % ("SAGLANDI" if e_ok else "SAGLANMADI (%d kayit)" % len(bad)))
    if a_ok and b_ok and c_ok and d_ok and e_ok:
        cls = "BASARI"
    elif c_ok and e_ok:
        cls = "KISMI (mekanizma ve tutarlilik tamam; simetri, yanlis alarm ya da bagimsizlik olcutu kaldi)"
    else:
        cls = "BASARISIZ (mekanizma ya da tutarlilik olcutu kaldi)"
    print("  SINIF: %s" % cls)

    print("\n== IKINCIL (tanimlayici, olcut degil) ==")
    print("  doz-yanit (simetrik yol): kol | lf | FIRE | Clopper-Pearson %95 (lf)")
    for L in ("k9sym", "k9ev16", "k9ev64", "k9ev256", "k9ev1024"):
        a = A[L]
        if a:
            k = c(a, "lf_fired")
            print("    %-9s %2d/%-2d | %2d/%-2d | [%.2f, %.2f]" % (L, k, len(a), c(a, "fire_cmd"), len(a), cp_lower(k, len(a)), cp_upper(k, len(a))))
    for L in ("k9ev16", "k9ev64", "k9ev256", "k9ev1024"):
        a = A[L]
        if a and c(a, "lf_fired") * 2 > len(a):
            print("  lf orani %%50'yi gecen en kucuk doz: %s" % L); break
    Pts = sum(x["k6_pos_t"] for x in S); Qts = sum(x["k6_neg_t"] for x in S)
    Ptz = sum(x["k6_pos_t"] for x in Z); Qtz = sum(x["k6_neg_t"] for x in Z)
    print("  kaba isaret: SYM %d:%d (p = %.3g) | ASYM %d:%d (p = %.3g) | kaba isaret raporu: SYM %d/%d, ASYM %d/%d" % (
        Pts, Qts, binom2(Pts, Pts + Qts), Ptz, Qtz, binom2(Ptz, Ptz + Qtz), c(S, "k6_mi_sign"), len(S), c(Z, "k6_mi_sign"), len(Z)))
    print("  kontrol egilimi (K6-K8'de q > p): SYM-NULL q > p boot %d/%d" % (sum(x["k6_neg_f"] > x["k6_pos_f"] for x in lean_s), len(lean_s)))
    print("  tasma (mu_fo medyan): " + ", ".join("%s %d" % (L, st.median(x["mu_fo"] for x in A[L])) for L in ARMS if A[L]))
    print("  sira bitleri dengesi (SYM-NULL, analiz edilen ciftler): 1 olan %d / %d" % (
        sum(signs(x)[1].count(1) for x in S), NP * len(S)))
    w = r[0]
    print("  isinma: kol=%s kural=%s k9_ok=%s lf=%s fire=%s p/q=%s/%s mu_fo=%s pstate=%s" % (
        w.get("arm_label"), w.get("verdict_rule"), w.get("k9_ok"), w.get("lf_fired"), w.get("fire_cmd"),
        w.get("k6_pos_f"), w.get("k6_neg_f"), w.get("mu_fo"), w.get("pstate_ratio")))
    print("  cikarilan kayitlar: %s" % [(i, r[i].get("arm_label"), r[i].get("pstate_ratio")) for i in sorted(set(excl) | set(bad))])
