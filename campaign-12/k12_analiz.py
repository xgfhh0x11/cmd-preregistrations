#!/usr/bin/env python3
"""Kampanya-12 analizi. Kosumdan ONCE yazildi (1 Ara 2026).
Soru: son aracin (simetrik yol + ayni mesaj + soe cikis sayisi denetimi) null'u oturumlar ve imaj
yerlesimleri arasinda tutuyor mu?
Kollar (hepsi null; v4 bayraklari 0x73):
  k11null         K11'in null imaji, degismedi (doz bayti 0)
  k12L1..k12L4    ayni kaynaktan yerlesim varyantlari: .text ve .data dolgusu (doz bayti 1..4 = yerlesim kimligi)
Duzen: uc oturum (campaign-12-s1, -s2, -s3), her biri 71 boot: isinma + 10 blok x [3 k11null, L1, L2, L3, L4].
On-kayitli olcutler (birincil kume: tutarli kayitlar, pstate 16; uc oturum birlikte):
  (a) ayni imaj:   isaret kurali k11null boot'larinin HICBIRINDE atesleme yapmaz
  (b) yerlesimler: isaret kurali k12L1..L4 boot'larinin HICBIRINDE atesleme yapmaz
  (c) egilim:      bes imajin sira dengeli theta'lari homojen (Cochran Q, sd 4, p >= 0.05) VE
                   bes imaj birlikte sira dengeli theta'nin %95 araligi [0.46, 0.54] icinde kalir
                   (bu aralikta, ciftler bagimsiz egilirse, boot basina seviye nominalin en cok ~2 katidir;
                   araligin 0.5'i icerip icermedigi ikincil olarak raporlanir)
  (d) soe:         hicbir boot'ta soe = 1 cikmaz
  (e) gecerlilik:  her kayit tutarli ve dogru imajdan; uc oturum da tam (71 kayit)
Sinif: GECERSIZ ((e) tutmuyorsa) | DESTEKLENDI (a, b, c, d) | KISMI (hangisi tutmadigi yazilir).
kullanim: python3 k12_analiz.py s1/verdicts.jsonl s2/verdicts.jsonl s3/verdicts.jsonl"""
import json
import random
import sys
from math import comb, exp, sqrt

NP = 23
NSES = 3
PER = 71
ARMS = ("k11null", "k12L1", "k12L2", "k12L3", "k12L4")
VAR = ARMS[1:]
DL = {"warmup": 0, "k11null": 0, "k12L1": 1, "k12L2": 2, "k12L3": 3, "k12L4": 4}
popc = lambda v: bin(v).count("1")

ses = []
for path in sys.argv[1:]:
    ses.append([json.loads(l) for l in open(path) if l.strip()])
r = [(s, i, x) for s, rows in enumerate(ses) for i, x in enumerate(rows)]


def binom2(k, n):
    if n == 0:
        return 1.0
    m = min(k, n - k)
    return min(1.0, 2 * sum(comb(n, x) for x in range(m + 1)) / 2 ** n)


def consistent(x):
    L = x.get("arm_label")
    if L not in DL:
        return False
    if not (x.get("accepted") and x.get("verdict_rule") == "sign" and x.get("layout") == 3 and x.get("n") == NP
            and x.get("k6_pairs") == NP and x.get("diag_mode") == 85 and x.get("k6_dose") == 0
            and x.get("k6_lf_decided") and x.get("pmu_live")):
        return False
    if not (x.get("k9_ok") and x.get("k9_np") == NP and x.get("k9_flags") == 0x73 and x.get("k9_dose_log2") == DL[L]):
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


def cochran(groups):
    """Cochran Q of the order-balanced fractions; returns (Q, df, p) with the closed-form chi-square tail for even df."""
    est = [theta(g)[:2] for g in groups]
    if any(t is None or s is None or s == 0 for t, s in est):
        return None, None, None
    w = [1 / s ** 2 for _, s in est]
    m = sum(wi * t for wi, (t, _) in zip(w, est)) / sum(w)
    q = sum(wi * (t - m) ** 2 for wi, (t, _) in zip(w, est))
    df = len(groups) - 1
    assert df in (2, 4)
    p = exp(-q / 2) * (1 + q / 2 if df == 4 else 1)
    return q, df, p


