# Devir Notu — Projeyi Devralan İçin

## 🏗️ 7 Aralık — 5 ekranlı mimari + koyu tema + alerjen DB genişletildi

Mobil uygulama **tek ekranlı yapıdan 5 ayrı ekrana** bölündü (alt gezinme
çubuğu ile): **Karşılama** (ilk açılışta tek seferlik onboarding) →
**Ana Sayfa** → **Tara** (fotoğraf çek/galeri/örnek tepsi) → **Sonuçlar**
(tespit kutuları + alerjen özeti + kompakt tabak listesi) → **Bilgi**.
Analiz sırasında artık ayrı bir **tam ekran tarama animasyonu**
(`TaramaAnimasyonEkrani` — köşe çerçeveli radar tarzı animasyon) açılıyor.
Alerjen açıklamaları artık **her zaman açık değil**, tabağa dokununca alt
sayfa (`DraggableScrollableSheet`) olarak açılıyor — Nazenin'in isteği
(uzun açıklamalar artık varsayılan gizli).

- **Yeni dosyalar:** `mobil/lib/ekranlar/` altında `karsilama_ekrani.dart`,
  `ana_iskelet.dart` (paylaşılan durum + alt nav burada), `ana_sayfa_ekrani.dart`,
  `tara_ekrani.dart`, `tarama_animasyon_ekrani.dart`, `sonuclar_ekrani.dart`,
  `bilgi_ekrani.dart`. `bilesenler.dart`'a `TabakSatiri` (kompakt satır +
  alt sayfa) ve `_SurukleTutamaci` eklendi.
- **⚠️ ÖNEMLİ — model/API mantığı DEĞİŞMEDİ.** Bu değişiklik sadece
  navigasyon/görünüm katmanı. ONNX çalıştırma, NMS, top-2 türetme, 3 katmanlı
  alerjen mantığı (`cihaz/` klasörü) **tek satır bile değişmedi**.
- **İsim korundu:** uygulama adı hâlâ "Yemek & Alerjen" (bir arkadaşın
  gönderdiği "FoodLens AI" turuncu/siyah tasarım promptundaki isim/renk
  **bilerek kullanılmadı** — kullanıcı açıkça "ismi FoodLens'e çevirme"
  dedi, yeşil palet korundu).
- **Koyu tema**: `tema.dart`'taki `Renk` sınıfı tamamen koyu orman yeşili
  zemine çevrildi (`zemin` #11201A, kart yüzeyi #1A2B22, metin neredeyse
  beyaz). `ColorScheme.fromSeed`'e `brightness: Brightness.dark` eklendi
  (yoksa NavigationBar'daki seçili olmayan ikon/etiketler otomatik koyu
  renk hesaplayıp görünmez oluyordu). İki yerde unutulmuş **sabit açık
  renk** bulundu ve düzeltildi: alerjen özet çipleri (`_OzetCipi`,
  `Colors.white` → `Renk.yuzey`) ve "yemek tanınamadı" uyarı metni
  (`Color(0xFF7C2D12)` → `Renk.dikkat`) — ikisi de koyu zeminde okunmaz
  hâldeydi, headless Chrome ekran görüntüsüyle yakalandı.
- **Doğrulama:** `flutter analyze` temiz, 8/8 Flutter testi geçiyor
  (ilk test onboarding→Tara akışını da kapsayacak şekilde güncellendi).
  Ana Sayfa, Sonuçlar (tespit kutuları + alerjen özeti + tabak listesi)
  ekranları headless Chrome ile hem açık hem koyu temada ekran görüntüsü
  alınıp kontrast kontrol edildi (`rapor/gorseller/tasarim_v2/09-11`).
- **Daha önce (aynı gece, bu commitlerden önce) yapılıp push'lanmış ama
  burada henüz not edilmemiş işler:** marka paleti kırık beyaz/adaçayı/koyu
  orman yeşiline çevrildi, yazı tipi Plus Jakarta Sans yapıldı (gömülü
  font, internet gerektirmez), "_diğer" alt sınıflar artık "Diğer Çorba" /
  "Diğer Ana Yemek" gibi gösteriliyor (`tema.dart` → `digerAdi()`).
  Alerjen veritabanı domates ötesine genişletildi: patates, havuç, biber,
  limon için WHO/IUIS doğrulanmış "bilgilendirme" seviyesi kayıtlar
  eklendi (`veritabani/ek_duyarliliklar.json`, her biri gerçek kaynaklı —
  uydurma kayıt YOK).
- **`modeller/yolo11m_arttırılmıs.pt` teyit edildi:** Nazenin'in gönderdiği
  dosya gerçek ağırlık dosyasıydı (zip olarak paketlenmişti, zaman damgası
  hatası düzeltilerek yeniden paketlendi), entegre edildi ve ONNX'e
  çevrildi — mobil arayüzde "yolo11m_arttırılmıs (cihazda)" yazıyor.
