// Cihaz üzerinde YOLO çıkarımı — internet/sunucu GEREKMEZ.
//
// sunucu/model.py'deki YoloModel.tahmin + top2_esle'nin Dart karşılığıdır.
// Algoritma (letterbox ön-işleme, kutu çözme, sınıf-başına NMS) Python'daki
// best.onnx çıktısıyla ve ultralytics'in kendi predict() sonucuyla elle
// karşılaştırılıp doğrulandı (bkz. proje notları) — rakamlar birebir aynı
// olmasa da (farklı resize kütüphanesi) aynı 3 tespiti, çok yakın güvenle
// üretiyor.
import 'dart:typed_data';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter_onnxruntime/flutter_onnxruntime.dart';
import 'package:image/image.dart' as img;

/// Model dosyasındaki sınıf sırası (siniflar.txt DEĞİL — bkz. sunucu/model.py
/// üstteki uyarı: EVREN sınıfları alfabetik sıralar, model kendi sırasını
/// ağırlıktan taşır). Bu liste best.onnx'in eğitim sırasıyla BİREBİR aynı
/// olmalı; `python -c "from ultralytics import YOLO; print(YOLO('best.pt').names)"`
/// ile üretildi.
const List<String> cihazSiniflari = [
  'ana_yemek_bezelye', 'ana_yemek_diger', 'ana_yemek_et_doner',
  'ana_yemek_fasulye', 'corba_diger', 'tatli_baklava', 'tatli_diger',
  'tatli_kadayif', 'tatli_puding', 'yan_urun_diger', 'yardimci_yemek_bulgur',
  'yardimci_yemek_diger', 'yardimci_yemek_makarna', 'yardimci_yemek_pilav',
];

const int _girdiBoyu = 640;
const double _confEsigi = 0.25; // sunucu/model.py YoloModel.tahmin varsayılanı
const double _nmsIou = 0.7; // ultralytics predict() varsayılanı
const double _top2Iou = 0.5; // sunucu/model.py top2_esle varsayılanı

class HamTespit {
  final int sinifId;
  final double guven;
  final double guvenTop2;
  final int? top2SinifId;
  final (double x, double y, double g, double h) kutu; // normalize 0-1
  HamTespit(this.sinifId, this.guven, this.guvenTop2, this.top2SinifId, this.kutu);
}

class _Aday {
  final int sinifId;
  final double guven;
  double x1, y1, x2, y2; // orijinal görüntü piksel uzayında
  _Aday(this.sinifId, this.guven, this.x1, this.y1, this.x2, this.y2);
}

double _iou(_Aday a, _Aday b) {
  final ix1 = a.x1 > b.x1 ? a.x1 : b.x1;
  final iy1 = a.y1 > b.y1 ? a.y1 : b.y1;
  final ix2 = a.x2 < b.x2 ? a.x2 : b.x2;
  final iy2 = a.y2 < b.y2 ? a.y2 : b.y2;
  final inter = (ix2 - ix1).clamp(0, double.infinity) * (iy2 - iy1).clamp(0, double.infinity);
  if (inter <= 0) return 0.0;
  final alanA = (a.x2 - a.x1).clamp(0, double.infinity) * (a.y2 - a.y1).clamp(0, double.infinity);
  final alanB = (b.x2 - b.x1).clamp(0, double.infinity) * (b.y2 - b.y1).clamp(0, double.infinity);
  return inter / (alanA + alanB - inter);
}

/// Sınıf-başına (agnostic olmayan) NMS — ultralytics'in varsayılan davranışı.
/// Farklı sınıfların aynı yerdeki kutuları KORUNUR (top2_esle bunu kullanır).
List<_Aday> _nmsSinifBasina(List<_Aday> adaylar, double iouEsigi) {
  final gruplar = <int, List<_Aday>>{};
  for (final a in adaylar) {
    gruplar.putIfAbsent(a.sinifId, () => []).add(a);
  }
  final tutulan = <_Aday>[];
  for (final liste in gruplar.values) {
    liste.sort((a, b) => b.guven.compareTo(a.guven));
    final kullanilan = List<bool>.filled(liste.length, false);
    for (var i = 0; i < liste.length; i++) {
      if (kullanilan[i]) continue;
      tutulan.add(liste[i]);
      for (var j = i + 1; j < liste.length; j++) {
        if (kullanilan[j]) continue;
        if (_iou(liste[i], liste[j]) >= iouEsigi) kullanilan[j] = true;
      }
    }
  }
  return tutulan;
}

/// sunucu/model.py top2_esle'nin birebir karşılığı: en yüksek güvenden
/// başlayarak, AYNI YERDEKİ (IoU >= 0.5) farklı sınıf kutusunu top-2 sayar.
List<HamTespit> _top2Esle(List<_Aday> adaylar, int w, int h) {
  final siraliListe = [...adaylar]..sort((a, b) => b.guven.compareTo(a.guven));
  final kullanilan = List<bool>.filled(siraliListe.length, false);
  final sonuc = <HamTespit>[];
  for (var i = 0; i < siraliListe.length; i++) {
    if (kullanilan[i]) continue;
    kullanilan[i] = true;
    final t = siraliListe[i];
    int? top2Id;
    double top2Guven = 0.0;
    for (var j = 0; j < siraliListe.length; j++) {
      if (kullanilan[j] || siraliListe[j].sinifId == t.sinifId) continue;
      if (_iou(t, siraliListe[j]) >= _top2Iou) {
        top2Id = siraliListe[j].sinifId;
        top2Guven = siraliListe[j].guven;
        kullanilan[j] = true;
        break;
      }
    }
    sonuc.add(HamTespit(
      t.sinifId,
      t.guven,
      top2Guven,
      top2Id,
      (
        (t.x1 + t.x2) / 2 / w,
        (t.y1 + t.y2) / 2 / h,
        (t.x2 - t.x1) / w,
        (t.y2 - t.y1) / h,
      ),
    ));
  }
  return sonuc;
}

