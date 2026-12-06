# Mobil Demo — Kurulum ve Prova Rehberi

Telefonda çalıştırmak için adım adım. Demo günü bu sayfayı aç.

---

## 1. Sunucuyu başlat (laptop)

```
cd C:\Users\demir\Desktop\yemek_proje
python -m uvicorn sunucu.main:app --host 0.0.0.0 --port 8000
```

`--host 0.0.0.0` **şart** — onsuz sunucu sadece laptopun kendisine açık olur,
telefon göremez.

Açılışta şunu görmelisin:
```
[model] Gerçek model yükleniyor: best.pt
```
Bunun yerine "SAHTE model kullanılıyor" yazıyorsa `best.pt` bulunamamış demektir.

Kontrol: tarayıcıda `http://localhost:8000/saglik` →
`{"durum":"ayakta","model":"YoloModel","gercek_model":true,...}`
`gercek_model: true` olmalı.

## 2. IP'yi öğren

```
ipconfig
```
"IPv4 Adresi" satırına bak. Senaryoya göre değişir:

| Durum | Laptop IP |
|---|---|
| Telefon ve laptop aynı Wi-Fi'da | `192.168.1.110` (ev ağı, değişebilir) |
| **LAPTOP** hotspot açtı | `192.168.137.1` |
| **TELEFON** hotspot açtı, laptop ona bağlandı | `192.168.43.x` — ipconfig'e bak |

> Demo günü üniversitede ev ağı olmayacak. **Telefon hotspot açsın, laptop ona
> bağlansın** — en güvenilir yöntem, internet gerekmez.

## 3. Uygulamayı kur

**APK hazır ve masaüstünde: `C:\Users\demir\Desktop\YemekAlerjen.apk`** (49 MB, yeni tasarım)
(Orijinali: `mobil/build/app/outputs/flutter-apk/app-release.apk`)

Telefona kopyala (USB / WhatsApp / Drive), dosyaya dokun, kur.
"Bilinmeyen kaynak" uyarısı çıkarsa izin ver.

> APK repoya konmadı (49 MB). Yeniden derlemek gerekirse:
> ```
> cd C:\Users\demir\Desktop\yemek_proje\mobil
> C:\flutter\flutter\bin\flutter build apk --release
> ```
> (flutter PATH'te değil, tam yol gerekiyor. İlk derleme ~6,5 dakika sürdü.)

## 4. Uygulamada IP'yi ayarla

Uygulama açılınca başlıktaki **nokta yeşilse** sunucuya zaten bağlısın, bu
adımı atla. Kırmızıysa: sağ üstteki **ayar ikonuna** (üç yatay çizgi) bas →
sunucu adresini yaz → **"Kaydet ve dene"**.

Format: `http://192.168.1.110:8000` (başına `http://`, sonuna port)

"Kaydet ve dene" sunucuya bağlanmayı test eder. **Yeşil/başarılı cevap
gelmeden devam etme.** Adres telefonda kalıcı saklanır, her açılışta
yeniden girmen gerekmez ve APK'yı yeniden derlemek gerekmez.

## 5. Kullan

- **Fotoğraf çek** → tepsiyi çek
- **Galeriden** → hazır fotoğraf seç
- **Örnek tepsiyle dene** → uygulamayla gelen örnek fotoğrafı GERÇEK sunucuya
  gönderir (sahte sonuç değil). Kamera/ışık sorun çıkarırsa **yedek plan.**

Sonuç ekranı:
1. Fotoğrafın üstünde her yemeğin numaralı, renkli etiketi
   (yeşil = tanındı, turuncu = emin değil, gri = tanınamadı)
2. Kırmızı **tepsi özeti** — tepsideki tüm kesin alerjenler, hangi tabaktan
   geldiği numarayla
3. **Tabak kartları** — aynı numaralar; alerjenler, olası alerjenler, açılır
   "İçindekiler ve bilgilendirme"

Ekran görüntüleri: `rapor/gorseller/uygulama_*.png`

---

## Sorun giderme

**"Sunucuya ulaşılamıyor"**
1. Telefon ve laptop **aynı ağda** mı? (hotspot açıksa telefon kendi
   hotspot'una bağlı olmalı, laptop da ona)
2. IP doğru mu? `ipconfig` ile tekrar bak — Wi-Fi değişince IP değişir.
3. Sunucu `--host 0.0.0.0` ile mi çalışıyor? `--host 127.0.0.1` işe yaramaz.
4. Güvenlik duvarı: Python için Public profilde Inbound Allow kuralı var
   (kontrol edildi, çalışıyor). Yine de sorun olursa Windows Defender
   Güvenlik Duvarı → Gelen Kuralları → python.exe kurallarının açık olduğunu
   doğrula.

**Analiz uzun sürüyor**
İlk istek yavaştır (model ısınır), sonrakiler ~1,6 saniye. Demo öncesi
bir kere boş istek at ki ilk gecikme sahnede yaşanmasın.

**Yanlış yemek çıkıyor**
Tepsiyi tek başına çerçevele. Model komşu tepsideki yemekleri de tespit
ediyor, "hangi tepsi" ayrımı yapmıyor (rapor §6.2e'de sınırlılık olarak yazılı).

---

## Demo öncesi kontrol listesi

- [ ] Sunucu açık, `gercek_model: true`
- [ ] Laptop IP öğrenildi ve uygulamaya girildi, "Kaydet ve dene" başarılı
- [ ] Telefon hotspot + laptop bağlı (internetsiz senaryo denendi)
- [ ] Bir kere boş/test isteği atıldı (model ısındı)
- [ ] Yedek: "Örnek tepsiyle dene" çalışıyor + 2-3 hazır fotoğraf galeride
- [ ] Bezelyeli tepsi riskli — kullanılacaksa önce test et (rapor §6.2e)
