# Mobil Uygulama (Flutter)

Tepsi fotoğrafını çeker veya galeriden seçer, laptoptaki FastAPI sunucusuna
gönderir. Sonucu şöyle gösterir:

1. **Fotoğrafın üstünde** her yemeğin kutusu, numarası ve adı
   (yeşil = tanındı, turuncu = emin değil, gri = tanınamadı)
2. **Tepsi özeti:** tepsideki tüm kesin alerjenler tek kutuda, hangi tabaktan
   geldiği numarayla (ör. "🥛 Süt ①②")
3. **Tabak kartları:** aynı numaralarla; önce alerjenler, sonra "hazırlamaya
   göre olası" alerjenler, en altta açılır "İçindekiler ve bilgilendirme"

Ekran görüntüleri: `../rapor/gorseller/uygulama_*.png`

## Dosyalar

```
lib/
├── main.dart        # giriş + ana ekranın durumu (seç → gönder → göster)
├── bilesenler.dart  # ekran parçaları: başlık, foto+kutular, özet, kart...
├── tema.dart        # renk paleti, tema, metin/simge yardımcıları
└── api.dart         # sunucu iletişimi + veri modelleri (API_SOZLESMESI.md)
assets/
└── ornek_tepsi.jpg  # "Örnek tepsiyle dene" butonu için
test/
└── widget_test.dart # 8 test (proje kuralları dahil, aşağıda)
```

**Tasarımı değiştirmek:** renkler `tema.dart` → `class Renk`. Kart, etiket,
özet görünümü `bilesenler.dart`. Ekran düzeni `main.dart` → `build()`.

## Hızlı çalıştırma

**flutter PATH'te değil**, tam yolla çağır: `C:\flutter\flutter\bin\flutter`

```powershell
# 1) Sunucu (proje kökünde)
cd C:\Users\demir\Desktop\yemek_proje
python -m uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# 2a) PC'de, tarayıcıda dene (telefon gerekmez, hot reload: r tuşu)
cd mobil
C:\flutter\flutter\bin\flutter run -d chrome --web-port 5173

# 2b) APK derle (telefona kurmak için, ~6 dk)
C:\flutter\flutter\bin\flutter build apk --release
#    -> build\app\outputs\flutter-apk\app-release.apk
```

Tarayıcıda **`?ornek=1`** ile açarsan örnek tepsi otomatik analiz edilir,
**`?ornek=1&alt=1`** sayfanın altına kaydırır (tasarım kontrolü için; yalnız
web'de çalışır, telefonda etkisi yok).

## Sunucu adresi

Uygulamada sağ üstteki **ayar** ikonundan değiştirilir, telefonda kalıcı
saklanır — **APK'yı yeniden derlemek gerekmez.** Başlıktaki nokta yeşilse
bağlı, kırmızıysa değil (dokununca tekrar dener).

| Durum | Adres |
|---|---|
| Aynı Wi-Fi (ev) | `http://192.168.1.110:8000` (varsayılan) |
| Laptop hotspot açtı | `http://192.168.137.1:8000` |
| Telefon hotspot açtı | `http://192.168.43.x:8000` (`ipconfig`'e bak) |
| Android emülatörü | `http://10.0.2.2:8000` |

Ayrıntılı demo rehberi ve sorun giderme: `../MOBIL_DEMO.md`

## Android ayarları (yapıldı, dokunma)

`android/app/src/main/AndroidManifest.xml` içinde zaten var:
- `INTERNET` ve `CAMERA` izinleri
- `android:usesCleartextTraffic="true"` — laptopa `http://` ile bağlanmak için
  şart (Android varsayılan olarak engeller)

## Testler

```powershell
C:\flutter\flutter\bin\flutter test      # 8 test
C:\flutter\flutter\bin\flutter analyze   # temiz olmalı
```

İki proje kuralı arayüz testiyle kilitli — kartı değiştirirken bozulursa
test kırılır:
- **Tanınmayan yemekte alerjen gösterilmez**, personele danışma uyarısı çıkar (md.9)
- **"Alerjen içermez" asla yazılmaz** — yalnızca "kesin eşleşme yok, bu alerjen
  içermediği anlamına gelmez" (md.8)

## Teknik notlar

- Fotoğraf **dosya yolu değil bayt** olarak taşınır (`Uint8List`). Bu yüzden
  aynı kod hem Android'de hem tarayıcıda çalışır. `dart:io` kullanmayın,
  web derlemesi kırılır.
- Kutu koordinatları sunucudan 0–1 normalize gelir (`kutu.y2` = yükseklik,
  bkz. `API_SOZLESMESI.md`). Fotoğraf `AspectRatio` + `BoxFit.fill` ile kendi
  oranında çizildiği için koordinatlar birebir oturur.
- Fotoğraf etiketinde ad kısaltılır ("Puding (Çikolatalı)" → "Puding"); tam
  ad kartta.

## Durum

- [x] Kamera / galeri / örnek tepsi → sunucu → sonuç
- [x] Fotoğraf üstüne numaralı kutu + ad
- [x] Tepsi alerjen özeti, tabak kartları, sunucu durum göstergesi
- [x] Web'de çalışıyor (PC'den geliştirme)
- [x] Release APK derleniyor (46 MB)
- [ ] **Gerçek telefonda deneme** (kamera izni, hotspot) — henüz yapılmadı
- [ ] `kararsiz` (turuncu, "X ya da Y") durumu gerçek modelde oluşmuyor:
      sunucu top-2 sınıfı doldurmuyor (`sunucu/model.py` → `YoloModel.tahmin`).
      Arayüz hazır, sadece sahte modelle görülebilir.
