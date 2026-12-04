# API Sözleşmesi — Mobil (Flutter) ↔ Sunucu (FastAPI)

Bu format, mobil ve model ekibinin **birbirini beklemeden** çalışabilmesi için
sabittir. İki taraf da bu JSON'a göre geliştirir. Değişiklik olursa ikisi de
haberdar edilir.

## Endpoint

```
POST /analiz
Content-Type: multipart/form-data
Body: dosya=<tepsi fotoğrafı (jpg/png)>
```

## Başarılı cevap (200)

```json
{
  "basarili": true,
  "goruntu": { "genislik": 3840, "yukseklik": 2160 },
  "tespitler": [
    {
      "kategori": "yardimci_yemek",
      "yemek": "Bulgur Pilavı",
      "yemek_anahtari": "yardimci_yemek_bulgur",
      "guven": 0.91,
      "durum": "tanindi",
      "kutu": { "x": 0.33, "y": 0.60, "g": 0.54, "y2": 0.31 },
      "icerik": ["bulgur", "domates salçası", "soğan", "tereyağı"],
      "alerjenler": [
        { "kod": "gluten", "ad": "Glüten içeren tahıllar", "malzemeler": ["bulgur"] },
        { "kod": "sut", "ad": "Süt", "malzemeler": ["tereyağı"] }
      ],
      "alternatifler": [],
      "uyari": "Bu bilgi reçeteden türetilmiştir; ..."
    }
  ]
}
```

## `durum` alanının 4 değeri (dokümanın md.9 / md.10'u)

| durum | Anlamı | Ekranda |
|---|---|---|
| `tanindi` | Alt sınıf güveni yüksek | Yemek adı + içerik + alerjen |
| `kategori_belirsiz` | Alt sınıf düşük, kategori yüksek | "Çorba — yemek tanınamadı", **alerjen YOK**, personele danış |
| `kararsiz` | top-1 / top-2 yakın (δ) | "Pilav veya bulgur olabilir" + **ikisinin de** alerjeni (`alternatifler` dolu) |
| `taninamadi` | Hiçbiri | "Tanınamadı", alerjen üretilmez |

### `kararsiz` örneği (iki yemek birlikte)

```json
{
  "durum": "kararsiz",
  "yemek": "Pirinç Pilavı",
  "guven": 0.52,
  "alerjenler": [ { "kod": "sut", "ad": "Süt" } ],
  "alternatifler": [
    {
      "yemek": "Bulgur Pilavı",
      "yemek_anahtari": "yardimci_yemek_bulgur",
      "guven": 0.46,
      "alerjenler": [ { "kod": "gluten", "ad": "Glüten içeren tahıllar" } ]
    }
  ]
}
```

### `kategori_belirsiz` örneği (alerjen verilmez)

```json
{
  "durum": "kategori_belirsiz",
  "kategori": "corba",
  "yemek": null,
  "alerjenler": [],
  "uyari": "Yemek tanınamadı. Lütfen yemekhane personeline danışınız."
}
```

## Kutu (`kutu`) formatı
YOLO ile aynı: normalize edilmiş merkez. `x,y` = merkez, `g` = genişlik,
`y2` = yükseklik (hepsi 0–1). Mobil tarafı fotoğraf üstüne kutu çizmek için
kullanabilir (isteğe bağlı).

## Hata cevabı (4xx/5xx)

```json
{ "basarili": false, "hata": "Görüntü okunamadı" }
```

## `olasi_alerjenler` — koşullu/hazırlamaya bağlı (projenin adı: "Olası Alerjen")
KESİN değil, hazırlama şekline bağlı olası alerjenler. Her biri `kosul` taşır.
Mobil taraf bunları ayrı, daha yumuşak bir "Olası alerjenler" başlığında gösterir.

```json
"olasi_alerjenler": [
  { "kod": "soya", "ad": "Soya", "malzeme": "soya",
    "kosul": "Hazır/paketli döner ise (soya proteini eklenebilir)" },
  { "kod": "sut", "ad": "Süt", "malzeme": "yoğurt",
    "kosul": "Sütle/yoğurtla terbiye edilmiş ise" }
]
```

## `bilgi_notlari` — TGK 14 DIŞI bilgilendirme (alerjen değil)
Yasal 14 grupta olmayan ama bilimsel olarak bilinen duyarlılıklar (baklagil/
phaseolin, sığır eti/alfa-gal). "Alerjen" DEĞİL, bilgilendirmedir. Mobil taraf
mavi "Bilgilendirme" başlığında gösterir.

```json
"bilgi_notlari": [
  { "grup": "baklagil", "ad": "Baklagil duyarlılığı", "aciklama": "...",
    "malzemeler": ["bezelye"] },
  { "grup": "sigir_eti", "ad": "Sığır eti (kırmızı et) duyarlılığı",
    "aciklama": "...", "malzemeler": ["dana eti"] }
]
```

## Alerjen `malzemeler` alanı
Her alerjen, onu TETİKLEYEN malzemeleri taşır. Mobil taraf bunu "Süt (tereyağı
nedeniyle)" gibi şeffaf/koşullu gösterebilir — reçeteye göre türetildiği,
kesin iddia olmadığı belli olur (md.4).

## Kritik kural
`durum` `tanindi` veya `kararsiz` değilse **alerjen listesi boş döner**
(md.8). Alerjen asla "yok/temiz" diye sunulmaz; her zaman `uyari` ile birlikte
"reçeteden türetilen bilgilendirme" olarak verilir.
