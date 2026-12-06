# İlerleme Notu — Yemek Tanıma & Alerjen Projesi

Her adım (olumlu ✅ / olumsuz ⚠️/❌) buraya kaydedilir. En yeni en üstte.

---

## 2026-12-06 (4 EĞİTİLMİŞ MODEL geldi — çoklu model altyapısı + rapor güncellemesi)

- ✅ **EVREN'den 4 ağırlık indirildi** → `modeller/` klasörü:
      `yolo11m_arttırılmıs.pt`, `yolo11m_ham.pt`, `yolov8m_arttırılmıs.pt`,
      `yolov8m_ham.pt`. Açık soru #1 ("EVREN best.pt indirtiyor mu?") **CEVAPLANDI:
      evet.** Dördü de sunucuda yüklendi ve tahmin üretti (CPU'da ~0,5 sn/model).
- ✅ Yeni script `modelleri_karsilastir.py`: her `.pt`'nin İÇİNDEKİ eğitim
      kaydını okuyor — epoch sayısı, tüm eğitim argümanları, eğitim sonu
      metrikleri, parametre sayısı, sınıf sırası, epoch eğrisi. Ekstra dosya
      (results.csv) gerekmiyor. `--veri data.yaml` ile kendi test kümemizde
      `val()` de koşuyor. Çıktılar: `MODEL_SKORLARI.md`, `modeller/skorlar.json`,
      `modeller/egriler/*.csv`.
- ✅ Yeni dosya **`MODEL_SKORLARI.md`** — otomatik üretilen skor/karşılaştırma
      raporu: otomatik bulgular, karşılaştırma tablosu, ayar diff tablosu, model
      detayları, mobil saha testi şablonu, karar bölümü.
- ✅ `sunucu/model.py` ÇOKLU MODEL'e çevrildi: `ModelDeposu` klasörü tarıyor,
      modelleri tembel yüklüyor, önbellekte tutuyor. Aktif model seçimi:
      `YEMEK_MODEL` env > `modeller/aktif.txt` > alfabetik ilk.
- ✅ `sunucu/main.py` yeni uç noktalar: `GET /modeller`, `POST /model-sec`,
      `POST /karsilastir`, `/analiz?model=...`. `/saglik` aktif modeli söylüyor.
      **Mobil sözleşme korundu** (`basarili` + `tespitler` aynı yerde) — telefonda
      hiçbir değişiklik gerekmiyor.
- ✅ Yeni script `model_sec.py`: modelleri listeler, aktif modeli değiştirir
      (sunucu açıkken anında, kapalıyken `aktif.txt`'ye yazar), `--kalici` ile
      seçimi kalıcılaştırır. **Tek tek deneme akışı bu.**
- ✅ `YoloModel.tahmin` artık top-2 türetiyor: aynı yerdeki (IoU ≥ 0,5) farklı
      sınıf kutusu top-2 sayılıyor → "kararsız" durumu (md.10) gerçek modelde de
      çalışıyor. Eskiden `guven_top2` sabit 0,0 olduğu için kararsız durumu
      gerçek modelde HİÇ tetiklenmiyordu. `top2_esle` + `iou` test edilebilir
      modül fonksiyonu olarak ayrıldı.
- ⚠️→✅ BUG: gerçek ağırlıklar klasöre girince **6 test düştü** — testler sahte
      görüntü baytı (`b"x"`) gönderiyor, gerçek model çözümleyemiyor.
      `YEMEK_MODEL` env değişkeni eklendi, `conftest.py` testleri `sahte` modele
      sabitledi. Boru hattı mantığı artık hangi ağırlığın klasörde durduğundan
      bağımsız. **23/23 geçiyor** (4 yeni uç nokta testi eklendi).
- 🔎 BULGU 1: `yolo11m_ham` COCO'dan değil **`finetune_base.pt`'den devam**
      etmiş; ilk doğrulamada zirve yapıp 104/300 epoch'ta erken durmuş (patience
      100). Yani eğitim boyunca iyileşme yok. Raporda "sıfırdan eğitildi"
      denmemeli.
- 🔎 BULGU 2: YOLO11m koşularında çevrimiçi augmentasyon AÇIK (mosaic 1,0 /
      mixup 0,15 / döndürme 10° / 300 epoch), YOLOv8m koşularında KAPALI
      (100 epoch). → Mimari karşılaştırması **saf değil**; rapora sınırlılık
      olarak yazıldı.
- 🔎 BULGU 3: Veri çoğaltma mAP50'yi değiştirmedi (0,907–0,909 bandı) ama
      mAP50-95'i her iki mimaride de ~+0,03 artırdı (YOLO11m 0,6281→0,6559;
      YOLOv8m 0,6178→0,6537). Yani *yemeği bulma* değil *kutuyu yerine oturtma*
      iyileşti. Raporun en güçlü deneysel bulgusu bu.
- 🔎 BULGU 4: `_ham` modelleri `siniflar.txt` sırasını, `_arttırılmıs` modelleri
      ALFABETİK sırayı kullanıyor. Sunucu her modelin kendi `model.names`
      sırasını okuduğu için sorun değil — bu tasarım kararı kendini kanıtladı.
- 🔎 BULGU 5: Dört koşu dört ayrı `data.yaml` kullanmış → eğitim sonu skorları
      birebir kıyaslanamaz. Nihai tablo için hepsi aynı test kümesinde
      ölçülmeli.
- ✅ Rapor/sunum dosyaları güncellendi: `RAPOR_SUNUM_HAZIRLIK.md` (§0 takvim,
      §1 durum, §1 Özet, §4 ham/arttırılmış veri tablosu, §5.2 mimari + eğitim
      ayarları tablosu, yeni §5.2b model seçimi, §6 tamamen yazıldı,
      §3 metrik rehberi, Slayt 4/7/10, 6 yeni soru-cevap, kontrol listeleri,
      açık sorular), `SUNUM_ISKELET.md`, `RAPOR_ISKELET.md`,
      `GENEL_OZET_VE_SUNUM.md`. Tüm "YOLO11s" → gerçeğe (m boyutu) düzeltildi.
