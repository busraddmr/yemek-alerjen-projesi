// Alt navigasyon iskeleti: Ana Sayfa / Tara / Sonuçlar / Bilgi.
// Paylaşılan durum (motor, son fotoğraf, son sonuç) burada tutulur; sekmeler
// arası geçişte kaybolmaz.
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:image_picker/image_picker.dart';
import '../api.dart';
import '../cihaz/cihaz_analiz.dart';
import '../tema.dart';
import 'ana_sayfa_ekrani.dart';
import 'bilgi_ekrani.dart';
import 'sonuclar_ekrani.dart';
import 'tara_ekrani.dart';
import 'tarama_animasyon_ekrani.dart';

class AnaIskelet extends StatefulWidget {
  const AnaIskelet({super.key});
  @override
  State<AnaIskelet> createState() => _AnaIskeletState();
}

class _AnaIskeletState extends State<AnaIskelet> {
  final _motor = CihazMotoru(); // cihaz üzerinde çalışır — internet gerekmez
  int _sekme = 0;

  Uint8List? _foto;
  double _oran = 4 / 3;
  List<Tespit>? _sonuclar;
  String? _model;
  int? _sureMs;
  bool _yukleniyor = false;
  String? _hata;
  bool? _modelHazir;

  @override
  void initState() {
    super.initState();
    _modeliYukle();
    // Tarayıcıda ?ornek=1 ile açılırsa örnek tepsiyi otomatik analiz et
    // (PC'den tasarım önizlemesi ve ekran görüntüsü için).
    if (kIsWeb && Uri.base.queryParameters['ornek'] == '1') {
      WidgetsBinding.instance.addPostFrameCallback((_) => _ornekDene());
    }
  }

  Future<void> _modeliYukle() async {
    setState(() => _modelHazir = null);
    try {
      await _motor.hazirla();
      if (mounted) setState(() => _modelHazir = true);
    } catch (_) {
      if (mounted) setState(() => _modelHazir = false);
    }
  }

  Future<void> _secVeAnaliz(ImageSource kaynak) async {
    final secilen = await ImagePicker().pickImage(source: kaynak, imageQuality: 90);
    if (secilen == null) return;
    await _analiz(await secilen.readAsBytes());
  }

  Future<void> _ornekDene() async {
    final veri = await rootBundle.load('assets/ornek_tepsi.jpg');
    await _analiz(veri.buffer.asUint8List());
  }

  Future<void> _analiz(Uint8List baytlar) async {
    var oran = 4 / 3;
    try {
      final codec = await ui.instantiateImageCodec(baytlar);
      final kare = await codec.getNextFrame();
      oran = kare.image.width / kare.image.height;
    } catch (_) {/* oran bulunamazsa varsayılan kalır */}

    setState(() {
      _foto = baytlar;
      _oran = oran;
      _sonuclar = null;
      _model = null;
      _sureMs = null;
      _hata = null;
      _yukleniyor = true;
    });

    if (!mounted) return;
    final paket = await Navigator.of(context).push<TaramaSonucu>(
      MaterialPageRoute(
        builder: (_) => TaramaAnimasyonEkrani(foto: baytlar, oran: oran, motor: _motor),
        fullscreenDialog: true,
      ),
    );

    if (!mounted) return;
    if (paket?.sonuc != null) {
      final sonuc = paket!.sonuc!;
      setState(() {
        _sonuclar = sonuc.tespitler;
        _model = sonuc.model;
        _sureMs = sonuc.sureMs;
        _modelHazir = true;
        _yukleniyor = false;
        _sekme = 2; // Sonuçlar sekmesine geç
      });
    } else if (paket?.hata != null) {
      setState(() {
        _hata = paket!.hata;
        _yukleniyor = false;
        _sekme = 2;
      });
    } else {
      // Kullanıcı tarama ekranını iptal etti (kapat tuşu).
      setState(() => _yukleniyor = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ekranlar = [
      AnaSayfaEkrani(modelHazir: _modelHazir, onTaraSekmesineGec: () => setState(() => _sekme = 1)),
      TaraEkrani(yukleniyor: _yukleniyor, onSec: _secVeAnaliz, onOrnek: _ornekDene),
      SonuclarEkrani(
        foto: _foto,
        oran: _oran,
        sonuclar: _sonuclar,
        model: _model,
        sureMs: _sureMs,
        hata: _hata,
        onYeniTarama: () => setState(() => _sekme = 1),
        onYenile: _modeliYukle,
      ),
      const BilgiEkrani(),
    ];

    return Scaffold(
      body: IndexedStack(index: _sekme, children: ekranlar),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _sekme,
        onDestinationSelected: (i) => setState(() => _sekme = i),
        backgroundColor: Renk.yuzey,
        indicatorColor: Renk.adacayiZemin,
        destinations: const [
          NavigationDestination(
              icon: Icon(Icons.home_outlined),
              selectedIcon: Icon(Icons.home, color: Renk.marka),
              label: 'Ana Sayfa'),
          NavigationDestination(
              icon: Icon(Icons.center_focus_strong_outlined),
              selectedIcon: Icon(Icons.center_focus_strong, color: Renk.marka),
              label: 'Tara'),
          NavigationDestination(
              icon: Icon(Icons.fact_check_outlined),
              selectedIcon: Icon(Icons.fact_check, color: Renk.marka),
              label: 'Sonuçlar'),
          NavigationDestination(
              icon: Icon(Icons.info_outline),
              selectedIcon: Icon(Icons.info, color: Renk.marka),
              label: 'Bilgi'),
        ],
      ),
    );
  }
}
