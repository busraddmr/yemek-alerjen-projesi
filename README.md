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
├── 01_veri_hazirlik.py         # manifest.csv + servis_id + --disa-aktar (data.yaml)
├── esik_tarama.py              # τ1 eşik taraması (md.11, eğitim sonrası)
├── egitim_colab.py             # YEDEK Colab eğitimi (EVREN best.pt vermezse)
├── siniflar.txt                # 14 sınıf (EVREN sırası)
├── mobil/                      # Flutter uygulaması (lib/, pubspec, README)
├── tests/                      # pytest: alerjen + sunucu + sınıf haritası (24 test)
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
- [x] FastAPI sunucu (sahte model + gerçek model)
- [x] Esma: `yemekler.json`'da her yemek için 2 kaynak + `dogrulandi: true`
- [x] Eğitilmiş `best.pt` ağırlığı (EVREN, mAP@50 %92,0)
- [x] Flutter uygulaması (kod hazır)
- [x] 24/24 test geçiyor
- [x] **Gerçek tepsi fotoğrafıyla uçtan uca doğrulama** — 3/3 tabak bulundu
      (puding %93, makarna %89, tanınmayan ana yemek doğru şekilde
      "kategori_belirsiz"). Görsel: `rapor/gorseller/tepsi_01_tespit.png`
- [ ] `esik_tarama.py` ile τ1/τ2/δ'nın gerçek doğrulama kümesinde taranması
- [ ] `02_sizinti_kontrol.py` EVREN veri setinde çalıştırılacak (küme sızıntısı)
- [ ] Rapor PDF (RAPOR_ISKELET.md doldurulacak)
