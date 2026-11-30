## 2026-12-01 — KAMPANYA-9 ÖN-KAYIT (ilk boot'tan önce; bu girdi değişmez)

Tasarım: `docs/kampanya-9-tasarim-2026-11-30.md`. Son hali 1 Aralık değişiklikleriyle: ASYM-ZERO K9 ağacından derleniyor; (b) ölçütü hükmün lf'si; 9'luk bloklar. Kullanıcı tasarıma (30 Kas) ve başlatmaya (1 Ara, "K9'u başlatabilirsin") izin verdi.

**Hazırlık**
- CMOS desen testi 3 (30 Kas 23:48–23:52, iki reboot): 0x48–0x4F ve üst bank 0xA0–0xAF temiz; değerler geri yüklendi.
- Yama: `kampanya-9-hazirlik/kaynak/patch_k9.py` (md5 ec05d32d…). WSL ağacının yedeği `/root/extp-backups/2026-12-01-pre-k9`. Fark dosyası k9.patch (248 satır, md5 fa03699a…). extp_k9_layout.h md5 339fd5a5…
- `vcpu.c` yedekle aynı (a5e09061).
- Testler:
  - QEMU işlev testi, 6 kol: 68 koşu; simetrik kollarda T_orig yol koşusu 34, ASYM-ZERO'da 0; v4 satırı basılıyor; bayrak ve doz doğru. `vcpu.c` geri yüklendi.
  - Host gidiş-dönüş testi `test_k9.c`: 20 000 vaka, 0 hata.
  - Okuyucu v5 derleniyor.

**İmajlar (md5).** Çekirdek: 692f7f556c29d32db37a3b64d00d7fb9 (değişmedi).

| imaj | md5 |
|---|---|
| sym-null | a2baaf9b73eee16ee10cf459200e59d6 |
| asym-zero | a691835b10d83c361e986de2c41bf037 |
| sym-ev16 | 9d673204aa9fca3cb764b97d2a393843 |
| sym-ev64 | 99f87ed37d7aa58e8a7933729670adc6 |
| sym-ev256 | 3611aba4f1717b589e91bc9a0954a600 |
| sym-ev1024 | 0ec8e961b0ef3319bc1427c81715aa16 |

**Betikler (sha256)**

| dosya | sha256 |
|---|---|
| k9_analiz.py | 937f41ad7def9a9b0e7ccd5861bb010f9af8ea60663d42daa07d6c0d133ffadf |
| k9_next.sh | 8759ac0dba3b5a2955f0f030cd30f55307dbc44662683e1af4fb2764f97fe202 |
| k9_watch_auto.sh | 9d4faab04161f33436a63cfd2174cddf81feceb4a7c11cf6b1ed47db7ffc7c14 |
| adim0-efi-k9.sh | b5c4d75da1ca9ccd88995f5b4913e5fa2abe1e7d551e0ae3dbb6db9bc04cd4a2 |
| cmos_verdict_read.c | 60323cd95ebd85107f7e7cea719defbcc927f43b35804aa7ac4fb5024ba4e1e3 |
| cvio_k9.h | 266eec1465dfdc8de541e7f9db5dd785927ea5a575c7ce7af841a777a8cd0c5d |
| cmos_verdict_io.h | 7c8a9d1967db2666d19c9e66db0e79f9061c571c705faf040b770ca51b79cf7f |

**Düzen.** 91 boot.
- idx 0 ısınma (SYM-NULL imajı, atılır).
- idx 1–90: 10 blok × 9 (4 k9sym, 1 k9asym, 1 k9ev16, 1 k9ev64, 1 k9ev256, 1 k9ev1024), blok içi rastgele. Tohum init'te `order_seed.txt`'e yazılır.
- Otomatik reboot (`k9_watch_auto.sh`): UYARI, GÜÇ ya da hata olursa durur. Şarj kapısı var. pstate ≠ 16 olan kayıt birincil kümeden çıkarılır.

**Ölçütler** (`k9_analiz.py`; eşikler değişmez)
- (a) SYM-NULL'da simetri: birleşik çift düzeyinde iki yönlü işaret testi p ≥ 0.01 VE eğilimli boot'larda p>q sayısı için iki yönlü binom p ≥ 0.01.
- (b) SYM-NULL'da hükmün işaret kuralı (lf) ≤ 1/40 boot. Hükmün FIRE'ı raporlanır.
- (c) Mekanizma: ASYM-ZERO'da birleşik p > q, tek yönlü binom p < 0.001 VE ASYM ile SYM çift düzeyi oranları için iki yönlü Fisher p < 0.001.
- (d) Bağımsızlık (SYM-NULL): aşağıdaki üç testin hiçbiri 0.01'de reddetmiyor.
  - boot içi lag-1 işaret otokorelasyonu (boot içi permütasyon, 20 000, tohum 20261201);
  - runs (aynı permütasyon);
  - işaret × sıra biti 2×2 Fisher.
- (e) Tutarlılık: her kayıt kabul edilmiş, doğru imajdan (mode, K6 dozu, v4 bayrak ve dozu); v4 bitleri sayaçlarla birebir; hüküm iki yoldan aynı.

**Sınıf**
- BAŞARI: (a)–(e) hepsi.
- KISMİ: (c) ve (e) var, (a), (b) ya da (d) yok.
- BAŞARISIZ: (c) ya da (e) yok.

**İkincil (ölçüt değil)**
- doz–yanıt tablosu, Clopper–Pearson aralıklarıyla;
- %50'yi geçen en küçük doz;
- kaba işaret: SYM ile ASYM;
- kontrol eğiliminin sürüp sürmediği;
- taşma (mu_fo);
- sıra bitlerinin dengesi.

**Kuru koşu** (`kampanya-9-hazirlik/kuru-kosu/`)
- simetrik senaryo: BAŞARI;
- eğik senaryo: KISMİ, (a) ve (b) kaldı;
- bozuk kayıt: (e) idx 17'yi yakaladı.

**Dış zaman damgası:** Bu ön-kayıt şimdilik yalnız bu yerel günlükte. Dışarıya yazmak kullanıcının onayını ister; karar sorulacak.
