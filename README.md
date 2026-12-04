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
├── 01_veri_hazirlik.py         # manifest.csv + servis_id + --disa-aktar (data.yaml)
├── esik_tarama.py              # τ1 eşik taraması (md.11, eğitim sonrası)
├── egitim_colab.py             # YEDEK Colab eğitimi (EVREN best.pt vermezse)
├── siniflar.txt                # 14 sınıf (EVREN sırası)
├── mobil/                      # Flutter uygulaması (lib/, pubspec, README)
├── tests/                      # pytest: alerjen + sunucu doğruluğu
├── API_SOZLESMESI.md           # mobil <-> sunucu JSON formatı
├── ETIKETLEME_KILAVUZU.md      # ekip için etiketleme kuralları
├── RAPOR_ISKELET.md            # Esma: rapor bölümleri
├── SUNUM_ISKELET.md            # sunum akışı + demo kontrol listesi
├── ILERLEME.md                 # her adımın günlüğü
└── requirements.txt
```

## Dokümanlar (önce bunları oku)
- **ETIKETLEME_KILAVUZU.md** — etiketleyenler (Nazenin, Bilge, Büşra) için.
- **RAPOR_ISKELET.md / SUNUM_ISKELET.md** — Esma + sunum.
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

# Sunucuyu başlat (sahte modelle, boru hattını test etmek için)
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# Testleri çalıştır (alerjen türetme + sunucu durum mantığı)
python -m pytest -q
```

## Durum

- [x] Alerjen veritabanı iskeleti (bu klasör)
- [x] Alerjen türetme kodu
- [x] FastAPI sunucu iskeleti (sahte model)
- [ ] Esma: `yemekler.json`'da her yemek için 2 kaynak + `dogrulandi: true`
- [ ] Eğitilmiş `best.pt` ağırlığı (etiketleme + eğitim bitince)
- [ ] Flutter uygulaması
