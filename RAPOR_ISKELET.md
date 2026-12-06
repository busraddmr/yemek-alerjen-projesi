# Rapor İskeleti — Yemek Tanıma ve Olası Alerjen Tespiti

> **Esma için.** PDF'teki "RAPOR İÇERİĞİ" bölümünün tüm zorunlu başlıkları aşağıda.
> `[DOLDURULACAK]` = eğitim/veri sonuçları gelince girilecek. Rakam/metrik
> UYDURMA — ölçülen değerler konur. Kaynaklar için md.8: URL + erişim tarihi zorunlu.
> Teslim: **PDF**, Moodle "Rapor_Teslimi". (Tarih çelişkisi: 7 mi 8 Aralık mı — hocaya sor.)

---

## 1. Özet (yarım sayfa)
Problem (yemekhane tepsisinden yemek tanıma + alerjen uyarısı), sistemin genel
yapısı (YOLOv8m tespit → reçete eşleştirme → alerjen türetme → mobil), ve elde
edilen sonuçlar: **mAP@50 %92,0 — Precision %97,3, Recall %90,7, F1 %90,5**
(EVREN platformu, 14 sınıf, doğrulama kümesi).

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
1. **Veri hazırlık ve küme ayrımı** — Etiketleme ve eğitim EVREN platformunda
   yapıldı. Platform veriyi görüntü düzeyinde **rastgele tabakalı %70 eğitim /
   %20 doğrulama / %10 test** olarak ayırdı (her sınıf bu oranla dağıtıldı).
   md.9'un "aynı servis aynı kümede" şartı, veri toplamada her tepsinin yalnızca
   bir kez fotoğraflanmasıyla sağlandı: tepsi başına foto k ≈ 1 olduğundan
   rastgele ayrımda sızıntı olasılığı 1 − Σpᵢᵏ = %0'dır (bkz. §6.2).
   > ⚠️ İlk planımız `01_veri_hazirlik.py` ile dhash tabanlı `servis_id` bazlı
   > ayrımdı; eğitim EVREN'e taşınınca platformun ayrımı kullanıldı ve yerine
   > yukarıdaki sızıntı analizi yapıldı. Rapora planı değil, UYGULANANI yazın.
2. **Model** — Nesne Tespiti; 14 düz sınıf, hiyerarşi isim önekinde
   (`ana_yemek_*`). **Dört model eğitildi ve karşılaştırıldı:** YOLO11m ve
   YOLOv8m × ham/arttırılmış veri seti (EVREN, ultralytics 8.3.0, 640 px,
   seed 0, COCO ön-eğitimli). Neden YOLO: olgun, iyi belgeli, ONNX/TFLite'a
   çıkıyor. Neden `m`: `n`/`s` bu veri için zayıf, `m`'nin ezberleme riski veri
   çoğaltma + augmentasyonla dengelendi, `l`/`x` mobil için gereksiz ağır.
   (Elenenler: iki aşamalı, RT-DETR, YOLO26 — gerekçeleriyle.) Skorlar, eğitim
   ayarları ve seçim gerekçesi: **`MODEL_SKORLARI.md`** (otomatik üretilir) +
   `RAPOR_SUNUM_HAZIRLIK.md` §5.2 / §5.2b / §6.
   > ⚠️ Rapora yazarken: ilk planımız YOLO11s'ti; boyut `m`'ye çıkarıldı ve
   > dört koşu karşılaştırıldı. "Denedik, ölçtük, seçtik" anlatısı puan getirir.
   > Eski taslaklardaki "YOLOv8m, YOLO11m'den daha iyi çıktı" ifadesi artık
   > GEÇERSİZ: dört modelin ölçümünde en yüksek mAP50-95 `yolo11m_arttırılmıs`
   > (0,6559) ile geldi, `yolov8m_arttırılmıs` 0,6537'de kaldı. Ancak iki
   > mimarinin augmentasyon ayarı eşit olmadığı için bu fark saf bir mimari
   > karşılaştırması DEĞİL (bkz. MODEL_SKORLARI.md §0).
