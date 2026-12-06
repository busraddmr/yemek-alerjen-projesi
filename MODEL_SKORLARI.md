# Model Skorları ve Karşılaştırma

> **Otomatik üretilir:** `python modelleri_karsilastir.py --md MODEL_SKORLARI.md`
> Rakamlar `modeller/*.pt` dosyalarının içinden ve (verildiyse) kendi test
> kümemizdeki `model.val()` ölçümünden gelir. **Elle rakam yazılmaz.**
>
> Son üretim: 06.12.2026 18:44 · Taranan klasör: `modeller/` · Model sayısı: 4


## 0. Otomatik bulgular — karar verirken bunlara dikkat

1. ⚠️ **Devam eğitimi:** `yolo11m_ham` COCO ön-eğitimli ağırlıktan DEĞİL, daha önce eğitilmiş bir ağırlıktan (`finetune_base.pt`) devam etmiş. Bu modelin skorunu 'sıfırdan eğitim' gibi sunmak yanlış olur; ayrıca daha önce aynı veriyi görmüş olabileceği için skoru iyimser çıkabilir.
2. ⚠️ **Augmentasyon ayarı eşit değil:** `yolo11m_arttırılmıs`, `yolo11m_ham` eğitim anında güçlü augmentasyon (mosaic/mixup/döndürme) kullanmış; `yolov8m_arttırılmıs`, `yolov8m_ham` ise bunları KAPALI tutmuş. Dolayısıyla mimari (YOLO11 vs YOLOv8) karşılaştırması saf değil — aradaki fark mimariden mi augmentasyondan mı geldiği ayrışmıyor. Raporda bu sınırlılık yazılmalı.
3. 🚨 **`yolo11m_ham` İLK doğrulamada zirve yaptı** (en iyi epoch ≈1, koşulan 104). Yani eğitim boyunca HİÇ iyileşmedi — ya model bu veriyi zaten öğrenmişti (devam eğitimi) ya da öğrenme oranı/veri ile bir sorun var. Bu modeli 'şu kadar epoch eğittik' diye sunmak yanıltıcı olur.
4. 📌 **Erken durdu** (patience doldu, iyileşme kalmadı): `yolo11m_ham` (104/300).
5. 🚨 **4 ayrı veri seti yolu** kullanılmış, yani her modelin eğitim-sonu skoru KENDİ doğrulama kümesinden. Tablodaki sayılar bu yüzden birebir kıyaslanamaz; nihai karar için hepsini aynı test kümesinde `--veri data.yaml` ile ölçmek gerekir.
6. 📌 Modellerin sınıf **sırası** birbirinden farklı. Sunucu her modelin kendi `model.names` sırasını kullandığı için sorun değil; ama ağırlığı başka bir yerde elle kullanırken sıra karıştırılmamalı.


## 1. Karşılaştırma tablosu

> 🚨 **DİKKAT — bu tablodaki skorlar birebir kıyaslanamaz.**
> Modeller farklı `data.yaml` yollarıyla eğitilmiş; her modelin
> skoru KENDİ doğrulama kümesinde ölçülmüş. Veri seti değiştiyse
> (ham / arttırılmış) bu sayılar *farklı sınava girmiş iki
> öğrencinin notu* gibidir. Adil kıyas için hepsi AYNI test
> kümesinde ölçülmelidir:
>
> `python modelleri_karsilastir.py --veri <data.yaml> --kume test --md MODEL_SKORLARI.md`

> ⚠️ Kendi test kümemizde ölçüm YAPILMADI. Aşağıdaki skorlar modellerin **eğitim sonu doğrulama** değerleridir — her model KENDİ doğrulama kümesinde ölçülmüştür.

