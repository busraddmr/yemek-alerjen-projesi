# Rapor İskeleti — Yemek Tanıma ve Olası Alerjen Tespiti

> **Esma için.** PDF'teki "RAPOR İÇERİĞİ" bölümünün tüm zorunlu başlıkları aşağıda.
> `[DOLDURULACAK]` = eğitim/veri sonuçları gelince girilecek. Rakam/metrik
> UYDURMA — ölçülen değerler konur. Kaynaklar için md.8: URL + erişim tarihi zorunlu.
> Teslim: **PDF**, Moodle "Rapor_Teslimi". (Tarih çelişkisi: 7 mi 8 Aralık mı — hocaya sor.)

---

## 1. Özet (yarım sayfa)
Problem (yemekhane tepsisinden yemek tanıma + alerjen uyarısı), sistemin genel
yapısı (YOLO11 tespit → reçete eşleştirme → alerjen türetme → mobil), ve elde
edilen sonuçlar [DOLDURULACAK: üst kat. doğruluğu %__, alt sınıf %__].

## 2. Giriş — Problem, amaç, motivasyon
- **Gerçek dünya bağlamı (güçlü motivasyon):** Türk Gıda Kodeksi Gıda Etiketleme
  ve Tüketicileri Bilgilendirme Yönetmeliği (Resmî Gazete 26.01.2017, S.29960
  mükerrer), Ek-1'deki 14 alerjen grubunun bildirimi; toplu tüketim yerlerinde
  (restoran, kantin, **okul**, hastane) **1 Ocak 2020'den beri zorunlu.**
  Yemekhane bunu zaten yapmak zorunda; proje bu bildirimi otomatikleştiriyor.
- Amaç: tepsi fotoğrafından yemekleri tanıyıp reçeteden türetilmiş alerjen
  bilgisini kullanıcıya güvenli (tıbbi iddia içermeyen) biçimde sunmak.

## 3. Literatür Özeti (tercihen ≥5 akademik kaynak)
> Aşağıdakiler GERÇEK ve tanınmış çalışmalar; başlangıç önerisi. Esma tam künye +
> erişim tarihi ekleyip okuyup özetlesin. En az 5'e tamamla.
- **Food-101** — Bossard, Guillaumin, Van Gool, "Food-101 – Mining Discriminative
  Components with Random Forests", ECCV 2014. (yemek sınıflandırma referans veri seti)
- **YOLO** — Redmon, Divvala, Girshick, Farhadi, "You Only Look Once: Unified,
  Real-Time Object Detection", CVPR 2016. (tek aşamalı nesne tespiti temeli)
- **Ultralytics YOLO (YOLOv8/YOLO11)** — Jocher vd., yazılım/teknik rapor.
  (kullandığınız mimari)
- **UEC-FOOD** — Kawano & Yanai, yemek görüntü tanıma / mobil (UEC-Food100/256).
- **Im2Calories** — Myers vd., ICCV 2015. (mobil görsel yemek günlüğü, Google)
- **Food Computing Survey** — Min vd., "A Survey on Food Computing", ACM Computing
  Surveys 2019. (alanın geniş özeti — lit. taraması için ideal)
> Not: Her kaynak için "yöntem + sonuç"u 2-3 cümleyle özetle; sizin yaklaşımınızla
> kıyasla (ör. "biz hazır veri yerine kendi yemekhane verimizi kullandık").

