## 2026-12-01 — KAMPANYA-12 ÖN-KAYIT (ilk boot'tan önce; bu girdi değişmez)

**Soru**
- Son aracın null sonucu (K10: 60 boot, K11: 20 boot) tek oturuma ve tek ikiliye dayanıyor. K7 imajın önemli olduğunu gösterdi, ama yerleşimi yalıtmadı.
- K12 iki şeyi sınar: (1) aynı imajda null, farklı oturumlarda tutuyor mu; (2) aynı kaynaktan, yalnız yerleşimi farklı dört imajda tutuyor mu.
- Kaynak: kullanıcının ilettiği dış okuma (1 Ara gece); hazırlık bu öneri üzerine yapıldı.

**Değişiklik** (K11 ağacının üstüne, `#if` korumalı)
- `EXTP_LAYOUT_ID`, `EXTP_LAYOUT_PAD_TEXT`, `EXTP_LAYOUT_PAD_DATA`: null imajının yerleşim varyantı.
  - `.text`: açılışta bir kez çağrılan bir işlevin içinde, üzerinden atlanan PAD_TEXT bayt NOP.
  - `.data`: açılışta bir kez dokunulan PAD_DATA bayt ilklendirilmiş veri.
  - Dolgu ölçüm sırasında ne koşar ne okunur. v4 doz baytı (null imajda 0) yerleşim kimliğini taşır; her kayıt hangi imajdan geldiğini söyler.
- Dolgu boyları seçilmedi, çekildi: python `random.Random(20261202)`, dört kez `(randrange(1,65536), randrange(1,65536))` = (text, data).
- Yama: patch_k12.py (md5 5ee1d4e5…), fark dosyası k12.patch (c16f86a5…). Yedek: `/root/extp-backups/2026-12-02-pre-k12`.
- QEMU (dört varyant): 68 koşu, 68 aynı mesaj, başka mesaj 0, çıkış sayıları eşit, `soe` = 0, bayraklar 0x73, doz baytı 1 / 2 / 3 / 4. `vcpu.c` geri yüklendi.
- Yerleşim gerçekten değişti (ELF simgeleri): `main` 0x403c5f (dolgusuz) → 0x406757 / 0x408bf7 / 0x40f75c / 0x405e66; sayaç yakalama ve yürüyüş-boşaltma işlevleri de aynı ölçüde kaydı. Dolgudan önce bağlanan kod (ör. `extp_cmos_hi_write`) kaymadı.

**İmajlar** (md5)

