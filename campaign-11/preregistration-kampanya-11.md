## 2026-12-01 — KAMPANYA-11 ÖN-KAYIT (ilk boot'tan önce; bu girdi değişmez)

**Soru**
- Ateşlemeler ve doz–yanıt (K8, K9) önceki araçlarda ölçüldü. Eşit-mesajlı simetrik araçta (K10'un aracı) tahliye kolu hiç koşmadı.
- K11 bunu sınar: son araçta işaret kuralı null'da susuyor mu, 256 ve 1 024 satırlık tahliyeyi görüyor mu?
- Aynı imajlarda `soe` artık çıkış sayısını da karşılaştırır. Eşit çıkış sayısı şimdiye kadar denetlenmeyen bir hipotezdi; K11'de boot başına denetlenir.
- Kullanıcı kampanyayı onayladı (1 Ara: "başlayabilirsin").

**Değişiklik** (K10 ağacının üstüne, hepsi `#if` korumalı)
- `EXTP_EQUAL_RUNMSG` artık tahliye koluyla da derlenir: cond-1 koşusu cond-0 ile birebir aynı satırı basar (`[EXTp][RUN] run=%d (intervention path with x' = x)`).
- `EXTP_SOE_EXIT_COUNT`: bir koşunun olay sayısı taban koşununkinden farklıysa `soe` = 1. (`extp_determinism_score` yalnız ortak öneki karşılaştırıyordu.) v4 bayraklarına b6 = 0x40 eklendi.
- `EXTP_SOE_COUNT_SELFTEST`: yalnız QEMU işlev sınaması; koşu 5'e bir sayı farkı enjekte eder.
- Yamalar: patch_k11.py (md5 d194adb5…), fark dosyası k11.patch (ca21d8d7…). Yedek: `/root/extp-backups/2026-12-01-pre-k11`.
- QEMU (dört kol): 68 koşu, 68 aynı mesaj, eski mesajlar 0, çıkış sayıları eşit, `soe` = 0; bayraklar 0x73 (null) ve 0x75 (tahliye), doz log2 6 / 8 / 10. Öz-sınama: enjekte edilen fark `soe` = 1 verdi. `vcpu.c` geri yüklendi.

**İmajlar** (md5; hepsi K11 ağacından, yeni)

| kol | imaj | md5 |
|---|---|---|
| k11null | extp-vmm-k11-null-image-x86_64-pc99 | df75d061b45d45b4c122fd8b133d31cd |
| k11ev64 | extp-vmm-k11-ev64-image-x86_64-pc99 | cd0e1993ba5bbfb7e5345de5819d6224 |
| k11ev256 | extp-vmm-k11-ev256-image-x86_64-pc99 | c013fdca7b7d43c5258bdee9c6c3f22b |
| k11ev1024 | extp-vmm-k11-ev1024-image-x86_64-pc99 | ec514c8b564004cf2b478a65be54cd05 |

Çekirdek değişmedi: 692f7f556c29d32db37a3b64d00d7fb9. Null imajı K10'un eşit-mesaj imajından farklı bir ikili (soe denetimi eklendi); bu yüzden null kolu aynı oturumda yeniden koşuyor ve K10'un 60 boot'u ile birleştirilmeyecek.

**Betikler (sha256)**

| dosya | sha256 |
|---|---|
| k11_analiz.py | 3ac2489ea667ec43c65cb0ac37d13c54a411cd7e1f83def3e1575b422138e69f |
| k11_next.sh | ebe9753e496a2b407505205f7d0001757d6dc531d8e6d1d20074a78be55e4dbd |
| k11_watch_auto.sh | 777807e4a90f6955e99a732915d12294843e368d449ef35896b531161eaffade |
| adim0-efi-k11.sh | c75044e38c6ae6e704cd24e9b6b709fa82b41cc4b14c792b31c52fba0cf7e781 |

Okuyucu K9 ve K10'dakiyle aynı (v5).

**Düzen.** 51 boot.
- idx 0 ısınma (k11null, atılır).
- idx 1–50: 10 blok × 5 (2 k11null, 1 k11ev64, 1 k11ev256, 1 k11ev1024), blok içi rastgele.
- Otomatik reboot ve durma koşulları K10 ile aynı. `soe` = 1 çıkan kayıt uyarı üretir ve izleyici durur; kayıt atılmaz, ölçüt (c)'ye girer.

**Ölçütler.** Birincil küme: tutarlı kayıtlar, pstate = 16.

| ölçüt | koşul |
|---|---|
| (a) null | işaret kuralı k11null boot'larının hiçbirinde ateşlemez |
| (b) tespit | işaret kuralı k11ev256'da en az 9/10 ve k11ev1024'te en az 9/10 boot'ta ateşler (kol 10'dan az kaldıysa: en fazla bir boot hariç hepsi) |
| (c) soe | hiçbir kolda hiçbir boot'ta `soe` = 1 çıkmaz |
| (e) geçerlilik | her kayıt tutarlı ve doğru imajdan (bayrak, doz, popcount, hüküm formülü) |

| sınıf | koşul |
|---|---|
| GEÇERSİZ | (e) tutmuyor |
| DESTEKLENDİ | (a), (b), (c) tutuyor |
| KISMİ | (a), (b), (c)'den en az biri tutmuyor; hangisi olduğu yazılır |

k11ev64 ölçüt taşımaz (K9'da işaretleri kaydırdı, ateşlemedi); ikincil olarak raporlanır.

**İkincil (ölçüt değil)**
- her kolda p:q, sıra dengeli θ ve aralığı, sıra etkisi;
- hüküm (FIRE) sayıları ve kaba cümlenin tuttuğu ateşlemeler;
- null için lf oranının tek yönlü %95 üst sınırı (20 boot'ta 0 gözlem %13.9 verir; bu kampanya null oranını tek başına sıkı sınırlamaz).

**Okuma sınırı (önceden yazılı).** Tahliye yine VMM'in inşa ettiği bir fark; (b) tutarsa bu "son araçta kural inşa edilmiş farkı görüyor" demektir, bir kanal bulgusu değildir. K9 dozlarıyla karşılaştırma oturumlar arasıdır ve betimleyicidir.

**Kuru koşu** (sahte_k11.py, 51 boot): ok → DESTEKLENDİ; zayıf tahliye → KISMİ (b); eğik null → KISMİ (a); bir boot'ta soe → KISMİ (c); yanlış bayrak → GEÇERSİZ.

**Dış zaman damgası:** github cmd-preregistrations/campaign-11, ilk boot'tan önce.
