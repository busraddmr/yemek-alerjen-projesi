# RAPOR & SUNUM HAZIRLIK — Çalışma Dosyası

> **Bu dosya ne işe yarar:** `RAPOR_ISKELET.md` ve `SUNUM_ISKELET.md` **yapıyı**
> veriyor (hangi bölüm/slayt olacak). Bu dosya **içeriği** veriyor: düzenlenip
> kullanılabilecek taslak metinler, hangi sayının hangi komuttan çıktığı, slayt
> konuşma notları ve hocanın soracağı sorulara cevaplar.
>
> **Kural:** Hiçbir rakam uydurulmaz. `[DOLDURULACAK]` işaretli her yer ölçülen
> değerle doldurulur. Taslak metinler **aynen kopyalanmaz**, okunup kendi
> cümlelerinizle yazılır (hoca md.2: alıntı rapor geçersiz, metni
> savunabilmelisiniz).
>
> Oluşturma: 4 Aralık 2026 · **Güncelleme: 6 Aralık 2026** (4 model eğitildi,
> veri sayıları değişti) · Veri kaynağı: `veritabani/*.json`, `sunucu/main.py`,
> `modeller/skorlar.json`, `MODEL_SKORLARI.md`, `ILERLEME.md`
>
> **6 Aralık değişikliği:** EVREN'de **4 model** eğitilip indirildi
> (`modeller/` klasöründe). Mimari artık YOLO11**m** ve YOLOv8**m** — eski
> metinlerdeki "YOLO11s" ifadeleri düzeltildi. Model skorları ayrı dosyada:
> **`MODEL_SKORLARI.md`** (otomatik üretilir, elle rakam yazılmaz).

---

## 0. GERİ SAYIM VE GÖREV DAĞILIMI

**Teslim: 7 Aralık 2026, 23:59** (PDF, Moodle → "Rapor_Teslimi").
PDF'te 7 vs 8 Aralık çelişkisi var → **hocaya sorulacak, en kötü senaryo 7'ye çalış.**
Bugün **6 Aralık** → **1 gün.** Model eğitimi BİTTİ; kalan iş rapor/sunum
metinleri + model seçimi + veri sayılarının yazılması.