def perm_counts(groups, key, nperm=20000, seed=12):
    """Monte-Carlo permutation test of homogeneity of a per-boot bit across groups (chi-square statistic)."""
    bits = [[1 if x.get(key) else 0 for x in g] for g in groups]
    sizes = [len(b) for b in bits]
    allb = [v for b in bits for v in b]
    tot, n = sum(allb), len(allb)
    if tot == 0 or tot == n:
        return [sum(b) for b in bits], 1.0

    def stat(seq):
        s, i = 0.0, 0
        for m in sizes:
            k = sum(seq[i:i + m]); i += m
            e = m * tot / n
            s += (k - e) ** 2 / e
        return s
    obs = stat(allb)
    rng = random.Random(seed)
    ge = 0
    for _ in range(nperm):
        rng.shuffle(allb)
        if stat(allb) >= obs - 1e-12:
            ge += 1
    return [sum(b) for b in bits], (ge + 1) / (nperm + 1)


def boot_ci(a, nrep=2000, seed=12):
    """Boot-clustered percentile interval for the order-balanced fraction (resampling boots)."""
    if len(a) < 2:
        return None
    rng = random.Random(seed)
    v = []
    for _ in range(nrep):
        t = theta([a[rng.randrange(len(a))] for _ in a])[0]
        if t is not None:
            v.append(t)
    v.sort()
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


print("oturum: %d | kayit: %s | kabul: %d | kural=sign: %d | k9_ok: %d | pstate 16: %d" % (
    len(ses), [len(s) for s in ses], sum(bool(x.get("accepted")) for _, _, x in r),
    sum(x.get("verdict_rule") == "sign" for _, _, x in r), sum(bool(x.get("k9_ok")) for _, _, x in r),
    sum(x.get("pstate_ratio") == 16 for _, _, x in r)))
bad = [(s + 1, i) for s, i, x in r if not consistent(x)]
excl = [(s + 1, i) for s, i, x in r if x.get("arm_label") != "warmup" and x.get("pstate_ratio") != 16]
complete = len(ses) == NSES and all(len(s) == PER for s in ses)
print("olcut (e) tutarsiz / yanlis imaj (oturum, idx): %s | cikarilan (pstate != 16): %s | uc oturum tam: %s" % (bad, excl, complete))
ok = lambda s, i: (s + 1, i) not in bad and (s + 1, i) not in excl
A = {L: [x for s, i, x in r if x.get("arm_label") == L and ok(s, i)] for L in ARMS}
AS = {(L, s): [x for s2, i, x in r if s2 == s and x.get("arm_label") == L and ok(s2, i)] for L in ARMS for s in range(len(ses))}


def line(name, a):
    if not a:
        print("%-12s  0 boot" % name)
        return
    lf = sum(bool(x["lf_fired"]) for x in a); fire = sum(bool(x["fire_cmd"]) for x in a)
    soe = sum(bool(x["soe_fired"]) for x in a); mi = sum(bool(x["timing_fired"]) for x in a)
    r0 = sum(bool(x.get("lf_fired_b")) for x in a)
    th, se, t = theta(a)
    P = sum(x["k6_pos_f"] for x in a); Q = sum(x["k6_neg_f"] for x in a)
    first = t[0] + t[3]; tot = sum(t)
    ths = "sira dengeli theta = %.4f [%.4f, %.4f]" % (th, th - 1.96 * se, th + 1.96 * se) if th is not None else "sira dengeli theta = -"
    print("%-12s %3d boot | lf %d FIRE %d soe %d mi %d R0-ince %d | p:q %d:%d (iki yonlu p = %.3g) | %s | once kosan daha cok %d/%d (p = %.2g)" % (
        name, len(a), lf, fire, soe, mi, r0, P, Q, binom2(P, P + Q), ths, first, tot, binom2(first, tot)))


for L in ARMS:
    line(L, A[L])
ALL = [x for L in ARMS for x in A[L]]
VARS = [x for L in VAR for x in A[L]]
line("varyantlar", VARS)
line("bes imaj", ALL)