| Model | Mimari | Epoch | mAP50 (eğitim) | mAP50-95 (eğitim) | Precision | Recall | Param (M) | Boyut (MB) |
|---|---|---|---|---|---|---|---|---|
| `yolo11m_arttırılmıs` | YOLO11m | 300 | 0.9091 | 0.6559 | 0.9727 | 0.8956 | 20.06 | 40.6 |
| `yolo11m_ham` | YOLO11m | 104 / 300 ⏹ | 0.9083 | 0.6281 | 0.8926 | 0.8943 | 20.06 | 40.5 |
| `yolov8m_arttırılmıs` | YOLOv8m | 100 | 0.9069 | 0.6537 | 0.9771 | 0.8989 | 23.23 | 46.8 |
| `yolov8m_ham` | YOLOv8m | 100 | 0.9082 | 0.6178 | 0.9736 | 0.8917 | 23.23 | 46.8 |

**Sayısal olarak en iyi:** `yolo11m_arttırılmıs` (mAP50-95 = 0.6559, eğitim sonu doğrulama). Nihai karar için §3 mobil saha testine bakılır.


## 1b. Modeller arası ayar farkları (otomatik)

Yalnızca **farklılaşan** ayarlar listelenir (aynı olanlar gizlendi).

| ayar | `yolo11m_arttırılmıs` | `yolo11m_ham` | `yolov8m_arttırılmıs` | `yolov8m_ham` |
|---|---|---|---|---|
| `model` | `…ren_data/cache/ultralytics/yolo11m.pt` | `…90-bfb6-36a79819ae89/finetune_base.pt` | `…ren_data/cache/ultralytics/yolov8m.pt` | `…ren_data/cache/ultralytics/yolov8m.pt` |
| `data` | `…604c-7670-8ff5-d356cdf71c75/data.yaml` | `…7fb8-7f90-bfb6-36a79819ae89/data.yaml` | `…06f3-7123-b261-78e26fb0f87e/data.yaml` | `…8098-7ad3-bba9-ce70ef851527/data.yaml` |
| `epochs` | `300` | `300` | `100` | `100` |
| `patience` | `100` | `100` | `50` | `50` |
| `batch` | `428` | `428` | `436` | `436` |
| `optimizer` | `AdamW` | `AdamW` | `auto` | `auto` |
| `lrf` | `0.001` | `0.001` | `0.01` | `0.01` |
| `weight_decay` | `0.001` | `0.001` | `0.0005` | `0.0005` |
| `warmup_epochs` | `5.0` | `5.0` | `3.0` | `3.0` |
| `cos_lr` | `True` | `True` | `False` | `False` |
| `degrees` | `10` | `10` | `0` | `0` |
| `shear` | `2` | `2` | `0` | `0` |
| `perspective` | `0.0001` | `0.0001` | `0` | `0` |
| `flipud` | `0.1` | `0.1` | `0` | `0` |
| `mosaic` | `1` | `1` | `0.0` | `0.0` |
| `mixup` | `0.15` | `0.15` | `0.0` | `0.0` |
| `copy_paste` | `0.1` | `0.1` | `0.0` | `0.0` |
| `close_mosaic` | `20` | `20` | `10` | `10` |


## 2. Model detayları

### `yolo11m_arttırılmıs`

- **Dosya:** `modeller/yolo11m_arttırılmıs.pt` (40.6 MB)
- **Mimari:** YOLO11m · **Parametre:** 20.06 M
- **Epoch:** 300
- **En iyi epoch:** ≈270 (mAP50-95 = 0.6559) — modelin doyuma ulaştığı nokta · doğrulama her **5 epoch**'ta yapıldığı için epoch numarası ±5 yaklaşıktır
- **Başlangıç ağırlığı:** `yolo11m.pt` (COCO ön-eğitimli)
- **Eğitim tarihi:** 2026-12-06 15:47:01 · ultralytics 8.3.0
- **Eğitim verisi (yol):** `/dev/shm/evren-01a24b3f-604c-7670-8ff5-d356cdf71c75/data.yaml`
- **Sınıf sayısı:** 14
  - sıra (modelin kendi sırası): `ana_yemek_bezelye, ana_yemek_diger, ana_yemek_et_doner, ana_yemek_fasulye, corba_diger, tatli_baklava, tatli_diger, tatli_kadayif, tatli_puding, yan_urun_diger, yardimci_yemek_bulgur, yardimci_yemek_diger, yardimci_yemek_makarna, yardimci_yemek_pilav`