| Gün | Rapor (Esma + destek) | Sunum (herkes) | Model (Büşra) |
|---|---|---|---|
| **4 Ara (Cum)** | §2 Giriş, §3 Literatür, §5 Yöntem yaz | Slayt 1-9 iskelet + görseller | Etiketleme bitir → eğitimi başlat |
| **5 Ara (Cmt)** | §4 Veri Seti (manifest'ten tablolar), §7 Sonuçlar | Slayt 11, 13 + konuşma provası | `best.pt` → sunucuya koy, eşik taraması |
| **6 Ara (Paz)** | §6 Metrikler + §1 Özet + §8 Kaynakça | Slayt 10, 12 (metrik+demo) + **tam prova** | ✅ 4 model eğitildi ve indirildi → mobilde tek tek dene, en iyisini seç |
| **7 Ara (Pzt)** | PDF'e çevir, son okuma, **TESLİM** | Demo kontrol listesi | Seçilen model `modeller/aktif.txt`'ye yazılı, demo provası |

**Roller (GENEL_OZET §1):** Büşra = model + mobil · Nazenin = etiketleme ·
Bilge = etiketleme + proje yürütme · Esma = rapor + sunum + reçete/alerjen DB.

> **Önemli:** Sunumda **tüm grup üyeleri konuşmak ve soru cevaplamak zorunda**,
> yoksa proje geçersiz. Slayt dağılımı §4'te.

---

## 1. DURUM: ŞİMDİ NE YAZILABİLİR, NE BEKLİYOR

**6 Aralık itibarıyla eğitim BİTTİ.** `modeller/` klasöründe 4 eğitilmiş ağırlık
var; eğitim sonu metrikleri `MODEL_SKORLARI.md`'de hazır. Artık bekleyen tek şey
(i) modellerin **aynı test kümesinde** ölçülmesi, (ii) mobil saha testiyle
birinin seçilmesi ve (iii) **veri sayılarının** yazılması.

### ✅ ŞİMDİ yazılabilir (modele/metriğe bağlı DEĞİL)

| Rapor | Sunum |
|---|---|
| §2 Giriş (TGK, motivasyon) | Slayt 1 Kapak |
| §3 Literatür Özeti (6 kaynak hazır) | Slayt 2 Problem & Motivasyon |
| §4 Veri Seti — tanım + sınırlılıklar | Slayt 3 Pilav/bulgur örneği |
| §5 Yöntem (5 alt bölümün tamamı) | Slayt 4-5 Veri + sınıf yapısı |
| §7 Sonuçlar — alerjen kapsamı tartışması | Slayt 6-9 Pipeline, model, eşik, alerjen |
| §8 Kaynakça (reçete + akademik) | Slayt 11 Mobil mimari · Slayt 13 Sonuç |

### ✅ 6 Aralık'ta GELDİ (artık yazılabilir)

| Ne | Nereye girer | Kaynağı |
|---|---|---|
| 4 modelin eğitim sonu mAP50 / mAP50-95 / P / R değerleri | §6, §1 Özet, Slayt 7, 10 | `MODEL_SKORLARI.md` (otomatik) |
| Eğitim yapılandırması (epoch, imgsz, batch, LR, augmentasyon) | §5.2, Slayt 7 | `MODEL_SKORLARI.md` → "Eğitim ayarları" |
| Epoch eğrisi (öğrenme grafiği) | §6, Slayt 10 | `modeller/egriler/<model>.csv` |
| Model karşılaştırma tablosu | §6, Slayt 7/10 | `MODEL_SKORLARI.md` §1 |
| Mimari gerekçesi (m boyutu, YOLO11 vs YOLOv8) | §5.2, Slayt 7 | §5.2 (yenilendi) |

### ⏳ HÂLÂ bekliyor

| Ne | Nereye girer | Kaynağı |
|---|---|---|
| **Veri sayıları** (toplam fotoğraf, ham vs arttırılmış, küme boyutları) | §4, §1 Özet, Slayt 4 | EVREN veri seti / `manifest.csv` |
| Sınıf dağılımı + grafik | §4, Slayt 4 | veri seti etiket sayımı |
| Bağımsız servis (`servis_id`) sayısı | §4 | `manifest.csv` |
| Aynı test kümesinde 4 modelin kıyası | §6, Slayt 10 | `modelleri_karsilastir.py --veri data.yaml` |
| Sınıf bazlı P/R/F1 + karışıklık matrisi (pilav↔bulgur!) | §6, Slayt 10 | aynı komut / ultralytics `val` |
| τ1/τ2/δ eşik eğrisi | §5.3, §6, Slayt 8 | `esik_tarama.py` |
| **Seçilen model + gerekçesi** | §5.2, §6, Slayt 7 | mobil saha testi → `MODEL_SKORLARI.md` §3-4 |
| Görsel çıktılar (başarılı + başarısız) | §6, Slayt 10, 12 | seçilen modelle çıkarım

---

## 2. RAPOR — BÖLÜM BÖLÜM TASLAK METİN

### §1 Özet (yarım sayfa) — EN SON YAZ

Metrikler gelmeden yazılamaz. Şablon:

> Bu çalışmada, üniversite yemekhanesi tepsi fotoğraflarından yemekleri tanıyan
> ve tanınan yemek için reçete veritabanından alerjen bilgisi türeten uçtan uca
> bir mobil sistem geliştirilmiştir. Yemek tespiti için **YOLO11m** nesne
> tespiti mimarisi, İstanbul Sabahattin Zaim Üniversitesi yemekhanesinde gerçek
> servis koşullarında toplanan [DOLDURULACAK: N] fotoğraflık özgün veri seti
> üzerinde eğitilmiştir. Sınıf şeması 3 üst kategori × 3 alt sınıf ve 5 "diğer"
> sınıfı olmak üzere 14 sınıftan oluşmaktadır. Karşılaştırma amacıyla iki
> mimari (YOLO11m, YOLOv8m) ham ve arttırılmış veri setleriyle olmak üzere
> **dört ayrı model** eğitilmiş; en iyi sonucu veren model mobil uygulamaya
> entegre edilmiştir. Alerjen bilgisi görüntüden doğrudan tahmin edilmemekte;
> tanınan yemek reçete veritabanıyla eşleştirilerek malzemelerden
> türetilmektedir. Seçilen modelde mAP50 = **[DOLDURULACAK]**, mAP50-95 =
> **[DOLDURULACAK]**, üst kategori doğruluğu **[DOLDURULACAK: %__]**
> (hedef ≥%85) ve alt sınıf doğruluğu **[DOLDURULACAK: %__]** (hedef ≥%75)
> elde edilmiştir. Sistem, model emin olmadığında sınıf atamayı reddeden eşik
> tabanlı bir belirsizlik mantığı içermekte ve hiçbir koşulda "alerjen içermez"
> güvencesi vermemektedir.

> **Rakamlar nereden:** `MODEL_SKORLARI.md` §1 tablosu. Eğitim sonu değerleri
> şu an elde (örn. en yüksek mAP50 ≈ 0,909; mAP50-95 ≈ 0,656) ama bunlar her
> modelin KENDİ doğrulama kümesinden; Özet'e yazılacak sayı, seçilen modelin
> **ortak test kümesindeki** ölçümü olmalı.

### §2 Giriş — Problem, amaç, motivasyon

**Vurgu:** Bu proje "yapılabilir mi" değil, **yasal olarak yapılması zorunlu**
bir bildirimi otomatikleştiriyor. Motivasyon bölümünün en güçlü kozu bu.

> Türk Gıda Kodeksi Gıda Etiketleme ve Tüketicileri Bilgilendirme Yönetmeliği
> (Resmî Gazete, 26.01.2017, Sayı 29960 mükerrer), Ek-1'de listelenen 14 alerjen
> grubunun tüketiciye bildirilmesini zorunlu kılmaktadır. Bu yükümlülük
> restoran, kantin, okul ve hastane gibi toplu tüketim yerleri için
> **1 Ocak 2020 tarihinden itibaren** yürürlüktedir. Dolayısıyla üniversite
> yemekhanesi bu bildirimi hâlihazırda yapmak durumundadır; bu çalışmanın amacı
> söz konusu bildirimi otomatikleştirerek öğrencinin kendi telefonundan,
> tepsisinin fotoğrafını çekerek erişebileceği hâle getirmektir.
>
> Problemin gerçek hayattaki ağırlığı somut bir örnekle görülebilir: yemekhane
> tepsisinde pirinç pilavı ile bulgur pilavı görsel olarak birbirine çok
> benzer. Ancak pirinç pilavı (şehriyesiz) glüten içermezken, bulgur buğday
> kırığı olduğu için glüten içerir. Çölyak hastası bir öğrenci için bu ayrım
> doğrudan sağlıkla ilgilidir ve tepsiye bakarak güvenle yapılamaz.
>
> Çalışmanın amacı, tepsi fotoğrafından (i) yemekleri tespit etmek,
> (ii) her yemeğe üst kategori ve alt sınıf atamak, (iii) model emin olmadığında
> tahmin yapmayı reddetmek ve (iv) tanınan yemek için reçeteden türetilmiş,
> tıbbi iddia içermeyen bir alerjen bilgilendirmesi sunmaktır.

### §3 Literatür Özeti (≥5 akademik kaynak)

Kaynaklar §6'da hazır formatta. **Her kaynak için 2-3 cümle:** (a) ne yapmış,
(b) sonucu, (c) bizden farkı. Örnek:

> Bossard vd. (2014), 101 yemek kategorisi ve kategori başına 1000 görüntüden
> oluşan Food-101 veri setini sunmuş ve ayırt edici bileşenleri rastgele
> ormanlarla madenleyen bir yöntem önermiştir. Çalışma yemek **sınıflandırma**
> problemini ele alır; görüntüde tek bir yemek bulunduğu varsayılır. Bizim
> problemimiz ise bir tepside **birden fazla yemeğin aynı karede** bulunduğu
> durumdur; bu nedenle sınıflandırma değil **nesne tespiti** yaklaşımı
> seçilmiştir. Ayrıca Food-101 gibi hazır veri setleri yerine, ders
> gereksinimi ve gerçek servis koşullarını yansıtma amacıyla kendi verimiz
> toplanmıştır.

**Diğer 5 kaynak için aynı kalıbı kur:**

- **Redmon vd. (2016), YOLO** → tek aşamalı tespitin temeli; bizim mimarimizin
  atası. "Neden tek aşamalı?" sorusunun literatür dayanağı.
- **Ultralytics YOLO11** → fiilen kullandığımız mimari; mobil export (ONNX/TFLite).
- **Kawano & Yanai, UEC-FOOD** → mobil yemek tanıma; gerçek zamanlı cihaz-üstü
  çalışma. Biz cihaz-üstü yerine yerel sunucu seçtik (gerekçe §5.5).
- **Myers vd. (2015), Im2Calories** → mobil görsel yemek günlüğü; görüntüden
  besin değeri çıkarımının zorluğunu gösterir. Biz besin değeri değil **alerjen**
  hedefliyoruz ve bunu görüntüden değil **reçeteden** türetiyoruz.
- **Min vd. (2019), A Survey on Food Computing** → alanın geniş taraması;
  "food computing" içinde tanıma, öneri ve sağlık uygulamalarının konumu.

### §4 Veri Seti

> Çalışmada hazır bir yemek veri seti kullanılmamış, veri tamamen özgün olarak
> toplanmıştır. Fotoğraflar İstanbul Sabahattin Zaim Üniversitesi yemekhanesinde,
> gerçek servis saatlerinde, 4 kişi tarafından yaklaşık 2 hafta boyunca
> çekilmiştir. Toplam görüntü sayısı [DOLDURULACAK: N]'dir. Çekimler farklı
> günleri, farklı tabak düzenlerini ve farklı açıları kapsamaktadır; cihazlar
> ağırlıklı olarak iPhone'dur.
>
> **Bağımsız örnek tanımı:** Aynı tepsinin farklı açılardan çekilmiş
> fotoğrafları bağımsız örnek sayılmaz. Bu nedenle `01_veri_hazirlik.py`
> içinde algısal karma (dhash) ile birbirine çok benzeyen fotoğraflar
> gruplanarak her gruba bir `servis_id` atanmıştır. Eğitim/doğrulama/test
> ayrımı fotoğraf bazında değil **`servis_id` bazında** yapılmıştır; böylece
> aynı tepsinin fotoğrafları birden fazla kümeye dağılmamaktadır. Ölçülen
> bağımsız örnek (servis) sayısı [DOLDURULACAK]'dır.
> **[TEYİT EDİLECEK: bu cümle ancak küme ayrımı gerçekten `servis_id` bazında
> yapıldıysa yazılabilir — aşağıdaki Roboflow uyarısına bak.]**

**Veri setinin iki sürümü — "ham" ve "arttırılmış" (6 Aralık'ta eklendi):**

> Model eğitimi iki veri seti sürümüyle ayrı ayrı yapılmıştır. **Ham** sürüm,
> yemekhanede çekilip etiketlenen özgün fotoğraflardan oluşur
> ([DOLDURULACAK: N_ham] görüntü). **Arttırılmış** sürüm, aynı etiketli veri
> setine **Roboflow** platformu üzerinde çevrimdışı veri çoğaltma
> (augmentasyon) uygulanarak üretilmiş ve model bu sürümle yeniden
> eğitilmiştir ([DOLDURULACAK: N_arttırılmış] görüntü). Uygulanan dönüşümler:
> [DOLDURULACAK: Roboflow'daki sürümün "Augmentations" kartından birebir
> kopyala — ör. yatay çevirme, ±15° döndürme, parlaklık ±%25, bulanıklık,
> gürültü]. Veri çoğaltmanın görüntü sayısını kaç katına çıkardığı da aynı
> ekranda yazılıdır ("x3 outputs per training example" gibi).
>
> Bu iki sürümün ayrı ayrı eğitilmesinin nedeni, veri çoğaltmanın bu problemde
> gerçekten işe yarayıp yaramadığını ölçmektir; sonuç §6'da verilmiştir.

> 📌 **Roboflow'da kontrol edilecek iki şey (rapora yazılmadan önce):**
>
> 1. **Augmentasyon hangi kümeye uygulandı?** Roboflow augmentasyonu
>    varsayılan olarak **yalnızca eğitim (train) kümesine** uygular; doğrulama
>    ve test kümeleri özgün kalır. Sürüm ekranında bunu teyit et. Eğer test
>    kümesine de uygulanmışsa bu bir **sınırlılık** olarak yazılmalıdır
>    (çoğaltılmış test görüntüleri doğruluğu yapay şişirir).
> 2. **Küme ayrımı (train/valid/test) neye göre yapıldı?** → bkz. aşağıdaki
>    uyarı. Bu, raporun en kritik noktası.

> 🚨 **DİKKAT — `servis_id` ayrımı ile Roboflow ayrımı çelişebilir (md.9).**
>
> Bu raporda (yukarıda ve §7'de) "küme ayrımı fotoğraf bazında değil `servis_id`
> bazında yapıldı, böylece aynı tepsinin fotoğrafları birden fazla kümeye
> dağılmadı" denmektedir. Bu iddia, ayrımı `01_veri_hazirlik.py --disa-aktar`
> yaptığında doğrudur. Ancak veri seti **Roboflow'da bölündüyse**, Roboflow
> görüntüleri **rastgele** train/valid/test'e dağıtır ve `servis_id`'yi
> bilmez — yani aynı tepsinin iki farklı açıdan fotoğrafı biri eğitimde biri
> testte kalabilir. Bu durumda:
>
> - Raporlanan doğruluk **yapay olarak şişer** (model test fotoğrafının neredeyse
>   aynısını eğitimde görmüştür),
> - Hocanın md.9 kuralı ihlal edilmiş olur,
> - §7'deki "servis_id sayesinde dürüst değerlendirme" cümlesi **yanlış** olur.
>
> **Yapılacak:** Roboflow'daki sürümün split'ine bak. Eğer bölme Roboflow'un
> rastgele split'iyle yapıldıysa iki seçenek var:
> **(a)** Kümeleri `servis_id`'ye göre kendimiz ayırıp (`01_veri_hazirlik.py
> --disa-aktar`) en azından **test kümesini** temiz hâle getirmek ve nihai
> metriği o kümede ölçmek (tercih edilen); ya da
> **(b)** Zaman yetmiyorsa §4 ve §7'deki `servis_id` iddiasını kaldırıp,
> "küme ayrımı rastgele yapılmıştır; aynı servise ait fotoğrafların farklı
> kümelere düşmesi mümkündür ve bu, raporlanan metrikleri iyimser kılabilir"
> diye **açıkça sınırlılık olarak** yazmak. Uydurmaktan iyisi budur ve hoca
> dürüstlüğe puan verir.

**Doldurulacak veri tablosu** (rapor §4'e birebir bu tablo girer):

| | Ham veri seti | Arttırılmış veri seti |
|---|---|---|
| Toplam görüntü | [DOLDURULACAK] | [DOLDURULACAK] |
| Bağımsız servis (`servis_id`) | [DOLDURULACAK] | [DOLDURULACAK] |
| Eğitim (train) | [DOLDURULACAK] | [DOLDURULACAK] |
| Doğrulama (val) | [DOLDURULACAK] | [DOLDURULACAK] |
| Test | [DOLDURULACAK] | [DOLDURULACAK] |
| Toplam etiketli kutu | [DOLDURULACAK] | [DOLDURULACAK] |
| En az örnekli sınıf | [DOLDURULACAK] | [DOLDURULACAK] |

> ⚠️ **Eski "1366 mı 1431 mi" tartışması geçersiz** — veri sayıları değişti
> (arttırılmış sürüm eklendi). Rapora yazılacak sayı EVREN'deki güncel veri
> setinden/`manifest.csv`'den alınacak; iki sürüm ayrı ayrı belirtilecek.

**Sınırlılıklar — dürüstçe yaz, puan getirir:**

> - Fotoğrafların bir bölümü yenmiş/yarım tabaklardan oluşmaktadır. Tanınamayacak
>   kadar tükenmiş tabaklar `ayiklanan/` klasörüne alınarak veri setinden
>   çıkarılmıştır; kısmen yenmiş ancak tanınabilir tabaklar eğitimde
>   tutulmuş, test kümesine ağırlıklı olarak taze tepsiler konulmuştur.
> - Fotoğrafların EXIF verisi büyük ölçüde silinmiştir (WhatsApp üzerinden
>   paylaşım); çekim tarihi dosya adlarından kurtarılmıştır.
> - Cihaz çeşitliliği sınırlıdır (ağırlıklı iPhone); farklı kamera
>   karakteristiklerine genelleme test edilememiştir.
> - Sınıf dağılımı dengesizdir; özellikle puding sınıfı en az örneğe sahiptir
>   [DOLDURULACAK: n=__]. Bu durum §6'daki sınıf bazlı metriklerde
>   gözlenmektedir.
> - Veri tek bir yemekhaneden toplanmıştır; başka bir mutfağın sunum
>   düzenine genellenebilirliği test edilmemiştir.

**Buraya tablo/grafik:** sınıf dağılım tablosu + çubuk grafik (`manifest.csv`'den),
gün bazlı dağılım, küme (train/val/test) boyutları.

### §5 Yöntem

**§5.1 Veri hazırlık ve etiketleme**

> Etiketleme EVREN platformunda, **Nesne Tespiti** (eksen hizalı dikdörtgen
> sınırlayıcı kutu) görevi olarak yapılmıştır; segmentasyon, döndürülmüş kutu
> veya poz tahmini kullanılmamıştır. Etiketleyiciler arası tutarlılığı sağlamak
> için `ETIKETLEME_KILAVUZU.md` hazırlanmış ve tüm etiketleyiciler bu kılavuza
> uymuştur. Kılavuzun kritik kuralları: kutu yemeği sıkı saracak şekilde
> çizilir (tabak değil), ekmek/su/çatal gibi yemek olmayan nesneler
> etiketlenmez, garnitürler ana yemeğin kutusuna dahil edilir ve pirinç
> pilavı ile bulgur pilavı renk ölçütüyle ayırt edilir (beyaz/krem → pilav,
> altın sarısı/pütürlü → bulgur). Kalite kontrolü için iki etiketleyicinin
> aynı 20 fotoğrafı bağımsız etiketleyip karşılaştırdığı bir tutarlılık testi
> uygulanmıştır.
>
> Etiketleme sürecinde platformun AI ön-etiketleme özelliği yalnızca
> hızlandırıcı olarak kullanılmış, **üretilen her kutu elle incelenip
> onaylanmış veya düzeltilmiştir.** Çözümün kendisi dil modeli tabanlı
> değildir; öğrenme tamamen etiketli görüntüler üzerinde denetimli olarak
> yapılmıştır.

**§5.2 Model mimarisi ve seçim gerekçesi**

> Sınıf şeması, 3 üst kategori (ana yemek, tatlı, yardımcı yemek) × 3 alt sınıf
> ve 5 adet "diğer" sınıfı olmak üzere **14 düz sınıftan** oluşmaktadır.
> Hiyerarşi ayrı bir başlık olarak modellenmemiş, sınıf isminin önekine
> kodlanmıştır (`ana_yemek_et_doner`, `yardimci_yemek_bulgur` gibi); üst
> kategori çıkarım anında önekten okunmaktadır. Bunun nedeni YOLO'nun kutu
> başına tek sınıf etiketi üretmesidir. "Diğer" sınıfları, modelin tepsideki
> her yemeğe en az kategori düzeyinde karşılık verebilmesi ve "tanınamadı"
> davranışının ölçülebilmesi için gereklidir.
>
> Mimari olarak tek aşamalı YOLO ailesi seçilmiştir. Gerekçeler: (i) tek
> aşamalı tespit, iki aşamalı mimarilere kıyasla daha hızlı ve uygulama
> tarafında daha basittir; (ii) YOLO olgun ve iyi belgelenmiş olup
> ONNX/TFLite'a export edilebilmektedir, bu da ileride cihaz-üstü çalışmaya
> geçişi mümkün kılar. Değerlendirilip elenen alternatifler: iki aşamalı
> tespitçiler (proje takviminde riskli), RT-DETR (daha fazla veri gerektirir)
> ve YOLO26 (çok yeni, belgelenmesi ve araç desteği olgunlaşmamış).
>
> Tek bir mimariye baştan karar vermek yerine **iki mimari × iki veri seti
> sürümü = dört model** eğitilmiş ve karşılaştırılmıştır: YOLO11m ve YOLOv8m,
> her biri ham ve arttırılmış veri setiyle. Boyut olarak **`m` (medium)**
> kullanılmıştır; `n`/`s` boyutları bu veri büyüklüğünde yeterli kapasiteye
> sahip değilken, `m`'nin aşırı öğrenme riski çevrimdışı veri çoğaltma ve
> güçlü çevrimiçi augmentasyon ile dengelenmiştir. Modeller EVREN platformunda
> tek GPU ile eğitilmiştir; dördünden üçü COCO üzerinde ön-eğitilmiş ağırlıktan
> (`yolo11m.pt` / `yolov8m.pt`) başlatılmış, `yolo11m_ham` koşusu ise daha önce
> eğitilmiş bir ağırlıktan (`finetune_base.pt`) devam etmiştir (bkz. §6.3).
> Çevrimdışı veri çoğaltma **Roboflow** üzerinde yapılmış, arttırılmış sürümle
> eğitim yeniden koşulmuştur (bkz. §4).
>
> **Eğitim yapılandırması** (`MODEL_SKORLARI.md` → "Eğitim ayarları"
> tablosundan birebir alınmıştır):
>
> | | YOLO11m koşuları | YOLOv8m koşuları |
> |---|---|---|
> | Epoch (planlanan) | 300 | 100 |
> | Patience (erken durma) | 100 | 50 |
> | Görüntü boyutu | 640 × 640 | 640 × 640 |
> | Batch | 428 (otomatik) | 436 (otomatik) |
> | Optimizer | AdamW | auto (SGD) |
> | Başlangıç LR / son LR oranı | 0,002 / 0,001 | 0,002 / 0,01 |
> | Kosinüs LR | açık | kapalı |
> | Warmup epoch | 5 | 3 |
> | Weight decay | 0,001 | 0,0005 |
> | Çevrimiçi augmentasyon | mosaic 1,0 · mixup 0,15 · copy-paste 0,1 · döndürme ±10° · shear 2 · dikey çevirme 0,1 | **kapalı** (mosaic/mixup/döndürme = 0) |
> | Ortak augmentasyon | HSV (0,015/0,7/0,4) · ölçek 0,5 · öteleme 0,1 · yatay çevirme 0,5 · erasing 0,4 | aynı |
> | Parametre sayısı | 20,06 M | 23,23 M |
> | Ağırlık dosyası boyutu | ~40,6 MB | ~46,8 MB |
>
> ⚠️ **Dürüstçe yazılacak sınırlılık:** İki mimarinin çevrimiçi augmentasyon
> ayarları aynı değildir (YOLO11m koşularında mosaic/mixup açık, YOLOv8m
> koşularında kapalı) ve epoch sayıları farklıdır (300 / 100). Bu nedenle
> YOLO11m ile YOLOv8m arasındaki fark **saf bir mimari karşılaştırması
> değildir**; aradaki farkın ne kadarının mimariden, ne kadarının eğitim
> yapılandırmasından geldiği bu deney tasarımıyla ayrıştırılamaz. Buna karşın
> *ham ↔ arttırılmış* karşılaştırması her mimari içinde aynı ayarlarla
> yapıldığı için anlamlıdır.

**§5.2b Model seçimi — dört model nasıl karşılaştırıldı (yeni bölüm)**

> Dört modelin hangisinin mobil uygulamaya entegre edileceği iki aşamalı bir
> değerlendirmeyle belirlenmiştir.
>
> **(1) Nicel değerlendirme.** Modellerin eğitim sonu doğrulama metrikleri
> ağırlık dosyalarının içindeki eğitim kaydından okunmuş
> (`modelleri_karsilastir.py`), ardından tüm modeller **aynı test kümesinde**
> yeniden ölçülmüştür. Aynı kümede ölçüm şarttır: her eğitim koşusu kendi
> doğrulama kümesini kullandığı için eğitim sonu değerleri birebir
> kıyaslanamaz.
>
> **(2) Nitel saha testi.** Modeller mobil uygulama üzerinden tek tek
> denenmiştir. Sunucudaki aktif model `python model_sec.py <model_adı>`
> komutuyla değiştirilir; mobil uygulamada hiçbir değişiklik gerekmez, telefon
> her zaman o an aktif olan modelle analiz yapar. Aynı tepsi fotoğraflarıyla
> her model denenip tanıma sonuçları, kararsız kalma sıklığı ve yanıt süresi
> kaydedilmiştir (`MODEL_SKORLARI.md` §3 tablosu).
>
> Seçim ölçütü yalnızca mAP değil, **alerjen güvenliği** açısından anlamlı
> olan davranıştır: tepsideki bir yemeği hiç tespit etmemek (düşük recall),
> yanlış tespit etmekten daha tehlikelidir çünkü verilmeyen bir uyarı
> kullanıcıya hiç ulaşmaz. Bu nedenle eşit mAP değerlerinde **recall'u yüksek**
> model tercih edilmiştir.
>
> Seçilen model: **[DOLDURULACAK: model adı]** — gerekçe:
> [DOLDURULACAK: sayısal skor + saha gözlemi].

**§5.3 Belirsizlik mantığı (projenin güvenlik omurgası)**

> Yanlış alerjen bilgisi vermek, bilgi vermemekten daha tehlikelidir. Bu nedenle
> sistem, modelin güven skorunu ham olarak kullanmak yerine üç eşik üzerinden
> karar vermektedir:
>
> - **τ1** — alt sınıf güven eşiği: altında kalırsa yemek adı söylenmez.
> - **τ2** — kategori güven eşiği: üstündeyse en az üst kategori bildirilir.
> - **δ** — top-1 ve top-2 skorları arasındaki fark: bu değerden küçükse iki
>   aday yemek birlikte gösterilir.
>
> Bu eşiklerin ürettiği dört davranış:
>
> | Durum | Koşul | Kullanıcıya gösterilen |
> |---|---|---|
> | `tanindi` | Alt sınıf güveni yüksek | Yemek adı + içerik + alerjen |
> | `kararsiz` | top-1 − top-2 < δ | "Pilav veya bulgur olabilir" + **ikisinin de** alerjeni |
> | `kategori_belirsiz` | Alt sınıf < τ1, kategori > τ2 | "Çorba — yemek tanınamadı", **alerjen üretilmez** |
> | `taninamadi` | Hiçbiri | "Tanınamadı, personele danışınız" |
>
> Kodda şu an kullanılan başlangıç değerleri τ1 = 0,60, τ2 = 0,30 ve
> δ = 0,15'tir. Nihai değerler **doğrulama kümesi üzerinde taranarak**
> seçilmiş, tarama eğrisi §6'da verilmiştir [DOLDURULACAK: τ1=__, τ2=__, δ=__].
> `kararsiz` durumunda iki yemeğin alerjenlerinin **birleşimi** gösterilir;
> bu, belirsizliği kullanıcı aleyhine değil lehine çözmek anlamına gelir.

**§5.4 Reçete eşleştirme ve alerjen türetme (projenin özgün katkısı)**

> **Alerjen bilgisi görüntüden tespit edilmemektedir.** Bir yemeğin içinde süt
> olup olmadığı fotoğraftan güvenilir biçimde anlaşılamaz. Bunun yerine iki
> aşamalı bir yapı kurulmuştur: model yemeği tanır, sistem tanınan yemeği
> reçete veritabanıyla eşleştirir ve alerjeni **malzeme listesinden türetir.**
>
> Veritabanı üç dosyadan oluşur: `alerjen_gruplari.json` (TGK Ek-1'in 14 grubu,
> sabit), `icerik_alerjen.json` (yaklaşık 90 malzemenin alerjen grubu
> eşleştirmesi) ve `yemekler.json` (9 yemek için malzeme listesi ve her yemek
> için en az 2 reçete kaynağı). Türetme `alerjen_hesapla.py` tarafından
> yapılır ve her alerjen, kendisini **tetikleyen malzemeyi** taşır; çıktı
> "Süt (tereyağı nedeniyle)" biçimindedir. Böylece uyarının nereden geldiği
> kullanıcı için şeffaftır ve kesin bir iddia değil reçeteye dayalı bir
> çıkarım olduğu anlaşılır.
>
> **Üç katmanlı sunum.** Alerjen bilgisi tek bir liste olarak değil, kaynağına
> ve kesinliğine göre üç katmanda sunulur:
>
> | Katman | Renk | Tanım | Dayanak |
> |---|---|---|---|
> | Kesin alerjen | Kırmızı | TGK Ek-1'in 14 grubundan, reçeteden türetilen | Yasal (TGK) |
> | Olası alerjen | Turuncu | Hazırlama biçimine bağlı, koşullu | Reçete varyasyonu |
> | Bilgilendirme | Mavi | TGK 14 dışı, bilimsel olarak bilinen duyarlılık | WHO/IUIS, Japonya listesi |
>
> Bu ayrımın gerekçesi §7.1'de tartışılmıştır. Sistem **hiçbir koşulda "alerjen
> içermez" ifadesi kullanmaz**; çıktı her zaman "bu bilgi reçeteden
> türetilmiştir" uyarısı ve personele danışma yönlendirmesiyle birlikte verilir.
> `tanindi` ve `kararsiz` dışındaki durumlarda alerjen listesi boş döner.

**§5.5 Mobil uygulama ve sunucu mimarisi**

> İstemci Flutter ile geliştirilmiştir; kullanıcı kamera veya galeriden fotoğraf
> seçer, uygulama görüntüyü `multipart/form-data` olarak FastAPI sunucusunun
> `/analiz` uç noktasına gönderir ve dönen JSON'u dört duruma göre renkli
> kartlar hâlinde gösterir. İstemci-sunucu arasındaki JSON sözleşmesi
> `API_SOZLESMESI.md` dosyasında sabitlenmiş; böylece mobil ve model tarafı
> birbirini beklemeden geliştirilebilmiştir.
>
> Çıkarımın cihaz üzerinde (TFLite) değil yerel bir sunucuda yapılması bilinçli
> bir karardır: TFLite tarafında kutu ayıklama ve NMS'in elle yazılması proje
> takvimi içinde riskliydi. İnternet bağımlılığı riski, demo sırasında telefonun
> mobil erişim noktası (hotspot) açılıp dizüstü bilgisayarın bu ağa bağlanması
> ve uygulamanın yerel IP adresine istek atmasıyla ortadan kaldırılmıştır;
> kampüs ağına ihtiyaç duyulmaz.

### §6 Deneysel Sonuçlar

**§6.1 Dört modelin karşılaştırması — eğitim sonu değerleri (ELDE)**

Aşağıdaki tablo `MODEL_SKORLARI.md`'den gelir; rakamlar ağırlık dosyalarının
içindeki eğitim kaydından **otomatik** okunmuştur (elle yazılmadı).

| Model | Mimari | Veri | Epoch | mAP50 | mAP50-95 | Precision | Recall |
|---|---|---|---|---|---|---|---|
| `yolo11m_arttırılmıs` | YOLO11m | arttırılmış | 300 | 0,9091 | **0,6559** | 0,9727 | 0,8956 |
| `yolov8m_arttırılmıs` | YOLOv8m | arttırılmış | 100 | 0,9069 | 0,6537 | **0,9771** | **0,8989** |
| `yolo11m_ham` | YOLO11m | ham | 104 / 300 (erken durdu) | 0,9083 | 0,6281 | 0,8926 | 0,8943 |
| `yolov8m_ham` | YOLOv8m | ham | 100 | 0,9082 | 0,6178 | 0,9736 | 0,8917 |

> ⚠️ Bu değerler her modelin **kendi doğrulama kümesinde** ölçülmüştür; dört
> koşu dört ayrı `data.yaml` kullandığı için tablo birebir kıyas değildir.
> Rapora giren nihai tablo, dört modelin **aynı test kümesinde** ölçüldüğü
> tablo olmalıdır:
> `python modelleri_karsilastir.py --veri <data.yaml> --kume test --md MODEL_SKORLARI.md`

**§6.2 Tablodan okunan üç bulgu (rapora yorum olarak yazılacak)**

> **(a) Veri çoğaltma kutu konumunu iyileştirdi, sınıf tanımayı değiştirmedi.**
> Her iki mimaride de arttırılmış veriyle eğitilen model, ham veriyle eğitilene
> göre mAP50-95'te belirgin biçimde daha iyidir (YOLO11m: 0,6281 → 0,6559,
> +0,028; YOLOv8m: 0,6178 → 0,6537, +0,036). Buna karşın mAP50 değerleri
> neredeyse hiç değişmemiştir (0,907–0,909 bandı). mAP50 gevşek bir örtüşme
> ölçütü (IoU ≥ 0,50), mAP50-95 ise kutunun konumunu da cezalandırır.
> Dolayısıyla veri çoğaltma modelin *yemeği bulma* yeteneğini değil,
> *kutuyu tam yerine oturtma* yeteneğini geliştirmiştir. Bu, tepside yan yana
> duran tabakların ayrımı için doğrudan değerlidir.
>
> **(b) İki mimari arasındaki fark küçük.** YOLO11m ve YOLOv8m en iyi
> koşularında mAP50-95'te yalnızca 0,002 fark vermektedir (0,6559 / 0,6537) —
> ölçüm gürültüsü mertebesinde. Mimari seçimi bu problemde belirleyici
> olmamıştır; belirleyici olan **veri**dir. Ayrıca YOLOv8m bu sonuca 100
> epoch ve çevrimiçi augmentasyon olmadan ulaşmıştır, yani daha ucuz bir
> eğitimle benzer başarıya erişilmiştir.
>
> **(c) Precision yüksek, recall daha düşük.** Modeller tespit ettikleri
> yemeklerde isabetlidir (precision 0,89–0,98) ancak tepsideki yemeklerin
> yaklaşık %10'unu kaçırmaktadır (recall 0,89–0,90). Alerjen bildirimi
> açısından kritik olan taraf budur: kaçırılan bir yemek, **verilmeyen bir
> uyarı** anlamına gelir. Bu nedenle model seçiminde recall'a ağırlık verilmiş
> ve sistem tasarımında "tanınamayan yemek" durumu kullanıcıyı personele
> yönlendirecek biçimde ele alınmıştır (§5.3).

**§6.3 Öğrenme eğrileri (ELDE)**

> Epoch bazlı eğriler `modeller/egriler/<model>.csv` dosyalarındadır
> (kolonlar: `epoch`, `train/box_loss`, `train/cls_loss`, `train/dfl_loss`,
> `metrics/precision(B)`, `metrics/recall(B)`, `metrics/mAP50(B)`,
> `metrics/mAP50-95(B)`). Rapora bu CSV'lerden çizilen grafik girecek.
>
> - `yolo11m_arttırılmıs`: 300 epoch'un tamamını koşmuş, en iyi değere
>   ≈270. epoch'ta ulaşmış → eğitim süresi veriye uygun, erken kesilmemiş.
> - `yolov8m_*`: 100 epoch'un sonunda hâlâ en iyi noktada → **doyuma
>   ulaşılmamış olabilir**; daha uzun eğitimle iyileşme ihtimali var. Bu bir
>   sınırlılık olarak yazılmalı.
> - `yolo11m_ham`: ilk doğrulamada (≈1. epoch) zirve yapmış, 104. epoch'ta
>   patience dolduğu için erken durmuş; eğitim boyunca iyileşme olmamıştır.
>   Bu koşu COCO ağırlığından değil, daha önce eğitilmiş bir ağırlıktan
>   (`finetune_base.pt`) devam ettiği için başlangıçta zaten yüksek
>   seviyededir — raporda bu koşuyu "sıfırdan 104 epoch eğitildi" diye
>   anlatmak **yanlış** olur; "önceki bir eğitimden devam edildi" denmelidir.
>
> Not: EVREN doğrulamayı her epoch'ta değil YOLO11m koşularında **5**,
> YOLOv8m koşularında **10** epoch'ta bir yapmıştır; bu yüzden "en iyi epoch"
> numarası ±aralık kadar yaklaşıktır.

**§6.4 Hâlâ ölçülecekler**

| Ne | Komut | Durum |
|---|---|---|
| Dört modelin aynı test kümesindeki skorları | `modelleri_karsilastir.py --veri <data.yaml> --kume test` | ⬜ |
| Sınıf bazlı Precision/Recall/mAP tablosu | aynı komut (otomatik üretir) | ⬜ |
| Karışıklık matrisi (pilav↔bulgur, kadayıf↔baklava) | ultralytics `val` çıktısı (`confusion_matrix.png`) | ⬜ |
| Üst kategori / alt sınıf doğruluğu (hedef ≥%85 / ≥%75) | test kümesi değerlendirmesi | ⬜ |
| τ1/τ2/δ eşik tarama eğrisi | `esik_tarama.py` | ⬜ |
| Mobil saha testi tablosu | `MODEL_SKORLARI.md` §3 (elle) | ⬜ |
| Başarılı **ve başarısız** örnek görseller | seçilen modelle çıkarım + ekran görüntüsü | ⬜ |

> Başarısız örnekleri saklamayın, koyun ve yorumlayın — hoca bunu arar.
> Özellikle pilav↔bulgur karışması varsa bu projenin motivasyon slaytıyla
> birebir bağlanır: "işte tam bu yüzden eşik mantığı ve kararsız durumu var."

### §7 Sonuçlar ve Yorumlanması

> **Güçlü yönler.** Çalışmanın sonucu izole bir model değil, fotoğraf
> çekiminden kullanıcı ekranına kadar uçtan uca çalışan bir sistemdir. Alerjen
> bilgisinin görüntüden değil reçeteden türetilmesi ve her uyarının tetikleyen
> malzemeyi taşıması, sistemi güvenli ve şeffaf kılmaktadır. `servis_id` bazlı
> küme ayrımı sayesinde raporlanan doğruluk, aynı tepsinin hem eğitim hem test
> kümesinde bulunmasından kaynaklanan yapay şişmeden arındırılmıştır
> **[bu cümle yalnızca küme ayrımı `servis_id` bazında yapıldıysa geçerlidir;
> Roboflow'un rastgele split'i kullanıldıysa bu cümle SİLİNİP §4'teki
> sınırlılık metni yazılmalıdır]**. Üç
> katmanlı alerjen sunumu, yasal listenin bütünlüğünü korurken bilimsel
> duyarlılıkları da kullanıcıya iletmektedir.
>
> **Zayıf yönler.** Yenmiş tabaklarda tespit başarısı düşmektedir; sınıf
> dağılımı dengesizdir (özellikle puding); cihaz çeşitliliği sınırlıdır; veri
> tek bir yemekhaneden gelmektedir. Reçete veritabanı 9 yemeği kapsamakta olup
> yemekhane menüsünün tamamını temsil etmemektedir.
>
> **Gelecek çalışmalar.** Veri setinin büyütülmesi ve sınıf sayısının
> artırılması; modelin TFLite'a export edilerek cihaz-üstü çalıştırılması
> (sunucu bağımlılığının kaldırılması); bilgilendirme katmanının WHO/IUIS
> veritabanı temelinde genişletilmesi; yemekhane menü sistemiyle entegrasyon
> yoluyla reçete veritabanının günlük otomatik güncellenmesi.

**§7.1 Alerjen kapsamı — kavramsal sınırlılık (tartışmanın en güçlü yeri)**

> Sistem yalnızca TGK Ek-1'de bildirimi **yasal olarak zorunlu** olan 14
> alerjen grubunu kapsar. Bu, "alerjenik protein" ile "düzenlenmiş alerjen"
> kavramlarının ayrılmasını gerektirir.
>
> Baklagillerin (fasulye, bezelye, nohut, mercimek) başlıca depo proteinleri
> vicilin (7S) ve legumin (11S) globülinleridir; ortak fasulyede baskın olan
> phaseolin bu ailededir. Bu proteinler ısıya nispeten dayanıklı olduğundan
> pişmiş baklagil de duyarlı kişilerde reaksiyon oluşturabilir ve baklagil
> alerjisi ile çapraz reaktivite klinik olarak bilinmektedir. Buna karşın
> ortak fasulye ve bezelye TGK'nın 14 zorunlu grubunda **yer almaz**;
> baklagillerden yalnızca yer fıstığı, soya ve acı bakla düzenlenmiştir.
>
> Düzenleyici listelerin kapsamı karşılaştırıldığında TGK 14 (AB ile uyumlu)
> en geniş zorunlu listedir; ABD'nin listesi daha dardır; Japonya'nın
> genişletilmiş listesi sığır eti, soya ve çeşitli meyveleri eklemekle birlikte
> ortak fasulye ve bezelyeyi yine içermez. Baklagil/phaseolin duyarlılığı
> yalnızca WHO/IUIS gibi bilimsel alerjen veritabanlarında kataloglanmıştır.
>
> Bu nedenle sistem taze fasulye ve bezelye için yasal bir **alerjen** uyarısı
> üretmez; ancak "alerjen içermez" güvencesi de vermez. Bunun yerine bu
> yemekler için mavi **bilgilendirme** katmanında baklagil duyarlılığı notu
> gösterilir ve kullanıcı personele yönlendirilir. Benzer şekilde dana eti
> içeren yemeklerde sığır eti (alfa-gal) duyarlılığı bilgilendirme olarak
> verilir. Bu üç katmanlı tasarım, yasal listenin bütünlüğünü bozmadan
> bilimsel derinliği kullanıcıya iletme yolu olarak bu çalışmanın özgün
> katkısıdır.

### §8 Kaynakça

Hazır liste §6'da. Kural: internet kaynaklarında **URL + erişim tarihi
zorunlu.** Reçete kaynakları (9 yemek × 2 = 18 kayıt) `yemekler.json`'dan
birebir aktarılır.

---

## 3. METRİKLERİ DOLDURMA REHBERİ — hangi sayı nereden çıkar

| İhtiyaç | Komut / kaynak | Gider |
|---|---|---|
| **4 modelin skorları + eğitim ayarları** | `python modelleri_karsilastir.py --md MODEL_SKORLARI.md` | §5.2, §6, Slayt 7, 10 |
| Aynı test kümesinde adil kıyas | `python modelleri_karsilastir.py --veri <data.yaml> --kume test` | §6, Slayt 10 |
| Öğrenme (epoch) eğrisi grafiği | `modeller/egriler/<model>.csv` | §6, Slayt 10 |
| Modeli mobilde denemek için değiştirme | `python model_sec.py <model_adı>` | §5.2b saha testi |
| Seçilen modeli kalıcı yapmak | `python model_sec.py <model_adı> --kalici` | demo |
| Fotoğraf sayısı (ham + arttırılmış ayrı ayrı) | EVREN veri seti / `python 01_veri_hazirlik.py` → `manifest.csv` | §4, Slayt 4 |
| Sınıf dağılımı + grafik | `manifest.csv`'den sınıf sayımı | §4 tablo, Slayt 4 |
| Bağımsız servis sayısı | `manifest.csv`'deki tekil `servis_id` sayısı | §4 |
| Küme boyutları (train/val/test) | `python 01_veri_hazirlik.py --disa-aktar` | §4, §5.1 |
| Üst kategori / alt sınıf doğruluğu | Eğitim sonrası test kümesi değerlendirmesi | §1, §6, Slayt 10 |
| Precision / Recall / F1, karışıklık matrisi | ultralytics `val` çıktıları | §6, Slayt 10 |
| τ1/τ2/δ eğrisi + seçilen eşik | `python esik_tarama.py` | §5.3, §6, Slayt 8 |
| Alerjen tablosu (9 yemek) | `python alerjen_hesapla.py` | §5.4, Slayt 9 |
| Yazılım doğruluk kanıtı | `python -m pytest -q` → **23/23 geçiyor** (6 Ara teyitli) | §5, Slayt 13 |
| Örnek görsel çıktılar | Eğitilmiş modelle çıkarım + ekran görüntüsü | §6, Slayt 10, 12 |

> **Metrik gelmezse ne yapılır?** Artık dört eğitilmiş model elde (6 Aralık),
> yani §6 boş kalmayacak. Ortak test kümesinde ölçüm yapılamazsa §6.1'deki
> eğitim sonu tablosu **"her model kendi doğrulama kümesinde"** notuyla
> verilir; bu notu düşmeden tabloyu koymak yanıltıcı olur. Uydurma rakam
> yazmak, eksik metrik yazmaktan çok daha ağır bir ihlaldir.

---

## 4. SUNUM — SLAYT SLAYT KONUŞMA NOTLARI

**Dağılım önerisi** (herkes konuşmak zorunda):
Bilge → 1-3 · Nazenin → 4-5 · Büşra → 6-7, 11-12 · Esma → 8-10, 13-14.
Prova: **6 Aralık, baştan sona, süre tutarak.**

| # | Slayt | Ne söyleyeceksin (özet) | Hazır olunacak "neden" |
|---|---|---|---|
| 1 | Kapak | Proje adı, ekip, ders, hoca | — |
| 2 | Problem & Motivasyon | "Alerjen bildirimi 2020'den beri yasal zorunluluk; TGK Ek-1, 14 grup; okul ve kantinler dahil. Çölyak veya süt alerjisi olan öğrenci için tepsideki içeriği bilmek hayati." | *Neden bu problem?* Zorunluluk var, otomasyon yok |
| 3 | Gerçek dünya örneği | "Tepside pilav ve bulgur neredeyse aynı görünür. Pilav glutensiz, bulgur glutenli. Projenin varlık sebebi tek örnekte." | *Neden bu örnek?* Benzer çift + net alerjen farkı |
| 4 | Veri Seti | "Kendi verimiz: İSZÜ yemekhanesi, gerçek servis, 4 kişi ~2 hafta, [N] fotoğraf. Hazır veri seti kullanmadık. Veriyi iki sürümde kullandık: ham ve çevrimdışı arttırılmış." + dağılım grafiği | *Neden kendi verimiz?* Ders kuralı + gerçek servis koşulları. *Neden iki sürüm?* Çoğaltmanın işe yarayıp yaramadığını ölçmek |
| 5 | Sınıf yapısı | "3 üst kategori × 3 alt sınıf + 5 diğer = 14 sınıf. Hiyerarşi sınıf isminin önekinde." | *Neden "diğer"?* Her yemeğe kategori atanabilsin + "tanınamadı" ölçülebilsin. *Neden düz 14 sınıf?* YOLO kutu başına tek sınıf verir |
| 6 | Pipeline | Akış diyagramı: foto → tespit → kategori+alt sınıf → eşik → reçete eşleştirme → alerjen türetme → ekran | Her kutu için bir cümle gerekçe |
| 7 | **Model: 4 modeli karşılaştırdık** | "Tek mimariye baştan karar vermedik: YOLO11m ve YOLOv8m × ham/arttırılmış veri = 4 model eğittik. En iyi mAP50-95: YOLO11m + arttırılmış veri (0,656). İkisi arasındaki fark 0,002 — mimari değil VERİ belirleyici oldu. Eledik: iki aşamalı, RT-DETR, YOLO26." + karşılaştırma tablosu | *Neden 4 model?* Veri çoğaltmanın etkisini ölçmek. *Neden `m`?* Çoğaltılmış veri `m` kapasitesini taşıyor. *Neden YOLO?* Olgunluk + TFLite yolu |
| 8 | Belirsizlik mantığı | "τ1/τ2/δ. Model emin değilse zorla sınıf atamıyoruz → 'tanınamadı, personele danışın'. Kararsızsa iki yemeği birlikte gösteriyoruz." + eşik eğrisi | *Neden reddediyoruz?* Yanlış alerjen vermek bilgi vermemekten tehlikeli |
| 9 | **Reçete & Alerjen (özgün kısım)** | "Alerjen görüntüden DEĞİL reçeteden türetilir. TGK 14 temel. 3 katman: kesin / olası / bilgilendirme. 'Alerjen içermez' asla demiyoruz. Her uyarı tetikleyen malzemeyi gösteriyor: 'Süt (tereyağı nedeniyle)'." + **canlı `alerjen_hesapla.py` demosu** | *Neden görüntüden değil?* Fotoğraftan süt görülmez. *Neden 3 katman?* Yasal liste temiz kalsın, bilim de iletilsin |
| 10 | Deneysel Sonuçlar | 4 model tablosu + öğrenme eğrisi, P/R/F1, karışıklık matrisi (pilav↔bulgur), eşik eğrisi, başarılı + başarısız örnekler. **Vurgu:** "Veri çoğaltma mAP50'yi değiştirmedi ama mAP50-95'i +0,03 artırdı → kutuyu daha doğru yerleştiriyor." | *Neden bu hata oldu?* Her başarısız örnek için bir yorum. *Precision yüksek recall düşük, sorun mu?* Evet — kaçırılan yemek = verilmeyen uyarı |
| 11 | Mobil mimari | "Flutter + laptopta FastAPI. Cihazda TFLite'ta NMS elle yazmak takvimde riskliydi. Demo günü hotspot: telefon ağ açar, laptop bağlanır, uygulama yerel IP'ye gider — kampüs wifi gerekmez." | *Neden sunucu tarafı?* Risk yönetimi, bilinçli ödünç |
| 12 | **DEMO** | Yemekhanede çekilmiş **yeni** bir tepsi fotoğrafı → kamera → analiz → kategori, yemek, içerik, 3 katmanlı renkli alerjen | Yedek: önceden çekilmiş video + 2-3 hazır foto |
| 13 | Sonuç & Gelecek | Güçlü: uçtan uca sistem, güvenli/şeffaf alerjen sunumu, `servis_id` ile dürüst değerlendirme, 3 katmanlı özgün model, 19/19 test. Zayıf: yenmiş tabak, sınıf dengesizliği, cihaz çeşitliliği. Gelecek: daha çok veri, cihaz-üstü TFLite | *Ne öğrendiniz?* "Regüle alerjen" ≠ "alerjenik protein"; veri sızıntısını `servis_id` ile önleme; eşik mantığının değeri |
| 14 | Teşekkür / Sorular | Herkes en az bir bölüm anlatmış olmalı | — |

---

## 5. SORU-CEVAP HAZIRLIĞI — hoca bunları soracak

> Hoca her adımda "bunu neden yaptınız?" diye soruyor ve **tüm grup** cevap
> vermek zorunda. Herkes bu listeyi okusun; kendi slaytının dışındakileri de.

**Model / yöntem**

1. *Neden sınıflandırma değil nesne tespiti?* → Bir tepside birden fazla yemek
   var; her birinin yerini ve sınıfını ayrı ayrı bulmamız gerekiyor.
2. *Neden tek aşamalı (YOLO), iki aşamalı değil?* → Hız ve uygulama
   basitliği; proje takvimi içinde iki aşamalı mimariyi doğru kurup eğitmek riskli.
3. *Neden `m` boyutu?* → `n`/`s` bu veri büyüklüğünde yeterli kapasiteye
   sahip değil. `m`'nin ezberleme riskini çevrimdışı veri çoğaltma ve (YOLO11m
   koşularında) güçlü çevrimiçi augmentasyonla dengeledik. `l`/`x` boyutları
   mobil demo için gereksiz ağır olurdu (40 MB yerine 100 MB+).
3b. *Neden tek model değil dört model eğittiniz?* → İki soruyu ayrı ayrı
   ölçmek için: (i) mimari farkı var mı (YOLO11m vs YOLOv8m), (ii) veri
   çoğaltma işe yarıyor mu (ham vs arttırılmış). Sonuç: mimari farkı
   0,002 (ihmal edilebilir), veri çoğaltma farkı +0,03 (anlamlı). Yani
   **belirleyici olan veriydi.**
3c. *YOLO11 ile YOLOv8 karşılaştırmanız adil mi?* → **Tam olarak değil, ve
   bunu raporda yazdık.** YOLO11m koşularında mosaic/mixup açıktı ve 300 epoch
   koştu; YOLOv8m koşularında augmentasyon kapalıydı ve 100 epoch koştu.
   Dolayısıyla mimari etkisi augmentasyon ve epoch etkisinden ayrışmıyor.
   Ham↔arttırılmış karşılaştırması ise her mimari içinde aynı ayarlarla
   yapıldığı için geçerli.
3d. *mAP50 ile mAP50-95 farkı nedir, neden ikincisine bakıyorsunuz?* → mAP50,
   kutunun gerçek kutuyla %50 örtüşmesini yeterli sayar (gevşek). mAP50-95,
   %50'den %95'e 10 eşiğin ortalamasıdır; kutunun konumunu da cezalandırır.
   Dört modelin mAP50'si neredeyse aynı (0,907–0,909) olduğu için ayırt edici
   ölçüt mAP50-95 oldu (0,618–0,656).
3e. *Precision 0,97 ama recall 0,89 — bu iyi mi kötü mü?* → Bizim problemde
   recall daha kritik. Precision "tespit ettiğimin kaçı doğru", recall
   "tepsidekilerin kaçını yakaladım". Yakalanmayan yemek = hiç verilmeyen
   alerjen uyarısı. Bu yüzden eşit mAP'te yüksek recall'lu modeli seçiyoruz ve
   tanınmayan yemekte kullanıcıyı personele yönlendiriyoruz.
3f. *Modellerden biri 104. epoch'ta durmuş, neden?* → `yolo11m_ham` koşusu
   patience (100) dolduğu için erken durdu: ilk doğrulamadan sonra hiç
   iyileşme olmadı. Nedeni bu koşunun COCO ağırlığından değil, daha önce
   eğitilmiş bir ağırlıktan devam etmesi — model o veriyi zaten öğrenmişti.
   Bu yüzden onu "sıfırdan eğitildi" diye sunmuyoruz.
4. *Neden 14 düz sınıf, hiyerarşik model değil?* → YOLO kutu başına tek sınıf
   üretiyor; hiyerarşiyi sınıf isminin önekine kodlayıp kategoriyi çıkarım
   anında okuyoruz. Daha az karmaşıklık, aynı sonuç.
5. *"Diğer" sınıfları olmasa ne olurdu?* → Model menüdeki her yemeği 9
   sınıftan birine zorla atardı. "Diğer"ler sayesinde model
   "bu benim bildiğim bir şey değil" diyebiliyor ve bunu ölçebiliyoruz.

**Veri**

6. *Neden hazır veri seti kullanmadınız?* → Ders kuralı; ayrıca Food-101 gibi
   setler bizim yemekhanemizin tabak düzenini, ışığını ve menüsünü yansıtmıyor.
7. *Veri sızıntısını nasıl engellediniz?* → Aynı tepsinin farklı açılardan
   fotoğrafları bağımsız örnek değil. dhash ile `servis_id` atadık, küme
   ayrımını fotoğraf değil **servis** bazında yaptık. Aksi halde doğruluk
   yapay şişerdi.
7b. *Veriyi nasıl arttırdınız?* → **Roboflow** üzerinde çevrimdışı veri
   çoğaltma uyguladık ve arttırılmış sürümle eğitimi yeniden koştuk. Uygulanan
   dönüşümler [DOLDURULACAK: Roboflow sürüm ekranından]. Ayrıca YOLO11m
   koşularında eğitim anında (çevrimiçi) mosaic/mixup/döndürme de açıktı.
   Çoğaltmanın etkisini ölçtük: mAP50 değişmedi, mAP50-95 ~+0,03 arttı.
7c. *Çoğaltılmış görüntüler test kümesine karıştı mı?* → Roboflow
   augmentasyonu varsayılan olarak yalnızca eğitim kümesine uygular; doğrulama
   ve test özgün fotoğraflardan oluşur. [TEYİT: Roboflow sürüm ekranından
   kontrol edildi.] Karışmış olsaydı metrikler iyimser olurdu ve bunu
   sınırlılık olarak yazmamız gerekirdi.
7d. *Küme ayrımını kim yaptı, `servis_id`'ye saygı duyuldu mu?* →
   [TEYİT EDİLECEK — kritik]. `01_veri_hazirlik.py` ayrımı `servis_id` bazında
   yapıyor; ancak bölme Roboflow'un rastgele split'iyle yapıldıysa aynı
   tepsinin fotoğrafları farklı kümelere düşebilir ve doğruluk yapay şişer.
   Cevap "rastgele" ise dürüst yol: bunu sınırlılık olarak söylemek ya da test
   kümesini `servis_id`'ye göre yeniden ayırıp metriği orada ölçmek.
8. *Etiketleyiciler arası tutarlılığı nasıl sağladınız?* → Yazılı kılavuz +
   iki kişinin aynı 20 fotoğrafı bağımsız etiketleyip karşılaştırdığı test;
   fark çıkan her durum kurala dönüştürüldü.
9. *AI ön-etiketleme kullandınız mı?* → Evet, **sadece hızlandırıcı olarak** ve
   her kutuyu elle onayladık. Raporda da böyle yazdık. Çözümün kendisi dil
   modeli tabanlı değil.

**Alerjen (en çok soru buradan gelir)**

10. *Alerjeni görüntüden mi buluyorsunuz?* → **Hayır.** Fotoğraftan bir yemeğin
    içinde süt olup olmadığı güvenilir biçimde anlaşılmaz. Model yemeği tanır,
    biz tanınan yemeği reçeteyle eşleştirip alerjeni malzemeden türetiriz.
11. *Yemek yanlış tanınırsa alerjen de yanlış olmaz mı?* → Riski üç yolla
    yönetiyoruz: (i) eşik altındaysa yemek adı söylenmiyor ve alerjen
    üretilmiyor, (ii) kararsızsa iki yemeğin alerjenlerinin birleşimi
    gösteriliyor, (iii) her çıktı "reçeteden türetilmiştir + personele
    danışınız" uyarısıyla veriliyor.
12. *Neden "alerjen içermez" demiyorsunuz?* → Böyle bir güvence tıbbi iddiadır;
    çapraz bulaşma, reçete değişikliği ve ölçüm hatası ihtimalini
    dışlayamayız. Verebileceğimiz en dürüst çıktı, türetilmiş bilgi + yönlendirme.
13. *Fasulye ve bezelye baklagil, neden alerjen uyarısı yok?* → "Alerjenik
    protein" ile "yasal olarak bildirimi zorunlu alerjen" farklı. Baklagil depo
    proteinleri (vicilin/legumin, fasulyede phaseolin) duyarlılık yapabilir ama
    TGK'nın 14 zorunlu grubunda baklagillerden yalnızca yer fıstığı, soya ve
    acı bakla var. Bu yüzden yasal alerjen demiyoruz, **mavi bilgilendirme**
    katmanında gösteriyoruz.
14. *Neden üç katman, tek liste değil?* → Tek listede birleştirsek yasal
    listenin sınırı bulanıklaşır ve her şey aynı aciliyetle görünür. Üç katman
    yasal zorunluluğu (kırmızı), hazırlamaya bağlı koşulu (turuncu) ve bilimsel
    bilgiyi (mavi) ayrı tutuyor.
15. *Reçete bilgisi nereden?* → Her yemek için en az 2 bağımsız reçete kaynağı
    (URL + erişim tarihi `yemekler.json`'da kayıtlı) ve yemekhane versiyonunun
    teyidi. İki kaynak arasında alerjen farkı varsa güvenlik için
    **birleşim** alınıyor (ör. ev yapımı baklava hamurunda yumurta ve yoğurt var).

**Mimari / mühendislik**

16. *Neden cihazda değil sunucuda çalışıyor?* → TFLite tarafında kutu ayıklama
    ve NMS'i elle yazmak takvimde riskliydi. Bilinçli bir ödünç; gelecek
    çalışma olarak cihaz-üstü export planlı.
17. *İnternet yoksa demo nasıl çalışacak?* → Telefon hotspot açar, laptop
    bağlanır, uygulama laptopun yerel IP'sine istek atar. Kampüs ağı gerekmez.
18. *Yazılımın doğru çalıştığını nasıl biliyoruz?* → 19 otomatik test var ve
    hepsi geçiyor; kritik davranışları kilitliyorlar: bulgur→glüten,
    pilav→glutensiz, baklava→4 alerjen, "diğer"→alerjen yok, belirsiz
    durumda alerjen listesi boş, kararsızda alternatif geliyor.

---

## 6. KAYNAKÇA — HAZIR LİSTE

### Mevzuat ve kurumsal kaynaklar

- Türk Gıda Kodeksi Gıda Etiketleme ve Tüketicileri Bilgilendirme Yönetmeliği,
  **Resmî Gazete**, 26.01.2017, Sayı 29960 (mükerrer). Ek-1: Alerjen madde ve
  ürünler listesi (14 grup). Toplu tüketim yerlerinde bildirim zorunluluğu:
  1 Ocak 2020. [URL + erişim tarihi eklenecek]
- **WHO/IUIS Allergen Nomenclature Sub-Committee**, Allergen Nomenclature
  veritabanı, allergen.org. [erişim tarihi eklenecek]
- Japonya genişletilmiş alerjen listesi (önerilen kalemler; sığır eti dahil) —
  Tüketici İşleri Ajansı. [künye + erişim tarihi eklenecek]

### Akademik kaynaklar (≥5 şartını karşılar)

1. Bossard, L., Guillaumin, M., & Van Gool, L. (2014). *Food-101 – Mining
   Discriminative Components with Random Forests.* European Conference on
   Computer Vision (ECCV).
2. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). *You Only Look
   Once: Unified, Real-Time Object Detection.* IEEE Conference on Computer
   Vision and Pattern Recognition (CVPR).
3. Jocher, G., Qiu, J., ve diğerleri. *Ultralytics YOLO11* (2024). Yazılım ve
   teknik dokümantasyon, Ultralytics.
4. Kawano, Y., & Yanai, K. (2014). *Automatic Expansion of a Food Image Dataset
   Leveraging Existing Categories with Domain Adaptation.* ECCV Workshops
   (UEC-FOOD veri seti).
5. Myers, A., Johnston, N., Rathod, V., ve diğerleri (2015). *Im2Calories:
   Towards an Automated Mobile Vision Food Diary.* IEEE International
   Conference on Computer Vision (ICCV).
6. Min, W., Jiang, S., Liu, L., Rui, Y., & Jain, R. (2019). *A Survey on Food
   Computing.* ACM Computing Surveys, 52(5).

> ⚠️ **Teslim öncesi zorunlu:** Her akademik kaynağın sayfa aralığını ve
> DOI'sini yayının kendisinden teyit edin. Yukarıdaki künyeler başlangıç
> listesidir; eksik alanlar doldurulmadan teslim edilmemeli. Künye ezberden
> yazılmaz.

### Reçete kaynakları (9 yemek × 2 kaynak, tümü nefisyemektarifleri.com, erişim 28.11.2026)

`yemekler.json` içinde başlık + URL + erişim tarihi olarak kayıtlı. Rapora
aktarılacak liste:

| Yemek | Kaynak 1 | Kaynak 2 |
|---|---|---|
| Puding (Çikolatalı) | Çikolatalı Puding Tarifi (videolu) | Ev Yapımı Çikolatalı Puding (videolu) |
| Kadayıf (Cevizli Tel) | Tel Tel Çıtır Çıtır Şerbetli Kadayıf Tatlısı | Kadayıf Tatlısı (Klasik, Cevizli) |
| Baklava | Cevizli Baklava Tarifi | Cevizli Baklava |
| Pirinç Pilavı | Tereyağlı Pirinç Pilavı (Tane Tane) | Ölçüsü Şaşmaz Tereyağlı Pirinç Pilavı |
| Makarna (Salçalı) | Demleme Usulü Salçalı Makarna | Şipşak Naneli Salçalı Makarna (videolu) |
| Bulgur Pilavı | Bulgur Pilavı Tarifi (videolu) | Tam Ölçülü Salçalı Bulgur Pilavı |
| Taze Fasulye (Zeytinyağlı) | Zeytinyağlı Patatesli Taze Fasulye Tarifi | Patatesli Taze Fasulye Yemeği |
| Et Döner | Ev Yapımı Yumuşacık Et Döner | Et Döner (Et Dürüm) |
| Bezelye (Etli) | Etli Bezelye Yemeği (Patatesli Havuçlu) | Etli Bezelye Tarifi (videolu) |

> Tam URL'ler `veritabani/yemekler.json` içinde. Kaynakçaya dökmek için:
> `python kaynakca_dok.py` (bkz. §10)

---

## 7. RAPORA GİRECEK ALERJEN TABLOSU (koddan doğrulandı, 4 Aralık 2026)

`python alerjen_hesapla.py` çıktısıyla birebir aynı. Rapor §5.4 ve Slayt 9'a girer.

| Yemek | 🔴 Kesin alerjen (tetikleyen malzeme) | 🟠 Olası | 🔵 Bilgilendirme |
|---|---|---|---|
| Puding (Çikolatalı) | Süt (süt), Glüten (un), Yumurta (yumurta) | — | — |
| Kadayıf (Cevizli) | Glüten (kadayıf), Süt (tereyağı), Sert kabuklu (ceviz) | — | — |
| Baklava | Glüten (yufka, un), Yumurta (yumurta), Süt (yoğurt, tereyağı), Sert kabuklu (ceviz) | — | — |
| Pirinç Pilavı | Süt (tereyağı) — **glutensiz** | — | — |
| Makarna (Salçalı) | Glüten (makarna), Süt (tereyağı) | — | — |
| Bulgur Pilavı | Glüten (bulgur), Süt (tereyağı) | — | — |
| Taze Fasulye (Zeytinyağlı) | — | — | Baklagil (taze fasulye) |
| Et Döner | Süt (tereyağı) | Soya — hazır/paketli dönerse | Sığır eti (dana eti) |
| Bezelye (Etli) | — | — | Baklagil (bezelye), Sığır eti (dana eti) |

**Sunumda vurgulanacak desenler:**

- Pilav (glutensiz) ↔ Bulgur (glutenli): görsel olarak benzer, alerjen farkı net.
- Tatlılar en riskli grup; baklava 4 ayrı alerjen taşıyor.
- Süt 6/9 yemekte var ve hepsinde kaynak **tereyağı** — yemekhane teyidiyle geldi.
- Ana yemekler TGK alerjeni taşımıyor, ama "güvenlidir" **denmiyor** — bilgilendirme
  katmanı ve personele yönlendirme devrede.
- Et Döner, üç katmanın hepsinin aktif olduğu örnek: kesin süt / olası soya /
  bilgi sığır eti. Demo için en gösterişli yemek.

---

## 8. TESLİM KONTROL LİSTESİ

### Rapor (PDF, Moodle "Rapor_Teslimi")

- [ ] 8 zorunlu bölümün hepsi var (Özet, Giriş, Literatür, Veri Seti, Yöntem, Sonuçlar, Yorum, Kaynakça)
- [ ] ≥5 akademik kaynak, tam künyeyle
- [ ] Tüm internet kaynaklarında URL + erişim tarihi
- [ ] Hiçbir `[DOLDURULACAK]` kalmadı (veya ölçülemediyse **gerekçesi yazılı**)
- [ ] Sınıf dağılım tablosu/grafiği var
- [ ] Karışıklık matrisi + eşik eğrisi var
- [ ] **Başarısız** örnek görseller ve yorumları var
- [ ] Sınırlılıklar bölümü dürüst ve ayrıntılı
- [ ] Hedef metriklerle (≥%85 / ≥%75) karşılaştırma yapılmış
- [ ] Metin grubun kendi cümleleriyle yazılmış (md.2)
- [ ] PDF'e çevrildi, görseller bozulmadı

### Sunum

- [ ] 12-15 slayt
- [ ] Her üye hangi slaytı anlattığını biliyor
- [ ] Baştan sona prova yapıldı, süre tutuldu
- [ ] §5'teki soruların cevapları herkes tarafından okundu
- [ ] Her slaytta "neden" cevabı hazır

### Demo (6 Aralık'ta prova!)

- [ ] Laptop + telefon hotspot bağlantısı çalışıyor
- [ ] `mobil/lib/api.dart` içindeki IP güncel (`ipconfig | Select-String IPv4`)
- [ ] Sunucu `--host 0.0.0.0` ile açık
- [ ] Seçilen model `modeller/` içinde ve aktif (`python model_sec.py` ile
      kontrol; `/saglik` → `"gercek_model": true` dönüyor)
- [ ] Seçim kalıcı yazıldı (`python model_sec.py <model> --kalici` →
      `modeller/aktif.txt`), sunucu kapanıp açılsa da aynı model geliyor
- [ ] Yemekhanede çekilmiş **yeni** tepsi fotoğrafı hazır (md.4)
- [ ] Yedek: önceden çekilmiş demo videosu + 2-3 hazır fotoğraf
- [ ] Telefon şarjı, laptop şarjı, kablo

### Arşiv

- [ ] Kod, etiketler ve reçete veritabanı düzenli arşivlendi
- [ ] Repo **PRIVATE** kalıyor (sunum bitene kadar açık yayın yasak — md.6).
      4 Aralık 2026'da doğrulandı: repo private.

---

## 9. AÇIK SORULAR — cevap gelince buraya yaz

| # | Soru | Kime | Neden kritik | Cevap |
|---|---|---|---|---|
| 1 | EVREN eğitilen ağırlığı indirtiyor mu? | Büşra → platform | İndirmezse `egitim_colab.py` yedeğine geçilir | ✅ **EVET** — 6 Ara'da 4 ağırlık indirildi, `modeller/` klasöründe, sunucuda çalıştığı doğrulandı |
| 2 | Teslim 7 mi 8 Aralık mı? | Hoca | PDF'te çelişki var; 7'ye çalışılıyor | ⬜ |
| 3 | Sunum 8-9 mu 15-16 Aralık mı? | Hoca | Prova takvimi buna bağlı | ⬜ |
| 4 | Ham ve arttırılmış veri setlerinin sayıları kaç? (toplam görüntü, servis, train/val/test, kutu sayısı) | Büşra → EVREN veri seti | Rapor §4 tablosu, §1 Özet ve Slayt 4 bu sayılara bağlı; eski "1366 vs 1431" geçersiz | ⬜ **ÖNCELİKLİ** |
| 4b | Arttırma (augmentasyon) çevrimdışı olarak hangi dönüşümlerle yapıldı? Test kümesine de uygulandı mı? | Büşra | §4'e yazılacak; test kümesine uygulandıysa sınırlılık olarak belirtilmeli | ⬜ |
| 4c | `yolo11m_ham` koşusunun başlangıç ağırlığı (`finetune_base.pt`) hangi eğitimden geldi? | Büşra → EVREN | §6.3'te "önceki eğitimden devam" olarak anlatılıyor; hangi eğitim olduğu yazılmalı | ⬜ |
| 4d | Dört modelden hangisi seçildi? | mobil saha testi | §5.2b, §6, Slayt 7 | ⬜ |
| 5 | **Küme ayrımı (train/valid/test) `servis_id`'ye saygı duyuyor mu, yoksa Roboflow'un rastgele split'i mi kullanıldı?** | Büşra → Roboflow sürüm ekranı | Rastgele ayırdıysa aynı tepsi hem eğitimde hem testte olabilir → md.9 ihlali, doğruluk yapay şişer, §4 ve §7'deki `servis_id` iddiası yanlış olur | ⬜ **EN KRİTİK** |
| 5b | Roboflow augmentasyonu yalnızca eğitim kümesine mi uygulandı? | Büşra → Roboflow | Test kümesine de uygulandıysa metrikler iyimser; sınırlılık olarak yazılmalı | ⬜ |
| 6 | Bezelye yemekhanede etli mi servis ediliyor? | Esma → yemekhane | Sığır eti bilgilendirme katmanını etkiler | ⬜ |

---

## 10. YARDIMCI KOMUTLAR

```bash
# Alerjen tablosunu üret (rapor §5.4 + Slayt 9)
python alerjen_hesapla.py

# Yazılımın doğru çalıştığını kanıtla (rapor §5 + Slayt 13)
python -m pytest -q

# Kaynakçayı reçete veritabanından dök (rapor §8)
python kaynakca_dok.py

# Model skorlarını ve eğitim ayarlarını üret (rapor §5.2 + §6 + Slayt 7/10)
python modelleri_karsilastir.py --md MODEL_SKORLARI.md --json modeller/skorlar.json

# Dört modeli AYNI test kümesinde ölç (rapora giren nihai tablo)
python modelleri_karsilastir.py --veri <data.yaml> --kume test --md MODEL_SKORLARI.md

# Hangi modeller var, hangisi aktif?
python model_sec.py

# Mobilde denemek için aktif modeli değiştir (mobil uygulama değişmez)
python model_sec.py yolo11m_arttırılmıs

# Kazanan modeli kalıcı yap (sunucu açılışta bunu yükler)
python model_sec.py <kazanan> --kalici

# Veri seti sayılarını üret (rapor §4 + Slayt 4)
python 01_veri_hazirlik.py
python 01_veri_hazirlik.py --disa-aktar

# Eşik taraması, eğitim sonrası (rapor §5.3, §6 + Slayt 8)
python esik_tarama.py

# Sunucuyu demo için başlat
uvicorn sunucu.main:app --host 0.0.0.0 --port 8000
```
