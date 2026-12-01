## 2026-12-01 — KAMPANYA-10 ÖN-KAYIT (ilk boot'tan önce; bu girdi değişmez)

**Hipotez (K9 sonrası, sonradan bulundu)**
- K9 simetrik null'unda sıra etkisi çıkarıldıktan sonra kalan küçük koşul etkisi θ = 0.458; K6–K8 kontrol eğilimi 0.457.
- Bu imajlarda iki koşul arasında tek kod farkı var: koşudan önce basılan konsol mesajı. cond-1'in mesajı daha uzun.
- Hipotez: kalan etki bu farktan geliyor.
- Kullanıcı sınamaya izin verdi (1 Ara: "sınayalım").

**Değişiklik**
- `EXTP_EQUAL_RUNMSG`: simetrik null imajında iki koşul birebir aynı mesajı basar (`[EXTp][RUN] run=%d (intervention path with x' = x)`). v4 bayraklarına b5 eklendi, böylece EQ imajı kayıttan ayırt edilebilir (0x33; K9 SYM 0x13).
- Başka hiçbir şey değişmez. Yamalar: patch_k10.py (md5 1c3b44d1…) ve patch_k10b.py (2e8193e6…); fark dosyası k10.patch (8c357249…). Yedek: `/root/extp-backups/2026-12-01-pre-k10`.
- QEMU: 68 koşu, 68 aynı mesaj, eski mesaj 0, bayrak 0x33. `vcpu.c` geri yüklendi.

**İmajlar**
- k10-eq: 62cdd20a4a2dc6ad420b70670fa8bab9 (yeni).
- k10sym kolu K9 SYM-NULL imajını değiştirmeden kullanır: a2baaf9b73eee16ee10cf459200e59d6.
- Çekirdek: 692f7f556c29d32db37a3b64d00d7fb9.

**Betikler (sha256)**

| dosya | sha256 |
|---|---|
| k10_analiz.py | b6e4b540229e5949d23dc62d988ebeb12694d0368849cc2a063595b619503396 |
| k10_next.sh | 8d40ba083c6489ff34befb2e4599571efcb9315df45226e3e5e66fb33a96f654 |
| k10_watch_auto.sh | 9d3ce7bab57aab729ad836b5b831b2d9c849b27f905ea2fad7cdd4e7e041e36e |
| adim0-efi-k10.sh | 7a8568823d8a6b0ffef751da5ac27b8ce2239e09db0b0e78fcf371e9e0d9316b |

Okuyucu K9'dakiyle aynı (v5).

**Düzen.** 81 boot.
- idx 0 ısınma (k10eq, atılır).
- idx 1–80: 20 blok × 4 (3 k10eq, 1 k10sym), blok içi rastgele.
- Otomatik reboot ve durma koşulları K9 ile aynı.

**Birincil ölçüt.** k10eq'da sıra dengeli θ = (P(T_c > T_o | T_c önce) + P(T_c > T_o | T_o önce)) / 2, %95 aralık normal yaklaşımla.

| sınıf | koşul |
|---|---|
| DESTEKLENDİ | aralık 0.5'i içerir ve 0.458'i dışlar |
| ÇÜRÜTÜLDÜ | aralık 0.458'i içerir ve 0.5'i dışlar |
| BELİRSİZ | diğer durumlar |
| GEÇERSİZ | tutarsız kayıt var (imaj, bayrak, popcount, hüküm) |

pstate ≠ 16 olan kayıt birincil kümeden çıkarılır.

**İkincil (ölçüt değil)**
- k10sym θ ve EQ − SYM farkı, aralıklarıyla;
- EQ'da sıra kontrollü keskin null testi;
- lf ve FIRE sayıları;
- sıra etkisi.

**Kuru koşu** (sahte_k10.py, 81 boot): θ_eq = 0.50 → DESTEKLENDİ; θ_eq = 0.458 → ÇÜRÜTÜLDÜ.

**Dış zaman damgası:** github cmd-preregistrations/campaign-10, ilk boot'tan önce.