| kol | imaj | text dolgu | data dolgu | md5 |
|---|---|---|---|---|
| k11null | extp-vmm-k11-null-image-x86_64-pc99 (K11'in imajı, yeniden derlenmedi) | — | — | df75d061b45d45b4c122fd8b133d31cd |
| k12L1 | extp-vmm-k12-L1-image-x86_64-pc99 | 10 984 | 39 980 | 29a6c8684fb7bd810f78d8153ca86bce |
| k12L2 | extp-vmm-k12-L2-image-x86_64-pc99 | 20 360 | 768 | 8a009a11b73af7ff816b0b7a0b09acc3 |
| k12L3 | extp-vmm-k12-L3-image-x86_64-pc99 | 47 853 | 57 453 | 668c2de0fdb14f354d9e61f94445dcab |
| k12L4 | extp-vmm-k12-L4-image-x86_64-pc99 | 8 695 | 59 158 | 6bb2713f441b59995812ef5892802c7c |

- Çekirdek değişmedi: 692f7f556c29d32db37a3b64d00d7fb9. Kaynak yorumlarındaki ve yedek dizinindeki "2026-12-02" tarihi yanlış yazıldı; yama ve imajlar 1 Aralık 2026 gecesi üretildi.
- K12 ağacından dolgusuz derleme K11 null imajını bayt bayt üretmiyor (md5 fa7c5bc8…; yama satır eklediği için kaynak satır numaraları kayıyor). Bu yüzden k11null kolu K11'in kendi imajıyla koşar; varyantlar ondan dolgu ve bu satır numarası farkıyla ayrılır.

**Betikler (sha256)**

| dosya | sha256 |
|---|---|
| k12_analiz.py | 523a3e86e5076088e3d07c43266c8ca83870a34878af7efa490f115dcbb25467 |
| k12_next.sh | d4c1eef9bbb69b981f98a5a472608c11688d9f46ba0cda0f9476101656e081b9 |
| k12_watch_auto.sh | 77c2e96c9c5d2983a5b9cf91ec55bf89daadbd8841f819970e6bc1618a1263a4 |
| adim0-efi-k12.sh | 836338ef139cf013c575823dc3763cd3b82b1229c16f0c6dacc62a3daf9511ee |

Okuyucu K9–K11'dekiyle aynı (v5).

**Düzen.** Üç oturum, toplam 213 boot.
- Her oturum ayrı kampanya dizini (campaign-12-s1, -s2, -s3) ve ayrı sıra tohumu; 71 boot.
- idx 0 ısınma (k11null, atılır). idx 1–70: 10 blok × 7 (3 k11null, k12L1, k12L2, k12L3, k12L4), blok içi rastgele.
- Oturumlar en az iki ayrı takvim gününe yayılır; ardışık iki oturum arasında en az 3 saat ve laptopun tam kapatılıp açılması vardır.
- Otomatik reboot ve durma koşulları K11 ile aynı.
- Toplam: k11null 90 boot, her varyant 30 boot.

**Ölçütler.** Birincil küme: tutarlı kayıtlar, pstate = 16, üç oturum birlikte.

| ölçüt | koşul |
|---|---|
| (a) aynı imaj | işaret kuralı k11null boot'larının hiçbirinde ateşlemez |
| (b) yerleşimler | işaret kuralı k12L1–L4 boot'larının hiçbirinde ateşlemez |
| (c) eğilim | beş imajın sıra dengeli θ'ları homojen (Cochran Q, sd 4, p ≥ 0.05) **ve** beş imaj birlikte θ'nın %95 aralığı [0.46, 0.54] içinde |
| (d) soe | hiçbir boot'ta `soe` = 1 çıkmaz |
| (e) geçerlilik | her kayıt tutarlı ve doğru imajdan (bayrak, doz baytı, popcount, hüküm formülü); üç oturum da tam |

| sınıf | koşul |
|---|---|
| GEÇERSİZ | (e) tutmuyor |
| DESTEKLENDİ | (a), (b), (c), (d) tutuyor |
| KISMİ | en az biri tutmuyor; hangisi olduğu yazılır |

**(c)'deki aralık neden [0.46, 0.54].**
- K11'in null kestirimi 0.492 idi (görülmüş veri). 4 800 çiftle "aralık 0.5'i içerir" ölçütü, seviyeyi fark edilir biçimde değiştirmeyen bir eğilimde de düşer.
- θ = 0.46 ya da 0.54'te, çiftler bağımsız eğilirse, boot başına seviye 9.7 × 10⁻⁴'tür: nominalin 1.98 katı. Ölçüt "veriyle bağdaşan her eğilim seviyeyi en çok iki katına çıkarır" der.
- Aralığın 0.5'i içerip içermediği ikincil olarak raporlanır. Bu sınır K11 verisi görüldükten sonra seçildi; K12 verisi görülmeden.

**Yanlış "kısmi" olasılığı.** Gerçek durum tam homojen ve θ = 0.5 ise (c)'nin Q bölümü %5 olasılıkla düşer. Bu kabul edildi.

**Güç (önceden yazılı).** Varyant başına 30 boot yaklaşık 690 çifttir; θ'nın standart hatası ~0.019. Tek bir imajda 0.05'ten küçük bir eğilim farkı büyük olasılıkla görülmez.

**İkincil (ölçüt değil)**
- lf oranının tek yönlü %95 üst sınırı: k11null yalnız bu kampanya (90 boot, sıfır ateşte %3.3); K11'in 20 boot'u ile (110, %2.7); beş imaj birlikte (210, %1.4; tek bir imajın oranı değil, tasarımın bu beş imajdaki ortalaması).
- k11null için oturumlar arası Cochran Q (sd 2).
- Eşikli ince cümle (rapor biti) ve MI cümlesi: imaj başına ateş sayıları, homojenlik için permütasyon testi (20 000 permütasyon, tohum 12). K7'nin "imaj önemli" bulgusunun bu araçtaki doğrudan sınaması budur.
- Boot-kümeli %95 aralıklar (boot'lar yeniden örneklenir, 2 000 tekrar, tohum 12).
- Kol başına p:q, sıra etkisi, hüküm sayıları.

**Okuma sınırı (önceden yazılı).**
- Beş imaj tek kaynaktan, tek makinede, tek konuk ve tek sayaç olayıyla. (b) ve (c) tutarsa bu "bu dört dolgu yerleşiminde null bozulmadı" demektir; her yerleşim için bir kanıt değildir.
- Dolgu, kodun ve verinin adresini kaydırır; bağlama sırasını, hizalamayı ya da derleyici kararlarını değiştirmez.
- Tespit tarafı bu kampanyada ölçülmez (tahliye kolu yok).

**Kuru koşu** (sahte_k12.py; K11 null kayıtlarından türetilmiş sahte kayıtlar, 3 × 71): ok → DESTEKLENDİ; bir varyant eğik → KISMİ (c); k11null'da bir ateş → KISMİ (a); bir boot'ta soe → KISMİ (d); yanlış doz baytı → GEÇERSİZ; eksik oturum → GEÇERSİZ.

**Dış zaman damgası:** github cmd-preregistrations/campaign-12, ilk boot'tan önce.