n0 = len(A["k11null"]); lf0 = sum(bool(x["lf_fired"]) for x in A["k11null"])
nv = len(VARS); lfv = sum(bool(x["lf_fired"]) for x in VARS)
ca = n0 > 0 and lf0 == 0
cb = all(len(A[L]) > 0 for L in VAR) and lfv == 0
q, df, pq = cochran([A[L] for L in ARMS]) if all(A[L] for L in ARMS) else (None, None, None)
tha, sea, _ = theta(ALL) if ALL else (None, None, None)
cc = pq is not None and pq >= 0.05 and tha is not None and 0.46 <= tha - 1.96 * sea and tha + 1.96 * sea <= 0.54
soe_n = sum(bool(x["soe_fired"]) for x in ALL)
cd = bool(ALL) and soe_n == 0
if bad or not complete:
    cls = "GECERSIZ (tutarsiz kayit ya da eksik oturum)"
elif ca and cb and cc and cd:
    cls = "DESTEKLENDI"
else:
    cls = "KISMI (tutmayan: %s)" % ", ".join(n for n, k in (("a ayni imaj", ca), ("b yerlesimler", cb), ("c egilim", cc), ("d soe", cd)) if not k)
print("\n== ON-KAYITLI OLCUTLER ==")
print("  (a) ayni imaj:   k11null lf %d/%d -> %s" % (lf0, n0, ca))
print("  (b) yerlesimler: k12L1..L4 lf %d/%d -> %s" % (lfv, nv, cb))
if pq is not None and tha is not None:
    print("  (c) egilim:      Cochran Q = %.3f (sd %d, p = %.3g); bes imaj theta = %.4f [%.4f, %.4f] -> %s" % (
        q, df, pq, tha, tha - 1.96 * sea, tha + 1.96 * sea, cc))
else:
    print("  (c) egilim:      hesaplanamadi -> False")
print("  (d) soe:         %d boot -> %s" % (soe_n, cd))
print("  SINIF: %s" % cls)

print("\n== IKINCIL (olcut degil) ==")
if tha is not None:
    print("  bes imaj theta araligi 0.5'i iceriyor mu: %s" % (tha - 1.96 * sea <= 0.5 <= tha + 1.96 * sea))
ub = lambda n: 100 * (1 - 0.05 ** (1 / n)) if n else float("nan")
print("  lf oraninin tek yonlu %%95 ust siniri (0 gozlem varsayimiyla): k11null bu kampanya (%d boot) %.1f%%; K11'in 20 null boot'u ile (%d) %.1f%%; bes imaj birlikte (%d) %.1f%%" % (
    n0, ub(n0), n0 + 20, ub(n0 + 20), len(ALL), ub(len(ALL))))
for L in ARMS:
    print("  oturum bazinda %-8s: " % L + " | ".join(
        "s%d %d boot lf %d theta %s" % (s + 1, len(AS[(L, s)]), sum(bool(x["lf_fired"]) for x in AS[(L, s)]),
                                        ("%.3f" % theta(AS[(L, s)])[0]) if AS[(L, s)] and theta(AS[(L, s)])[0] is not None else "-")
        for s in range(len(ses))))
if len(ses) == NSES and all(AS[("k11null", s)] for s in range(NSES)):
    qs, dfs, ps = cochran([AS[("k11null", s)] for s in range(NSES)])
    if ps is not None:
        print("  k11null oturumlar arasi: Cochran Q = %.3f (sd %d, p = %.3g)" % (qs, dfs, ps))
if all(A[L] for L in ARMS):
    for key, name in (("lf_fired_b", "R0 ince cumle (esikli, rapor)"), ("timing_fired", "MI cumlesi")):
        cnt, pp = perm_counts([A[L] for L in ARMS], key)
        print("  %s, imaj basina ates: %s / %s; homojenlik permutasyon p = %.3g" % (name, cnt, [len(A[L]) for L in ARMS], pp))
for L in ARMS + ("bes imaj",):
    a = ALL if L == "bes imaj" else A[L]
    ci = boot_ci(a)
    if ci:
        print("  boot-kumeli %%95 aralik (2000 yeniden ornekleme) %-9s: [%.4f, %.4f]" % (L, ci[0], ci[1]))
for s, rows in enumerate(ses):
    if rows:
        w = rows[0]
        print("  isinma s%d: kol=%s k9_flags=%s doz=%s lf=%s p/q=%s/%s pstate=%s" % (
            s + 1, w.get("arm_label"), w.get("k9_flags"), w.get("k9_dose_log2"), w.get("lf_fired"),
            w.get("k6_pos_f"), w.get("k6_neg_f"), w.get("pstate_ratio")))