## 4. Veri Seti — kaynak, içerik, sayı, özellik, SINIRLILIKLAR
- Kaynak: İSZÜ yemekhanesi, gerçek servis; 4 kişi, ~2 hafta, çoğu iPhone.
- Sayı: **iki sürüm ayrı ayrı yazılacak** — ham veri seti [DOLDURULACAK] ve
  çevrimdışı arttırılmış veri seti [DOLDURULACAK] görüntü. (Eski "1366 vs 1431"
  tartışması geçersiz: 6 Aralık'ta veri sayıları değişti.) `manifest.csv`'den
  sınıf/kategori/gün dağılım tabloları ve grafikleri (md.11).
- **Arttırma (augmentasyon):** çevrimdışı uygulanan dönüşümler
  [DOLDURULACAK]; yalnızca eğitim kümesine mi uygulandı [DOLDURULACAK — test
  kümesine de uygulandıysa sınırlılık olarak yazılmalı].
- **Bağımsız örnek** tanımı (md.4): farklı kişi/tabak/servis. `servis_id` ile
  ölçülen bağımsız örnek sayısı: [DOLDURULACAK].
- **Sınırlılıklar (dürüstçe yaz — puan getirir):**
  - Fotoğrafların bir kısmı **yenmiş/yarım tabak**; kalan toplamalar taze
    tepsiden, test kümesine taze örnek konuldu.
  - EXIF çoğu silinmiş (WhatsApp); tarih dosya adından kurtarıldı.
  - Kaynak cihaz çeşitliliği sınırlı (ağırlıklı iPhone).
  - Puding sınıfı en az örnekli; [DOLDURULACAK] ile dengelendi.

## 5. Yöntem (her bileşen ayrı alt başlık)
1. **Veri hazırlık** — `01_veri_hazirlik.py`: dhash ile `servis_id`, manifest,
   servis_id bazlı %70/%10/%20 ayrım (md.9 — aynı tepsi aynı kümede).
2. **Model** — Nesne Tespiti; 14 düz sınıf, hiyerarşi isim önekinde
   (`ana_yemek_*`). **Dört model eğitildi ve karşılaştırıldı:** YOLO11m ve
   YOLOv8m × ham/arttırılmış veri seti. Neden YOLO: olgun, iyi belgeli,
   ONNX/TFLite'a çıkıyor. Neden `m`: `n`/`s` bu veri için zayıf, `m`'nin
   ezberleme riski veri çoğaltma + augmentasyonla dengelendi, `l`/`x` mobil
   için gereksiz ağır. (Elenenler: iki aşamalı, RT-DETR, YOLO26 —
   gerekçeleriyle.) Skorlar, eğitim ayarları ve seçim gerekçesi:
   **`MODEL_SKORLARI.md`** (otomatik üretilir) + `RAPOR_SUNUM_HAZIRLIK.md`
   §5.2 / §5.2b / §6.
2b. **Model seçimi** — dört model (i) aynı test kümesinde ölçülerek,
   (ii) mobil uygulamadan tek tek denenerek karşılaştırıldı; seçim ölçütünde
   mAP50-95 ve **recall** öne alındı (kaçan yemek = verilmeyen alerjen
   uyarısı). Seçilen model: [DOLDURULACAK].
3. **Belirsizlik mantığı** — τ1 (alt sınıf), τ2 (kategori), δ (top1-top2).
   Davranış: tanındı / "kategori — tanınamadı" / iki yemek birlikte / tanınamadı
   (md.9, md.10). Eşikler doğrulama kümesinde tarandı (bkz. §6).
4. **Reçete & alerjen** — `yemekler.json` + `icerik_alerjen.json`; alerjen
   malzemeden türetilir (`alerjen_hesapla.py`), görüntüden DEĞİL (md.8). TGK Ek-1,
   14 grup. "Alerjen içermez" denmez.
5. **Mobil + sunucu** — Flutter istemci + laptopta FastAPI çıkarım; demo'da
   hotspot ile internetsiz çalışır.

## 6. Deneysel Sonuçlar
- Metrikler (test kümesi): üst kategori doğruluğu [__] (hedef ≥%85), alt sınıf
  [__] (hedef ≥%75), **Precision/Recall/F1** sınıf bazında [DOLDURULACAK].
- Karışıklık matrisi; özellikle pilav↔bulgur ve kadayıf↔baklava.
- **Eşik grafiği (md.11):** τ1/τ2/δ taramasının eğrisi + seçilen nokta gerekçesi
  (`esik_tarama.py` çıktısı).
- Görsel çıktılar: örnek tepsi → kutulu tahmin → ekran kartı (başarılı + başarısız
  örnek).
- Beklenen vs. elde edilen, yorum.

## 7. Sonuçlar ve Yorumlanması
- Güçlü yönler (uçtan uca çalışan sistem, güvenli alerjen sunumu, servis_id ile
  dürüst değerlendirme). Zayıf yönler (yenmiş tabak, sınıf dengesizliği, cihaz
  çeşitliliği). Gelecek: daha çok veri, cihaz-üstü TFLite, sınıf ekleme.

### Alerjen kapsamı — önemli kavramsal sınırlılık (tartışma için güçlü nokta)
Sistem yalnızca **TGK Ek-1'deki 14 YASAL olarak bildirimi zorunlu alerjen
grubunu** kapsar. Bu, "alerjenik protein" ile "düzenlenmiş alerjen" ayrımını
gerektirir:
- Baklagillerin (fasulye, bezelye, nohut, mercimek) depo proteinleri **vicilin
  (7S) ve legumin (11S)** globülinleridir; ortak fasulyede başlıca **phaseolin**.
  Bu proteinler ısıya nispeten dayanıklıdır, dolayısıyla pişmiş baklagil de
  duyarlı kişilerde reaksiyon yapabilir; baklagil alerjisi ve çapraz-reaktivite
  klinik olarak bilinir.
- Buna rağmen ortak fasulye/bezelye TGK'nın 14 zorunlu grubunda DEĞİLDİR
  (baklagillerden yalnızca yer fıstığı, soya ve acı bakla düzenlenmiştir).
- Bu nedenle sistemimiz fasulye/bezelye için yasal ALERJEN uyarısı üretmez;
  "alerjen içermez" güvencesi de vermez, kullanıcıyı personele yönlendirir.
- **Çözümümüz — 3 katmanlı alerjen sunumu:**
  1. **Kesin alerjen** (TGK 14, reçeteden türetilir): ör. bulgur → glüten+süt.
  2. **Olası alerjen** (hazırlamaya bağlı, koşullu): ör. döner → hazırsa soya,
     yoğurtlu terbiyeliyse süt.
  3. **Bilgilendirme** (TGK 14 DIŞI, bilimsel): baklagil (vicilin/legumin/
     phaseolin) ve sığır eti (alfa-gal). "Alerjen" denmez, bilgi olarak sunulur.
- **Kapsam karşılaştırması (tartışma):** Regüle listeler arasında TGK 14 (=AB)
  en geniştir; ABD 9 daha dardır; Japonya'nın ~28'lik genişletilmiş listesi
  sığır eti/soya/çeşitli meyveleri ekler ama ORTAK FASULYE/BEZELYE'yi yine
  içermez. Baklagil/phaseolin yalnızca bilimsel WHO/IUIS veritabanında
  kataloglanmıştır; bu yüzden onu yasal alerjen değil, bilgilendirme olarak
  ekledik. Sığır eti duyarlılığı için Japonya'nın önerilen listesi referanstır.

## 8. Kaynakça
- Bilimsel referans kurallarına uy; internet kaynaklarında **URL + erişim tarihi**
  (md.8). Reçete kaynakları (her yemek ≥2) `yemekler.json`'dan buraya aktarılır.