- ❌ Mobil uygulamaya model seçici eklenmişti, **kullanıcı isteğiyle geri
      alındı** — mobil dosyalara dokunulmuyor. Model değişimi sunucu tarafında
      (`model_sec.py`) yapılıyor; telefon aktif modeli kullanıyor.
- 📌 KULLANICI BİLGİSİ: arttırılmış veri seti **Roboflow**'da çoğaltılıp eğitime
      yeniden girilmiş. Rapor §4 buna göre yazıldı (Roboflow adı geçiyor).
- 🚨 YENİ RİSK (rapora uyarı olarak kondu): Veri seti Roboflow'da bölündüyse
      küme ayrımı **rastgele**dir ve `servis_id`'yi bilmez → aynı tepsinin iki
      fotoğrafı biri eğitimde biri testte kalabilir. Bu durumda raporlanan
      doğruluk yapay şişer, hocanın md.9 kuralı ihlal edilir ve §4/§7'deki
      "servis_id bazlı ayrım" iddiası YANLIŞ olur. §4'e kontrol listesi ve iki
      çözüm yolu (test kümesini servis_id'ye göre yeniden ayır / iddiayı kaldırıp
      sınırlılık yaz) eklendi; §4 ve §7'deki iddialar koşullu hâle getirildi.
      Açık soru #5 "EN KRİTİK" olarak güncellendi.
- ⬜ EKSİK: **ham ve arttırılmış veri setlerinin sayıları** (toplam görüntü,
      servis, train/val/test, kutu sayısı). Rapor §4 tablosu ve §1 Özet bunu
      bekliyor. Eski "1366 vs 1431" sorusu geçersiz.

---

## 2026-12-06 — gece (MOBİL ARAYÜZ YENİDEN TASARLANDI + proje denetimi)

