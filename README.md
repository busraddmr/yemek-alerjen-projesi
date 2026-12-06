# Yemek Tanıma ve Olası Alerjen Tespiti

BIM Makine Görmesi Projesi — İstanbul Sabahattin Zaim Üniversitesi
Öğretim Üyesi: Hasibe Büşra Aytekin

Tepsi fotoğrafından yemekleri tanıyan (YOLOv8m), tanınan yemeği reçete
veritabanıyla eşleştiren ve malzemeden **alerjen türeten** bir mobil sistem.

## Model

`best.pt` — EVREN platformunda eğitildi (2026-12-04), 14 sınıf, 640 px.

| Metrik | Değer |
|--------|-------|
| mAP@50 | **%92,0** |
| mAP@50-95 | %68,6 |
| Precision | %97,3 |
| Recall | %90,7 |
| F1 | %90,5 |

> **F1 neden %90,5, %93,9 değil?** EVREN'in üst rozetinde F1 %93,9 yazıyor ama
> bu, ekranda gösterilen P ve R'den hesaplanan harmonik ortalama
> (2·0,973·0,907/(0,973+0,907) = %93,9). Metrikler sayfasındaki **F1 kartı
> %90,5** — platformun kendi ölçtüğü değer. Raporda ölçülen değeri kullanıyoruz;
> türetilmiş rozet rakamı savunulabilir değil.

3 deneme yapıldı; seçilen: YOLOv8m / 100 epoch / orta artırma. Karşılaştırma
tablosu ve yorumu `RAPOR_ISKELET.md` §6'da.

> ⚠️ **Sınıf sırası uyarısı.** EVREN sınıfları ALFABETİK sıralar; `siniflar.txt`
> içindeki sıra farklıdır. Bu yüzden `YoloModel` sınıf adlarını **ağırlık
> dosyasından** okur, `siniflar.txt`'den değil. Yeni bir ağırlık koyarken bu
> kurala dokunmayın — yanlış sıra = yanlış yemek = **yanlış alerjen uyarısı**.

## Klasör yapısı

```
yemek_proje/
├── veritabani/
│   ├── alerjen_gruplari.json   # TGK Ek-1, 14 alerjen grubu (sabit)
│   ├── icerik_alerjen.json     # malzeme -> alerjen grubu (bir kez yazılır)
│   └── yemekler.json           # yemek -> malzeme listesi + kaynaklar (Esma doldurur)
├── alerjen_hesapla.py          # malzemeden alerjen türetir + eksikleri raporlar
├── best.pt                     # eğitilmiş YOLOv8m ağırlığı (45 MB, EVREN)
├── sunucu/
│   ├── main.py                 # FastAPI çıkarım sunucusu (/analiz /saglik /alerjen-db)
│   └── model.py                # SahteModel + YoloModel (best.pt gelince otomatik)
├── modeller/                   # EĞİTİLMİŞ AĞIRLIKLAR (EVREN'den indirilir)
│   ├── yolo11m_arttırılmıs.pt  # 4 model: YOLO11m / YOLOv8m × ham / arttırılmış
│   ├── ...
│   ├── aktif.txt               # seçilen model (model_sec.py --kalici yazar)
│   ├── skorlar.json            # makine okunur skor dökümü
│   └── egriler/*.csv           # epoch bazlı öğrenme eğrileri (rapor §6 grafiği)
├── modelleri_karsilastir.py    # .pt içindeki eğitim kaydını okur -> MODEL_SKORLARI.md
├── model_sec.py                # aktif modeli değiştir (mobil değişmez)
├── 01_veri_hazirlik.py         # manifest.csv + servis_id + --disa-aktar (data.yaml)
├── 02_sizinti_kontrol.py       # küme sızıntısı denetimi (md.9) — 3 mod
├── 03_dogrulama_tahmin.py      # ağırlığı doğrulama kümesinde çalıştırıp CSV üretir
├── esik_tarama.py              # τ1 eşik taraması (md.11) — 03'ün CSV'sini okur
├── egitim_colab.py             # YEDEK Colab eğitimi (EVREN ağırlık vermezse)
├── kaynakca_dok.py             # reçete kaynaklarını kaynakça formatında döker
├── siniflar.txt                # 14 sınıf — yalnız KÜME kontrolü; sırası EVREN'inkiyle
│                               #   AYNI DEĞİL, sınıf sırası ağırlık dosyasından okunur
├── mobil/                      # Flutter uygulaması — bkz. mobil/README.md
├── tests/                      # pytest: alerjen + sunucu + sınıf haritası
├── test_veri/gercek/           # gerçek tepsi fotoğrafları (git'te yok)
├── rapor/gorseller/            # tespit görselleri + uygulama ekran görüntüleri
├── API_SOZLESMESI.md           # mobil <-> sunucu JSON formatı
├── MOBIL_DEMO.md               # telefonda demo: kurulum, IP, sorun giderme
├── YARIN_DEVAM.md              # ⭐ devralan kişi için: durum + yapılacaklar
├── ETIKETLEME_KILAVUZU.md      # ekip için etiketleme kuralları
├── MODEL_SKORLARI.md           # ⭐ model skorları + karşılaştırma (OTOMATİK üretilir)
├── RAPOR_SUNUM_HAZIRLIK.md     # rapor+sunum çalışma dosyası (taslak metin, S-C, kontrol listesi)
├── RAPOR_ISKELET.md            # Esma: rapor bölümleri
├── SUNUM_ISKELET.md            # sunum akışı + demo kontrol listesi
├── ILERLEME.md                 # her adımın günlüğü
└── requirements.txt
```