class CihazModeli {
  OrtSession? _oturum;
  bool get hazir => _oturum != null;

  Future<void> yukle() async {
    if (_oturum != null) return;
    final rt = OnnxRuntime();
    // WEB: createSessionFromAsset asset anahtarını doğrudan URL sayıyor, ama
    // Flutter web varlıkları gerçekte "assets/<anahtar>" altında sunar (ör.
    // assets/model/best.onnx -> http://.../assets/assets/model/best.onnx).
    // Diğer platformlarda (Android/iOS/masaüstü) dosya rootBundle'dan
    // doğru çıkarılıyor, oradaki standart yol kullanılır.
    _oturum = kIsWeb
        ? await rt.createSession('assets/assets/model/best.onnx')
        : await rt.createSessionFromAsset('assets/model/best.onnx');
  }

  /// Fotoğraf baytlarından ham tespit listesi üretir (normalize kutularla).
  Future<List<HamTespit>> tahmin(Uint8List baytlar) async {
    if (_oturum == null) await yukle();
    final orijinal = img.decodeImage(baytlar);
    if (orijinal == null) {
      throw Exception('Görüntü çözümlenemedi (bozuk veya desteklenmeyen format).');
    }
    final w = orijinal.width, h = orijinal.height;

    // --- letterbox: en/boy oranını koruyarak 640x640'a sığdır + gri doldur ---
    final oranW = _girdiBoyu / w, oranH = _girdiBoyu / h;
    final gercekOlcek = oranW < oranH ? oranW : oranH;
    final yeniW = (w * gercekOlcek).round();
    final yeniH = (h * gercekOlcek).round();
    final kucultulmus = img.copyResize(orijinal, width: yeniW, height: yeniH, interpolation: img.Interpolation.linear);
    final tuval = img.Image(width: _girdiBoyu, height: _girdiBoyu);
    img.fill(tuval, color: img.ColorRgb8(114, 114, 114));
    final padX = ((_girdiBoyu - yeniW) / 2).round();
    final padY = ((_girdiBoyu - yeniH) / 2).round();
    img.compositeImage(tuval, kucultulmus, dstX: padX, dstY: padY);

    // --- NCHW float32 tensöre çevir (RGB, 0-1 normalize) ---
    final girdi = Float32List(1 * 3 * _girdiBoyu * _girdiBoyu);
    const kanalBoyu = _girdiBoyu * _girdiBoyu;
    for (var y = 0; y < _girdiBoyu; y++) {
      for (var x = 0; x < _girdiBoyu; x++) {
        final p = tuval.getPixel(x, y);
        final idx = y * _girdiBoyu + x;
        girdi[idx] = p.r / 255.0;
        girdi[kanalBoyu + idx] = p.g / 255.0;
        girdi[2 * kanalBoyu + idx] = p.b / 255.0;
      }
    }

    final girdiDegeri = await OrtValue.fromList(girdi, [1, 3, _girdiBoyu, _girdiBoyu]);
    final girdiAdi = _oturum!.inputNames.first;
    final cikti = await _oturum!.run({girdiAdi: girdiDegeri});
    final ciktiDegeri = cikti.values.first;
    final duz = (await ciktiDegeri.asList()); // iç içe liste: [1][18][8400]
    await girdiDegeri.dispose();
    for (final v in cikti.values) {
      await v.dispose();
    }

    // Çıktı [1,18,8400] şeklinde iç içe liste olarak gelir.
    final List<dynamic> kanallar = (duz[0] as List);
    final int nKanal = kanallar.length; // 18 = 4 kutu + 14 sınıf
    final int nAnchor = (kanallar[0] as List).length; // 8400
    final int nSinif = nKanal - 4;

    List<double> satir(int k) => (kanallar[k] as List).map((e) => (e as num).toDouble()).toList();
    final cx = satir(0), cy = satir(1), ww = satir(2), hh = satir(3);
    final sinifSkorlari = List.generate(nSinif, (k) => satir(4 + k));

    final adaylar = <_Aday>[];
    for (var i = 0; i < nAnchor; i++) {
      var enIyiSinif = 0;
      var enIyiSkor = sinifSkorlari[0][i];
      for (var k = 1; k < nSinif; k++) {
        if (sinifSkorlari[k][i] > enIyiSkor) {
          enIyiSkor = sinifSkorlari[k][i];
          enIyiSinif = k;
        }
      }
      if (enIyiSkor < _confEsigi) continue;

      final bcx = cx[i], bcy = cy[i], bw = ww[i], bh = hh[i];
      var x1 = bcx - bw / 2, y1 = bcy - bh / 2, x2 = bcx + bw / 2, y2 = bcy + bh / 2;
      // letterbox'tan orijinal görüntü piksel uzayına geri çevir
      x1 = (x1 - padX) / gercekOlcek;
      x2 = (x2 - padX) / gercekOlcek;
      y1 = (y1 - padY) / gercekOlcek;
      y2 = (y2 - padY) / gercekOlcek;
      x1 = x1.clamp(0.0, w.toDouble());
      x2 = x2.clamp(0.0, w.toDouble());
      y1 = y1.clamp(0.0, h.toDouble());
      y2 = y2.clamp(0.0, h.toDouble());
      adaylar.add(_Aday(enIyiSinif, enIyiSkor, x1, y1, x2, y2));
    }

    final tutulan = _nmsSinifBasina(adaylar, _nmsIou);
    return _top2Esle(tutulan, w, h);
  }

  Future<void> kapat() async {
    await _oturum?.close();
    _oturum = null;
  }
}
