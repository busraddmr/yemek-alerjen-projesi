// Ekran 3 — Analiz sırasında tam ekran, koyu/sinematik tarama animasyonu.
// GERÇEK canlı kamera önizlemesi YOK (proje image_picker kullanıyor, native
// kamera uygulamasını açıyor) — bu ekran fotoğraf ÇEKİLDİKTEN SONRA, cihazda
// model çalışırken gösterilir. Animasyon gerçek işlemi GECİKTİRMEZ: model
// bitince otomatik olarak sonuç ekranına geçilir (bkz. ana_iskelet.dart).
import 'dart:typed_data';
import 'package:flutter/material.dart';
import '../api.dart';
import '../cihaz/cihaz_analiz.dart';
import '../tema.dart';

class TaramaAnimasyonEkrani extends StatefulWidget {
  final Uint8List foto;
  final double oran;
  final CihazMotoru motor;
  const TaramaAnimasyonEkrani(
      {super.key, required this.foto, required this.oran, required this.motor});

  @override
  State<TaramaAnimasyonEkrani> createState() => _TaramaAnimasyonEkraniState();
}

class _TaramaAnimasyonEkraniState extends State<TaramaAnimasyonEkrani>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c;
  String _durum = 'Yemekler analiz ediliyor...';

  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(seconds: 2))
      ..repeat();
    _calistir();
  }

  Future<void> _calistir() async {
    try {
      final sonuc = await widget.motor.analizEt(widget.foto);
      if (!mounted) return;
      setState(() => _durum = 'Alerjen bilgileri kontrol ediliyor...');
      await Future.delayed(const Duration(milliseconds: 350));
      if (!mounted) return;
      Navigator.of(context).pop(TaramaSonucu(sonuc: sonuc));
    } catch (e) {
      if (!mounted) return;
      Navigator.of(context).pop(TaramaSonucu(hata: '$e'));
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(fit: StackFit.expand, children: [
        Center(
          child: AspectRatio(
            aspectRatio: widget.oran,
            child: Image.memory(widget.foto, fit: BoxFit.cover),
          ),
        ),
        Container(color: Colors.black.withValues(alpha: 0.46)),
        AnimatedBuilder(
          animation: _c,
          builder: (context, _) => CustomPaint(
            painter: _TaramaCizici(_c.value),
            child: const SizedBox.expand(),
          ),
        ),
        Positioned(
          left: 0,
          right: 0,
          bottom: 72,
          child: Column(children: [
            Text(_durum,
                style: const TextStyle(
                    color: Colors.white, fontWeight: FontWeight.w700, fontSize: 15.5)),
            const SizedBox(height: 10),
            const SizedBox(
              width: 22,
              height: 22,
              child: CircularProgressIndicator(
                  color: Renk.adacayi, strokeWidth: 2.4),
            ),
          ]),
        ),
        SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Align(
              alignment: Alignment.topLeft,
              child: IconButton(
                onPressed: () => Navigator.of(context).pop(null),
                icon: const Icon(Icons.close, color: Colors.white),
                style: IconButton.styleFrom(
                  backgroundColor: Colors.white.withValues(alpha: 0.14),
                ),
              ),
            ),
          ),
        ),
      ]),
    );
  }
}

/// Yukarıdan aşağı süzülen ince tarama çizgisi + köşe çerçevesi.
class _TaramaCizici extends CustomPainter {
  final double t;
  _TaramaCizici(this.t);

  @override
  void paint(Canvas canvas, Size size) {
    final cerceve = Rect.fromCenter(
        center: size.center(Offset.zero),
        width: size.width * 0.82,
        height: size.height * 0.5);
    final kose = Paint()
      ..color = Renk.adacayi
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke;
    const uzunluk = 26.0;
    void koseCiz(Offset p, double dx, double dy) {
      canvas.drawLine(p, p + Offset(dx * uzunluk, 0), kose);
      canvas.drawLine(p, p + Offset(0, dy * uzunluk), kose);
    }

    koseCiz(cerceve.topLeft, 1, 1);
    koseCiz(cerceve.topRight, -1, 1);
    koseCiz(cerceve.bottomLeft, 1, -1);
    koseCiz(cerceve.bottomRight, -1, -1);

    final cizgiY = cerceve.top + cerceve.height * t;
    final cizgiBoyasi = Paint()
      ..shader = LinearGradient(colors: [
        Renk.adacayi.withValues(alpha: 0.0),
        Renk.adacayi.withValues(alpha: 0.9),
        Renk.adacayi.withValues(alpha: 0.0),
      ]).createShader(Rect.fromLTWH(cerceve.left, cizgiY - 1, cerceve.width, 2));
    canvas.drawRect(Rect.fromLTWH(cerceve.left, cizgiY - 1, cerceve.width, 2), cizgiBoyasi);
  }

  @override
  bool shouldRepaint(covariant _TaramaCizici old) => old.t != t;
}

/// Bu ekranın geri döndürdüğü paket — ya sonuç ya hata, ya da iptal (null).
class TaramaSonucu {
  final AnalizSonucu? sonuc;
  final String? hata;
  TaramaSonucu({this.sonuc, this.hata});
}