## Dokümanlar (önce bunları oku)
- **YARIN_DEVAM.md** — ⭐ projeyi devralan kişi önce bunu okusun.
- **MOBIL_DEMO.md** — telefonda çalıştırma + demo günü kontrol listesi.
- **ETIKETLEME_KILAVUZU.md** — etiketleyenler (Nazenin, Bilge, Büşra) için.
- **RAPOR_SUNUM_HAZIRLIK.md** — ⭐ rapor + sunum çalışma dosyası: taslak metinler,
  slayt konuşma notları, metrik doldurma rehberi, hocanın soracağı sorular,
  teslim kontrol listesi. Rapor/sunum yazarken **buradan başla.**
- **RAPOR_ISKELET.md / SUNUM_ISKELET.md** — yapı (hangi bölüm/slayt olacak).
- **MODEL_SKORLARI.md** — ⭐ 4 eğitilmiş modelin skorları, eğitim ayarları,
  otomatik bulgular ve mobil saha testi tablosu. **Elle rakam yazılmaz**,
  `python modelleri_karsilastir.py` ile yeniden üretilir.
- **ILERLEME.md** — şimdiye kadar ne yapıldı, açık sorular.

## Çalışma mantığı (kritik kural — dokümanın md.8'i)

Alerjen bilgisi **görüntüden tespit edilmiş gibi sunulmaz.** Önce yemek
tanınır, sonra `yemekler.json` + `icerik_alerjen.json` üzerinden alerjen
**türetilir**. "Alerjen içermez" ifadesi asla kullanılmaz; çıktı her zaman
"reçeteden türetilen bilgilendirme" olarak sunulur.

## Hızlı başlangıç

```bash
pip install -r requirements.txt

# Alerjen veritabanını doğrula ve eksikleri gör
python alerjen_hesapla.py

# Sunucuyu başlat (modeller/ klasöründeki aktif modeli yükler;
# klasör boşsa sahte modelle boru hattını test eder)
#   açılışta "[model] yükleniyor: <ad>" görmelisin
python -m uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# Model skorlarını üret / güncelle (MODEL_SKORLARI.md)
python modelleri_karsilastir.py

# Hangi modeller var, hangisi aktif?
python model_sec.py

# Modeli değiştir (telefondan tek tek denemek için; mobil uygulama değişmez)
python model_sec.py yolo11m_arttırılmıs

# Testleri çalıştır (sahte modelle koşar -> ağırlıktan bağımsız)
python -m pytest -q

# Mobil: 8 Flutter testi + çalıştırma -> mobil/README.md
```

## Modelleri tek tek deneme akışı

Mobil uygulama her zaman **sunucuda o an aktif olan** modeli kullanır; model
değiştirmek için uygulamaya dokunmak gerekmez:

1. `python -m uvicorn sunucu.main:app --host 0.0.0.0 --port 8000` (açık kalsın)
2. `python model_sec.py <model_adı>` → aktif model anında değişir
3. Telefondan tepsi fotoğrafı çek, sonucu `MODEL_SKORLARI.md` §3 tablosuna yaz
4. Dört model için 2-3. adımları **aynı fotoğraflarla** tekrarla
5. Kazananı kalıcı yap: `python model_sec.py <kazanan> --kalici`

Telefonsuz hızlı deneme: sunucu açıkken `mobil/` içinde
`C:lutterlutterinlutter run -d chrome --web-port 5173`, uygulamada
**"Örnek tepsiyle dene"**.

## Durum

- [x] Alerjen veritabanı iskeleti (bu klasör)
- [x] Alerjen türetme kodu
- [x] FastAPI sunucu (sahte model + gerçek model)
- [x] Esma: `yemekler.json`'da her yemek için 2 kaynak + `dogrulandi: true`
- [x] Eğitilmiş ağırlıklar — **4 model** `modeller/` klasöründe (6 Ara):
      YOLO11m / YOLOv8m × ham / arttırılmış. Skorlar: `MODEL_SKORLARI.md`
- [x] Çoklu model sunucusu + `model_sec.py` ile model değiştirme
- [x] Flutter uygulaması: fotoğraf üstünde numaralı yemek adları, tepsi
      alerjen özeti, tabak kartları; web'de de çalışıyor; release APK derleniyor
- [x] 23/23 Python + 8/8 Flutter testi geçiyor
- [x] **Gerçek tepsi fotoğrafıyla uçtan uca doğrulama** — 3/3 tabak bulundu
      (puding %93, makarna %89, tanınmayan ana yemek doğru şekilde
      "kategori_belirsiz"). Görsel: `rapor/gorseller/tepsi_01_tespit.png`
- [x] Küme sızıntısı riski kapandı (her tepsi tek kez çekildi → k≈1 → %0)
- [ ] 4 modeli mobilden tek tek dene, **birini seç** (`MODEL_SKORLARI.md` §3-4)
- [ ] 4 modeli AYNI test kümesinde ölç (`modelleri_karsilastir.py --veri ...`)
- [ ] Ham/arttırılmış veri setlerinin sayıları (rapor §4 bekliyor)
- [ ] Eşik taraması (τ1/τ2/δ) — araçlar hazır, doğrulama kümesi EVREN'den
      indirilmeli (`03_dogrulama_tahmin.py` → `esik_tarama.py`)
- [ ] Uygulamanın gerçek telefonda denenmesi (APK hazır)
- [ ] Rapor PDF (RAPOR_ISKELET.md büyük ölçüde dolu)

Ayrıntılı yapılacaklar listesi: **YARIN_DEVAM.md**
