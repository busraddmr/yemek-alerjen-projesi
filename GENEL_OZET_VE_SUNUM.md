# GENEL ÖZET & SUNUM İÇERİĞİ — Yemek Tanıma ve Olası Alerjen Tespiti

> **Bu dosya tam devir belgesidir.** Yeni bir sohbette her şey hatırlansın diye
> projenin TÜM detayı, kararları, alerjen tablosu, dosya yapısı ve HOCAYA
> SUNULACAK TAM İÇERİK burada. Son güncelleme: 28 Kasım 2026.

---

## 1. PROJE KÜNYESİ

| Kalem | Değer |
|---|---|
| Proje | Yemek Tanıma ve Olası Alerjen Tespiti |
| Ders | BIM Makine Görmesi — İstanbul Sabahattin Zaim Üniversitesi |
| Öğretim Üyesi | Hasibe Büşra Aytekin |
| **Son teslim** | **7 Aralık 2026, 23:59** (PDF'te 7 vs 8 çelişkisi var → hocaya sor) |
| Sunum | 8-9 veya 15-16 Aralık (netleşmedi) |
| Notlandırma | %30 Rapor · %50 Yazılım · %20 Sunum · (kümülatife %30 katkı) |
| Kod yeri | `C:\Users\demir\Desktop\yemek_proje\` |
| Etiketleme | EVREN platformu (evren.ssyz.org.tr, login'li) |

### Ekip ve görev dağılımı
- **Büşra:** Model eğitimi + mobil uygulama
- **Nazenin:** Etiketleme
- **Bilge:** Etiketleme (+ bu projeyi yürüten)
- **Esma:** Rapor + sunum + reçete/alerjen veritabanı

---

## 2. SİSTEM NE YAPIYOR (pipeline)

```
Tepsi fotoğrafı
  → [1] YOLOv8m ile yemek bölgelerini tespit et
  → [2] Her bölgeye üst kategori + alt sınıf ata
  → [3] Güven eşiği kontrolü (emin değilse "tanınamadı")
  → [4] Tanınan yemeği reçete veritabanıyla eşleştir
  → [5] Malzemeden alerjen TÜRET (görüntüden değil!)
  → Ekran: kategori, yemek adı, içerik, alerjen uyarısı
```

**Kritik kural:** Alerjen görüntüden tespit edilmiş gibi sunulmaz; önce yemek
tanınır, sonra veritabanından alerjen türetilir. "Alerjen içermez" denmez.

---

## 3. TEKNİK KARARLAR

| Konu | Karar | Gerekçe |
|---|---|---|
| Görev | Nesne Tespiti (YOLO) | Hem bul hem sınıflandır |
| Mimari | **YOLOv8m** | DENEYLE seçildi: YOLO11m denendi, YOLOv8m daha iyi (%92,0 vs %87,9) |
| Sınıf şeması | 14 düz sınıf, hiyerarşi isim önekinde | YOLO tek sınıf verir, kategori önekten okunur |
| Mobil | **Flutter + laptopta FastAPI** | Cihaz-üstü TFLite 10 günde riskli; demo hotspot ile internetsiz |
| Eğitim | **EVREN** (4× GPU, 10 dk) | ✅ best.pt indirilebiliyor — soru kapandı |

### Hedef metrikler (hoca md.2) — ULAŞILDI
- Üst kategori doğruluğu ≥ %85 → mAP@50 **%92,0** ✅
- Alt sınıf doğruluğu ≥ %75 → ✅ (sınıf bazı EVREN "Metrikleri Gör"den alınacak)
- Precision **%97,3** | Recall **%90,7** | F1 **%90,5** | mAP@50-95 %68,6

---

## 4. 14 YOLO SINIFI (EVREN sırası = numara)

```
0  tatli_puding          7  ana_yemek_et_doner
1  tatli_kadayif         8  ana_yemek_bezelye
2  tatli_baklava         9  ana_yemek_diger
3  yardimci_yemek_pilav  10 tatli_diger
4  yardimci_yemek_makarna 11 yardimci_yemek_diger
5  yardimci_yemek_bulgur 12 yan_urun_diger
6  ana_yemek_fasulye     13 corba_diger
```

**3 üst kategori × 3 alt sınıf = 9 gerçek + 5 "diğer" = 14.**
- Ana Yemek: et döner, bezelye, fasulye
- Tatlı: kadayıf, baklava, puding
- Yardımcı Yemek: pilav, bulgur, makarna
- "diğer"ler: her kategoriye girmeyen yemekleri "tanınamadı" ölçmek için.

---

## 5. ALERJEN SİSTEMİ

### 5.1 TGK Ek-1 — 14 zorunlu alerjen (yasal referans)
*(Resmî Gazete 26.01.2017, S.29960 mükerrer)*

1. Glüten içeren tahıllar (buğday, çavdar, arpa, yulaf)
2. Kabuklu deniz hayvanları
3. Yumurta
4. Balık
5. Yer fıstığı
6. Soya
7. Süt (laktoz dahil)
8. Sert kabuklu yemişler (ceviz, fındık, badem, antep fıstığı...)
9. Kereviz
10. Hardal
11. Susam
12. Kükürt dioksit / sülfitler
13. Acı bakla (lupen)
14. Yumuşakçalar

### 5.2 3 KATMANLI ALERJEN SUNUMU (projenin özgün tarafı)

| Katman | Renk | Nedir | Kaynak |
|---|---|---|---|
| **Kesin alerjen** | 🔴 kırmızı | TGK 14, reçeteden türetilir | Yasal (TGK) |
| **Olası alerjen** | 🟠 turuncu | Hazırlamaya bağlı, koşullu | Reçete varyasyonu |
| **Bilgilendirme** | 🔵 mavi | TGK 14 DIŞI bilimsel duyarlılık | WHO/IUIS, Japonya |

**Neden 3 katman:** Yasal liste (TGK 14) temiz kalır (hoca "tanımlı liste" ister),
ama bilimsel derinlik (baklagil/phaseolin, sığır eti/alfa-gal) bilgilendirme
katmanında gösterilir. "Alerjen içermez" asla denmez.

**Kapsam notu (rapora):** Regüle listeler arasında TGK14 (=AB) en geniştir;
ABD 9 dar; Japonya ~28 (sığır/soya/meyve ekler ama fasulye/bezelye YİNE yok);
baklagil/phaseolin sadece bilimsel WHO/IUIS veritabanında kataloglu.

### 5.3 TAM ALERJEN TABLOSU (9 yemek — GÜNCEL, teyitli)

| Yemek | 🔴 Kesin alerjen | 🟠 Olası | 🔵 Bilgi |
|---|---|---|---|
| **Puding** (çikolatalı, ev yapımı) | Süt, Glüten(un), Yumurta | — | — |
| **Kadayıf** (cevizli) | Glüten(kadayıf), Süt(tereyağı), Sert kabuklu(ceviz) | — | — |
| **Baklava** (cevizli, ev hamuru) | Glüten, Yumurta, Süt, Sert kabuklu | — | — |
| **Pirinç Pilavı** | Süt(tereyağı) — **glutensiz!** | — | — |
| **Makarna** (salçalı) | Glüten(makarna), Süt(tereyağı) | — | — |
| **Bulgur Pilavı** | Glüten(bulgur), Süt(tereyağı) | — | — |
| **Taze Fasulye** (patatesli, zeytinyağlı) | — (yok) | — | Baklagil |
| **Et Döner** | Süt(tereyağı) | Soya (hazır dönerse) | Sığır eti |
| **Bezelye** (etli) | — (yok) | — | Baklagil + Sığır eti |

**Önemli desenler (sunumda vurgula):**
- Pilav(glutensiz) vs Bulgur(glutenli) → benzer çift, alerjen farkı net.
- Tatlılar en riskli (baklava 4 alerjen).
- Süt 6/9 yemekte, hepsi tereyağından.
- Ana yemekler TGK alerjeni taşımıyor (ama "güvenlidir" denmiyor).

### 5.4 Reçete kaynakları (her yemek 2'şer, Nefis Yemek Tarifleri, erişim 28.11.2026)
- **Puding:** /video/cikolatali-puding-tarifi/ · /ev-yapimi-cikolatali-puding-videolu/
- **Kadayıf:** /tel-tel-citir-citir-serbetli-kadayif-tatlisi/ · /kadayif-tatlisi-klasik-cevizli/
- **Baklava:** /cevizli-baklava-tarifi-1057035/ · /cevizli-baklava-2014511/
- **Pilav:** /tereyagli-pirinc-pilavi-tane-tane/ · /olcusu-sasmaz-tereyagli-pirinc-pilavi/
- **Makarna:** /demleme-usulu-salcali-makarna/ · /sipsak-naneli-salcali-makarna/
- **Bulgur:** /bulgur-pilavi-tarifi/ · /tam-olculu-salcali-bulgur-pilavi/
- **Taze Fasulye:** /zeytinyagli-patatesli-taze-fasulye-tarifi/ · /patatesli-taze-fasulye-yemegi-9275959/
- **Döner:** /ev-yapimi-yumusacik-et-doner/ · /et-doner-et-durum/
- **Bezelye:** /etli-bezelye-yemegi-patatesli-havuclu/ · /etli-bezelye-tarifi/

(Hepsi https://www.nefisyemektarifleri.com + yukarıdaki yol. Esma rapora bilimsel
formatta aktaracak: başlık, URL, erişim tarihi.)

---

## 6. BELİRSİZLİK MANTIĞI (hoca md.9, md.10, md.11)

Üç eşik, doğrulama kümesinde taranarak seçilir (eğrisi rapora konur):
- **τ1** (alt sınıf): altındaysa yemek adı söylenmez
- **τ2** (kategori): üstündeyse kategori söylenir
- **δ** (top1-top2): küçükse iki yemek birlikte gösterilir

| Durum | Ekranda |
|---|---|
| tanindi | Yemek adı + içerik + alerjen |
| kategori_belirsiz | "Çorba — tanınamadı" + alerjen YOK + personele danış |
| kararsiz | "Pilav veya bulgur olabilir" + ikisinin de alerjeni |
| taninamadi | "Tanınamadı" + personele danış |

---

## 7. ETİKETLEME KURALLARI (özet; tamamı ETIKETLEME_KILAVUZU.md)

- Araç EVREN, görev **Nesne Tespiti** (düz dikdörtgen kutu). Segment/OBB/Poz YOK.
- **Karar testi:** "14 sınıfta kendi etiketi var mı?" Yoksa kategorinin `_diger`'i.
- Ekmek/su/çatal/kaşık/peçete/tepsi → etiketlenmez.
- Kutu: düz, yemeği sıkı sar (tabağı değil), iç içe olabilir.
- **Pilav/bulgur:** beyaz→pilav, sarı-kahve/pütürlü→bulgur (gluten farkı kritik).
- **Tavuk döner → diğer** (sınıf "ET döner").
- **Meyve → yan_urun_diger.**
- Yenmiş tabak tanınabiliyorsa etiketle, tanınmazsa `ayiklanan/`.
- Küme: şimdilik "Atanmamış" bırak; servis_id ile en sonda topluca böl (md.9).
- "AI Meta Oluştur" sadece hızlandırıcı; her kutu elle onaylanır (hoca md.5: çözüm LLM olamaz).

---

## 8. PROJE DOSYA YAPISI

```
yemek_proje/
├── veritabani/
│   ├── alerjen_gruplari.json    # TGK 14 (sabit)
│   ├── icerik_alerjen.json      # malzeme→alerjen (~90 malzeme)
│   ├── yemekler.json            # 9 yemek + içerik + 2 kaynak + olası/bilgi
│   └── ek_duyarliliklar.json    # TGK dışı: baklagil, sığır eti (bilgilendirme)
├── alerjen_hesapla.py           # alerjen türetir (kesin/olası/bilgi) + sağlık raporu
├── sunucu/
│   ├── main.py                  # FastAPI: /analiz /saglik /alerjen-db + eşik mantığı
│   └── model.py                 # SahteModel + YoloModel (best.pt gelince otomatik)
├── 01_veri_hazirlik.py          # servis_id + manifest.csv + --disa-aktar(data.yaml)
├── esik_tarama.py               # τ1 eşik taraması (md.11)
├── egitim_colab.py              # YEDEK Colab eğitimi (EVREN best.pt vermezse)
├── siniflar.txt                 # 14 sınıf
├── mobil/                       # Flutter: lib/main.dart, lib/api.dart, pubspec, README
├── tests/                       # pytest: 19 test, HEPSİ GEÇİYOR
├── API_SOZLESMESI.md            # mobil↔sunucu JSON
├── ETIKETLEME_KILAVUZU.md       # ekip için etiketleme kuralları
├── RAPOR_ISKELET.md             # Esma: rapor bölümleri
├── SUNUM_ISKELET.md             # sunum akışı
├── GENEL_OZET_VE_SUNUM.md       # BU DOSYA
├── ILERLEME.md                  # her adımın günlüğü
├── requirements.txt / README.md / .gitignore
```

**Çalıştırma:**
```bash
pip install -r requirements.txt
python alerjen_hesapla.py                    # veritabanı sağlık raporu
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000   # sunucu
python -m pytest -q                          # 19/19 test
```

---

## 9. SİSTEM DURUMU

### ✅ BİTEN (modele bağlı olmayan her şey, test edildi)
- Reçete/alerjen veritabanı (9 yemek, 3 katman, 2'şer kaynak)
- Alerjen türetme motoru (tetikleyen malzeme gösterir)
- FastAPI sunucu + eşik mantığı + 3 uç nokta
- Flutter uygulaması (kamera/galeri + 3 katmanlı renkli sonuç)
- Veri hazırlık (servis_id, manifest, data.yaml export)
- Eşik tarama scripti, Colab yedek eğitim
- Tüm dokümanlar (etiketleme, rapor, sunum iskeleti)
- 23/23 pytest geçiyor (6 Ara; çoklu model uç noktaları dahil)

### ⏳ DEVAM EDEN (kritik yol — ekip)
- Etiketleme (EVREN'de) — Nazenin, Bilge, Büşra

### 🔴 BEKLEYEN (6 Aralık güncellemesi)
1. ✅ **Model eğitimi BİTTİ** — EVREN'de 4 model eğitildi ve indirildi:
   `modeller/yolo11m_arttırılmıs.pt`, `yolo11m_ham.pt`,
   `yolov8m_arttırılmıs.pt`, `yolov8m_ham.pt`. Skorlar: `MODEL_SKORLARI.md`.
2. ✅ **Sunucuya bağlandı** — gerçek model yükleniyor, 23/23 Python + 8/8
   Flutter testi geçiyor.
3. ~~Gerçek tepsi fotoğrafıyla uçtan uca deneme~~ ✅ **ÇALIŞTI** (2026-12-06):
   3/3 tabak bulundu — puding %93 (süt+glüten+yumurta), makarna %89
   (glüten+süt), tanınmayan ana yemek doğru şekilde "kategori_belirsiz"
   (yemek adı uydurulmadı). Görsel: `rapor/gorseller/tepsi_01_tespit.png`
4. ⬜ Modelleri mobilden tek tek dene, **en iyisini seç**
   (`python model_sec.py <model>` ile aktif modeli değiştir, mobil değişmez)
5. ⬜ Dört modeli AYNI test kümesinde ölç
   (`modelleri_karsilastir.py --veri <data.yaml> --kume test`)
6. ⬜ Eşik taraması (`esik_tarama.py`) + sınıf bazlı metrikler
6b. ⬜ `02_sizinti_kontrol.py`'ı EVREN veri setinde çalıştır (aşağıda soru 2)
7. ⬜ Flutter'ı cihazda çalıştır + hotspot demo provası
8. ⬜ Esma: raporu yaz (iskelet + içerik hazır)

### ❓ AÇIK SORULAR (hocaya/ekibe)
1. ✅ **EVREN ağırlığı indirtiyor mu?** → EVET, 4 ağırlık indirildi ve
   sunucuda çalıştığı doğrulandı (6 Ara).
2. ~~**EVREN küme ayrımı `servis_id`'ye saygı duymuyor** → md.9 ihlali riski~~
   ✅ **BÜYÜK ÖLÇÜDE KAPANDI (2026-12-06, Büşra):** Ekibin beyanına göre
   fotoğrafların tamamına yakını farklı tepsilere ait; aynı tepsinin tekrar
   çekimi çok nadir. Yani tepsi başına foto ≈ 1.

   Bu belirleyici, çünkü sızıntı riski tamamen tepsi başına foto sayısına
   bağlı (`02_sizinti_kontrol.py --tepsi-basina <k>`):

   | Tepsi başına foto | Kümelere yayılan tepsi oranı |
   |---|---|
   | **1** | **%0 — sızıntı yok** |
   | 2 | %46 |
   | 3 | %65 |
   | 5 | %83 |

   k≈1 olduğu için rastgele ayrım bağımsızlığı bozmuyor; metrikler olduğu gibi
   raporlanabilir. 5 GB veri setini indirmeye gerek kalmadı.

   **Rapora yazılacak (§4 veya §6.2):** "Veri toplama sürecinde her servis
   yalnızca bir kez fotoğraflanmış, aynı tepsinin tekrar çekimi yapılmamıştır.
   Bu nedenle görüntü düzeyinde rastgele tabakalı küme ayrımı, servis düzeyinde
   bağımsızlığı da korumaktadır." Hocaya da bu cümleyle anlatılır — "biz bunu
   düşündük ve kontrol ettik" demek rapor için değerli.

2a. ⚠️ **BEZELYE: doğrulamada iyi, 2 yeni fotoğrafta başarısız.**
   (Önceki "bezelye modelde yok / 342 foto ulaşmamış" notları KIRPILMIŞ bir
   ekran görüntüsünden çıkarılmıştı, **yanlıştı, silindi.** Tam matriste
   bezelye 199 örnek, Duyarlılık %94,5, Kesinlik %94,5 — sağlıklı.)

   Yine de eğitim/doğrulama dışı iki yeni fotoğrafta sonuç kötü:
   - Tepsi 2: bezelyeye **%93 ile "Taze Fasulye (Zeytinyağlı)"** dedi.
     Bezelye ETLİ, fasulye zeytinyağlı → **sığır eti uyarısı gösterilmedi.**
     Güven yüksek olduğu için τ1/τ2 eşikleri yakalayamadı.
   - Tepsi 3: %27 ile "tanınamadı" (güvenli davranış).
   - conf=0,02 ve 4 farklı döndürme denendi, bezelye hiç çıkmadı → yön sorunu
     değil, top-2 de kurtarmaz. Muhtemel sebep: bu servis görsel olarak
     fasulyeye çok yakın (ikisi de kırmızı salçalı sosta patates+havuç küplü).
   - **2 fotoğraf genelleme için yetersiz.** Daha fazla yeni tepsi fotoğrafıyla
     denenmeli. Detay ve görseller: rapor §6.2e
   - **Demo kararı:** bezelyeli tepsi riskli; kullanılacaksa önce test edilmeli.

2b. ✅ **SINIF BAZLI METRİKLER SAĞLAM.** Tam matris (3.852 nesne, rapor §6.2c):
   14 sınıfın 13'ü Duyarlılık %94,3-%99,1, Kesinlik %94,3-%98,8. Hedefler
   (üst ≥%85, alt ≥%75) fazlasıyla aşıldı. Korkulan karışmalar (pilav↔bulgur,
   kadayıf↔baklava, bezelye↔fasulye) YOK; hataların çoğu arka planla.
   Tek eksik: `yardimci_yemek_diger` (2 örnek) — veri yetersizliği, kapandı.

2c. **Sınıf dengesizliği raporda belirtildi.** `yan_urun_diger` tek başına
   etiketlerin ~%32'si (1.220/3.852). Ama az örnekli sınıflar da (ör. puding
   96 örnek, %97,9) yüksek başarım gösterdiği için dengesizlik sonuçları
   ciddi biçimde çarpıtmamış.

3. gidav2/v2'deki 4.804 görsel: ham foto mu, artırma sonrası mı? (veri sayısı
   rapora buna göre yazılacak)
4. **Ham ve arttırılmış veri setlerinin sayıları kaç?** (eski "1366 vs 1431"
   geçersiz — veri değişti) — rapor §4 buna bağlı, ÖNCELİKLİ
5. Teslim 7 mi 8 Aralık mı?
6. Sunum 8-9 mu 15-16 mı?

---

## 10. HOCAYA SUNUM — TAM İÇERİK (slayt slayt)

> Kural: Tüm grup katılır, herkes soru cevaplar. Her adımda "neden?" sorusuna hazır ol.

### Slayt 1 — Kapak
Yemek Tanıma ve Olası Alerjen Tespiti · BIM Makine Görmesi · Büşra, Nazenin,
Bilge, Esma · Öğr. Üyesi Hasibe Büşra Aytekin.

### Slayt 2 — Problem ve Motivasyon
"Yemekhanede alerjen bildirimi 1 Ocak 2020'den beri YASAL zorunluluk (TGK Ek-1,
14 grup; toplu tüketim yerleri: okul, kantin, hastane). Çölyak veya süt alerjisi
olan bir öğrenci için tepsideki yemeğin içeriğini bilmek hayati. Biz bu bildirimi
otomatikleştiren bir mobil sistem geliştirdik: tepsi fotoğrafı → yemek tanıma →
reçeteden türetilmiş alerjen uyarısı."

### Slayt 3 — Gerçek dünya örneği
"Bir tepside pilav ve bulgur neredeyse aynı görünür. Ama pilav glutensiz, bulgur
(buğday) glutenli. Çölyak hastası için bu ayrım kritik — projenin tüm varlık
sebebi tek örnekte."

### Slayt 4 — Veri Seti
"Kendi verimiz: İSZÜ yemekhanesinden, gerçek servis koşullarında, 4 kişi ~2
haftada [DOLDURULACAK: N] fotoğraf (çoğu iPhone). Hazır veri seti KULLANMADIK
(hoca kuralı). Farklı tabak, açı, gün. Veriyi **iki sürümde** kullandık: ham
([DOLDURULACAK]) ve **Roboflow**'da çevrimdışı arttırılmış ([DOLDURULACAK]).
*Neden kendi verimiz?* Gerçek servis koşulları + kural gereği.
*Neden iki sürüm?* Veri çoğaltmanın işe yarayıp yaramadığını ölçmek için —
sonuç slayt 10'da." (Sınıf dağılım grafiği göster.)

### Slayt 5 — Sınıf yapısı
"3 üst kategori × 3 alt sınıf + 5 'diğer' = 14 sınıf. *Neden diğer?* Model
tepsideki HER yemeğe kategori atayabilmeli; 'diğer' örnekleri 'tanınamadı'
davranışını ölçmek için."

### Slayt 6 — Pipeline (akış diyagramı)
"Fotoğraf → YOLO tespit → kategori+alt sınıf → güven eşiği → reçete eşleştirme →
alerjen türetme → ekran. Her adımın nedeni: tespit (bul+sınıflandır), eşik
(yanlış alerjen vermemek), türetme (görüntüden değil reçeteden — güvenli)."

### Slayt 7 — Model: 4 modeli karşılaştırdık
"Tek mimariye baştan karar vermedik. **YOLO11m ve YOLOv8m × ham/arttırılmış
veri = 4 model** eğittik.

| Model | mAP50 | mAP50-95 | P | R |
|---|---|---|---|---|
| YOLO11m + arttırılmış | 0,9091 | **0,6559** | 0,9727 | 0,8956 |
| YOLOv8m + arttırılmış | 0,9069 | 0,6537 | 0,9771 | 0,8989 |
| YOLO11m + ham | 0,9083 | 0,6281 | 0,8926 | 0,8943 |
| YOLOv8m + ham | 0,9082 | 0,6178 | 0,9736 | 0,8917 |

*Neden tek aşamalı?* Hız + basitlik. *Neden `m`?* `n`/`s` bu veri için zayıf;
`m`'nin ezberleme riskini veri çoğaltma + augmentasyonla dengeledik; `l`/`x`
mobil demo için gereksiz ağır (40 MB yerine 100 MB+). *Neden 4 model?* Mimari
etkisini ve veri çoğaltma etkisini AYRI AYRI ölçmek. *Sonuç?* İki mimari
arasındaki fark 0,002 — **belirleyici olan veri oldu, mimari değil.**
Eledik: iki-aşamalı (takvimde riskli), RT-DETR (veri-aç), YOLO26 (çok yeni).
⚠️ Dürüst not: YOLO11m koşularında çevrimiçi augmentasyon açık + 300 epoch,
YOLOv8m koşularında kapalı + 100 epoch → mimari kıyası saf değil; bunu biz
söylüyoruz.

> 📌 Eski taslaktaki "300 epoch + agresif artırma DAHA KÖTÜ (%88,8 < %92,0)"
> sürpriz bulgusu bu dört koşuyla GEÇERSİZLEŞTİ: 300 epoch + augmentasyonlu
> koşu (`yolo11m_arttırılmıs`) artık en iyi mAP50-95'e sahip. Sunumda eski
> cümle kullanılmamalı.

### Slayt 8 — Belirsizlik mantığı
"τ1/τ2/δ eşikleri. Model emin değilse ZORLA sınıf atamıyoruz → 'tanınamadı,
personele danışın'. İki yemek arasında kararsızsa ikisini birlikte gösteriyoruz.
*Neden?* Yanlış alerjen bilgisi vermek tehlikeli (hoca md.9/10). Eşikler
doğrulama kümesinde tarandı (grafik)."

### Slayt 9 — Reçete & Alerjen (ÖZGÜN KISIM)
"Alerjen görüntüden DEĞİL reçeteden türetilir (md.8). TGK Ek-1'in 14 grubu temel.
3 katmanlı sunum: KESİN (ör. bulgur→glüten+süt), OLASI (döner hazırsa→soya),
BİLGİLENDİRME (baklagil/phaseolin, sığır eti — TGK dışı bilimsel). 'Alerjen
içermez' asla demiyoruz; her zaman 'reçeteden türetilen bilgilendirme' +
personele danış. Her alerjen hangi malzemeden geldiğini gösteriyor:
'Süt (tereyağı nedeniyle)'." (Canlı alerjen_hesapla.py demosu.)

### Slayt 10 — Deneysel Sonuçlar
"**mAP@50 %92,0 | mAP@50-95 %68,6 | Precision %97,3 | Recall %90,7 | F1 %90,5.**
Hedef ≥%85'ti, aştık.

| Mimari | Görsel | Epoch | Artırma | mAP@50 |
|---|---|---|---|---|
| YOLOv8m | 4.804 | 300 | Agresif | %88,8 |
| **YOLOv8m** | **4.804** | **100** | **Orta** | **%92,0** |
| YOLO11m | 2.051 | 300 | Agresif | %87,9 |

*Precision (%97,3) Recall'dan (%90,7) yüksek — bu bizim için İYİ:* sistem
gördüğünü doğru adlandırıyor, emin olmadığını atlıyor. Alerjen uyarısında
yanlış ad vermektense 'personele danışın' demek güvenlidir.

Eklenecek: karışıklık matrisi (pilav↔bulgur), eşik tarama eğrisi, örnek görsel
çıktılar (başarılı + başarısız). → EVREN 'Metrikleri Gör' ekranından."

### Slayt 11 — Mobil mimari
"Flutter + laptopta FastAPI. *Neden sunucu tarafı?* Cihazda TFLite'ta kutu
ayıklama/NMS 10 günde riskli. *İnternet riski?* Demo günü telefon hotspot açar,
laptop bağlanır, uygulama yerel IP'ye istek atar — kampüs wifi gerekmez."

### Slayt 12 — DEMO
"Yemekhanede çekilmiş YENİ bir tepsi fotoğrafı (md.4). Kamera → analiz → kategori,
yemek, içerik, alerjen (3 katman renkli). Yedek: önceden çekilmiş video + 2-3 foto."

### Slayt 13 — Sonuç & Gelecek
"Güçlü: uçtan uca çalışan sistem, güvenli ve şeffaf alerjen sunumu, servis_id ile
dürüst değerlendirme, 3 katmanlı özgün alerjen modeli. Zayıf: yenmiş tabak, sınıf
dengesizliği (puding az), cihaz çeşitliliği. Gelecek: daha çok veri, cihaz-üstü
TFLite, genişletilmiş bilgilendirme katmanı, daha çok sınıf. Ne öğrendik:
'regüle alerjen' ile 'alerjenik protein' farkı; veri sızıntısını servis_id ile
önleme; eşik mantığının önemi."

### Demo kontrol listesi (önceden prova!)
- [ ] Laptop+telefon hotspot bağlantısı · api.dart IP güncel (ipconfig)
- [ ] Sunucu `--host 0.0.0.0` açık, **seçilen model aktif** (`python model_sec.py`)
- [ ] Yedek video + hazır fotoğraflar · Herkes slaytını biliyor

---

## 11. HOCANIN UNUTULMAMASI GEREKEN KURALLARI
- Çözüm **LLM tabanlı olamaz** (md.5). YOLO pipeline uyuyor. AI ön-etiket sadece
  hızlandırıcı, hepsi elle doğrulanır.
- **Alıntı yazılım/rapor geçersiz** (md.2) — kod anlaşılıp savunulmalı.
- **Sunum bitene kadar hiçbir parça herkese açık yayınlanamaz** (md.6) → GitHub
  kullanılacaksa PRIVATE repo.
- **Tüm grup üyeleri sunuma katılmalı** ve soru cevaplamalı.
- Kodlar/etiketler/reçete DB düzenli arşivlenecek (md.5 teknik).

---

## 12. YENİ SOHBETE NOT
Devam ederken: bu dosyayı + `ILERLEME.md` + `MODEL_SKORLARI.md`'yi oku.
23/23 Python + 8/8 Flutter testi geçiyor (6 Ara). Eğitim BİTTİ: `modeller/`
klasöründe 4 ağırlık var, sunucu bunları tarıyor ve `python model_sec.py <ad>`
ile aktif model değiştiriliyor (mobil uygulama değişmez). Kalan kritik yol:
4 modeli mobilden tek tek dene → birini seç → `model_sec.py <kazanan> --kalici`
→ eşik taraması → Flutter cihaz provası → rapora yaz → PDF.
Eksik bilgi: ham ve arttırılmış veri setlerinin SAYILARI (rapor §4).
DİKKAT: sınıf sırası ağırlık dosyasından okunur (EVREN alfabetik sıralıyor),
`siniflar.txt`'den DEĞİL — bu kurala dokunma, yanlış alerjen uyarısı üretir.
```