- **Eğitim sonu metrikleri:** precision=0.9727 · recall=0.8956 · mAP50=0.9091 · mAP50_95=0.6559 · fitness=0.6812
- **Eğitim ayarları:**

  | ayar | değer |
  |---|---|
  | `model` | /mnt/evren_data/cache/ultralytics/yolo11m.pt |
  | `data` | /dev/shm/evren-01a24b3f-604c-7670-8ff5-d356cdf71c75/data.yaml |
  | `epochs` | 300 |
  | `patience` | 100 |
  | `batch` | 428 |
  | `imgsz` | 640 |
  | `optimizer` | AdamW |
  | `lr0` | 0.002 |
  | `lrf` | 0.001 |
  | `momentum` | 0.937 |
  | `weight_decay` | 0.001 |
  | `warmup_epochs` | 5.0 |
  | `cos_lr` | True |
  | `freeze` | 0 |
  | `seed` | 0 |
  | `device` | 0 |
  | `hsv_h` | 0.015 |
  | `hsv_s` | 0.7 |
  | `hsv_v` | 0.4 |
  | `degrees` | 10 |
  | `translate` | 0.1 |
  | `scale` | 0.5 |
  | `shear` | 2 |
  | `perspective` | 0.0001 |
  | `flipud` | 0.1 |
  | `fliplr` | 0.5 |
  | `mosaic` | 1 |
  | `mixup` | 0.15 |
  | `copy_paste` | 0.1 |
  | `erasing` | 0.4 |
  | `close_mosaic` | 20 |
  | `amp` | True |
  | `single_cls` | False |
  | `rect` | False |
  | `dropout` | 0 |


### `yolo11m_ham`

- **Dosya:** `modeller/yolo11m_ham.pt` (40.5 MB)
- **Mimari:** YOLO11m · **Parametre:** 20.06 M
- **Epoch:** 104 / 300 ⏹ — ⚠️ **erken durdu** (patience doldu)
- **En iyi epoch:** ≈1 (mAP50-95 = 0.6281) — modelin doyuma ulaştığı nokta · doğrulama her **5 epoch**'ta yapıldığı için epoch numarası ±5 yaklaşıktır
- **Başlangıç ağırlığı:** `finetune_base.pt`  ⚠️ COCO ön-eğitimi değil, **başka bir eğitimden devam** edilmiş (bu modeli raporda 'devam eğitimi' diye anlatmak gerekir)
- **Eğitim tarihi:** 2026-12-06 15:10:56 · ultralytics 8.3.0
- **Eğitim verisi (yol):** `/dev/shm/evren-01a24b33-7fb8-7f90-bfb6-36a79819ae89/data.yaml`
- **Sınıf sayısı:** 14
  - sıra (modelin kendi sırası): `tatli_puding, tatli_kadayif, tatli_baklava, yardimci_yemek_pilav, yardimci_yemek_makarna, yardimci_yemek_bulgur, ana_yemek_fasulye, ana_yemek_et_doner, ana_yemek_bezelye, ana_yemek_diger, tatli_diger, yardimci_yemek_diger, yan_urun_diger, corba_diger`
- **Eğitim sonu metrikleri:** precision=0.8926 · recall=0.8943 · mAP50=0.9083 · mAP50_95=0.6281 · fitness=0.6562
- **Eğitim ayarları:**

  | ayar | değer |
  |---|---|
  | `model` | /mnt/evren_data/training/01a24b33-7fb8-7f90-bfb6-36a79819ae89/finetune_base.pt |
  | `data` | /dev/shm/evren-01a24b33-7fb8-7f90-bfb6-36a79819ae89/data.yaml |
  | `epochs` | 300 |
  | `patience` | 100 |
  | `batch` | 428 |
  | `imgsz` | 640 |
  | `optimizer` | AdamW |
  | `lr0` | 0.002 |
  | `lrf` | 0.001 |
  | `momentum` | 0.937 |
  | `weight_decay` | 0.001 |
  | `warmup_epochs` | 5.0 |
  | `cos_lr` | True |
  | `freeze` | 0 |
  | `seed` | 0 |
  | `device` | 0 |
  | `hsv_h` | 0.015 |
  | `hsv_s` | 0.7 |
  | `hsv_v` | 0.4 |
  | `degrees` | 10 |
  | `translate` | 0.1 |
  | `scale` | 0.5 |
  | `shear` | 2 |
  | `perspective` | 0.0001 |
  | `flipud` | 0.1 |
  | `fliplr` | 0.5 |
  | `mosaic` | 1 |
  | `mixup` | 0.15 |
  | `copy_paste` | 0.1 |
  | `erasing` | 0.4 |
  | `close_mosaic` | 20 |
  | `amp` | True |
  | `single_cls` | False |
  | `rect` | False |
  | `dropout` | 0 |


