# Kampanya-9 — simetrik araç yolu, doz–yanıt ve bağımsızlık kaydı (TASARIM, 30 Kas 2026)

Durum: **tasarım taslağı**. Kullanıcı tasarıma izin verdi (30 Kas). Henüz kod, imaj, kurulum, boot ya da
ön-kayıt yok. Ön-kayıt bu belgenin onaylanmış halinden, imajlar kurulduktan ve md5'leri
yazıldıktan sonra, ilk boot'tan önce günlüğe girilecek. Çalıştırma kararı ayrıca kullanıcıda.

## 1. Neden (hakem turu 1)

Ayrıntı: `cmd-paper/hakem-turu-1-2026-11-30.md`, A2–A3 ve A5'in doz kısmı.

- **Seviye yanlış null'a karşı hesaplanıyor.** 2^-11 seviyesi, işaretlerin simetrik ve bağımsız olduğu null'a göre tanımlı. Gerçek bir müdahalede müdahale yolu hep T_c'de çalışıyor. K8'in sıfır-etki kolunda (x' = x) çift düzeyinde p:q = 343:116 (θ̂ = 0.747), 20 boot'un 20'sinde p > q. Bu eğilimle n = 23'te boot başına ateşleme olasılığı yaklaşık 0.13.
- **Kaynak kodda belli.** `EXTP_ZERO_EFFECT_ARM` müdahale yolunu (ekstra `WriteRegisters` IPC'si, kimlik değeri) yalnız cond-1 koşularında çalıştırıyor; cond-0 koşularında yol hiç yok (main.c:793–836). Sıra rastgelelemesi sırayı dengeler, bu koşul farkını dengelemez.
- **Kontrolde de zayıf bir eğilim var.** K6, K7 ve K8'de q > p; birleşik 627:745, p ≈ 0.0016.
- **Sıra kaydedilmiyor.** Analiz edilen çiftlerin sırası kayda geçmiyor (layout 3'te seed8 = 0). Koşu ya da çift düzeyinde işaret dizisi de dışa aktarılmıyor, bu yüzden çiftler arası bağımsızlık test edilemiyor.
- **Pozitif kontrolün dozu çok büyük.** Tek doz 1 024 satır (çift başına yaklaşık 8.6 σ). Eşik çevresinde güç eğrisi yok.

## 2. Soru

Q1 (birincil): Müdahale yolu iki koşuda da çalışınca, değer değişmiyorsa (x' = x), ince yüzeyde işaret simetrisi geri geliyor mu? Bu durumda hüküm yanlış alarm vermiyor mu?

Q2 (mekanizma): K8'deki eğilim, yolun yalnız T_c'de çalışmasından mı kaynaklanıyor? Asimetrik sıfır-etki kolu eğilimi tekrar üretirken simetrik kol üretmiyor mu?

Q3 (bağımsızlık): Simetrik null'da çift işaretleri bağımsız ve sıradan bağımsız görünüyor mu?

Q4 (doz–yanıt): Simetrik yol altında tahliye dozu küçüldükçe ince kural ve hüküm hangi oranda ateşliyor?

## 3. Mühendislik (uygulama sonra; burada gereksinim)

### 3.1 Yeni derleme seçeneği: `EXTP_SYMMETRIC_PATH`

`EXTP_K8` ve `EXTP_K6` gerektirir. cond-0 koşularında da müdahale yolu kimlik değeriyle çalışır:

    enabled = 1, after_event = 1, target_reg = R8, identity = 1

Bu, sıfır-etki kolunun cond-1 ayarıyla aynıdır. Kol başına davranış:

| Kol | cond-0 (T_o) | cond-1 (T_c) |
|---|---|---|
| **SYM-NULL** | yol, x' = x | yol, x' = x |
| **ASYM-ZERO** (K8 sıfır-etki imajının birebir eşi) | yol yok | yol, x' = x |
| **SYM-EVICT-d** | yol, x' = x | yol, x' = x; ayrıca PMU kenarından önce yürüyüş bölgesinin ilk d satırı CLFLUSH (`EXTP_EVICT_LINES = d`) |

Gerçek bir müdahale (x' ≠ x) bu tasarımda yalnız değer farkı taşır, bu kampanyada çalıştırılmaz.

**ASYM-ZERO yeniden kullanılır:** K8'in sıfır-etki imajı (`53323104…`), yeni imaj yapılmaz. Böylece K8'deki eğilimin tekrar üretilmesi, kodu değişmemiş bir imajla sınanır.

**[DEĞİŞTİ 2026-12-01, ön-kayıttan ve ilk boot'tan önce]** ASYM-ZERO, K8 imajı yerine K9 ağacından derlenir (`EXTP_ZERO_EFFECT_ARM`, `EXTP_SYMMETRIC_PATH` kapalı). Gerekçe: K7 imajın kendisinin oranları değiştirdiğini gösterdi. K8 imajı kullanılırsa SYM-NULL ile ASYM-ZERO arasındaki fark, simetriyle birlikte imaj farkını da içerir. Bu düzenlemede iki imaj yalnız müdahale yolunda ayrışıyor.

### 3.2 Yeni tanı alanları (layout 4)

Raporlar; karar bitlerine dokunmaz.

- **ORD:** analiz edilen n çiftinin sıra bitleri (takas maskesinin ısınma sonrası dilimi), 24 bit.
- **SGN:** ince yüzeyde çift başına işaret, 24 bit (1 = T_c > T_o).
- **TIE:** eşitlik maskesi, 24 bit.
- **XOR:** her bloğun kendi XOR'u.

Toplam yaklaşık 10 bayt. CMOS'ta yer gerekiyor; aday 0x40–0x4F (bu laptopta henüz sınanmadı). **Ön koşul:** desen sondası (yaz, reboot et, karşılaştır; 2–3 boot), eski yöntemle. Uygun yer çıkmazsa SGN ve TIE yerine çift başına 2 bitlik trit kodlaması (6 bayt) kullanılır.

**[UYGULAMA 2026-12-01]** Desen testi 3 (`kampanya-9-hazirlik/cmos_desen3.txt`, iki reboot): alt bankta 0x48–0x4F, üst bankta 0xA0–0xAF temiz. Kullanılan yer: üst bank 0xA0–0xAF, portlar 0x72/0x73. Yerleşim (`extp_k9_layout.h`):

| Bayt | İçerik |
|---|---|
| 0xA0–A2 | ORD |
| 0xA3–A5 | SGN (ince) |
| 0xA6–A8 | TIE (ince) |
| 0xA9–AB | SGN (zamanlama) |
| 0xAC | bayraklar |
| 0xAD | log2 doz |
| 0xAE | np |
| 0xAF | XOR |

Her analiz edilen çift fiziksel bir çift (çift 11–33). ORD biti `swapmask`'tan, analiz edilen çiftin fiziksel indeksiyle alınıyor.

**Okuyucu v5:** layout 4'ü ayrıştırır, `ord`, `sgn` ve `tie` alanlarını JSON'a yazar. **Hüküm baytı, magic C3 02 ve reducer değişmez.** Isabelle'e dokunulmaz.

### 3.3 Testler (kurulumdan önce)

- **QEMU işlev matrisi:** her kol için.
- **Host tutarlılık testi:** `p_f = popcount(SGN & ~TIE)`, `q_f = popcount(~SGN & ~TIE & mask_n)`. Bunlar layout 3'ün `p_f/q_f` alanlarıyla birebir aynı olmalı; aynı kontrol her kayıtta tekrarlanır.
- **K8 diferansiyel testi (4 117 vaka):** yeni başlıklarla tekrar geçmeli.

## 4. Kampanya düzeni

| Kol | Boot | İmaj |
|---|---|---|
| ısınma | 1 | SYM-NULL; analiz dışı |
| SYM-NULL | 40 | yeni |
| ASYM-ZERO | 10 | K8 sıfır-etki, yeniden kullanım |
| SYM-EVICT-16 | 10 | yeni |
| SYM-EVICT-64 | 10 | yeni |
| SYM-EVICT-256 | 10 | yeni |
| SYM-EVICT-1024 | 10 | yeni |
| **toplam** | **91** | |

- Rastgele bloklar (tohum kayıtlı), otomatik reboot (k8_watch_auto ile aynı durma koşulları), şarj kapısı. **[2026-12-01]** Bloklar 9'luk: her blokta 4 SYM-NULL, 1 ASYM-ZERO ve her dozdan 1; 10 blok ve 1 ısınma (SYM-NULL imajı).
- Süre yaklaşık 1.5–2 saat (boot başına ~1 dk).
- **Neden SYM-NULL 40 boot:** 920 çift (eşitlikler düşünce yaklaşık 850), 0.01 düzeyinde (normal yaklaşım) θ = 0.55'lik bir eğilimi yaklaşık %65, θ = 0.56'yı yaklaşık %85, θ = 0.58'i yaklaşık %98 güçle görür. K8'deki 0.747 eğilimi kesin görür. Boot düzeyinde 0/40 için üst sınır %7.2. Bu, seviyeyi doğrulamak için değil, eğilimin kaybolduğunu göstermek içindir; seviye iddiası çift düzeyi simetri ve bağımsızlık testlerine dayanır.

## 5. Ön-kayıtlı ölçütler (taslak)

| Ölçüt | Ne | Eşik |
|---|---|---|
| (a) | SYM-NULL'da simetri | Birleşik çift düzeyinde iki yönlü işaret testi p ≥ 0.01 VE eğilimli boot sayısında (p ≠ q) iki yönlü binom p ≥ 0.01 |
| (b) | SYM-NULL'da hükmün işaret kuralı (lf) | ≤ 1/40 (2026-12-01 kesinleşti: hükmün FIRE'ı değil lf; MI'ın geri tuttuğu ateşlemeler de sayılır, daha sıkı; FIRE raporlanır) |
| (c) | Mekanizma | ASYM-ZERO'da birleşik çift düzeyinde p > q, tek yönlü p < 0.001 VE ASYM-ZERO ile SYM-NULL oranları farklı, iki yönlü Fisher (çift düzeyi) p < 0.001 |
| (d) | Bağımsızlık (SYM-NULL) | Aşağıdaki üç testin hiçbiri 0.01'de reddetmiyor |
| (e) | Tutarlılık | Her kayıt kabul edilmiş, doğru imajdan, SGN/TIE ile p_f/q_f birebir, `verdict_rule = sign` (K8'in (d) ölçütü artı layout 4) |

(d)'nin üç testi, SYM-NULL çiftleri üzerinde:

1. Boot içi lag-1 işaret otokorelasyonu, birleşik permütasyon testi.
2. Wald–Wolfowitz runs testi (birleşik).
3. İşaret ile sıra biti arasındaki ilişki: 2×2 Fisher.

**Sınıf:**
- BAŞARI: (a)–(e) hepsi.
- KISMİ: (c) ve (e) sağlanıyor, (a) ya da (d) kalıyor.
- BAŞARISIZ: (e) ya da (c) kalıyor.

**İkincil ve tanımlayıcı (ölçüt değil):**
- Doz–yanıt tablosu: her doz için ince kural ve hüküm oranı, Clopper–Pearson aralıklarıyla.
- Ateşleme oranının %50'yi geçtiği en küçük doz.
- Kaba yüzeyde SYM-NULL ile ASYM-ZERO karşılaştırması: kaba işaret raporu.
- Kontrol eğiliminin (K6–K8: q > p) SYM-NULL'da sürüp sürmediği.
- Taşma (carry-over): evict kollarında mu_fo ile SYM-NULL'un mu_fo'su.

Eşikler bu belgeden sonra değişmez. Hiçbir veri görülmeden ön-kayda girer.

## 6. Makaleye etkisi (beklenen; sonuç ne olursa olsun yazılır)

- **BAŞARI:** İşaret kuralının null'u "araç yolu iki tarafta" diye tanımlanır. Seviye iddiası bu null'a, simetri ve bağımsızlık testlerine dayanır. K8'deki eğilim mekanizmasıyla açıklanır. Doz–yanıt eğrisi tabloya girer.
- **KISMİ ya da BAŞARISIZ:** Makale seviyeyi bir öncül olarak değil, ölçülmüş bir sınır olarak verir (ya da hiç vermez). Kural "dağılımdan bağımsız" diye sunulmaz.

## 7. Açık kararlar (kullanıcı)

1. **Dışarıdan zaman damgalı ön-kayıt:** Hakem B9. Seçenekler:
   - ön-kayıt metnini ve md5'leri herkese açık bir depoya commit etmek;
   - OSF;
   - imajlarla birlikte Zenodo'da kısıtlı bir taslak.

   Dış servise yazmak kullanıcının onayını ister.
2. **Kampanyayı çalıştırma:** İmajlar ve QEMU testleri hazır olunca ayrıca sorulacak.
3. **CMOS desen sondası** (2–3 boot), kampanyadan önce.