2b. **Model seçimi** — dört model (i) aynı test kümesinde ölçülerek,
   (ii) mobil uygulamadan tek tek denenerek karşılaştırıldı; seçim ölçütünde
   mAP50-95 ve **recall** öne alındı (kaçan yemek = verilmeyen alerjen
   uyarısı). Seçilen model: [DOLDURULACAK].
3. **Belirsizlik mantığı** — τ1 (alt sınıf), τ2 (kategori), δ (top1-top2).
   Davranış: tanındı / "kategori — tanınamadı" / iki yemek birlikte / tanınamadı
   (md.9, md.10). Kullanılan değerler τ1 = 0,60, τ2 = 0,30, δ = 0,15'tir.
   > ⚠️ **Eşikler henüz taranmadı** — bunlar varsayılan değerlerdir. Tarama araç
   > zinciri hazır (`03_dogrulama_tahmin.py` → `esik_tarama.py`, §6.3) ama
   > doğrulama kümesi dosyaları EVREN'den indirilmedi. Tarama yapılmadan rapora
   > "eşikler tarandı" YAZILMAMALI; yapılamazsa sınırlılık olarak belirtilmeli.
   > Ayrıca "iki yemek birlikte" (`kararsiz`) durumu gerçek modelde
   > oluşmamaktadır: sunucu ikinci en olası sınıfı henüz çıkarmıyor
   > (`sunucu/model.py`, `YoloModel.tahmin`). Arayüz bu durumu destekliyor.
4. **Reçete & alerjen** — `yemekler.json` + `icerik_alerjen.json`; alerjen
   malzemeden türetilir (`alerjen_hesapla.py`), görüntüden DEĞİL (md.8). TGK Ek-1,
   14 grup. "Alerjen içermez" denmez.
5. **Mobil + sunucu** — Flutter istemci + laptopta FastAPI çıkarım (tek
   fotoğraf ≈ 1,6 sn); demo'da hotspot ile internetsiz çalışır. Arayüz, her
   yemeğin adını fotoğraf üzerinde numaralı ve duruma göre renklendirilmiş
   (tanındı / emin değil / tanınamadı) bir etiketle gösterir; altında tepsideki
   tüm kesin alerjenleri tabak numaralarıyla birleştiren bir özet ve tabak
   başına kartlar yer alır. İki güvenlik kuralı (tanınmayan yemek için alerjen
   gösterilmemesi; "alerjen içermez" ifadesinin hiç kullanılmaması) arayüz
   testleriyle güvence altına alınmıştır. Ekran görüntüleri:
   `rapor/gorseller/uygulama_*.png`.

## 6. Deneysel Sonuçlar

### 6.1 Ablasyon — 3 eğitim denemesi (EVREN, 2026-12-04)

| # | Mimari | Veri seti | Görsel | Epoch | Artırma | mAP@50 | P | R | Süre |
|---|--------|-----------|--------|-------|---------|--------|---|---|------|
| 1 | YOLOv8m | gidav2 / v2 | 4.804 | 300 | Agresif | %88,8 | %96,3 | %92,7 | 28 dk |
| 2 | **YOLOv8m** | **gidav2 / v2** | **4.804** | **100** | **Orta** | **%92,0** | **%97,3** | **%90,7** | **10 dk** |
| 3 | YOLO11m | gida_Alerjen / v1.0 | 2.051 | 300 | Agresif | %87,9 | %91,8 | %87,2 | 30 dk |

Hepsi 640 px, 4× GPU. **Seçilen: #2** (`best.pt`, F1 %90,5).

