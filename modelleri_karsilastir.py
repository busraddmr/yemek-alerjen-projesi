# -*- coding: utf-8 -*-
"""
modelleri_karsilastir.py — `modeller/` klasöründeki TÜM .pt ağırlıklarını okur,
eğitim bilgilerini ve skorlarını çıkarır, karşılaştırma tablosu üretir.

Neden: EVREN/HPC/Colab'de birden çok model eğitildi. Hangisini mobilde
kullanacağımıza karar vermek için (a) eğitimde ölçülen skorlar (b) bizim
test kümemizdeki skorlar yan yana gerekiyor. Rapor §6 tablosu da buradan çıkar.

Ne okur:
  1) .pt içindeki eğitim kaydı — ekstra dosya gerekmez:
       epoch sayısı, eğitim argümanları (imgsz, batch, lr0, augment...),
       eğitim sonu metrikleri (mAP50, mAP50-95, precision, recall),
       parametre sayısı, dosya boyutu, eğitim tarihi, ultralytics sürümü.
  2) .pt'nin yanındaki (varsa) `results.csv` / `args.yaml` — EVREN indirmesinde
     gelirse epoch eğrisi ve tam argüman listesi oradan tamamlanır.
  3) --veri data.yaml verilirse: KENDİ test kümemizde `model.val()` çalıştırır
     (gerçek, karşılaştırılabilir skor — rapora giren sayı budur).

Kullanım:
    python modelleri_karsilastir.py                      # sadece .pt içi bilgi
    python modelleri_karsilastir.py --veri veri/data.yaml --kume test
    python modelleri_karsilastir.py --md MODEL_SKORLARI.md --json modeller/skorlar.json

Not: YOLO .pt dosyaları PyTorch pickle'ıdır; yüklemek kod çalıştırır.
Yalnızca KENDİ eğittiğiniz (EVREN/Colab) ağırlıkları bu klasöre koyun.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):          # Windows konsolunda Türkçe
    sys.stdout.reconfigure(encoding="utf-8")

PROJE = Path(__file__).parent
MODELLER = PROJE / "modeller"

# Eğitim argümanlarından rapora girecek olanlar (sıra önemli)
ILGINC_ARG = ["model", "data", "epochs", "patience", "batch", "imgsz",
              "optimizer", "lr0", "lrf", "momentum", "weight_decay",
              "warmup_epochs", "cos_lr", "freeze", "seed", "device",
              "hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale",
              "shear", "perspective", "flipud", "fliplr", "mosaic", "mixup",
              "copy_paste", "erasing", "close_mosaic", "amp", "single_cls",
              "rect", "dropout"]

METRIK_ADLARI = {
    "metrics/precision(B)": "precision",
    "metrics/recall(B)": "recall",
    "metrics/mAP50(B)": "mAP50",
    "metrics/mAP50-95(B)": "mAP50_95",
    "fitness": "fitness",
}


def ckpt_oku(yol: Path) -> dict:
    """.pt içindeki eğitim kaydını okur (ultralytics'in kendi yükleyicisiyle)."""
    try:
        from ultralytics.nn.tasks import torch_safe_load
        ckpt, _ = torch_safe_load(str(yol))
    except Exception:
        import torch
        ckpt = torch.load(str(yol), map_location="cpu", weights_only=False)
    return ckpt if isinstance(ckpt, dict) else {}


def model_bilgisi(yol: Path) -> dict:
    """Bir .pt dosyasından çıkarılabilen her şeyi toplar."""
    b = {
        "ad": yol.stem,
        "dosya": (yol.relative_to(PROJE).as_posix()
                  if PROJE in yol.parents else yol.name),
        "boyut_mb": round(yol.stat().st_size / 1e6, 1),
        "hata": None,
    }
    try:
        ckpt = ckpt_oku(yol)
    except Exception as e:
        b["hata"] = f"okunamadı: {e}"
        return b

    b["egitim_tarihi"] = str(ckpt.get("date", "")) or None
    b["ultralytics_surum"] = ckpt.get("version")

    # epoch sayısı: ckpt["epoch"] eğitim BİTİNCE -1 olur (ultralytics ağırlığı
    # sıyırır). Gerçek sayı train_results eğrisinin uzunluğundan okunur.
    b["egri"] = _egri_oku(ckpt)
    b["kosulan_epoch"] = len(b["egri"]["epoch"]) if b["egri"] else None
    if ckpt.get("epoch") not in (None, -1):
        b["kosulan_epoch"] = ckpt["epoch"] + 1       # yarıda kalmış ağırlık
    b["bitti"] = ckpt.get("epoch") == -1

    # --- eğitim argümanları ------------------------------------------------
    arg = dict(ckpt.get("train_args") or {})
    yan_args = yol.parent / "args.yaml"
    if yan_args.exists():                      # EVREN indirmesi args.yaml verirse
        try:
            import yaml
            arg = {**yaml.safe_load(yan_args.read_text(encoding="utf-8")), **arg}
        except Exception:
            pass
    b["args"] = {k: arg[k] for k in ILGINC_ARG if k in arg}
    b["mimari"] = _mimari_adi(arg, ckpt)
    b["taban_agirlik"] = Path(str(arg.get("model") or "")).name or None
    b["planlanan_epoch"] = arg.get("epochs")
    b["erken_durdu"] = bool(
        b.get("kosulan_epoch") and arg.get("epochs")
        and b["kosulan_epoch"] < int(arg["epochs"]))

    # Eğrinin en iyi epoch'u (mAP50-95 tepe noktası) — raporda "kaçıncı epoch'ta
    # doyuma ulaştı" sorusunun cevabı.
    if b["egri"] and b["egri"].get("metrics/mAP50-95(B)"):
        seri = b["egri"]["metrics/mAP50-95(B)"]
        en_iyi = max(range(len(seri)), key=lambda i: seri[i])
        b["en_iyi_epoch"] = int(b["egri"]["epoch"][en_iyi])
        b["en_iyi_epoch_map"] = _yuvarla(seri[en_iyi])
        # EVREN her epoch'ta doğrulama yapmıyor; aynı değer N epoch tekrar eder.
        b["dogrulama_araligi"] = _dogrulama_araligi(seri)

    # --- eğitim sonu metrikleri (modelin KENDİ doğrulama kümesi) -----------
    mt = ckpt.get("train_metrics") or {}
    b["egitim_metrikleri"] = {ad: _yuvarla(mt[k]) for k, ad in METRIK_ADLARI.items() if k in mt}

    # --- sınıflar ----------------------------------------------------------
    try:
        m = ckpt.get("model")
        adlar = getattr(m, "names", None) or {}
        b["siniflar"] = [adlar[i] for i in sorted(adlar)] if adlar else []
        b["parametre_m"] = round(sum(p.numel() for p in m.parameters()) / 1e6, 2) if m else None
    except Exception:
        b["siniflar"], b["parametre_m"] = [], None

    # --- yanındaki results.csv (epoch eğrisi) ------------------------------
    b["results_csv"] = None
    for aday in (yol.parent / "results.csv", yol.parent.parent / "results.csv"):
        if aday.exists():
            b["results_csv"] = str(aday)
            b["egitim_suresi_dk"] = _son_epoch_suresi(aday)
            break
    return b


def _dogrulama_araligi(seri):
    """Doğrulama kaç epoch'ta bir yapılmış? (aynı metrik değerinin tekrar sayısı)

    Eğitim platformu her epoch'ta doğrulama yapmazsa metrik değeri aradaki
    epoch'larda SABİT kalır. En sık görülen blok uzunluğu = doğrulama aralığı.
    Bu yüzden "en iyi epoch" ±aralık kadar yaklaşıktır.
    """
    import itertools
    from collections import Counter
    bloklar = [len(list(g)) for _, g in itertools.groupby(round(x, 6) for x in seri)]
    if len(bloklar) < 3:
        return None
    sik = Counter(bloklar[1:-1]).most_common(1)[0][0]
    return sik if sik > 1 else None


def _egri_oku(ckpt: dict):
    """ckpt['train_results'] -> {kolon: [epoch başına değer]}.

    Ultralytics eğitim bitince epoch eğrisini ağırlığın İÇİNE yazar; results.csv
    indirilmese bile eğitim grafiği buradan çıkar (rapor §6).
    """
    tr = ckpt.get("train_results")
    if not isinstance(tr, dict) or not tr:
        return None
    try:
        return {k: [float(x) for x in v] for k, v in tr.items()
                if isinstance(v, (list, tuple)) and v}
    except (TypeError, ValueError):
        return None


# Mimari adı sayılmayacak genel dosya adları (ara/çıktı ağırlıkları)
_GENEL_AD = {"best", "last", "finetune_base", "model", "weights", "epoch"}


def _mimari_adi(arg: dict, ckpt: dict) -> str:
    """Mimariyi bulur: önce modelin kendi yaml'ı, sonra eğitim taban ağırlığı.

    Dikkat: train_args['model'] bazen 'finetune_base.pt' gibi genel bir ada
    işaret eder (EVREN'de bir modelden devam eğitimi yapıldığında). O durumda
    mimari modelin kendi yaml dosyasından okunur.
    """
    net = ckpt.get("model")

    # 1) modelin kendi yaml'ı: {'yaml_file': 'yolo11m.yaml', 'scale': 'm'}
    y = getattr(net, "yaml", None)
    if isinstance(y, dict):
        yf = Path(str(y.get("yaml_file") or "")).stem
        if yf and yf.lower() not in _GENEL_AD:
            ad = yf
            # 'yolo11' + scale 'm' -> 'yolo11m' (yaml bazen ölçeksiz gelir)
            if y.get("scale") and not ad.lower().endswith(str(y["scale"]).lower()):
                ad += str(y["scale"])
            return _bicimle(ad)

    # 2) eğitimin başladığı taban ağırlık: 'yolov8m.pt'
    taban = Path(str(arg.get("model") or "")).stem
    if taban and taban.lower() not in _GENEL_AD:
        return _bicimle(taban)

    # 3) son çare: katman adlarından/scale'den
    if isinstance(y, dict) and y.get("scale"):
        return f"? ({y['scale']})"
    return "?"


def _bicimle(ad: str) -> str:
    """'yolo11m' -> 'YOLO11m', 'yolov8m' -> 'YOLOv8m', 'rtdetr-l' -> 'RTDETR-l'."""
    a = ad.lower()
    if a.startswith("yolov"):
        return "YOLOv" + a[5:]
    if a.startswith("yolo"):
        return "YOLO" + a[4:]
    return ad.upper()


def _son_epoch_suresi(csv_yol: Path):
    """results.csv'nin son satırındaki kümülatif 'time' (sn) -> dakika."""
    try:
        satirlar = [s for s in csv_yol.read_text(encoding="utf-8").splitlines() if s.strip()]
        basliklar = [h.strip() for h in satirlar[0].split(",")]
        if "time" not in basliklar:
            return None
        i = basliklar.index("time")
        return round(float(satirlar[-1].split(",")[i]) / 60, 1)
    except Exception:
        return None


def _yuvarla(x, n=4):
    try:
        return round(float(x), n)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Kendi test kümemizde doğrulama
# ---------------------------------------------------------------------------

def dogrula(yol: Path, veri: str, kume: str, imgsz: int, cihaz: str) -> dict:
    """model.val() ile BİZİM kümemizde ölçüm. Rapora giren sayı budur."""
    from ultralytics import YOLO
    m = YOLO(str(yol))
    s = m.val(data=veri, split=kume, imgsz=imgsz, device=cihaz,
              verbose=False, plots=False)
    kutu = s.box
    sonuc = {
        "kume": kume,
        "mAP50": _yuvarla(kutu.map50),
        "mAP50_95": _yuvarla(kutu.map),
        "precision": _yuvarla(kutu.mp),
        "recall": _yuvarla(kutu.mr),
        "hiz_ms": {k: round(v, 1) for k, v in (s.speed or {}).items()},
        "sinif_bazli": {},
    }
    try:
        adlar = m.names
        for i, c in enumerate(kutu.ap_class_index):
            p, r, ap50, ap = kutu.class_result(i)
            sonuc["sinif_bazli"][adlar[int(c)]] = {
                "precision": _yuvarla(p), "recall": _yuvarla(r),
                "mAP50": _yuvarla(ap50), "mAP50_95": _yuvarla(ap),
            }
    except Exception as e:
        sonuc["sinif_bazli_hata"] = str(e)
    return sonuc


# ---------------------------------------------------------------------------
# Markdown üretimi
# ---------------------------------------------------------------------------

SABLON_BASLIK = """# Model Skorları ve Karşılaştırma

> **Otomatik üretilir:** `python modelleri_karsilastir.py --md MODEL_SKORLARI.md`
> Rakamlar `modeller/*.pt` dosyalarının içinden ve (verildiyse) kendi test
> kümemizdeki `model.val()` ölçümünden gelir. **Elle rakam yazılmaz.**
>
> Son üretim: {tarih} · Taranan klasör: `{klasor}` · Model sayısı: {n}
"""


def md_uret(modeller: list, veri=None, kume=None) -> str:
    p = [SABLON_BASLIK.format(tarih=datetime.now().strftime("%d.%m.%Y %H:%M"),
                              klasor="modeller/", n=len(modeller))]

    if modeller:
        p.extend(bulgular_bolumu(modeller))

    if not modeller:
        p.append("\n⚠️ `modeller/` klasöründe hiç `.pt` dosyası yok. "
                 "EVREN'den indirdiğin ağırlıkları bu klasöre kopyala ve scripti "
                 "yeniden çalıştır.\n")
        return "\n".join(p) + MOBIL_BOLUMU + KARAR_BOLUMU

    # --- 1) Karşılaştırma tablosu -----------------------------------------
    p.append("\n## 1. Karşılaştırma tablosu\n")
    olculdu = any(m.get("test") for m in modeller)

    # Modeller farklı veri setleriyle eğitildiyse eğitim metrikleri KIYASLANAMAZ.
    veri_yollari = {(m.get("args") or {}).get("data") for m in modeller}
    veri_yollari.discard(None)
    if len(veri_yollari) > 1 and not olculdu:
        p.append("> 🚨 **DİKKAT — bu tablodaki skorlar birebir kıyaslanamaz.**")
        p.append("> Modeller farklı `data.yaml` yollarıyla eğitilmiş; her modelin")
        p.append("> skoru KENDİ doğrulama kümesinde ölçülmüş. Veri seti değiştiyse")
        p.append("> (ham / arttırılmış) bu sayılar *farklı sınava girmiş iki")
        p.append("> öğrencinin notu* gibidir. Adil kıyas için hepsi AYNI test")
        p.append("> kümesinde ölçülmelidir:")
        p.append(">")
        p.append("> `python modelleri_karsilastir.py --veri <data.yaml> --kume test --md MODEL_SKORLARI.md`")
        p.append("")
    if olculdu:
        p.append(f"`model.val()` ile **{kume}** kümesinde ölçüldü · veri: `{veri}`\n")
        p.append("| Model | Mimari | Epoch | mAP50 | mAP50-95 | Precision | Recall | Çıkarım (ms) | Param (M) | Boyut (MB) |")
        p.append("|---|---|---|---|---|---|---|---|---|---|")
        for m in modeller:
            t = m.get("test") or {}
            p.append("| `{ad}` | {mim} | {ep} | {m50} | {m} | {pr} | {rc} | {hz} | {par} | {bo} |".format(
                ad=m["ad"], mim=m.get("mimari", "?"), ep=_epoch_metni(m),
                m50=_y(t.get("mAP50")), m=_y(t.get("mAP50_95")),
                pr=_y(t.get("precision")), rc=_y(t.get("recall")),
                hz=_g((t.get("hiz_ms") or {}).get("inference")),
                par=_g(m.get("parametre_m")), bo=_g(m.get("boyut_mb"))))
    else:
        p.append("> ⚠️ Kendi test kümemizde ölçüm YAPILMADI. Aşağıdaki skorlar "
                 "modellerin **eğitim sonu doğrulama** değerleridir — her model "
                 "KENDİ doğrulama kümesinde ölçülmüştür.")
        p.append("")
        p.append("| Model | Mimari | Epoch | mAP50 (eğitim) | mAP50-95 (eğitim) | Precision | Recall | Param (M) | Boyut (MB) |")
        p.append("|---|---|---|---|---|---|---|---|---|")
        for m in modeller:
            e = m.get("egitim_metrikleri") or {}
            p.append("| `{ad}` | {mim} | {ep} | {m50} | {m} | {pr} | {rc} | {par} | {bo} |".format(
                ad=m["ad"], mim=m.get("mimari", "?"), ep=_epoch_metni(m),
                m50=_y(e.get("mAP50")), m=_y(e.get("mAP50_95")),
                pr=_y(e.get("precision")), rc=_y(e.get("recall")),
                par=_g(m.get("parametre_m")), bo=_g(m.get("boyut_mb"))))

    # --- 2) En iyi model ---------------------------------------------------
    def skor(m):
        t = m.get("test") or m.get("egitim_metrikleri") or {}
        return t.get("mAP50_95") or t.get("mAP50") or -1

    en_iyi = max(modeller, key=skor)
    if skor(en_iyi) > 0:
        olcum = "test kümesi" if en_iyi.get("test") else "eğitim sonu doğrulama"
        p.append(f"\n**Sayısal olarak en iyi:** `{en_iyi['ad']}` "
                 f"(mAP50-95 = {_y(skor(en_iyi))}, {olcum}). "
                 "Nihai karar için §3 mobil saha testine bakılır.\n")

    # --- 2b) Ayar farkları (otomatik diff) ---------------------------------
    p.extend(ayar_diff_bolumu(modeller))

    # --- 3) Model detayları ------------------------------------------------
    p.append("\n## 2. Model detayları\n")
    for m in modeller:
        p.append(f"### `{m['ad']}`\n")
        if m.get("hata"):
            p.append(f"❌ {m['hata']}\n")
            continue
        p.append(f"- **Dosya:** `{m['dosya']}` ({m['boyut_mb']} MB)")
        p.append(f"- **Mimari:** {m.get('mimari','?')} · "
                 f"**Parametre:** {_g(m.get('parametre_m'))} M")
        p.append(f"- **Epoch:** {_epoch_metni(m)}"
                 + (" — ⚠️ **erken durdu** (patience doldu)" if m.get("erken_durdu") else "")
                 + (f" · **Eğitim süresi:** {m['egitim_suresi_dk']} dk"
                    if m.get("egitim_suresi_dk") else ""))
        if m.get("en_iyi_epoch") is not None:
            ar = m.get("dogrulama_araligi")
            p.append(f"- **En iyi epoch:** {'≈' if ar else ''}{m['en_iyi_epoch']} "
                     f"(mAP50-95 = {_y(m.get('en_iyi_epoch_map'))}) — "
                     "modelin doyuma ulaştığı nokta"
                     + (f" · doğrulama her **{ar} epoch**'ta yapıldığı için epoch "
                        f"numarası ±{ar} yaklaşıktır" if ar else ""))
        if m.get("taban_agirlik"):
            devam = m["taban_agirlik"].lower().split(".")[0] in _GENEL_AD
            p.append(f"- **Başlangıç ağırlığı:** `{m['taban_agirlik']}`"
                     + ("  ⚠️ COCO ön-eğitimi değil, **başka bir eğitimden devam** "
                        "edilmiş (bu modeli raporda 'devam eğitimi' diye anlatmak gerekir)"
                        if devam else " (COCO ön-eğitimli)"))
        if m.get("egitim_tarihi"):
            p.append(f"- **Eğitim tarihi:** {m['egitim_tarihi'][:19].replace('T', ' ')}"
                     + (f" · ultralytics {m['ultralytics_surum']}"
                        if m.get("ultralytics_surum") else ""))
        if (m.get("args") or {}).get("data"):
            p.append(f"- **Eğitim verisi (yol):** `{m['args']['data']}`")
        p.append(f"- **Sınıf sayısı:** {len(m.get('siniflar') or [])}")
        sin = m.get("siniflar") or []
        if sin:
            p.append(f"  - sıra (modelin kendi sırası): `{', '.join(sin)}`")

        e = m.get("egitim_metrikleri") or {}
        if e:
            p.append("- **Eğitim sonu metrikleri:** "
                     + " · ".join(f"{k}={_y(v)}" for k, v in e.items() if v is not None))

        a = m.get("args") or {}
        if a:
            p.append("- **Eğitim ayarları:**")
            p.append("")
            p.append("  | ayar | değer |")
            p.append("  |---|---|")
            for k, v in a.items():
                p.append(f"  | `{k}` | {v} |")
            p.append("")

        t = m.get("test")
        if t:
            p.append(f"- **Kendi {t['kume']} kümemizde ölçüm:** "
                     f"mAP50={_y(t.get('mAP50'))} · mAP50-95={_y(t.get('mAP50_95'))} · "
                     f"P={_y(t.get('precision'))} · R={_y(t.get('recall'))}")
            sb = t.get("sinif_bazli") or {}
            if sb:
                p.append("")
                p.append("  **Sınıf bazlı** (rapor §6 tablosu):")
                p.append("")
                p.append("  | sınıf | precision | recall | mAP50 | mAP50-95 |")
                p.append("  |---|---|---|---|---|")
                for ad, d in sorted(sb.items(), key=lambda x: -(x[1]["mAP50"] or 0)):
                    p.append(f"  | `{ad}` | {_y(d['precision'])} | {_y(d['recall'])} | "
                             f"{_y(d['mAP50'])} | {_y(d['mAP50_95'])} |")
                p.append("")
        p.append("")

    return "\n".join(p) + MOBIL_BOLUMU + KARAR_BOLUMU


# Çevrimiçi (eğitim anında) augmentasyon yapan ayarlar
AUG_AYARLARI = ["mosaic", "mixup", "copy_paste", "degrees", "shear",
                "perspective", "flipud", "translate", "scale", "erasing",
                "hsv_h", "hsv_s", "hsv_v", "fliplr"]


def bulgular_bolumu(modeller: list) -> list:
    """Checkpoint'lerden ÇIKAN, karar için kritik olguları madde madde yazar.

    Hepsi .pt içindeki kayıttan deterministik olarak türetilir; yorum değil
    olgu. Her madde raporda/sunumda hocaya verilecek cevabın kaynağıdır.
    """
    p = ["", "## 0. Otomatik bulgular — karar verirken bunlara dikkat", ""]
    bulgu = []

    # 1) Devam eğitimi mi, COCO ön-eğitiminden mi?
    devam = [m["ad"] for m in modeller
             if (m.get("taban_agirlik") or "").lower().split(".")[0] in _GENEL_AD]
    if devam:
        bulgu.append(
            "⚠️ **Devam eğitimi:** " + ", ".join(f"`{a}`" for a in devam) +
            " COCO ön-eğitimli ağırlıktan DEĞİL, daha önce eğitilmiş bir "
            "ağırlıktan (`finetune_base.pt`) devam etmiş. Bu modelin skorunu "
            "'sıfırdan eğitim' gibi sunmak yanlış olur; ayrıca daha önce aynı "
            "veriyi görmüş olabileceği için skoru iyimser çıkabilir.")

    # 2) Çevrimiçi augmentasyon açık mı?
    acik, kapali = [], []
    for m in modeller:
        a = m.get("args") or {}
        güçlü = any(_sayi(a.get(k)) for k in
                    ["mosaic", "mixup", "copy_paste", "degrees", "shear",
                     "perspective", "flipud"])
        (acik if güçlü else kapali).append(m["ad"])
    if acik and kapali:
        bulgu.append(
            "⚠️ **Augmentasyon ayarı eşit değil:** " +
            ", ".join(f"`{a}`" for a in acik) + " eğitim anında güçlü "
            "augmentasyon (mosaic/mixup/döndürme) kullanmış; " +
            ", ".join(f"`{a}`" for a in kapali) + " ise bunları KAPALI "
            "tutmuş. Dolayısıyla mimari (YOLO11 vs YOLOv8) karşılaştırması "
            "saf değil — aradaki fark mimariden mi augmentasyondan mı geldiği "
            "ayrışmıyor. Raporda bu sınırlılık yazılmalı.")
    elif kapali and not acik:
        bulgu.append(
            "📌 **Çevrimiçi augmentasyon kapalı** (mosaic/mixup/döndürme = 0). "
            "Augmentasyon varsa veri setinde (çevrimdışı) yapılmış demektir.")

    # 3) İlk doğrulamada zirve + erken durma
    for m in modeller:
        ar = m.get("dogrulama_araligi") or 1
        if (m.get("en_iyi_epoch") is not None
                and m["en_iyi_epoch"] <= 2 * ar and (m.get("kosulan_epoch") or 0) > 10):
            bulgu.append(
                f"🚨 **`{m['ad']}` İLK doğrulamada zirve yaptı** "
                f"(en iyi epoch ≈{m['en_iyi_epoch']}, koşulan "
                f"{m.get('kosulan_epoch')}). Yani eğitim boyunca HİÇ "
                "iyileşmedi — ya model bu veriyi zaten öğrenmişti (devam "
                "eğitimi) ya da öğrenme oranı/veri ile bir sorun var. "
                "Bu modeli 'şu kadar epoch eğittik' diye sunmak yanıltıcı olur.")

    # 4) Erken durma
    erken = [f"`{m['ad']}` ({m['kosulan_epoch']}/{m['planlanan_epoch']})"
             for m in modeller if m.get("erken_durdu")]
    if erken:
        bulgu.append("📌 **Erken durdu** (patience doldu, iyileşme kalmadı): "
                     + ", ".join(erken) + ".")

    # 5) Farklı veri seti
    yollar = {}
    for m in modeller:
        d = (m.get("args") or {}).get("data")
        if d:
            yollar.setdefault(d, []).append(m["ad"])
    if len(yollar) > 1:
        bulgu.append(
            f"🚨 **{len(yollar)} ayrı veri seti yolu** kullanılmış, yani her "
            "modelin eğitim-sonu skoru KENDİ doğrulama kümesinden. Tablodaki "
            "sayılar bu yüzden birebir kıyaslanamaz; nihai karar için hepsini "
            "aynı test kümesinde `--veri data.yaml` ile ölçmek gerekir.")

    # 6) Sınıf listesi tutarlılığı
    beklenen = set(_beklenen_siniflar())
    for m in modeller:
        sin = set(m.get("siniflar") or [])
        if sin and sin != beklenen:
            bulgu.append(
                f"🚨 **`{m['ad']}` sınıf listesi `siniflar.txt` ile aynı değil.** "
                f"Modelde olmayan: {sorted(beklenen - sin) or '—'}; fazladan: "
                f"{sorted(sin - beklenen) or '—'}. Alerjen eşleştirmesi sınıf "
                "adına bağlı; bu model yanlış yemek adı üretebilir.")

    # 7) Sınıf SIRASI farkı (sunucu her modelin kendi sırasını kullanır)
    siralar = {tuple(m.get("siniflar") or ()) for m in modeller}
    if len(siralar) > 1:
        bulgu.append(
            "📌 Modellerin sınıf **sırası** birbirinden farklı. Sunucu her "
            "modelin kendi `model.names` sırasını kullandığı için sorun değil; "
            "ama ağırlığı başka bir yerde elle kullanırken sıra karıştırılmamalı.")

    if not bulgu:
        bulgu.append("✅ Dikkat çeken bir tutarsızlık bulunmadı.")

    p += [f"{i}. {b}" for i, b in enumerate(bulgu, 1)]
    p.append("")
    return p


def _sayi(v):
    """Ayar değeri sıfırdan farklı bir sayı mı?"""
    try:
        return abs(float(v)) > 1e-9
    except (TypeError, ValueError):
        return False


def _beklenen_siniflar():
    try:
        with open(PROJE / "siniflar.txt", encoding="utf-8") as f:
            return [x.strip() for x in f if x.strip()]
    except OSError:
        return []


def ayar_diff_bolumu(modeller: list) -> list:
    """Modeller arasında FARKLI olan eğitim ayarlarını tablolar.

    "Bu iki model birbirinden neyle farklı?" sorusunun cevabı. Ortak ayarlar
    gizlenir; yalnızca farklılaşan satırlar gösterilir. Önemli: ayarlar aynı
    çıkıyorsa fark EĞİTİM AYARINDA değil VERİ SETİNDEDİR (örn. çevrimdışı
    çoğaltılmış/arttırılmış veri) — bu da ayrıca yazılır.
    """
    if len(modeller) < 2:
        return []
    anahtarlar = []
    for m in modeller:
        for k in (m.get("args") or {}):
            if k not in anahtarlar:
                anahtarlar.append(k)

    farkli = []
    for k in anahtarlar:
        degerler = [str((m.get("args") or {}).get(k, "—")) for m in modeller]
        if len(set(degerler)) > 1:
            farkli.append((k, degerler))

    p = ["", "## 1b. Modeller arası ayar farkları (otomatik)", ""]
    adlar = [m["ad"] for m in modeller]
    if not farkli:
        p.append("Tüm modellerin eğitim ayarları **birebir aynı**. Aralarındaki "
                 "fark eğitim ayarından değil **veri setinden** geliyor.")
        p.append("")
        return p

    # 'data' satırı her zaman farklıdır (EVREN her koşuya ayrı yol verir);
    # gerçek ayar farklarını ondan ayırmak için ayrı ele alınır.
    gercek = [(k, v) for k, v in farkli if k not in ("data", "model")]
    p.append("Yalnızca **farklılaşan** ayarlar listelenir (aynı olanlar gizlendi).")
    p.append("")
    p.append("| ayar | " + " | ".join(f"`{a}`" for a in adlar) + " |")
    p.append("|---" * (len(adlar) + 1) + "|")
    for k, degerler in farkli:
        p.append(f"| `{k}` | " + " | ".join(
            f"`{_kisalt(v)}`" for v in degerler) + " |")
    p.append("")

    if not gercek:
        p.append("> 📌 `data` ve `model` yolları dışında **hiçbir eğitim ayarı "
                 "farklı değil.** Yani modellerin arasındaki fark hiperparametre "
                 "değil **veri setidir** (çevrimdışı arttırılmış veri). Raporda "
                 "bunu böyle anlatmak gerekir: *aynı tarif, farklı veri.*")
        p.append("")
    return p


def _kisalt(v: str, n: int = 38) -> str:
    """Uzun yolları tabloyu bozmayacak şekilde kısaltır (sonu korunur)."""
    return v if len(v) <= n else "…" + v[-(n - 1):]


MOBIL_BOLUMU = """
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
"""

KARAR_BOLUMU = """
## 4. Karar

- **Seçilen model:** `[DOLDURULACAK]`
- **Gerekçe:** `[DOLDURULACAK — sayısal skor + mobil saha gözlemi]`
- **Sunumda kullanılacak ağırlık:** `modeller/[DOLDURULACAK].pt`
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
"""


def _epoch_metni(m: dict) -> str:
    """'300' / '104 / 300 ⏹' (erken durduysa planlanan da gösterilir)."""
    k, pl = m.get("kosulan_epoch"), m.get("planlanan_epoch")
    if k is None:
        return "—"
    if pl and m.get("erken_durdu"):
        return f"{k} / {pl} ⏹"
    return str(k)


def egri_dok(modeller: list, klasor: Path) -> list:
    """Her modelin epoch eğrisini CSV'ye yazar (rapor §6 grafiği için)."""
    klasor.mkdir(parents=True, exist_ok=True)
    yazilan = []
    for m in modeller:
        e = m.get("egri")
        if not e:
            continue
        kolonlar = list(e.keys())
        n = min(len(e[k]) for k in kolonlar)
        satirlar = [",".join(kolonlar)]
        for i in range(n):
            satirlar.append(",".join(f"{e[k][i]:.6g}" for k in kolonlar))
        yol = klasor / f"{m['ad']}.csv"
        yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
        yazilan.append(str(yol))
    return yazilan


def _y(x):
    return "—" if x is None else f"{x:.4f}".rstrip("0").rstrip(".")


def _g(x):
    return "—" if x in (None, "") else str(x)


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="modeller/*.pt karşılaştırma raporu")
    ap.add_argument("--klasor", default=str(MODELLER), help="ağırlık klasörü")
    ap.add_argument("--veri", help="data.yaml — verilirse kendi kümemizde val() çalışır")
    ap.add_argument("--kume", default="test", choices=["test", "val", "train"])
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--cihaz", default="cpu", help="cpu veya 0 (GPU)")
    ap.add_argument("--md", default="MODEL_SKORLARI.md", help="yazılacak markdown")
    ap.add_argument("--json", dest="json_yol", default=None, help="makine okunur çıktı")
    ap.add_argument("--egri-yok", dest="egri_yok", action="store_true",
                    help="epoch eğrisi CSV'lerini yazma")
    a = ap.parse_args()

    klasor = Path(a.klasor)
    dosyalar = sorted(klasor.rglob("*.pt")) if klasor.is_dir() else []
    eski = PROJE / "best.pt"
    if eski.exists() and eski not in dosyalar:
        dosyalar.append(eski)

    print(f"Klasör: {klasor}")
    print(f"Bulunan ağırlık: {len(dosyalar)}")
    if not dosyalar:
        print("⚠️  Hiç .pt yok. EVREN'den indirdiğin modelleri modeller/ içine koy.")

    modeller = []
    for yol in dosyalar:
        print(f"\n--- {yol.name} ---")
        b = model_bilgisi(yol)
        if b.get("hata"):
            print(f"  ❌ {b['hata']}")
        else:
            e = b.get("egitim_metrikleri") or {}
            print(f"  mimari={b.get('mimari')} epoch={_epoch_metni(b)} "
                  f"param={b.get('parametre_m')}M boyut={b['boyut_mb']}MB"
                  + (f" en_iyi_epoch={b['en_iyi_epoch']}" if b.get("en_iyi_epoch") is not None else ""))
            print(f"  eğitim metrikleri: {e or '(kayıtta yok)'}")
            print(f"  sınıf: {len(b.get('siniflar') or [])}")
            if a.veri:
                try:
                    print(f"  {a.kume} kümesinde doğrulanıyor...")
                    b["test"] = dogrula(yol, a.veri, a.kume, a.imgsz, a.cihaz)
                    t = b["test"]
                    print(f"  -> mAP50={t['mAP50']} mAP50-95={t['mAP50_95']} "
                          f"P={t['precision']} R={t['recall']}")
                except Exception as e2:
                    print(f"  ⚠️ doğrulama başarısız: {e2}")
                    b["test_hatasi"] = str(e2)
        modeller.append(b)

    if not a.egri_yok:
        yazilan = egri_dok(modeller, klasor / "egriler")
        if yazilan:
            print(f"\n✓ Epoch eğrileri yazıldı ({len(yazilan)} dosya): {klasor / 'egriler'}")

    md = md_uret(modeller, veri=a.veri, kume=a.kume)
    Path(a.md).write_text(md, encoding="utf-8")
    print(f"\n✓ Markdown yazıldı: {a.md}")

    if a.json_yol:
        # eğri JSON'u şişirir, CSV'ye ayrı yazıldı
        temiz = [{k: v for k, v in m.items() if k != "egri"} for m in modeller]
        Path(a.json_yol).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json_yol).write_text(
            json.dumps({"uretim": datetime.now().isoformat(timespec="seconds"),
                        "modeller": temiz}, ensure_ascii=False, indent=2),
            encoding="utf-8")
        print(f"✓ JSON yazıldı: {a.json_yol}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