- ✅ **Mobil arayüz baştan tasarlandı** (Büşra: "yemeğin üstünde adı yazsın,
      altta alerjen uyarıları versin, düzenli ve estetik olsun"):
      - **Fotoğraf üstünde** her yemeğin kutusu + numaralı, duruma göre renkli
        ad etiketi (yeşil tanındı / turuncu emin değil / gri tanınamadı).
        Sunucu `kutu` koordinatlarını zaten gönderiyordu, uygulama okumuyordu.
      - **Tepsi özeti:** tepsideki tüm kesin alerjenler tek kartta, simgeli,
        hangi tabaktan geldiği numarayla ("🥛 Süt ①②").
      - **Tabak kartları:** aynı numaralar; önce alerjenler (kaynağıyla:
        "Süt · tereyağı"), sonra olası, en altta açılır içindekiler/bilgilendirme.
      - Gradyanlı başlık + **sunucu durum noktası** (yeşil/kırmızı, dokununca
        tekrar dener), boş ekranda 3 adımlı anlatım, yükleniyor katmanı,
        hata kartı, uyarı metni tek sefer en altta.
      - **"Örnek tepsiyle dene"** butonu: gömülü örnek fotoğrafı GERÇEK sunucuya
        gönderir. Demo yedeği + PC'de tasarım kontrolü için.
      - Kod üç dosyaya bölündü: `tema.dart` (renkler), `bilesenler.dart`
        (parçalar), `main.dart` (ekran mantığı).
- ✅ **Tasarım headless Chrome ekran görüntüsüyle doğrulandı.** İlk turda iki
      kusur bulunup düzeltildi: dar kutuda (puding) ad etiketi tamamen
      kayboluyordu → etiket kutu genişliğinden bağımsız yapıldı; "Süt · süt"
      tekrarı → malzeme adı alerjen adıyla aynıysa gizleniyor.
      Görüntüler: `rapor/gorseller/uygulama_1/2/3_*.png`.
- ✅ **Flutter testleri 3 → 8.** Yeni: kutu okuma, başlıklar ve iki proje kuralı
      arayüz testiyle kilitlendi — tanınmayan yemekte alerjen gösterilmez;
      "alerjen içermez" hiçbir yerde yazmaz. `flutter analyze` temiz.
- ✅ Release APK yeniden derlendi (49 MB) → `Desktop\YemekAlerjen.apk`.

- 🔎 **Proje denetimi** — bulunan ve düzeltilenler:
      - 🔴 **Rapor §5.1** "servis_id bazlı %70/%10/%20 ayrım" diyordu; gerçekte
        EVREN rastgele tabakalı %70/%20/%10 yaptı. Uygulanan yazıldı + k≈1
        sızıntı gerekçesi.
      - 🔴 **Rapor §5.3** "eşikler doğrulama kümesinde tarandı" diyordu —
        **taranmadı.** Varsayılan değerler olduğu ve `kararsiz`ın gerçek
        modelde oluşmadığı açıkça yazıldı.
      - Rapor §5.5 (mobil) ve §7 (güçlü/zayıf yönler) gerçek duruma göre
        yeniden yazıldı; §8'e 18 reçete kaynağı `yemekler.json`'dan aktarıldı.
      - README'de `siniflar.txt # (EVREN sırası)` yazıyordu — **tam tersi**;
        düzeltildi. Yeni dosyalar yapıya eklendi.
      - `mobil/README.md` hâlâ "flutter create yapılmadı" diyordu, baştan yazıldı.
      - GENEL_OZET'te "YOLO11" ve test sayıları güncellendi.
      - Kontrol edildi, sorun yok: 9 sınıfın 9'unun reçetesi var, hepsi
        doğrulanmış ve ikişer kaynaklı; `alerjen_hesapla.py` eksik bildirmiyor.
- ✅ **`YARIN_DEVAM.md` yazıldı** — devralan kişi için durum, 3 komutla
      çalıştırma, öncelikli yapılacaklar (P0 teslim / P1 demo / P2 iyileştirme),
      tuzaklar ve rapora lazım sayılar.

- ⚠️ **Açık kalanlar** (ayrıntı `YARIN_DEVAM.md`):
      teslim tarihi (7/8 Aralık) teyidi · rapor §3 literatür özetleri ve §4 veri
      sayıları · eşik taraması (veri gerekli) · APK'nın gerçek telefonda
      denenmesi · `kararsiz` top-2 · bezelye demo riski.

---

## 2026-12-06 — akşam (GERÇEK TEPSİ FOTOĞRAFIYLA UÇTAN UCA DOĞRULAMA ✅)

- ✅ **Sistem ilk kez gerçek yemekhane fotoğrafında çalıştı.** Büşra'nın çektiği
      tepsi (`test_veri/gercek/tepsi_01.png`) → `MODEL.tahmin` → eşik mantığı →
      alerjen türetme zinciri sorunsuz aktı. **3 tabağın 3'ü de bulundu:**

      | Tespit | Güven | Durum | Alerjen çıktısı |
      |---|---|---|---|
      | `tatli_puding` | 0,930 | tanindi | Süt, Glüten, Yumurta (KESİN) |
      | `yardimci_yemek_makarna` | 0,894 | tanindi | Glüten, Süt (KESİN) |
      | `ana_yemek_diger` | 0,884 | kategori_belirsiz | — (yemek adı söylenmedi) |

      Üçüncüsü **tasarlandığı gibi** davrandı: tabaktaki köfte+patates 3 bilinen
      ana yemekten (fasulye/döner/bezelye) hiçbiri değil; model "ana yemek ama
      hangisi bilinmiyor" dedi, sistem yemek adı uydurmadı ve alerjen
      türetmedi — md.9 kuralının gerçek veride ilk doğrulaması.
      Masadaki su şişesi/çatal/tepsi yüzeyi yanlış tespit üretmedi.
- ✅ Görsel çıktı: `rapor/gorseller/tepsi_01_tespit.png` (yeşil=tanindi,
      turuncu=kategori_belirsiz). Rapor §6 ve sunum Slayt 10 için hazır.

- 🔴 **Sınıf sırası hatası gerçek veriyle kanıtlandı.** Bu fotoğrafta çıkan 3 id,
      eski (hatalı) `siniflar.txt` sırasıyla okunsaydı:

      | id | Modelin dediği | `siniflar.txt` ne derdi | Sonuç |
      |---|---|---|---|
      | 8 | tatli_puding | ana_yemek_bezelye | Pudinge "bezelye" |
      | 12 | yardimci_yemek_makarna | yan_urun_diger | **Makarnanın glüteni kaybolurdu** |
      | 1 | ana_yemek_diger | tatli_kadayif | Köfteye "Kadayıf" + yanlış alerjen |

      Yani 3 tespitin 3'ü de yanlış olurdu ve bir tanesinde çölyak hastası için
      hayati olan **glüten uyarısı hiç gösterilmezdi**. Düzeltme teorik değil,
      ölçülmüş bir hatayı kapatıyor. Raporda §6'da bu tablo kullanılacak.

- ✅ **`02_sizinti_kontrol.py` yazıldı** (küme sızıntısı denetimi, aşağıdaki
      md.9 riski için). EVREN'den indirilen veri setini alıp dhash ile aynı
      tepsinin fotoğraflarını gruplar ve bir servisin train/val/test'e birden
      düşüp düşmediğini sayar. Yerel veride duman testi geçti.
      Kullanım: `python 02_sizinti_kontrol.py <evren_veri_klasoru>`
      Veri elde yoksa indirmeden hesap yapan mod: `--tepsi-basina <k>`.

- ✅ **MOBİL DEMO HAZIR.** Sunucu `0.0.0.0:8000`'de ayakta, LAN üzerinden
      doğrulandı: `/saglik` → `gercek_model: true`, `/analiz` → **1,6 saniyede**
      doğru sonuç. Güvenlik duvarında python.exe için Public profilde Inbound
      Allow kuralı mevcut (ek kural gerekmedi). AndroidManifest'te
      `usesCleartextTraffic`, INTERNET ve CAMERA izinleri zaten vardı.
      `api.dart` varsayılan adresi emülatör IP'sinden (10.0.2.2) laptopun
      gerçek LAN IP'sine (192.168.1.110) çekildi; uygulamadaki ⚙ ayar ekranı
      sayesinde IP telefondan değiştirilebiliyor, APK yeniden derlemek gerekmiyor.
      **`MOBIL_DEMO.md` yazıldı:** kurulum, IP tablosu (aynı Wi-Fi / laptop
      hotspot / telefon hotspot / emülatör), APK kurulumu, sorun giderme,
      demo kontrol listesi. Release APK derleniyor.

- ✅ **EŞİK TARAMASI ZİNCİRİ TAMAMLANDI (md.11) — tek eksik veri.**
      `esik_tarama.py` vardı ama girdi CSV'sini üreten halka yoktu.
      **`03_dogrulama_tahmin.py` yazıldı:** best.pt'yi doğrulama kümesinde
      çalıştırıp `dosya,gercek_sinif,tahmin_sinif,guven` CSV'sini üretiyor.
      Zincir uçtan uca denendi, çalışıyor:
          python 03_dogrulama_tahmin.py <veri_klasoru> --kume val
          python esik_tarama.py --girdi dogrulama_tahmin.csv
      Sınıf adları ağırlıktan okunuyor (sıra tuzağı); etiket dosyaları farklı
      sırayla dışa aktarıldıysa `--siniflar` ile harici liste verilebiliyor.
      **Eksik olan tek şey doğrulama kümesinin görüntü+etiket dosyaları.**
      Gelmeden eşikler gerekçelendirilemez; şu anki τ1=0,60 τ2=0,30 δ=0,15
      varsayılan değerler ve raporda sınırlılık olarak yazıldı (§6.3).

- ✅ **SINIF BAZLI METRİKLER (TAM MATRİS) — MODEL SAĞLIKLI.**
      ⚠️ Düzeltme: önce gelen ekran görüntüsü ÜSTTEN KIRPIKTI, `ana_yemek_bezelye`
      ve `ana_yemek_diger` satırları görünmüyordu. O kırpık görüntüden
      "bezelye Recall %0", "342 foto var ama 4 ulaşmış", "etiketleme boru hattı
      bozuk" sonuçları çıkarılmıştı — **hepsi yanlıştı, geçersiz.**

      Tam matristen gerçek tablo (3.852 etiketli nesne, rapor §6.2c):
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

      **14 sınıfın 13'ü %94,3-%99,1.** Hedefler (üst ≥%85, alt ≥%75) fazlasıyla
      aşıldı. Korkulan karışmalar (pilav↔bulgur, kadayıf↔baklava,
      bezelye↔fasulye) YOK. Hataların çoğu sınıflar arası değil arka planla
      (111 yanlış pozitif, 60 kaçırma). Tek gerçek eksik:
      `yardimci_yemek_diger` (2 örnek) — Büşra "takma, 10 foto falan vardı"
      dedi, haklı, metrik anlamsız.

      **Ders (kendime):** kırpılmış ekran görüntüsünden metrik okuma. Eksik
      satır = uydurulmuş teşhis. Tam görüntü istenmeli.

- ⚠️ **BEZELYE SAHA TESTİ — doğrulama iyi ama 2 yeni fotoda başarısız.**
      Bezelye doğrulamada %94,5 Duyarlılık (yukarıdaki tablo). Buna rağmen
      eğitim/doğrulama dışında yeni çekilen iki bezelye fotoğrafında da
      doğru sonuç çıkmadı:

      **Tepsi 2 (dikey) — güvenli DEĞİL:** bezelyeye **%93,1 ile "Taze Fasulye
      (Zeytinyağlı)"** dedi. τ1=0,60'ın çok üstünde olduğu için belirsizlik
      mekanizmaları devreye girmedi. Somut zarar:
      | | Bezelye (Etli) | Taze Fasulye (Zeytinyağlı) |
      |---|---|---|
      | et | **dana eti var** | yok |
      | bilgi notu | Baklagil + **Sığır eti duyarlılığı** | Baklagil |
      Yani **sığır eti uyarısı gösterilmedi.** Çorbayı da `yan_urun` %59 sandı.

      **Tepsi 3 (yatay) — güvenli:** `ana_yemek_bezelye` %26,6 → τ2=0,30 altı →
      **"tanınamadı"**. Hiçbir şey uydurmadı. Çorbayı %97 buldu.

      **Sebep araştırması:**
      - conf=0,02'ye indirildi → tepsi 2'de bezelye hiçbir aday kutuda yok,
        yani top-2 / `kararsiz` mantığı da kurtarmazdı.
      - 90°/180°/270° döndürüldü → bezelye hiçbir yönelimde çıkmadı; fasulye
        tahmini %93,1'den %48,9-%80,7'ye düştü. **Yön sorunu değil.**
      - Kalan açıklama: bu servis görsel olarak fasulyeye çok yakın (ikisi de
        kırmızı salçalı sosta patates+havuç küplü baklagil yemeği).

      **DERS (rapor §6.2e):** eşik mekanizması sadece model DÜŞÜK güven
      ürettiğinde koruyor; model yanılıp YÜKSEK güven ürettiğinde koruma yok.
      **Ama 2 fotoğraf genelleme için yetersiz** — daha fazla yeni fotoğrafla
      denenmeli. Doğrulama metrikleri sağlam, bu bir dağılım-dışı gözlem.

      **Demo notu:** tepsi 3'te komşu tepsideki yemekleri de tespit etti.
      Sistem "hangi tepsi" ayrımı yapmıyor — demoda tepsiyi tek başına çek.

      Görseller: `rapor/gorseller/tepsi_02_bezelye_tespit.png`, `tepsi_03_*`.

- ✅ **Eğitim parametreleri teyit edildi (EVREN Model Kartı):** yolov8m,
      4× H200, 100 epoch, batch -1 (otomatik), 640 px, **0,7 GPU-saat**.
      Metrikler: mAP@50 0,9204 | mAP@50-95 0,6861 | Kesinlik 0,9732 |
      Duyarlılık 0,9073 | **F1 0,9045** | En iyi epoch 100.
      (F1 0,9045 → %90,5; rozetteki %93,9'un türetilmiş olduğu kesinleşti.)

- ⚠️→✅ **F1 rakamı düzeltildi: %93,9 değil %90,5.** EVREN'in üst rozetindeki
      F1 %93,9, ekrandaki P ve R'den hesaplanan harmonik ortalama
      (2·0,973·0,907/(0,973+0,907)); Metrikler sayfasındaki F1 kartı ise
      **%90,5** — platformun kendi ölçtüğü değer. Tüm dokümanlarda %90,5'e
      çevrildi. Hoca "bu F1 nereden geliyor" diye sorarsa türetilmiş rozet
      rakamını savunamayız; ölçülen değeri yazıyoruz.
      Eğitim 100 epoch, en iyi epoch da 100 — yani eğri hâlâ hafif yükseliyordu,
      daha uzun eğitim denenebilirdi (ama 300 epoch denemesi daha kötü çıkmıştı;
      fark artırma agresifliğinden). Bu da rapor §6.1'de yorumlanabilir.

- ✅ **md.9 SIZINTI RİSKİ KAPANDI — veri seti indirmeye gerek kalmadı.**
      Risk tamamen tepsi başına foto sayısına (k) bağlı: k fotoğraflı bir
      tepsinin kümelere yayılma olasılığı 1 − Σpᵢᵏ. k=1 → %0, k=2 → %46,
      k=3 → %65, k=5 → %83.
      **Büşra: "tüm fotoğraflarımız farklı, aynı tepsi çok nadir denk gelir"**
      → k ≈ 1 → sızıntı yok. Rastgele tabakalı ayrım bu veride servis düzeyinde
      bağımsızlığı da koruyor, metrikler olduğu gibi raporlanabilir.
      Rapor §6.2'ye olasılık tablosu + gerekçe cümlesi işlendi.
      (5 GB veri seti indirilmedi; gerekirse script kesin sayım da yapabilir.)

- ⚠️ **Yerine geçen yeni kontrol: sınıf bazında küme büyüklüğü.** Sızıntı ayrı,
      dağılım ayrı. Tabakalı ayırma oranları korur ama az örnekli bir sınıfın
      test tarafında 5-10 görüntüsü kalırsa o sınıfın P/R değeri anlamsızdır.
      EVREN → *Metrikleri Gör* → sınıf bazında örnek sayıları alınacak;
      <20 olanlar raporda sınırlılık yazılacak. İndirme gerektirmiyor.

---

## 2026-12-06 (EĞİTİLMİŞ MODEL GELDİ + kritik sınıf sırası hatası düzeltildi)

- ✅ `best.pt` EVREN'den indirildi ve repoya eklendi (45 MB, `.gitignore`'dan
      çıkarıldı — GitHub 100 MB sınırının altında).
      **YOLOv8m, mAP@50 %92,0 | mAP@50-95 %68,6 | P %97,3 | R %90,7 | F1 %90,5.**
- ✅ EVREN'de 3 deneme yapılmış; ablasyon tablosu rapora işlendi (§6.1):
      | Mimari | Görsel | Epoch | Artırma | mAP@50 |
      | YOLOv8m | 4.804 | 300 | Agresif | %88,8 |
      | **YOLOv8m** | **4.804** | **100** | **Orta** | **%92,0** ← seçildi |
      | YOLO11m | 2.051 | 300 | Agresif | %87,9 |
      Bulgular: (a) daha çok epoch + agresif artırma DAHA KÖTÜ sonuç verdi,
      (b) veri miktarı mimariden baskın çıktı, (c) Precision > Recall —
      alerjen uygulaması için doğru hata dengesi.

- ❌→✅ **KRİTİK HATA: sınıf sırası uyuşmazlığı.** EVREN sınıfları ALFABETİK
      sıralıyor, `siniflar.txt`'deki sıra ise kategori bazlıydı. `YoloModel`
      sınıf adlarını `siniflar.txt`'den okuduğu için her tahmin yanlış yemeğe
      eşlenecekti:
        model "0 = ana_yemek_bezelye" der → sistem "0 = tatli_puding" anlar
      Sonuç: **bezelyeye süt+glüten+yumurta uyarısı, pudinge "alerjen yok".**
      Alerjen uygulamasında bu doğrudan güvenlik hatası.
      Düzeltme: `YoloModel` artık sınıf adlarını **ağırlık dosyasından** okuyor
      (`siniflar_modelden`). Ayrıca `siniflari_dogrula` eklendi — sınıf KÜMESİ
      `siniflar.txt` ile tutmazsa `ValueError`. Bu hata bilerek yakalanmıyor:
      yanlış haritayla sessizce sahte modele düşmek, yanlış uyarı üretmek demek.
- ✅ `tests/test_model_siniflar.py` (5 test) — hata kilitlendi: alfabetik sıra
      kabul edilir, eksik/fazla sınıf hata fırlatır.
- ✅ `ultralytics` 8.3 + `opencv-python` kuruldu, `requirements.txt`'te artık
      yorum değil ZORUNLU. Gerçek model yükleniyor, 14 sınıf doğru sırada.
- ✅ **24/24 test geçiyor.**

- 🔎 **Doğrulama ekranı (EVREN küme dağılımı sorusu):** %70/%20/%10 ayrımı
      tabakalı (stratified) yapılıyor — sınıflar ayrı ayrı değil, tüm görseller
      topluca karıştırılıp her sınıfın örnekleri bu oranla dağıtılıyor.
      gida_Alerjen v1.0 için: 1.436 / 410 / 205.

- ⚠️ **AÇIK RİSK 1 — md.9 ihlali olabilir.** EVREN ayrımı `servis_id`'ye göre
      yapmıyor (rastgele tabakalı). Aynı tepsinin farklı fotoğrafları eğitim ve
      test kümesine birden düşmüş olabilir → metrikler iyimser çıkmış olabilir.
      Raporda dürüstçe sınırlılık yazılmalı, ya da `01_veri_hazirlik.py
      --disa-aktar` ile servis_id'li ayrım yapılıp yeniden eğitilmeli.
- ⚠️ **AÇIK RİSK 2 — uçtan uca GERÇEK fotoğrafla doğrulanmadı.** `test_veri/`
      içindeki 5 görüntü eski boru hattı testinden kalma **64×64 sentetik**
      görseller; model bunlarda (beklendiği gibi) hiçbir şey bulmuyor. Gerçek
      tepsi fotoğrafı gerekiyor. Ağırlığın eğitildiği doğrulandı: 362 tensörün
      361'i stok COCO `yolov8m.pt`'den farklı.
- ⚠️ **AÇIK EKSİK 3 — "kararsız" durumu gerçek modelde hiç tetiklenmiyor.**
      `YoloModel.tahmin` top-2 sınıf skorunu doldurmuyor (`guven_top2=0.0`,
      `top2_sinif_id=None`), bu yüzden md.10'daki "iki yemek birlikte" davranışı
      yalnızca sahte modelde çalışıyor. Sunumda bu durum gösterilecekse
      ultralytics ham çıktısından top-2 çıkarılmalı.

---

## 2026-12-04 (rapor & sunum hazırlık dosyası)

- ✅ Proje GitHub'dan yeni makineye klonlandı (`Desktop\Yeni klasör`). Bağımlılıklar
      kuruldu, **19/19 test tekrar geçti**, `alerjen_hesapla.py` "eksik yok ✓" verdi.
      Kod ile dokümanlardaki alerjen tablosu birebir uyuşuyor (teyit edildi).
- ✅ Repo görünürlüğü doğrulandı: **PRIVATE** (kimliksiz GitHub API 404 veriyor)
      → hocanın md.6 kuralı (sunum bitene kadar açık yayın yasak) ihlal edilmiyor.
- ✅ Yeni dosya: `RAPOR_SUNUM_HAZIRLIK.md` — iskeletlerin üstüne **içerik** dosyası:
      3 günlük takvim + görev dağılımı, 8 rapor bölümü için düzenlenebilir taslak
      metin, metriklerin hangi komuttan çıktığı tablosu, 14 slayt için konuşma
      notları + slayt dağılımı, hocanın soracağı **18 soru ve cevabı**, hazır
      kaynakça (3 mevzuat + 6 akademik + 18 reçete), teslim/demo kontrol listesi,
      6 açık soru takip tablosu.
- ✅ Yeni script: `kaynakca_dok.py` — `yemekler.json`'daki 18 reçete kaynağını
      rapor kaynakçası formatında (başlık + URL + erişim tarihi) döküyor.
      Test edildi: 18 kaynak / 9 yemek. `--dosya` ile md olarak kaydediyor.
- 📌 TESPİT: Raporun ~%80'i `best.pt` olmadan yazılabilir (§2, §3, §4, §5, §7, §8
      ve slayt 1-9, 11, 13). Eğitimi beklemek gereksiz; metriğe bağlı olan sadece
      §1 Özet'in rakamları, §6 ve slayt 10/12.