- **Yeni APK** `C:\Users\demir\Desktop\YemekAlerjen.apk`'ye kopyalandı
  (~192 MB, final kod — bypass yok, onboarding akışı aktif).

## 🚨 6 Aralık gece — MOBİL ARTIK TAMAMEN OFFLINE (büyük mimari değişiklik)

Mobil uygulama artık **laptop/sunucuya hiç ihtiyaç duymadan**, modeli
**telefonun kendi işlemcisinde** (ONNX Runtime ile) çalıştırıyor. Aynı
Wi-Fi/hotspot zorunluluğu kalktı — APK tek başına çalışır.

- **Nasıl:** `best.pt` → `best.onnx`'e çevrildi (ultralytics export), Flutter'a
  `flutter_onnxruntime` paketiyle gömüldü. YOLO kutu çözme + sınıf-başına NMS +
  top-2 türetme (`sunucu/model.py`'deki mantık) ve eşik/kategori/alerjen
  mantığı (`sunucu/main.py` + `alerjen_hesapla.py`) **birebir Dart'a taşındı**:
  `mobil/lib/cihaz/model_calistir.dart` ve `alerjen_motoru.dart`.
  Alerjen JSON'ları (`veritabani/*.json`) `mobil/assets/veritabani/` altına
  gömüldü.
- **Doğrulama:** Python'da ONNX çıktısı elle decode edilip ultralytics'in
  kendi `predict()` sonucuyla karşılaştırıldı (aynı 3 tespit, çok yakın güven
  — bkz. commit mesajı). Web'de (`flutter build web` + headless Chrome)
  gerçek örnek tepsiyle uçtan uca denendi: Puding %93, Makarna %75,
  tanınmayan ana yemek doğru şekilde adsız/alerjensiz kaldı.
- **APK artık ~200 MB** (model + ONNX Runtime native kütüphaneleri gömülü
  olduğu için büyüdü — beklenen, sorun değil).
- **✅ GÜNCELLEME (22:50):** Yukarıdaki kısıt giderildi — Nazenin
  `yolo11m_arttırılmıs.pt`'yi ayrıca gönderdi, ONNX'e çevrildi ve cihaz
  modeli bu oldu. `modeller/yolo11m_arttırılmıs.pt` artık repoda (`.gitignore`
  istisnası eklendi, `best.pt` gibi). Sınıf sırası aynı çıktı (alfabetik,
  `cihazSiniflari` listesi değişmedi). Yeni gerçek tepsi fotoğrafıyla
  (bezelye riski testi) da doğrulandı: bezelye artık %92,8 ile DOĞRU
  tanınıyor (eski modeldeki "Taze Fasulye" yanılgısı bu fotoda çıkmadı —
  tek foto, genelleme için yetersiz ama olumlu işaret).
  `mobil/assets/model/best.onnx` artık bu modelin ONNX hali; mobil
  arayüzde "Model: yolo11m_arttırılmıs (cihazda)" yazıyor.
- **Sunucu modu TAMAMEN SİLİNMEDİ**, sadece mobil uygulama artık ona
  bağlanmıyor. `sunucu/`, `model_sec.py`, `MODEL_SKORLARI.md` §3 mobil saha
  testi akışı hâlâ çalışıyor — 4 modeli karşılaştırmak için hâlâ o yöntem
  kullanılabilir (ayrı bir "sunucu modu" APK'sı gerekirse `api.dart`'taki
  `analizEt()` fonksiyonu hâlâ duruyor, sadece `main.dart` artık onu
  çağırmıyor).
- **Web önizleme notu:** `mobil/web/index.html`'e `ort.min.js` CDN script'i
  eklendi — SADECE tarayıcıda deneme/ekran görüntüsü içindir, Android/iOS
  native ONNX Runtime kullandığı için bu dosyaya hiç ihtiyaç duymaz.
- Testler: 29/29 Python + 8/8 Flutter + `flutter analyze` temiz.

## 🎨 6 Aralık 23:10 — Görsel cila (ikon + tarama animasyonu + güven halkası)

- **Yeni uygulama ikonu** — tabak+çatal+onay rozeti, marka renklerinde
  (`mobil/assets/icon/`, `flutter_launcher_icons` paketiyle üretildi).
  ⚠️ **`mobil/android/` klasörü `.gitignore`'da**, yani üretilen ikon
  dosyaları (mipmap PNG'ler) GİTHUB'A GİTMEDİ. Başka bir makinede ikonu
  görmek için: `flutter pub get` sonrası `flutter pub run flutter_launcher_icons`
  tekrar çalıştırılmalı (tek seferlik, 10 saniye sürer).
- **Tarama animasyonu**: fotoğraf analiz edilirken eski spinner yerine
  radar/nabız tarzı genişleyen daireler (`_TaramaEfekti`, `bilesenler.dart`).
- **Dairesel güven göstergesi**: tabak kartlarındaki "%91 tanıma güveni"
  artık düz yazı + çubuk yerine renkli halka (`_GuvenHalkasi`) — referans
  görsellerdeki "Health Score" hissi.
- APK yeniden derlendi, 8/8 Flutter testi + `flutter analyze` temiz.

---


> Son güncelleme: **6 Aralık 2026 sabahı.** Bu dosyayı oku, sonra işe başla.
> Ayrıntılı geçmiş: `ILERLEME.md`. Proje özeti ve sunum içeriği:
> `GENEL_OZET_VE_SUNUM.md`.

---

## 🚨 İlk iş: teslim tarihi

PDF'te **rapor teslimi için 7 Aralık ve 8 Aralık ikisi de geçiyor.** Bugün 6
Aralık, yani teslim **yarın** olabilir. **Hocaya hemen sor.** Aşağıdaki
listede rapor bu yüzden en üstte.

---

## Şu an ne çalışıyor

| Parça | Durum |
|---|---|
| Model (`best.pt`) | ✅ YOLOv8m, mAP@50 **%92,0**, F1 **%90,5**, 14 sınıfın 13'ü %94–99 |
| Alerjen veritabanı | ✅ 9 yemek, hepsi doğrulanmış, ikişer kaynaklı |
| Sunucu (FastAPI) | ✅ Gerçek modelle çalışıyor, analiz ≈ 1,6 sn |
| Mobil uygulama | ✅ Yeni tasarım: fotoğrafta numaralı yemek adları, alerjen özeti, kartlar |
| APK | ✅ `C:\Users\demir\Desktop\YemekAlerjen.apk` (49 MB) — **telefonda henüz denenmedi** |
| Testler | ✅ 24/24 Python + 8/8 Flutter |
| Gerçek fotoğraf testi | ✅ 3 tepsi denendi (sonuçlar rapor §6.2b ve §6.2e'de) |

---

## 3 komutla çalıştır

```powershell
# 1) Sunucu — proje kökünde. Açılışta "Gerçek model yükleniyor: best.pt" görmelisin
cd C:\Users\demir\Desktop\yemek_proje
python -m uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# 2) Uygulamayı PC'de tarayıcıda aç (telefon gerekmez)
cd mobil
C:\flutter\flutter\bin\flutter run -d chrome --web-port 5173
#    -> uygulamada "Örnek tepsiyle dene" butonuna bas

# 3) Testler
cd ..
python -m pytest -q                              # 24 test
cd mobil; C:\flutter\flutter\bin\flutter test    # 8 test
```

`flutter` PATH'te **değil**, yukarıdaki gibi tam yolla çağır.

---

## Yapılacaklar (öncelik sırasıyla)

### P0 — Teslim için şart

1. **Teslim tarihini hocadan teyit et** (7 mi 8 mi). Sunum tarihi de belirsiz
   (8-9 mu 15-16 mı).

2. **Raporu PDF'e çevir** — `RAPOR_ISKELET.md` büyük ölçüde dolu, şunlar eksik:
   - **§3 Literatür:** 6 çalışma listelendi ama her biri için 2-3 cümlelik
     özet ve tam künye yazılmadı. En az 5 gerekli. Okumadan özet uydurma.
   - **§4 Veri seti sayıları:** `[DOLDURULACAK]` yazan üç yer var.
     Ham fotoğraf sayısı 1366 mı 1431 mi? Puding dengesizliği nasıl giderildi?
   - **§6.2 notu:** EVREN'deki 4.804 görsel ham fotoğraf mı, artırma sonrası mı?
     EVREN veri seti sayfasından bak. Rapordaki veri sayısı buna bağlı.
   - **§8 Kaynakça:** reçete kaynakları (18 adet) otomatik eklendi. TGK resmî
     URL'si ve akademik künyeler eksik.
   - Görseller hazır: `rapor/gorseller/` (tespit görselleri + uygulama ekranları).

3. **Eşik taraması — karar ver:**
   - **(a) Yap:** EVREN'den doğrulama kümesini (görüntü + etiket) indir, sonra:
     ```
     python 03_dogrulama_tahmin.py <indirilen_klasor> --kume val
     python esik_tarama.py --girdi dogrulama_tahmin.csv
     ```
     Çıkan eğriyi ve önerilen τ1'i rapor §6.3'e koy.
   - **(b) Yapma:** raporda sınırlılık olarak zaten yazılı (§5.3). Ama o zaman
     raporda **"eşikler tarandı" yazmasın** — taranmadı.

### P1 — Demo için

4. **APK'yı gerçek telefona kur ve prova et.** `MOBIL_DEMO.md` adım adım
   anlatıyor. Kontrol et:
   - Kamera izni çıkıyor mu, fotoğraf çekiliyor mu?
   - Başlıktaki nokta yeşil mi (sunucuya bağlı mı)?
   - **Hotspot provası:** telefon hotspot açsın, laptop ona bağlansın,
     `ipconfig` ile yeni IP'yi bul, uygulamada ayar ikonundan gir.
5. **Bezelye riski:** iki gerçek bezelye fotoğrafından birinde model %93
   güvenle "Taze Fasulye" dedi (ayrıntı: rapor §6.2e). Demoda bezelyeli tepsi
   kullanacaksanız **önce dene.** Güvenli seçim: puding/makarna/pilav içeren
   tepsi.
6. **Tepsiyi tek başına çerçevele** — model yan tepsideki yemekleri de buluyor.
7. **Yedek plan:** internet/kamera sorun çıkarırsa uygulamadaki
   **"Örnek tepsiyle dene"** butonu gerçek sunucuya örnek fotoğraf gönderir.
8. **Sunum slaytları:** akış `SUNUM_ISKELET.md`'de, metin
   `GENEL_OZET_VE_SUNUM.md` §10'da. Herkes en az bir bölüm anlatmalı.

### P2 — Zaman kalırsa

9. **"İki yemek birlikte" (`kararsiz`) durumu gerçek modelde oluşmuyor.**
   `sunucu/model.py` → `YoloModel.tahmin` ikinci en olası sınıfı doldurmuyor
   (`guven_top2=0.0`). Arayüz bu durumu destekliyor (turuncu "X ya da Y"
   kartı). Doldurmak için YOLO'nun ham sınıf olasılıklarına erişmek gerekir.
10. `yardimci_yemek_diger` sınıfı: doğrulamada yalnızca 2 örnek var, model
    öğrenmemiş. Veri toplanırsa yeniden eğitim.
11. Daha fazla yeni (eğitimde olmayan) tepsi fotoğrafıyla deneme. Şu ana kadar
    3 tepsi denendi, genelleme için az.

---

## ⚠️ Dikkat — bunlara dokunurken bil

- **Sınıf sırası tuzağı.** EVREN sınıfları alfabetik sıralıyor,
  `siniflar.txt` farklı sırada. `YoloModel` sınıf adlarını **`best.pt`'den**
  okur. Bunu `siniflar.txt`'ye çevirirsen model "puding" derken sistem
  "bezelye" anlar ve **yanlış alerjen uyarısı** verir. `tests/test_model_siniflar.py`
  bu hatayı yakalar — testler kırılırsa ciddiye al.
- **"Alerjen içermez" asla yazılmaz.** Yalnızca "kesin eşleşme yok, bu
  alerjen içermediği anlamına gelmez". Flutter testiyle kilitli.
- **Tanınmayan yemek için alerjen gösterilmez**, personele yönlendirilir.
  Bu da testle kilitli.
- **Mobilde `dart:io` kullanma** — web derlemesi kırılır. Fotoğraf bayt
  (`Uint8List`) olarak taşınıyor.
- **Ekran görüntüsünden metrik okurken tam görüntü iste.** Bir kez kırpık
  karışıklık matrisinden "bezelye %0" diye yanlış teşhis kuruldu; tam matriste
  bezelye %94,5 çıktı.
- **GitHub reposu public.** Hocanın kuralı (md.6) private diyor ama ekip
  bilerek public bıraktı. Tekrar tartışmaya gerek yok.

---

## Sayılar (rapora/sunuma lazım olur)

| Ne | Değer | Kaynak |
|---|---|---|
| mAP@50 / mAP@50-95 | %92,0 / %68,6 | EVREN Metrikler |
| Precision / Recall / F1 | %97,3 / %90,7 / **%90,5** | EVREN (rozetteki %93,9 türetilmiş, kullanma) |
| Eğitim | YOLOv8m, 100 epoch, 640 px, 4× H200, 0,7 GPU-saat | EVREN Model Kartı |
| Doğrulama nesne sayısı | 3.852 | karışıklık matrisi |
| Sınıf bazında | 13/14 sınıf %94,3–%99,1 duyarlılık | rapor §6.2c |
| Ablasyon | v8m-100ep %92,0 · v8m-300ep %88,8 · 11m-300ep %87,9 | rapor §6.1 |
| Sızıntı | tepsi başına 1 foto → %0 | rapor §6.2 |
| Analiz süresi | ≈ 1,6 sn / fotoğraf | LAN üzerinden ölçüldü |

---

## Ekip

Büşra (model + mobil) · Nazenin, Bilge (etiketleme) · Esma (rapor + reçete DB)
