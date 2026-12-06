# Yemek Tanıma ve Olası Alerjen Tespiti

BIM Makine Görmesi Projesi — İstanbul Sabahattin Zaim Üniversitesi
Öğretim Üyesi: Hasibe Büşra Aytekin

Tepsi fotoğrafından yemekleri tanıyan (YOLO11), tanınan yemeği reçete
veritabanıyla eşleştiren ve malzemeden **alerjen türeten** bir mobil sistem.

## Klasör yapısı

```
yemek_proje/
├── veritabani/
│   ├── alerjen_gruplari.json   # TGK Ek-1, 14 alerjen grubu (sabit)
│   ├── icerik_alerjen.json     # malzeme -> alerjen grubu (bir kez yazılır)
│   └── yemekler.json           # yemek -> malzeme listesi + kaynaklar (Esma doldurur)
├── alerjen_hesapla.py          # malzemeden alerjen türetir + eksikleri raporlar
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
├── esik_tarama.py              # τ1 eşik taraması (md.11, eğitim sonrası)
├── egitim_colab.py             # YEDEK Colab eğitimi
├── siniflar.txt                # 14 sınıf (EVREN sırası)
├── mobil/                      # Flutter uygulaması (lib/, pubspec, README)
├── tests/                      # pytest: alerjen + sunucu doğruluğu
├── kaynakca_dok.py             # reçete kaynaklarını kaynakça formatında döker
├── API_SOZLESMESI.md           # mobil <-> sunucu JSON formatı
├── ETIKETLEME_KILAVUZU.md      # ekip için etiketleme kuralları
├── MODEL_SKORLARI.md           # ⭐ model skorları + karşılaştırma (OTOMATİK üretilir)
├── RAPOR_SUNUM_HAZIRLIK.md     # rapor+sunum çalışma dosyası (taslak metin, S-C, kontrol listesi)
├── RAPOR_ISKELET.md            # Esma: rapor bölümleri
├── SUNUM_ISKELET.md            # sunum akışı + demo kontrol listesi
├── ILERLEME.md                 # her adımın günlüğü
└── requirements.txt
```

## Dokümanlar (önce bunları oku)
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
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# Model skorlarını üret / güncelle (MODEL_SKORLARI.md)
python modelleri_karsilastir.py

# Hangi modeller var, hangisi aktif?
python model_sec.py

# Modeli değiştir (telefondan tek tek denemek için; mobil uygulama değişmez)
python model_sec.py yolo11m_arttırılmıs

# Testleri çalıştır (sahte modelle koşar -> ağırlıktan bağımsız)
python -m pytest -q
```

## Modelleri tek tek deneme akışı

Mobil uygulama her zaman **sunucuda o an aktif olan** modeli kullanır; model
değiştirmek için uygulamaya dokunmak gerekmez:

1. `uvicorn sunucu.main:app --host 0.0.0.0 --port 8000` (açık kalsın)
2. `python model_sec.py <model_adı>` → aktif model anında değişir
3. Telefondan tepsi fotoğrafı çek, sonucu `MODEL_SKORLARI.md` §3 tablosuna yaz
4. Dört model için 2-3. adımları **aynı fotoğraflarla** tekrarla
5. Kazananı kalıcı yap: `python model_sec.py <kazanan> --kalici`

## Durum

- [x] Alerjen veritabanı iskeleti (bu klasör)
- [x] Alerjen türetme kodu
- [x] FastAPI sunucu iskeleti (sahte model)
- [ ] Esma: `yemekler.json`'da her yemek için 2 kaynak + `dogrulandi: true`
- [x] Eğitilmiş ağırlıklar — **4 model** `modeller/` klasöründe (6 Ara)
- [x] Çoklu model sunucusu + `model_sec.py` ile model değiştirme
- [ ] 4 modeli mobilden tek tek dene, **birini seç** (`MODEL_SKORLARI.md` §3-4)
- [ ] Ham/arttırılmış veri setlerinin sayıları (rapor §4 bekliyor)
- [ ] Flutter uygulaması