- ⚠️ Teslim 7 Aralık ise **3 gün kaldı.** Kritik yol değişmedi: etiketleme →
      eğitim → best.pt → sunucu → gerçek metrikler.
- ⚠️ `mobil/README.md` ve `GENEL_OZET_VE_SUNUM.md` eski yolu (`C:\Users\demir\...`)
      gösteriyor; demo öncesi güncellenmeli. README'nin durum listesi de eski
      (Esma'nın kaynak görevi işaretsiz ama script bitmiş olduğunu söylüyor).

---

## 2026-11-28 (döner ince ayar — süt yağdan, yoğurt sadece bilgi)

- ✅ Döner: yoğurt kesin içerikten çıkarıldı (abartı). Süt KESİN kaldı ama artık
      TEREYAĞINDAN (yağdan) türüyor: "Süt (tereyağı)". Yoğurt sadece kaynak_farki
      notunda bilgi olarak. Soya olası, sığır eti bilgi aynı. 19/19 geçti.

## 2026-11-28 (kaynak güncellemeleri — kullanıcının verdiği linkler)

- ✅ Puding, Kadayıf, Baklava, Taze Fasulye kaynakları kullanıcının gönderdiği
      yeni NYT linkleriyle değiştirildi. Alerjen türetmeleri AYNI kaldı.
- ✅ Taze Fasulye artık "patatesli" -> icerik'e patates eklendi (alerjensiz).
- ✅ alerjen_hesapla "eksik yok ✓", 19/19 test geçiyor.

## 2026-11-28 (döner güncellemesi — süt artık KESİN)

- 🔄 Kullanıcı kararı değişti: döner tariflerini inceleyince "kesin yağ+yoğurt"
      çıkıyor. (Önce "yoğurt yok" demişti, en güncel karar: kesin var.)
- ✅ Döner icerik'e yoğurt + tereyağı eklendi -> SÜT artık KESİN alerjen
      (önceden olasıydı). "Süt (yoğurt, tereyağı)".
- ✅ Kaynaklar 2 yoğurtlu tarifle değiştirildi: "Ev Yapımı Yumuşacık Et Döner"
      (yoğurt+tereyağı) + "Et Döner (Et Dürüm)". Eski sade tarifler çıkarıldı.
- ✅ Soya hâlâ olası (hazır dönerse). Sığır eti bilgilendirmede (dana eti).
- ✅ Döner artık 3 katmanın da aktif olduğu örnek: Kesin süt / Olası soya /
      Bilgi sığır eti.
- ✅ 2 test güncellendi (döner kesin süt + olası soya). 19/19 geçti.

## 2026-11-28 (BİLGİLENDİRME katmanı — TGK 14 dışı, baklagil + sığır eti)

- ✅ Kullanıcı sorusu: "TGK 14 dışı daha kapsamlı liste?" -> araştırıldı:
      TGK14=AB en geniş regüle liste; ABD 9 dar; Japonya ~28 (sığır/soya/meyve)
      ama ortak fasulye/bezelye YİNE yok; baklagil/phaseolin sadece bilimsel
      WHO/IUIS DB'de. Bu yüzden 3. katman "bilgilendirme" olarak eklendi.
- ✅ Yeni dosya: ek_duyarliliklar.json — TGK 14 DIŞI bilgilendirme listesi.
      Gruplar: baklagil (vicilin/legumin/phaseolin, WHO/IUIS) + sigir_eti
      (alfa-gal / Japonya önerilen liste). 'alerjen' değil 'bilgi'.
- ✅ 3 KATMANLI sistem artık: kesin alerjen (TGK14) / olası alerjen (koşullu) /
      bilgilendirme (TGK14 dışı). Hepsi mobilde ayrı renk: kırmızı/turuncu/mavi.
- ✅ alerjen_hesapla + sunucu + mobil + API sözleşmesi güncellendi.
- ✅ Örnek çıktı: Taze Fasulye -> Bilgi: Baklagil. Etli Bezelye -> Bilgi:
      Baklagil (bezelye) + Sığır eti (dana eti). Döner -> Olası soya/süt + Bilgi sığır eti.
- ✅ Rapora kapsam karşılaştırması + 3 katman açıklaması eklendi.
- ✅ Yeni test. 19/19 geçti.

## 2026-11-28 (OLASI ALERJEN özelliği — projenin adı gibi)

- ✅ Yeni kavram: "olasi_alerjenler" — KESİN değil, hazırlamaya bağlı koşullu
      alerjenler. Projenin adı "Olası Alerjen Tespiti" ile birebir.
- ✅ Et Döner: kesin alerjen YOK ama OLASI: Soya (hazır/paketli dönerse,
      soya proteini dolgusu) + Süt (yoğurtla terbiye edilmişse). Her biri 'kosul'
      taşıyor. 3. kaynak eklendi: "Mükemmel Katık Döner" (yoğurtlu terbiye, NYT).
- ✅ alerjen_hesapla.py olasi_alerjenler türetiyor + raporda "Olası: ... (koşul)".
- ✅ sunucu/main.py olasi_alerjenler'i tanindi + kararsiz çıktısına geçiriyor.
- ✅ Mobil: OlasiAlerjen modeli + "Olası alerjenler (hazırlamaya göre)" bölümü
      (turuncu, koşul metniyle). api.dart + main.dart.
- ✅ API_SOZLESMESI'ne olasi_alerjenler örneği + açıklama.
- ✅ 2 yeni test (alerjen + sunucu). 18/18 geçti.

## 2026-11-28 (tetikleyen malzeme + taze fasulye + kapsamlı liste)

- ✅ Fasulye düzeltildi: Kuru -> TAZE Fasulye (Zeytinyağlı). Yeşil fasulye
      baklagil ama TGK 14'te değil -> alerjen yok. 2 NYT kaynağı eklendi.
- ✅ Alerjen çıktısına TETİKLEYEN MALZEME eklendi: her alerjen hangi malzemeden
      geldiğini taşıyor. Çıktı artık "Süt (tereyağı nedeniyle)", "Glüten (bulgur)"
      gibi -> koşullu/şeffaf uyarı (reçeteye göre türetildiği belli, md.4).
      Örnek: Baklava -> "Süt (yoğurt, tereyağı)".
- ✅ icerik_alerjen.json KAPSAMLI hale getirildi (~90 malzeme): daha fazla glüten/
      süt/kabuklu/balık kaynağı + baklagil açıklama notu (fasulye/bezelye/nohut/
      mercimek TGK'da değil).
- ✅ Mobil: Alerjen.etiket -> "Süt (tereyağı nedeniyle)"; çipte gösteriliyor.
- ✅ API_SOZLESMESI'ne alerjen.malzemeler alanı + açıklama eklendi.
- ✅ 'Tanınamadı/diğer/düşük güven -> alerjen ÜRETME + personele danış' kuralı
      zaten main.py'de (satır 85-98,120-125); doğrulandı, test mevcut.
- ✅ Yeni test (tetikleyen malzeme) eklendi. 16/16 geçti.

## 2026-11-28 (yemekhane TEYİTLERİ işlendi)

Kullanıcıdan yemekhane versiyonu teyitleri alındı ve işlendi:
- ✅ Pilav/Bulgur/Makarna: TEREYAĞI kullanılıyor -> hepsine SÜT eklendi.
- ✅ Baklava: EV YAPIMI hamur -> yumurta+yoğurt kaldı (glüten+yumurta+süt+sert kabuklu).
- ✅ Puding: EV YAPIMI -> un(glüten)+yumurta eklendi -> Süt+Glüten+Yumurta.
- ✅ Döner: terbiyede YOĞURT YOK -> alerjen yok. Yanında PATATES (garnitür) ->
      icerik'e eklendi, etiketlemede dönerin kutusuna dahil (ayrı kutu yok).
- Güncel alerjenler: Puding→Süt+Glüten+Yumurta | Kadayıf→Glüten+Süt+Sertkabuklu |
  Baklava→Glüten+Yumurta+Süt+Sertkabuklu | Pilav→Süt | Makarna→Glüten+Süt |
  Bulgur→Glüten+Süt | Fasulye/Döner/Bezelye→yok.
- ⚠️→✅ test_puding eski {sut} bekliyordu, düştü; yeni gerçeğe ({sut,gluten,yumurta})
      göre güncellendi. 15/15 tekrar geçti.

## 2026-11-28 (reçete veritabanı — Nefis Yemek Tarifleri kaynaklı)

- ✅ 9 yemeğin TAMAMI `yemekler.json`'da gerçek 2'şer NYT kaynağıyla dolduruldu
      (TASLAK — Esma gözden geçirip yemekhane versiyonunu teyit edecek).
- ✅ `alerjen_hesapla.py` artık "Tüm yemekler doğrulanmış, eksik yok ✓" (çıkış 0).
      Türetilen alerjenler:
        Puding→Süt | Kadayıf→Glüten+Süt+Sert kabuklu |
        Baklava→Glüten+YUMURTA+Süt+Sert kabuklu | Pilav→Süt (glutensiz!) |
        Makarna→Glüten | Bulgur→Glüten | Fasulye/Döner/Bezelye→yok
- 🔎 ÖNEMLİ BULGU: Ev yapımı baklava hamurunda yumurta+yoğurt var (hazır yufkada
      yok) → kaynak farkı olarak kaydedildi, güvenlik için birleşim içeriğe kondu.
- 📌 Esma için her yemeğe `kaynak_farki` notu: yemekhane versiyonunda teyit
      edilecek noktalar (yağ türü, etli/etsiz, paketli puding, hazır yufka vb.).
- ✅ 15/15 test hâlâ geçiyor (yeni malzemeler icerik_alerjen.json'da tanımlı).

## 2026-11-28 (gece — kullanıcı uyurken, sormadan kapsamlı çalışma)

Ekip/raporu bekletmeyen, modele bağlı OLMAYAN her şey tamamlandı:
- ✅ `ETIKETLEME_KILAVUZU.md` — konuştuğumuz TÜM kurallar tek belgede
      (14-sınıf testi, pilav/bulgur renk kuralı, meyve→yan_urun_diger,
      tavuk döner→diğer, kutu sıkılığı/düzlüğü, yenmiş tabak, küme=Atanmamış,
      AI ön-etiket uyarısı, 20-foto QC).
- ✅ `RAPOR_ISKELET.md` — PDF'teki 8 zorunlu bölüm + bildiğimiz gerçekler.
      Literatür: GERÇEK ve ünlü 6 kaynak önerildi (Food-101, YOLO, Ultralytics,
      UEC-Food, Im2Calories, Food Computing Survey) — Esma künye+tarih ekleyecek.
      Metrikler [DOLDURULACAK] bırakıldı (uydurma yok).
- ✅ `SUNUM_ISKELET.md` — 14 slayt + "neden" vurguları + demo kontrol listesi.
- ✅ `egitim_colab.py` — YEDEK eğitim (EVREN best.pt vermezse). ultralytics ile
      YOLO11s eğitim + test metrikleri. (Burada çalıştırılamadı: GPU/ultralytics yok.)
- ✅ `esik_tarama.py` — τ1 taraması (md.11). Sentetik 90-satır CSV ile TEST EDİLDİ:
      eğri üretti, Youden J ile τ1=0.65 önerdi, CSV yazdı. ✅
- ✅ `01_veri_hazirlik.py` → `--disa-aktar` eklendi: servis_id ayrımına göre
      images/labels train/val/test + data.yaml üretir. Sentetik veriyle TEST EDİLDİ,
      data.yaml 14 sınıf doğru çıktı. ✅
- ✅ `sunucu/main.py` → `/saglik` ve `/alerjen-db` uç noktaları eklendi.
- ✅ `tests/` (pytest): `test_alerjen.py` (8 test) + `test_sunucu.py` (7 test).
      **15/15 GEÇTİ.** Kilitlenen doğruluklar: bulgur→gluten, pilav→glutensiz,
      baklava→3 alerjen, 'diğer'→None, belirsiz durumda alerjen boş (md.8),
      et_doner→ana_yemek, kararsız→alternatif gelir.
- ✅ `.gitignore` (best.pt, test çıktıları, flutter build, private repo notu),
      `requirements.txt` güncellendi (Pillow, pytest, httpx).
- ⚠️ Test çıktıları (test_veri/ test_labels/ rapor/ *.csv) SİLİNMEDİ (kullanıcı
      silmeyi reddetti). .gitignore'a konuldu; istenirse elle silinebilir.

## 2026-11-28 (devam 2)

- ✅ dhash `tobytes()` düzeltmesi doğrulandı — deprecation uyarısı gitti, script temiz.
- ✅ EVREN eğitim ekranı incelendi (ekran görüntüsü): TAM eğitim var.
      Görev=Nesne Tespiti (doğru), Model aileleri: YOLO26/YOLO11/v10/v9/v8/
      RT-DETR/RF-DETR/D-FINE. GPU: 1 GPU=10 CR/h ... 48 GPU=1680 CR/h.
      Standart tarif: epoch 100, imgsz 640, patience 50, LR 0.01, augment orta.
- 📌 KARAR: Model=YOLO11, boyut=s, Hesaplama=Tek GPU (1), Öncelikli=kapalı.
- 📌 STRATEJİ: Etiketleme bitmeden KÜÇÜK deneme eğitimi yapılacak (mevcut
      etiketli fotolarla) → iki açık soruyu test etmek için:
      (a) best.pt indirilebiliyor mu? (b) küme ayrımı servis_id'ye göre yapılabiliyor mu?
- ✅ `RAPOR_ISKELET.md` oluşturuldu (Esma için, PDF'teki zorunlu bölümlerle).

## 2026-11-28

### Backend temeli (modele bağlı olmayan kısım) — TAMAM
- ✅ Proje iskeleti kuruldu: `Desktop\yemek_proje\`
- ✅ `veritabani/alerjen_gruplari.json` — TGK Ek-1, 14 alerjen grubu
- ✅ `veritabani/icerik_alerjen.json` — malzeme→alerjen eşleştirmesi
- ✅ `veritabani/yemekler.json` — 9 yemek + taslak içerik (Esma doğrulayacak)
- ✅ `alerjen_hesapla.py` — çalıştırıldı, türetme DOĞRU:
      Puding→Süt, Kadayıf→Glüten+Süt+Sert kabuklu, Bulgur→Glüten,
      Fasulye/Döner/Bezelye→yok. Çıkış kodu 1 (Esma kaynakları eksik, beklenen).
- ⚠️ Windows konsolunda Türkçe bozuk çıktı → `sys.stdout.reconfigure(utf-8)`
      eklenerek düzeltildi. ✅
- ✅ `API_SOZLESMESI.md` — 4 durum (tanindi/kararsiz/kategori_belirsiz/taninamadi)
- ✅ `sunucu/model.py` — SahteModel (best.pt yokken) + YoloModel (gelince otomatik)
- ✅ `sunucu/main.py` — FastAPI + eşik mantığı (τ1=.60 τ2=.30 δ=.15)
- ✅ Uçtan uca test (TestClient): 4 durumun hepsi doğru üretildi,
      kararsiz→iki yemek+ikisinin alerjeni çalıştı.
- ❌→✅ BUG: Et Döner kategorisi `ana_yemek_et` çıkıyordu (rsplit hatası).
      `_kategori` sabit kategori önekiyle düzeltildi → `ana_yemek`. Doğrulandı.
- ✅ `requirements.txt`, `README.md`, `siniflar.txt` (14 sınıf, EVREN sırası)
- ✅ Bağımlılıklar kuruldu: fastapi, uvicorn, python-multipart, httpx

### Flutter mobil uygulama — TAMAM (cihazda test kullanıcıda)
- ✅ `mobil/pubspec.yaml` (image_picker + http)
- ✅ `mobil/lib/api.dart` — sunucuya multipart gönderme + veri modelleri
- ✅ `mobil/lib/main.dart` — kamera/galeri + 4 durum renkli sonuç kartları
- ✅ `mobil/README.md` — flutter create, 2 Android ayarı, hotspot demo
- ⏳ Flutter burada test edilemedi (SDK/cihaz yok) — kullanıcı çalıştıracak

### Veri hazırlık
- ✅ `01_veri_hazirlik.py` yazıldı — servis_id (dhash) + manifest.csv + küme ayrımı
- ✅ Sentetik 5 fotoğrafla test edildi: manifest üretti, küme ayırdı
- ⚠️ dhash eşiği (10) sentetik gradient görsellerde iki farklı tepsiyi birleştirdi
      (2 servis_id çıktı, 3 beklenmişti). GERÇEK yüksek çözünürlüklü/farklı
      tepsilerde sorun olmamalı ama `--esik` GERÇEK veride ayarlanmalı + manifest
      elle gözden geçirilmeli.
- ⚠️→✅ Pillow 12 `getdata` deprecation uyarısı → `tobytes()` ile düzeltildi.

### Kararlar / teyitler
- ✅ Pilav ŞEHRİYESİZ (sade pirinç) teyit edildi → glüten YOK. yemekler.json
      güncellendi. Pilav(glutensiz)/bulgur(glutenli) = temiz benzer çift.
- ✅ Export formatı: YOLOv5/v8 PyTorch (Y5) — YOLO11 eğitimi için data.yaml dahil.
- ✅ EVREN'de TAM eğitim var (GPU kredili). Görev=Nesne Tespiti doğru seçili.

### Açık / bekleyen
- ❓ EVREN eğitilen `best.pt` ağırlığını İNDİRTİYOR mu? (FastAPI için şart)
      → Deneme eğitimiyle test edilecek.
- ❓ EVREN küme ayrımını rastgele mi yapıyor? servis_id'ye saygı duymazsa md.9
      ihlali. Kontrol edilecek.
- ⏳ Etiketleme devam ediyor (fotolar tam değil) — kritik yol.
- ⏳ Esma: 9 yemek × 2 kaynak, yemekler.json doğrulama.