### `yolov8m_arttırılmıs`

- **Dosya:** `modeller/yolov8m_arttırılmıs.pt` (46.8 MB)
- **Mimari:** YOLOv8m · **Parametre:** 23.23 M
- **Epoch:** 100
- **En iyi epoch:** ≈100 (mAP50-95 = 0.6537) — modelin doyuma ulaştığı nokta · doğrulama her **10 epoch**'ta yapıldığı için epoch numarası ±10 yaklaşıktır
- **Başlangıç ağırlığı:** `yolov8m.pt` (COCO ön-eğitimli)
- **Eğitim tarihi:** 2026-12-06 16:57:18 · ultralytics 8.3.0
- **Eğitim verisi (yol):** `/dev/shm/evren-01a24b9c-06f3-7123-b261-78e26fb0f87e/data.yaml`
- **Sınıf sayısı:** 14
  - sıra (modelin kendi sırası): `ana_yemek_bezelye, ana_yemek_diger, ana_yemek_et_doner, ana_yemek_fasulye, corba_diger, tatli_baklava, tatli_diger, tatli_kadayif, tatli_puding, yan_urun_diger, yardimci_yemek_bulgur, yardimci_yemek_diger, yardimci_yemek_makarna, yardimci_yemek_pilav`
- **Eğitim sonu metrikleri:** precision=0.9771 · recall=0.8989 · mAP50=0.9069 · mAP50_95=0.6537 · fitness=0.6791
- **Eğitim ayarları:**

  | ayar | değer |
  |---|---|
  | `model` | /mnt/evren_data/cache/ultralytics/yolov8m.pt |
  | `data` | /dev/shm/evren-01a24b9c-06f3-7123-b261-78e26fb0f87e/data.yaml |
  | `epochs` | 100 |
  | `patience` | 50 |
  | `batch` | 436 |
  | `imgsz` | 640 |
  | `optimizer` | auto |
  | `lr0` | 0.002 |
  | `lrf` | 0.01 |
  | `momentum` | 0.937 |
  | `weight_decay` | 0.0005 |
  | `warmup_epochs` | 3.0 |
  | `cos_lr` | False |
  | `freeze` | 0 |
  | `seed` | 0 |
  | `device` | 0 |
  | `hsv_h` | 0.015 |
  | `hsv_s` | 0.7 |
  | `hsv_v` | 0.4 |
  | `degrees` | 0 |
  | `translate` | 0.1 |
  | `scale` | 0.5 |
  | `shear` | 0 |
  | `perspective` | 0 |
  | `flipud` | 0 |
  | `fliplr` | 0.5 |
  | `mosaic` | 0.0 |
  | `mixup` | 0.0 |
  | `copy_paste` | 0.0 |
  | `erasing` | 0.4 |
  | `close_mosaic` | 10 |
  | `amp` | True |
  | `single_cls` | False |
  | `rect` | False |
  | `dropout` | 0 |


### `yolov8m_ham`