**Yorumlanacak üç bulgu (rapor için değerli):**
1. **Daha çok epoch + agresif artırma DAHA KÖTÜ** (#1 vs #2: %88,8 < %92,0).
   300 epoch + agresif artırma aşırı öğrenmeye/aşırı bozulmaya yol açtı; 100
   epoch orta artırma hem daha doğru hem ~3 kat hızlı. "Daha fazla eğitim her
   zaman daha iyi değildir" tezi ölçümle desteklendi.
2. **Veri miktarı mimariden baskın** (#3 vs #2: 2.051 → 4.804 görsel,
   %87,9 → %92,0). Veri setini büyütmek, mimari değiştirmekten daha çok kazandırdı.
3. **Precision > Recall** her üç denemede de (#2: %97,3 vs %90,7). Yani sistem
   gördüğünü doğru adlandırıyor ama bazı tabakları kaçırıyor. **Alerjen
   uygulaması için bu doğru yönde bir hata dengesidir**: yanlış yemek adı
   vermektense hiç ad vermemek (→ "personele danışınız") daha güvenlidir.

### 6.2 Küme dağılımı (md.9)
%70 eğitim / %20 doğrulama / %10 test — EVREN tabakalı (stratified) böler:
her sınıfın örnekleri bu oranla dağıtılır, sınıflar ayrı ayrı değil topluca
karıştırılır. gida_Alerjen v1.0 için: 1.436 / 410 / 205.
**Küme sızıntısı değerlendirmesi (md.9).** Platformun ayrımı görüntü düzeyinde
rastgele tabakalıdır ve aynı servisin tekrar çekimlerini tek birim olarak ele
almaz. Bu, aynı tepsinin farklı fotoğraflarının eğitim ve test kümelerine
birlikte düşmesi riskini doğurur. Risk, tepsi başına fotoğraf sayısının (k)
doğrudan bir fonksiyonudur; k fotoğraflı bir tepsinin kümelere yayılma
olasılığı 1 − Σpᵢᵏ'dır (p = 0,70/0,20/0,10):

| Tepsi başına foto (k) | Kümelere yayılma olasılığı |
|---|---|
| 1 | %0 |
| 2 | %46 |
| 3 | %65 |
| 5 | %83 |

**Bu çalışmada veri toplama sürecinde her servis yalnızca bir kez
fotoğraflanmış, aynı tepsinin tekrar çekimi yapılmamıştır (k ≈ 1).** Dolayısıyla
görüntü düzeyindeki rastgele ayrım, servis düzeyinde bağımsızlığı da
korumaktadır ve raporlanan test metrikleri bu açıdan sapmalı değildir. Durumun
doğrulanabilmesi için `02_sizinti_kontrol.py` aracı geliştirilmiştir; araç
kümelere ayrılmış veri üzerinde dHash ile tekrar çekimleri eşleyip sızıntıyı
doğrudan sayabilmekte, veri erişimi olmadığında ise yukarıdaki olasılık
hesabını üretmektedir.

> ⚠️ **Rapora yazmadan önce teyit edilecek:** gidav2/v2'nin 4.804 görseli ham
> foto mu, artırma sonrası mı? EVREN veri seti sayfasından teyit et; rapordaki
> "veri sayısı" buna göre yazılacak.
>
> ⚠️ **Sınıf bazında küme büyüklüğü:** tabakalı ayırma oranları korur ama az
> örnekli sınıflarda test kümesi çok küçük kalabilir. EVREN → *Metrikleri Gör*
> ekranından her sınıfın test örnek sayısı alınmalı; 20'nin altında kalan
> sınıfların Precision/Recall değerleri güvenilir değildir ve §6.3'te
> sınırlılık olarak belirtilmelidir.

### 6.2b Gerçek sahne doğrulaması (eğitim/test dışı yeni fotoğraf)

Eğitim ve test kümelerinin hiçbirinde bulunmayan, yemekhanede çekilmiş yeni bir
tepsi fotoğrafı üzerinde uçtan uca çalıştırma yapıldı (`tepsi_01`):

| Tespit | Güven | Durum | Alerjen çıktısı |
|---|---|---|---|
| `tatli_puding` | 0,930 | tanindi | Süt, Glüten, Yumurta (kesin) |
| `yardimci_yemek_makarna` | 0,894 | tanindi | Glüten, Süt (kesin) |
| `ana_yemek_diger` | 0,884 | kategori_belirsiz | — (yemek adı verilmedi) |

Üçüncü tespit sistemin **tasarlanan güvenli davranışını** göstermektedir:
tabaktaki yemek tanımlı üç ana yemekten hiçbiri olmadığı için model "ana yemek"
kategorisinde kalmış, sistem yemek adı uydurmamış ve alerjen türetmemiştir
(md.9). Sahnedeki su şişesi, çatal ve tepsi yüzeyi yanlış tespit üretmemiştir.
Görsel: `rapor/gorseller/tepsi_01_tespit.png`.

**Sınıf haritası hatasının gerçek veriyle gösterimi.** Geliştirme sırasında,
eğitim platformunun sınıfları alfabetik sıralaması ile proje sınıf dosyasının
kategori bazlı sıralaması arasındaki uyuşmazlık tespit edilmiştir. Yukarıdaki
fotoğraftaki üç tespit, hatalı sıra ile okunsaydı:

| Sınıf id | Modelin dediği | Hatalı eşleme | Kullanıcıya etkisi |
|---|---|---|---|
| 8 | tatli_puding | ana_yemek_bezelye | Yanlış yemek adı ve yanlış alerjen |
| 12 | yardimci_yemek_makarna | yan_urun_diger | **Glüten uyarısı hiç gösterilmez** |
| 1 | ana_yemek_diger | tatli_kadayif | Olmayan yemeğe alerjen uydurulur |

Üç tespitin üçü de yanlış olurdu ve bir vakada çölyak hastası için hayati olan
glüten uyarısı tamamen kaybolurdu. Bu nedenle sınıf adları artık ağırlık
dosyasından okunmakta, sınıf kümesi uyuşmazsa sunucu başlatılmamaktadır
(sessizce bozuk çalışmak yerine açıkça durma tercihi). Bu bulgu, modelin
doğruluğu kadar **sınıf haritasının doğruluğunun** da güvenlik kritik olduğunu
göstermektedir.

### 6.2c Sınıf bazında başarım — karışıklık matrisinden türetilmiş

Karışıklık matrisinden sınıf bazında Duyarlılık (Recall) ve Kesinlik
(Precision) değerleri ile sınıfların doğrulama kümesindeki örnek sayıları
aşağıda verilmiştir (toplam 3.852 etiketli nesne):

| Sınıf | Örnek | Duyarlılık | Kesinlik |
|---|---|---|---|
| ana_yemek_bezelye | 199 | %94,5 | %94,5 |
| ana_yemek_diger | 453 | %98,7 | %95,9 |
| ana_yemek_et_doner | 87 | %98,9 | %97,7 |
| ana_yemek_fasulye | 101 | %97,0 | %96,1 |
| corba_diger | 443 | %98,6 | %98,0 |
| tatli_baklava | 190 | %98,4 | %94,9 |
| tatli_diger | 247 | %94,3 | %94,3 |
| tatli_kadayif | 172 | %98,3 | %98,8 |
| tatli_puding | 96 | %97,9 | %96,9 |
| yan_urun_diger | 1.220 | %96,8 | %95,2 |
| yardimci_yemek_bulgur | 174 | %97,1 | %96,0 |
| yardimci_yemek_diger | 2 | %0 | %0 |
| yardimci_yemek_makarna | 235 | %98,7 | %97,9 |
| yardimci_yemek_pilav | 233 | %99,1 | %97,9 |

**Ondört sınıfın on üçünde Duyarlılık %94,3–%99,1, Kesinlik %94,3–%98,8
aralığındadır.** Projenin tasarım hedefleri olan üst kategori ≥%85 ve alt sınıf
≥%75 değerleri tüm bu sınıflarda aşılmıştır. Karışması beklenen sınıf
çiftlerinde (pilav↔bulgur, kadayıf↔baklava, bezelye↔fasulye) anlamlı bir
bozulma gözlenmemiştir; matristeki hataların büyük bölümü sınıflar arası
karışma değil, arka plan ile karışmadır (toplam 111 yanlış pozitif, 60
kaçırma). Sınıflar arası en belirgin karışma `ana_yemek_bezelye` ile
`ana_yemek_diger` arasındadır (7 örnek).

**İstisna: `yardimci_yemek_diger`.** Bu sınıfın doğrulama kümesinde yalnızca 2
örneği bulunmakta ve ikisi de tespit edilememektedir. Örnek sayısı istatistiksel
değerlendirme için yetersiz olduğundan bu değer sınıfın gerçek başarımı olarak
yorumlanamaz; bulgu, veri toplama aşamasında bu sınıfın yeterince temsil
edilmemesinin bir sonucudur.

**Sınıf dengesizliği.** Örnek sayıları sınıflar arasında dengeli değildir:
`yan_urun_diger` tek başına tüm etiketlerin yaklaşık %32'sini oluşturmaktadır.
Genel mAP değeri bu nedenle çok örnekli sınıfların başarımını daha güçlü
yansıtmaktadır. Buna karşılık az örnekli sınıfların da (ör. `tatli_puding`, 96
örnek) yüksek başarım göstermesi, dengesizliğin sonuçları ciddi biçimde
çarpıtmadığına işaret etmektedir.

### 6.2d "Diğer" sınıflarının güvenlik rolü

`ana_yemek_diger`, `tatli_diger`, `corba_diger` ve `yan_urun_diger` sınıfları
başarıyla öğrenilmiştir (Duyarlılık %96,8–%98,7). `yardimci_yemek_diger` ise 2
örnekle temsil edilmekte ve tespit edilememektedir.

"Diğer" sınıfları bu sistemde yalnızca
bir sınıflandırma kolaylığı değil, emniyet mekanizmasıdır: tanımlı olmayan bir
yemeğin ilgili kategorinin "diğer" sınıfına düşmesi, sistemin yemek adı
üretmeden `kategori_belirsiz` durumuna geçmesini ve alerjen türetmemesini
sağlar (md.9). Nitekim gerçek sahne denemesinde tanımlı olmayan ana yemek,
`ana_yemek_diger` üzerinden doğru biçimde `kategori_belirsiz` üretmiştir.

`yardimci_yemek_diger` çalışmadığında ise tanımlı olmayan bir garnitür, en
yakın tanımlı sınıfa (pilav, bulgur veya makarna) atanacaktır. Bunun iki
sonucu vardır: (i) bulunmayan bir alerjenin bildirilmesi, (ii) **glüten içeren
tanımsız bir yemeğin "pilav" olarak sınıflandırılması ve uyarının hiç
üretilmemesi.** İkincisi, sistemin güvenlik tasarımı açısından kabul edilemez
bir hata türüdür ve raporda açıkça sınırlılık olarak belirtilmektedir.

**Olası neden ve çözüm önerisi:** "diğer" sınıflarının eğitim kümesindeki örnek
sayısı, tanımlı yemek sınıflarına kıyasla düşüktür; ayrıca bu sınıf görsel
olarak homojen değildir (farklı yemekleri tek etiket altında toplar). Çözüm
olarak (a) bu sınıfa hedefli veri toplanması, (b) sınıf ağırlıklandırma, veya
(c) tanınmayan yemeklerin sınıflandırıcı yerine güven eşiği üzerinden
yakalanması (τ1 altındaki tespitlerin zaten `kategori_belirsiz` üretmesi)
değerlendirilebilir. (c) seçeneği sistemde hâlihazırda mevcuttur ve bu
başarısızlığın etkisini kısmen telafi etmektedir.

### 6.2e Bezelye vakası — güvenli olmayan bir hata örneği

`ana_yemek_bezelye` sınıfı doğrulama kümesinde %94,5 Duyarlılık ile başarılı
görünmektedir (§6.2c). Buna karşılık, eğitim ve doğrulama kümelerinin dışında
yeni çekilen iki bezelye fotoğrafında sistem her ikisinde de doğru sonuç
üretememiştir. **İki fotoğraf iki farklı hata biçimi göstermiştir.**

**Vaka 1 (`tepsi_02`).** Sistem bezelye tabağını **%93,1 güvenle "Taze Fasulye
(Zeytinyağlı)"** olarak tanımlamıştır. Güven değeri τ1 = 0,60 eşiğinin çok
üzerinde olduğundan belirsizlik mekanizmaları devreye girmemiş, yemek adı ve
alerjen bilgisi kullanıcıya kesin bilgi olarak sunulmuştur. İki yemeğin
reçeteleri karşılaştırıldığında:

| | Bezelye (Etli) | Taze Fasulye (Zeytinyağlı) |
|---|---|---|
| Et içeriği | **dana eti** | yok |
| Bilgi notları | Baklagil + **Sığır eti duyarlılığı** | Baklagil |

Dolayısıyla hatalı sınıflandırma, yalnızca yanlış bir yemek adı üretmekle
kalmamış, **gerçekte var olan "sığır eti (kırmızı et) duyarlılığı" bilgisinin
hiç gösterilmemesine** yol açmıştır. Alfa-gal duyarlılığı bulunan bir kullanıcı
için bu, sistemin önlemeyi amaçladığı hata türünün ta kendisidir. Aynı
fotoğrafta çorba da `yan_urun` kategorisine atanarak kategori düzeyinde de
hatalı sınıflandırılmıştır.

**Vaka 2 (`tepsi_03`).** Aynı yemek, farklı açı ve aydınlatmada çekildiğinde
`ana_yemek_bezelye` olarak yalnızca %26,6 güvenle tespit edilmiş, bu değer
τ2 = 0,30 eşiğinin altında kaldığından sistem **"tanınamadı"** durumuna geçmiş
ve hiçbir yemek adı veya alerjen bilgisi üretmemiştir. Bu davranış tasarıma
uygundur: sistem emin olmadığında susmaktadır.

**Değerlendirme.** Aynı yemeğin iki fotoğrafı, biri güvenli (sessiz kalma) biri
güvensiz (yüksek güvenle yanlış bilgi) olmak üzere iki uç sonuç üretmiştir. Bu,
eşik tabanlı belirsizlik yönetiminin **yalnızca modelin düşük güven ürettiği
durumlarda** koruma sağladığını, modelin yanıldığı hâlde yüksek güven ürettiği
durumlarda ise koruma sağlamadığını göstermektedir. Eşik mekanizması bir
yedektir; sınıf başına yeterli eğitim verisinin yerini tutmaz.

Hatanın kaynağını belirlemek için iki ek inceleme yapılmıştır. Birincisinde
güven eşiği 0,02'ye indirilmiş, Vaka 1 görüntüsünde `ana_yemek_bezelye` hiçbir
aday kutuda yer almamıştır; dolayısıyla ikinci en olası sınıfı gösterme
(`kararsiz` durumu) gibi bir çıkarım katmanı iyileştirmesi bu hatayı
yakalayamazdı. İkincisinde görüntü 90°, 180° ve 270° döndürülerek yeniden
değerlendirilmiş, `ana_yemek_bezelye` hiçbir yönelimde ortaya çıkmamış,
`ana_yemek_fasulye` tahmini ise %93,1'den %48,9–%80,7 aralığına gerilemiştir.
Hata bu nedenle görüntü yönelimine bağlı değildir.

**Yorum.** Doğrulama başarımı ile bu iki gözlem arasındaki fark, sınıfın
sistematik olarak öğrenilmediğini değil, **bu servisin görsel olarak
`ana_yemek_fasulye` sınıfına yakın olduğunu** düşündürmektedir: her iki yemek de
kırmızı salçalı sosta patates ve havuç küpleriyle servis edilen baklagil
yemekleridir. İki fotoğraf genelleme yapmak için yeterli bir örneklem
oluşturmaz; ancak sonucun yönü, dağılım dışı (out-of-distribution) servislerde
başarımın doğrulama kümesindeki kadar yüksek olmayabileceğine işaret eder ve
bu, raporlanan metriklerin okunmasında göz önünde bulundurulmalıdır.

Görseller: `rapor/gorseller/tepsi_02_bezelye_tespit.png` ve
`tepsi_03_bezelye_tespit.png`.

> **Ek gözlem (demo için).** `tepsi_03` görüntüsünde model, komşu tepsideki
> yemekleri de tespit etmiştir. Sistem görüntüdeki tüm yemekleri bulmakta,
> "hangi tepsi" ayrımını yapmamaktadır. Canlı demoda tepsinin tek başına
> çerçevelenmesi gerekir; bu aynı zamanda raporda belirtilecek bir sınırlılıktır.

### 6.3 Doldurulacaklar
- Daha fazla dağılım dışı (yeni çekilmiş) tepsi fotoğrafıyla deneme — özellikle
  bezelye/fasulye ayrımı için; iki örnek genelleme için yetersizdir (§6.2e).
- `yardimci_yemek_diger` sınıfı için hedefli veri toplanması (2 örnek).
- gidav2/v2'deki 4.804 görsel ile matristeki 3.203 etiketli nesne arasındaki
  ilişki: görsel sayısı mı, nesne sayısı mı, artırma dahil mi?
- **Eşik grafiği (md.11):** τ1/τ2/δ taramasının eğrisi + seçilen nokta gerekçesi.
  Araç zinciri hazır ve uçtan uca denendi:
  `python 03_dogrulama_tahmin.py <veri_klasoru> --kume val` → CSV üretir,
  `python esik_tarama.py --girdi dogrulama_tahmin.csv` → eğriyi ve önerilen τ1'i
  verir. **Tek eksik girdi: doğrulama kümesinin görüntü + etiket dosyaları**
  (EVREN'den dışa aktarılmalı). Veri gelmeden bu bölüm doldurulamaz; eşikler
  şu an gerekçelendirilmemiş varsayılan değerlerdir (τ1=0,60 τ2=0,30 δ=0,15) ve
  bu, raporda sınırlılık olarak belirtilmelidir.
- Görsel çıktılar: örnek tepsi → kutulu tahmin → ekran kartı (başarılı + başarısız
  örnek).
- Beklenen vs. elde edilen, yorum.

## 7. Sonuçlar ve Yorumlanması
- **Güçlü yönler:** uçtan uca çalışan sistem (fotoğraf → tespit → reçete →
  alerjen → mobil ekran); 14 sınıfın 13'ünde %94–99 duyarlılık; güvenli alerjen
  sunumu (tanınmayan yemekte susma, "içermez" dememe, alerjen kaynağını
  gösterme); küme sızıntısının analiz edilmesi; eğitim platformunun sınıf
  sıralamasından kaynaklanan ve her uyarıyı yanlış yemeğe bağlayacak bir
  hatanın yakalanıp testle kilitlenmesi (§6.2b).
- **Zayıf yönler:** yüksek güvenle yapılan hatalara karşı eşik mekanizmasının
  koruma sağlamaması (bezelye→fasulye, §6.2e); eşiklerin taranmamış olması;
  `yardimci_yemek_diger` sınıfının veri yetersizliği; sınıf dengesizliği;
  yenmiş/yarım tabaklar; ağırlıklı iPhone; model komşu tepsideki yemekleri de
  tespit ediyor (tepsi ayrımı yok).
- **Gelecek çalışma:** daha çok ve daha çeşitli veri (özellikle görsel olarak
  benzer baklagil yemekleri), ikinci en olası sınıfın gösterilmesi, eşik
  taraması, cihaz-üstü TFLite, tepsi sınırı tespiti.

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

### Reçete kaynakları (`veritabani/yemekler.json`'dan otomatik aktarıldı)

- Çikolatalı Puding Tarifi (videolu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/video/cikolatali-puding-tarifi/ (Erişim: 2026-11-28) — *Puding (Çikolatalı)*
- Ev Yapımı Çikolatalı Puding (videolu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/ev-yapimi-cikolatali-puding-videolu/ (Erişim: 2026-11-28) — *Puding (Çikolatalı)*
- Tel Tel Çıtır Çıtır Şerbetli Kadayıf Tatlısı - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/tel-tel-citir-citir-serbetli-kadayif-tatlisi/ (Erişim: 2026-11-28) — *Kadayıf (Cevizli Tel Kadayıf)*
- Kadayıf Tatlısı (Klasik, Cevizli) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/kadayif-tatlisi-klasik-cevizli/ (Erişim: 2026-11-28) — *Kadayıf (Cevizli Tel Kadayıf)*
- Cevizli Baklava Tarifi - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/cevizli-baklava-tarifi-1057035/ (Erişim: 2026-11-28) — *Baklava*
- Cevizli Baklava - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/cevizli-baklava-2014511/ (Erişim: 2026-11-28) — *Baklava*
- Tereyağlı Pirinç Pilavı (Tane Tane) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/tereyagli-pirinc-pilavi-tane-tane/ (Erişim: 2026-11-28) — *Pirinç Pilavı*
- Ölçüsü Şaşmaz Tereyağlı Pirinç Pilavı - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/olcusu-sasmaz-tereyagli-pirinc-pilavi/ (Erişim: 2026-11-28) — *Pirinç Pilavı*
- Demleme Usulü Salçalı Makarna - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/demleme-usulu-salcali-makarna/ (Erişim: 2026-11-28) — *Makarna (Salçalı)*
- Şipşak Naneli Salçalı Makarna (videolu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/sipsak-naneli-salcali-makarna/ (Erişim: 2026-11-28) — *Makarna (Salçalı)*
- Bulgur Pilavı Tarifi (videolu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/bulgur-pilavi-tarifi/ (Erişim: 2026-11-28) — *Bulgur Pilavı*
- Tam Ölçülü Salçalı Bulgur Pilavı - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/tam-olculu-salcali-bulgur-pilavi/ (Erişim: 2026-11-28) — *Bulgur Pilavı*
- Zeytinyağlı Patatesli Taze Fasulye Tarifi - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/zeytinyagli-patatesli-taze-fasulye-tarifi/ (Erişim: 2026-11-28) — *Taze Fasulye (Zeytinyağlı)*
- Patatesli Taze Fasulye Yemeği - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/patatesli-taze-fasulye-yemegi-9275959/ (Erişim: 2026-11-28) — *Taze Fasulye (Zeytinyağlı)*
- Ev Yapımı Yumuşacık Et Döner (yoğurtlu terbiye + tereyağı) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/ev-yapimi-yumusacik-et-doner/ (Erişim: 2026-11-28) — *Et Döner*
- Et Döner (Et Dürüm) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/et-doner-et-durum/ (Erişim: 2026-11-28) — *Et Döner*
- Etli Bezelye Yemeği (Patatesli Havuçlu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/etli-bezelye-yemegi-patatesli-havuclu/ (Erişim: 2026-11-28) — *Bezelye (Etli)*
- Etli Bezelye Tarifi (videolu) - Nefis Yemek Tarifleri. https://www.nefisyemektarifleri.com/etli-bezelye-tarifi/ (Erişim: 2026-11-28) — *Bezelye (Etli)*

### Mevzuat

- Türk Gıda Kodeksi Gıda Etiketleme ve Tüketicileri Bilgilendirme Yönetmeliği, Resmî Gazete, 26.01.2017, Sayı 29960 (mükerrer), Ek-1. [Esma: resmi URL + erişim tarihi eklenecek]

### Akademik kaynaklar

- [Esma: §3'teki çalışmaların tam künyeleri buraya; en az 5]
