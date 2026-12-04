# Mobil Uygulama (Flutter)

Tepsi fotoğrafını çeker/seçer, laptoptaki FastAPI sunucusuna gönderir,
dönen sonucu (yemek + içerik + alerjen uyarısı) gösterir.

## Kurulum (ilk sefer)

Bu klasörde yalnızca `lib/` ve `pubspec.yaml` var. Platform klasörlerini
(android/, ios/) üretmek için:

```bash
cd C:\Users\demir\Desktop\yemek_proje\mobil
flutter create .          # android/ ios/ vb. üretir, mevcut lib'i korur
flutter pub get           # bağımlılıkları indirir
```

## ⚠️ 2 zorunlu Android ayarı

`android/app/src/main/AndroidManifest.xml` dosyasında:

**1. İnternet izni** (`<manifest>` içine, `<application>` DIŞINA):
```xml
<uses-permission android:name="android.permission.INTERNET"/>
```

**2. HTTP (şifresiz) trafiğe izin** — laptopa `http://` ile bağlanmak için
şart (Android varsayılan olarak engeller). `<application>` etiketine ekle:
```xml
<application
    android:usesCleartextTraffic="true"
    ... >
```

## Sunucu adresini ayarla

`lib/api.dart` içindeki `sunucuUrl`:
- **Android emülatörü** → `http://10.0.2.2:8000` (varsayılan, laptop demek)
- **Gerçek telefon (hotspot demo)** → laptopun IP'sini yaz, örn.
  `http://192.168.137.1:8000`

Laptopun IP'sini öğrenmek için (PowerShell):
```powershell
ipconfig | Select-String IPv4
```

## Çalıştırma

```bash
# 1) Laptopta sunucuyu başlat (proje kök klasöründe)
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# 2) Telefon/emülatör bağlıyken
cd mobil
flutter run
```

> Sunucuyu `--host 0.0.0.0` ile başlat ki telefon ulaşabilsin (sadece
> `127.0.0.1` olursa dışarıdan erişilemez).

## Demo günü (internetsiz, md.4)

1. **Telefondan hotspot** aç
2. **Laptopu** o hotspot'a bağla
3. Laptopun yeni IP'sini `ipconfig` ile öğren, `api.dart`'a yaz (veya önceden
   ayarla)
4. Sunucuyu başlat, uygulamadan fotoğraf çek → çalışır. Kampüs wifi gerekmez.

## Durum
- [x] Kamera/galeri + sunucuya gönderme + sonuç ekranı (4 durum renkli)
- [ ] `flutter create .` + manifest ayarları (senin yapacağın)
- [ ] Gerçek cihazda hotspot testi
- [ ] (opsiyonel) fotoğraf üstüne kutu çizimi