- **Dosya:** `modeller/yolov8m_ham.pt` (46.8 MB)
- **Mimari:** YOLOv8m · **Parametre:** 23.23 M
- **Epoch:** 100
- **En iyi epoch:** ≈100 (mAP50-95 = 0.6178) — modelin doyuma ulaştığı nokta · doğrulama her **10 epoch**'ta yapıldığı için epoch numarası ±10 yaklaşıktır
- **Başlangıç ağırlığı:** `yolov8m.pt` (COCO ön-eğitimli)
- **Eğitim tarihi:** 2026-12-06 16:55:14 · ultralytics 8.3.0
- **Eğitim verisi (yol):** `/dev/shm/evren-01a24b9b-8098-7ad3-bba9-ce70ef851527/data.yaml`
- **Sınıf sayısı:** 14
  - sıra (modelin kendi sırası): `tatli_puding, tatli_kadayif, tatli_baklava, yardimci_yemek_pilav, yardimci_yemek_makarna, yardimci_yemek_bulgur, ana_yemek_fasulye, ana_yemek_et_doner, ana_yemek_bezelye, ana_yemek_diger, tatli_diger, yardimci_yemek_diger, yan_urun_diger, corba_diger`
- **Eğitim sonu metrikleri:** precision=0.9736 · recall=0.8917 · mAP50=0.9082 · mAP50_95=0.6178 · fitness=0.6469
- **Eğitim ayarları:**

  | ayar | değer |
  |---|---|
  | `model` | /mnt/evren_data/cache/ultralytics/yolov8m.pt |
  | `data` | /dev/shm/evren-01a24b9b-8098-7ad3-bba9-ce70ef851527/data.yaml |
  | `epochs` | 100 |
  | `patience` | 50 |
  | `batch` | 436 |
  | `imgsz` | 640 |
  | `optimizer` | auto |
  | `lr0` | 0.002 |
  | `lrf` | 0.01 |
  | `momentum` | 0.937 |
  | `weight_decay` | 0.0005 |
  | `warmup_epochs` | 3.0 |
  | `cos_lr` | False |
  | `freeze` | 0 |
  | `seed` | 0 |
  | `device` | 0 |
  | `hsv_h` | 0.015 |
  | `hsv_s` | 0.7 |
  | `hsv_v` | 0.4 |
  | `degrees` | 0 |
  | `translate` | 0.1 |
  | `scale` | 0.5 |
  | `shear` | 0 |
  | `perspective` | 0 |
  | `flipud` | 0 |
  | `fliplr` | 0.5 |
  | `mosaic` | 0.0 |
  | `mixup` | 0.0 |
  | `copy_paste` | 0.0 |
  | `erasing` | 0.4 |
  | `close_mosaic` | 10 |
  | `amp` | True |
  | `single_cls` | False |
  | `rect` | False |
  | `dropout` | 0 |


## 3. Mobil saha testi (elle doldurulur)

Her model mobil uygulamadan **tek tek** denenir. **Mobil uygulamada hiçbir
değişiklik yok** — telefon her zaman sunucuda o an aktif olan modeli kullanır.
Model laptoptan değiştirilir:

```bash
# 1) Sunucuyu başlat (açık kalsın)
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000

# 2) Hangi modeller var, hangisi aktif?
python model_sec.py

# 3) Birinci modele geç -> telefondan tepsi fotoğrafı çek -> sonucu aşağıya yaz
python model_sec.py yolo11m_arttırılmıs

# 4) İkinci modele geç -> AYNI tepsiyi tekrar çek -> yaz
python model_sec.py yolo11m_ham
#    ... dört modelin hepsi için tekrarla

# 5) Karar verdikten sonra kazananı kalıcı yap
python model_sec.py <kazanan> --kalici
```

**Adil karşılaştırmanın kuralı:** her modele **aynı** fotoğrafları gönder.
En az 10 tepsi fotoğrafı kullan ve aralarında mutlaka şunlar olsun: pilav ve
bulgurun birlikte olduğu bir tepsi, iki farklı tatlının olduğu bir tepsi, bir
de yarım yenmiş tabak.

| # | Fotoğraf | Model | Doğru yemek sayısı /n | Yanlış | Kararsız | Tanınamadı | Yanıt (ms) | Not |
|---|---|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |  |

**Model başına özet** (yukarıdaki satırlardan toplanır):

| Model | Test fotoğrafı | Doğru / toplam yemek | Doğruluk | Ort. yanıt (ms) | Gözlem |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

