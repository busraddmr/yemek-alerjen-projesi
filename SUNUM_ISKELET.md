# Sunum İskeleti — Yemek Tanıma ve Alerjen

> PDF "SUNUMLAR" bölümüne göre. **Tüm grup üyeleri katılmalı ve soru cevaplamalı**
> (yoksa proje geçersiz). Her adımda "bunu neden yaptık?" sorusuna hazır ol.
> Alıntı yazılım/rapor geçersiz (md.2) → kodu anlayıp savunabilmelisiniz.
> Sunum tarihi: 8-9 veya 15-16 Aralık (hocaya teyit). Demo şart.

## Slayt akışı (~12-15 slayt)

1. **Kapak** — Proje adı, ekip (Büşra, Nazenin, Bilge, Esma), ders, hoca.

2. **Problem & Motivasyon**
   - Yemekhanede alerjen bildirimi **2020'den beri yasal zorunluluk** (TGK Ek-1,
     14 grup). Çölyak/süt alerjisi olan için gerçek risk.
   - "Tepsi fotoğrafı → yemek + içerik + alerjen uyarısı" hedefi.

3. **Gerçek dünya örneği** — bir tepsi: pilav(glutensiz) vs bulgur(glutenli) —
   tek örnekte projenin varlık sebebi.

4. **Veri Seti** — kendi yemekhane verimiz (hazır veri değil, md.1); görsel
   sayısı, 4 kişi/2 hafta, farklı tabak/açı/gün; sınıf dağılım grafiği.
   Veri **iki sürümde** kullanıldı: **ham** (özgün fotoğraflar) ve
   **arttırılmış** (**Roboflow**'da çevrimdışı çoğaltılmış). Sayılar:
   [DOLDURULACAK]. ⚠️ Küme ayrımının `servis_id`'ye saygı duyup duymadığı
   teyit edilmeli (Roboflow rastgele bölüyorsa aynı tepsi hem eğitimde hem
   testte olabilir → doğruluk şişer, md.9 ihlali). Bkz. RAPOR_SUNUM_HAZIRLIK §4.
   *Neden kendi verimiz?* → gerçek servis koşulları + kural gereği.
   *Neden iki sürüm?* → veri çoğaltmanın gerçekten işe yarayıp yaramadığını
   ölçmek için (sonuç slayt 10'da).

5. **Sınıf yapısı** — 3 üst kategori × 3 alt sınıf + 5 "diğer" = 14 sınıf.
   *Neden "diğer"?* → model her yemeğe kategori atayabilmeli (md.1), tanınamadı
   davranışını ölçmek için.

6. **Pipeline (akış diyagramı)** — fotoğraf → YOLO tespit → kategori+alt sınıf →
   eşik kontrolü → reçete eşleştirme → alerjen türetme → ekran.
   *Her kutu için "neden": * bir cümle.

7. **Model — 4 modeli karşılaştırdık** — YOLO11**m** ve YOLOv8**m**, her biri
   ham ve arttırılmış veriyle = **4 eğitim**. Tablo: mAP50 / mAP50-95 / P / R
   (`MODEL_SKORLARI.md`'den). En iyi mAP50-95: YOLO11m + arttırılmış (0,656);
   YOLOv8m + arttırılmış 0,654 — **fark 0,002, yani mimari değil VERİ
   belirleyici oldu.**
   *Neden tek aşamalı (YOLO)?* hız + uygulama basitliği.
   *Neden `m` boyut?* `n`/`s` bu veri için zayıf; `m`'nin ezberleme riski veri
   çoğaltma + augmentasyonla dengelendi; `l`/`x` mobil demo için gereksiz ağır.
   *Neden 4 model?* mimari etkisini ve veri çoğaltma etkisini ayrı ayrı ölçmek.
   Elenenler kısaca (iki aşamalı, RT-DETR, YOLO26).
   ⚠️ Dürüst not: YOLO11m koşularında çevrimiçi augmentasyon açık ve 300 epoch,
   YOLOv8m koşularında kapalı ve 100 epoch → mimari kıyası saf değil, bunu
   sunumda biz söylüyoruz.

8. **Belirsizlik mantığı** — τ1/τ2/δ; "tanınamadı", "iki yemek birlikte".
   *Neden zorla sınıf atamıyoruz?* → yanlış alerjen vermek tehlikeli (md.9/10).

9. **Reçete & Alerjen** — alerjen görüntüden DEĞİL reçeteden türetilir (md.8);
   TGK Ek-1; "alerjen içermez" demiyoruz. `alerjen_hesapla.py` demosu.

10. **Deneysel Sonuçlar** — 4 model tablosu + öğrenme eğrisi, metrikler
    (üst ≥%85 / alt ≥%75), P/R/F1, karışıklık matrisi, eşik grafiği, örnek
    görsel çıktılar (başarılı + başarısız).
    **Anlatılacak ana bulgu:** veri çoğaltma mAP50'yi değiştirmedi
    (0,907–0,909 bandı) ama mAP50-95'i her iki mimaride de ~+0,03 artırdı →
    yani modelin *yemeği bulma* değil *kutuyu tam yerine oturtma* yeteneği
    gelişti. Tepside yan yana tabaklar için bu doğrudan değerli.
    **İkinci bulgu:** precision 0,89–0,98 ama recall 0,89–0,90 → yemeklerin
    ~%10'u kaçıyor. Alerjende kaçan yemek = verilmeyen uyarı, bu yüzden model
    seçiminde recall'a ağırlık verdik.

11. **Mobil mimari + arayüz** — Flutter + laptop FastAPI; *neden sunucu
    tarafı* (mobilde TFLite elle NMS riskli); hotspot ile internetsiz demo.
    Ekran görüntüleri hazır: `rapor/gorseller/uygulama_2_sonuc_ust.png`
    (fotoğrafta numaralı yemek adları + kırmızı alerjen özeti) ve
    `uygulama_3_sonuc_alt.png` (tanınmayan yemek → "personele danışın").
    *Neden tanınmayan yemekte susuyoruz?* → yanlış alerjen vermek, hiç
    vermemekten tehlikeli.

12. **DEMO** — canlı: yemekhanede çekilmiş **yeni** tepsi fotoğrafı (md.4).
    Yedek: uygulamadaki **"Örnek tepsiyle dene"** (gerçek sunucuya gider) +
    birkaç hazır fotoğraf. Bezelyeli tepsiden kaçın (rapor §6.2e).

13. **Sonuç & Gelecek** — güçlü/zayıf yönler, ne öğrendik, cihaz-üstü TFLite,
    daha fazla sınıf/veri.

14. **Teşekkür / Sorular** — herkes en az bir bölümü anlatmış olsun.

## Demo kontrol listesi (önceden prova!)

> **Ayrıntılı adım adım rehber: `MOBIL_DEMO.md`** — kurulum, IP tablosu,
> sorun giderme ve kontrol listesi orada.

- [ ] Laptop + telefon hotspot bağlantısı çalışıyor
- [ ] Uygulamadaki ⚙ ayarlardan IP girildi, "Kaydet ve dene" başarılı
      (IP için `ipconfig`; APK'yı yeniden derlemeye gerek YOK)
- [ ] Sunucu `--host 0.0.0.0` ile açık, **seçilen model aktif**
      (`python model_sec.py` ile kontrol et; `/saglik` → `gercek_model: true`)
- [ ] Seçim kalıcı: `python model_sec.py <kazanan> --kalici`
- [ ] Model ısıtıldı (ilk istek yavaş, sonrası ~1,6 sn)
- [ ] Yedek video + 2-3 hazır fotoğraf galeride hazır
- [ ] Tepsi tek başına çerçeveleniyor (komşu tepsiyi de tespit ediyor)
- [ ] Bezelyeli tepsi riskli — kullanılacaksa önce test edildi (§6.2e)
- [ ] Her üye hangi slaytı anlatacağını biliyor
