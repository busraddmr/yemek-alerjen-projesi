# Etiketleme Kılavuzu — Yemek Tanıma Projesi

**Amaç:** Herkesin AYNI şekilde etiketlemesi. Bu kılavuzdaki kurallar, iki kişi
aynı fotoğrafı etiketlediğinde aynı sonucu vermeli. Tutarsızlık = model kafası
karışır = doğruluk düşer.

> Etiketleyenler: Nazenin, Bilge, Büşra. Tereddüt ettiğin her fotoğrafı
> işaretle, ekiple karara bağla, sonra bu kılavuza ekle.

---

## 0. Araç ve format
- **EVREN**, Görev = **Nesne Tespiti** (dikdörtgen kutu / BBox).
- Segmentasyon / Poz / Döndürülmüş Kutu **KULLANMA**.
- Export: **YOLOv5/v8 PyTorch (Y5)** — eğitim için data.yaml dahil.

## 1. 14 sınıf (EVREN sırası = numara)
```
0 tatli_puding        7 ana_yemek_et_doner
1 tatli_kadayif       8 ana_yemek_bezelye
2 tatli_baklava       9 ana_yemek_diger
3 yardimci_yemek_pilav   10 tatli_diger
4 yardimci_yemek_makarna 11 yardimci_yemek_diger
5 yardimci_yemek_bulgur  12 yan_urun_diger
6 ana_yemek_fasulye      13 corba_diger
```

## 2. Temel karar testi
> **"Bu şeyin 14 sınıf listesinde KENDİ etiketi var mı?"**
- Var (yoğurt, bulgur, baklava...) → kendi kutusu.
- Yok ama bir kategoriye girer (çorba, salata, meyve...) → o kategorinin
  `_diger` etiketi.
- Hiç yemek değil (ekmek, su, çatal...) → **etiketlenmez.**

## 3. Ne etiketlenir / etiketlenmez
| Durum | Kural |
|---|---|
| Tek tabakta tek yemek | Tabağın tamamı değil — **yemeğin kendisi** (bkz. §5) |
| Tek tabakta iki yemek (bulgur + yoğurt) | **İki ayrı kutu** |
| Garnitür (döner yanı patates, ketçap) | Ayrı kutu YOK, ana yemeğe dahil |
| Ekmek, su, çatal, kaşık, peçete, tepsi | **Etiketlenmez** |
| Arka plandaki başka tepsiler | **Etiketlenmez** |
| Tanınmayacak kadar bitmiş yemek | Etiketleme; fotoğrafı `ayiklanan/` klasörüne (bkz. §7) |

## 4. "diğer" kutuları — ATLAMA
9 ana sınıfa girmeyen her yemek, **kategorisiyle + diğer** olarak etiketlenir:
- Çorba (her tür) → `corba_diger` (13)
- Salata, cacık, yoğurt, **ayran** → `yan_urun_diger` (12)
- **Meyve (mandalina, elma, portakal...)** → `yan_urun_diger` (12)  ← KARAR
- Sütlaç, kazandibi, jöle (puding/kadayıf/baklava değilse) → `tatli_diger` (10)
- Pilav/bulgur/makarna dışı yardımcı (erişte, börek...) → `yardimci_yemek_diger` (11)
- Köfte/tavuk/balık/türlü gibi 3 ana sınıf dışı ana yemek → `ana_yemek_diger` (9)

> "diğer" kutusuna gerçek yemek adını (örn. "sütlaç", "mandalina") **nota** yaz
> (EVREN not alanı destekliyorsa). Modelin "tanınamadı" davranışını ölçmek için
> bu örnekler şart (hoca md.6).

## 5. Kutu nasıl çizilir
- **Düz dikdörtgen** (resim kenarlarına paralel). Eğik/döndürülmüş OLMAZ.
- **Kare olmak zorunda değil** — ince/geniş, fark etmez.
- **Yemeği sıkı sar, tabağı değil.** Boş tabak/tepsi kutuya girmesin.
  - Yemek tabağın ortasında küçük yığınsa → küçük sıkı kutu.
  - Yemek tüm tabağa yayılmışsa → büyük kutu (ama boş kenar yine girmesin).
- **İç içe / üst üste kutu normaldir** (bulgurun üstünde köfte → iki kutu çakışır, sorun değil).

## 6. ZOR AYRIMLAR (tutarlılık için kritik)

### Pilav mı Bulgur mu? (projenin can damarı — gluten farkı)
| | Pirinç Pilavı (3) | Bulgur Pilavı (5) |
|---|---|---|
| Renk | **Beyaz/krem/açık** | **Altın sarısı/kahverengi** |
| Tane | İnce, ayrı, parlak | İri, köşeli, pütürlü |
> Kural: **Beyaz → pilav (3). Sarı-kahve/pütürlü → bulgur (5).** Emin değilsen
> renge bak, tereddütte işaretle. (Yemekhane pilavı ŞEHRİYESİZ sade pirinç =
> glutensiz; bulgur = glutenli.)

### Et döner mi, "diğer" mi?
- **Dana (kırmızı) döner** → `ana_yemek_et_doner` (7).
- **Tavuk döner** (açık renk, lifli) → `ana_yemek_diger` (9), çünkü sınıf
  özellikle "ET döner".

### Kadayıf / Baklava
- Tel tel üstü → **kadayıf (1)**. Kat kat yufka/şerbetli dilim → **baklava (2)**.

## 7. Yenmiş / bitmiş tabaklar
- Yemek **hâlâ tanınabiliyorsa** → normal etiketle (ama bu fotoğrafı test
  kümesine koyma; "Küme: Atanmamış" bırak).
- **Tanınamayacak kadar bitmişse** → etiketleme, fotoğrafı `ayiklanan/`
  klasörüne al.

## 8. Küme (train/val/test) ataması
- Şimdilik **"Küme: Atanmamış"** bırak. Rastgele/elle tek tek atama YAPMA.
- Ayrım en sonda `servis_id`'ye göre toplu yapılacak (`01_veri_hazirlik.py`),
  çünkü aynı tepsinin fotoğrafları aynı kümede kalmalı (hoca md.9). Aksi halde
  doğruluk yapay şişer.

## 9. AI ön-etiket ("AI Meta Oluştur")
- Hızlandırıcı olarak kullanılabilir **ama her kutu elle onaylanır/düzeltilir.**
- Hocanın md.5'i: çözüm LLM tabanlı olamaz. Bu sadece etiketleme asistanı;
  raporda "AI ön-etiket kullandık, hepsini elle doğruladık" diye dürüstçe yazılır.

## 10. Kalite kontrol
- **20 fotoğraf testi:** İki kişi aynı 20 fotoğrafı ayrı etiketler, karşılaştırır.
  Fark çıkan her kutu → kural eksik, buraya ekle.
- **Sayaç:** 50 fotoğraftan sonra `corba_diger`/`yan_urun_diger` hâlâ 0 ise
  biri çorbayı/yoğurdu atlıyor demektir.
- **Partiler:** İlk 300 biter bitmez eğitime ver, boru hattını doğrula.