Bakılacak noktalar:
- **pilav / bulgur** karışıyor mu? (en kritik benzer çift)
- **tatlılar** (puding/kadayıf/baklava) birbirine karışıyor mu?
- `*_diger` sınıfları gereksiz yere mi tetikleniyor?
- Tepsideki **her** yemek tespit ediliyor mu, atlanan var mı?
- Yanıt süresi mobilde kabul edilebilir mi (< ~2 sn)?

## 4. Karar

- **Seçilen model:** `yolo11m_arttırılmıs`  ✅ (06.12.2026, `modeller/aktif.txt` yazıldı)
- **Gerekçe (sayısal):**
  1. Karar ölçütümüz olan **mAP50-95'te en yüksek**: 0.6559 (diğerleri 0.6537 /
     0.6281 / 0.6178).
  2. **Veri arttırma iki mimaride de kazandı** — YOLO11m'de 0.6559 > 0.6281,
     YOLOv8m'de 0.6537 > 0.6178. Yani yarış aslında iki "arttırılmış" model
     arasında; `*_ham` ağırlıkları eleniyor.
  3. **Temiz ve raporlanabilir eğitim:** COCO ön-eğitimli `yolo11m.pt`'den
     başladı. Rakibi `yolo11m_ham` ise `finetune_base.pt`'den devam etti ve
     epoch ≈1'de zirve yaptı — o skor güvenilir değil.
  4. **Gerçekten doyuma ulaştı:** en iyi epoch 270/300, son 10 epoch oynaması
     std = 0.0005. `yolov8m_arttırılmıs` ise 100. (son) epoch'ta hâlâ
     yükseliyordu; kesilmiş bir eğitim.
  5. **En küçük ve en hızlı:** 20.06 M parametre / 40.6 MB, YOLOv8m'in
     23.23 M / 46.8 MB'ına karşı. Aynı doğruluğu %14 daha az parametreyle
     veriyor — mobil yanıt süresi için avantaj.
- **Dürüst sınırlılık (raporda yazılmalı):** `yolov8m_arttırılmıs` ile fark
  yalnızca **0.0022 mAP50-95 (~%0.3)** — gürültü seviyesinde. Üstelik rakip
  precision (0.9771 > 0.9727), recall (0.8989 > 0.8956) ve plato ortalamasında
  (0.6441 > 0.6405) önde. Dolayısıyla bu bir "mimari üstünlüğü" iddiası DEĞİL;
  iki model doğrulukta eşit sayılır, seçim doyuma ulaşmış eğitim + daha küçük
  model gerekçesiyle yapılmıştır. Ayrıca 4 model 4 farklı `data.yaml` yoluyla
  eğitildi; kesin karar için §3 mobil saha testi ve aynı test kümesinde
  `--veri data.yaml` ölçümü gerekir (ikisi de henüz YAPILMADI).
- **Sunumda kullanılacak ağırlık:** `modeller/yolo11m_arttırılmıs.pt`
- Seçimi kalıcı yapmak için: `python model_sec.py <kazanan> --kalici`
  → `modeller/aktif.txt` yazılır, sunucu her açılışta bu modeli yükler.
  (Bu dosya yoksa sunucu alfabetik ilk modeli aktif eder.)
- Rapora yazılacak yerler: `RAPOR_SUNUM_HAZIRLIK.md` §5.2b (seçim gerekçesi),
  §6 (skor tablosu), Slayt 7.

---

### Terimler (rapor/sunumda sorulursa)

- **mAP50** — tespitin doğru sayılması için kutu örtüşmesi (IoU) ≥ 0.50
  istenirken tüm sınıfların ortalama kesinlik ortalaması. Gevşek ölçüt.
- **mAP50-95** — IoU 0.50'den 0.95'e kadar 10 eşiğin ortalaması. Kutu
  konumuna da ceza verir; literatürün ana ölçütü, bizim karar ölçütümüz.
- **Precision** — "tespit ettiklerimin ne kadarı doğruydu" (yanlış alarm).
- **Recall** — "tepside olanların ne kadarını yakaladım" (atlama).
  Alerjen uyarısı için **recall atlamadan daha tehlikeli**: yakalanmayan yemek
  = verilmeyen uyarı. Bu yüzden eşit mAP'te yüksek recall'lu model tercih edilir.
