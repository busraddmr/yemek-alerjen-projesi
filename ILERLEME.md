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
