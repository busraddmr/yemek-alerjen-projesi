// Uygulama girişi + ana ekranın durumu (fotoğraf seç → sunucuya gönder → göster).
// Görsel parçalar bilesenler.dart'ta, renkler ve metin yardımcıları tema.dart'ta.
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:image_picker/image_picker.dart';
import 'api.dart';
import 'bilesenler.dart';
import 'tema.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await sunucuUrlYukle();
  runApp(const YemekApp());
}

class YemekApp extends StatelessWidget {
  const YemekApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Yemek & Alerjen',
      debugShowCheckedModeBanner: false,
      theme: uygulamaTemasi(),
      home: const AnaEkran(),
    );
  }
}

const _varsayilanUyari =
    'Bu bilgiler reçeteden türetilmiştir; kesin içerik için yemekhane '
    'personeline danışınız.';

class AnaEkran extends StatefulWidget {
  const AnaEkran({super.key});
  @override
  State<AnaEkran> createState() => _AnaEkranState();
}

class _AnaEkranState extends State<AnaEkran> {
  Uint8List? _foto; // dosya yolu değil bayt: web'de de çalışsın
  double _oran = 4 / 3; // fotoğrafın en/boy oranı — kutuları doğru yere koymak için
  List<Tespit>? _sonuclar;
  String? _model;   // cevabı veren ağırlık (sunucudan gelir, gömülü değil)
  int? _sureMs;     // o fotoğrafın analiz süresi
  bool _yukleniyor = false;
  String? _hata;
  bool? _sunucuOk; // null = kontrol ediliyor
  final _kaydirma = ScrollController();

  @override
  void initState() {
    super.initState();
    _sunucuKontrol();
    // Tarayıcıda ?ornek=1 ile açılırsa örnek tepsiyi otomatik analiz et
    // (PC'den tasarım önizlemesi ve ekran görüntüsü için).
    if (kIsWeb && Uri.base.queryParameters['ornek'] == '1') {
      WidgetsBinding.instance.addPostFrameCallback((_) => _ornekDene());
    }
  }

  @override
  void dispose() {
    _kaydirma.dispose();
    super.dispose();
  }

  Future<void> _sunucuKontrol() async {
    setState(() => _sunucuOk = null);
    final ok = await sunucuyuDene();
    if (mounted) setState(() => _sunucuOk = ok);
  }

  Future<void> _secVeAnaliz(ImageSource kaynak) async {
    final secilen =
        await ImagePicker().pickImage(source: kaynak, imageQuality: 90);
    if (secilen == null) return;
    await _analiz(await secilen.readAsBytes(), secilen.name);
  }

  /// Uygulamayla gelen örnek fotoğrafı GERÇEK sunucuya gönderir (sahte sonuç
  /// yok). Sunumda kamera/ışık sorun çıkarırsa yedek olarak kullanılır.
  Future<void> _ornekDene() async {
    final veri = await rootBundle.load('assets/ornek_tepsi.jpg');
    await _analiz(veri.buffer.asUint8List(), 'ornek_tepsi.jpg');
  }

  Future<void> _analiz(Uint8List baytlar, String ad) async {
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
    try {
      final sonuc = await analizEt(baytlar, dosyaAdi: ad);
      setState(() {
        _sonuclar = sonuc.tespitler;
        _model = sonuc.model;
        _sureMs = sonuc.sureMs;
        _sunucuOk = true;
      });
      // Yalnız web önizlemesi: ?alt=1 ise sayfanın altını göster.
      if (kIsWeb && Uri.base.queryParameters['alt'] == '1') {
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (_kaydirma.hasClients) {
            _kaydirma.jumpTo(_kaydirma.position.maxScrollExtent);
          }
        });
      }
    } catch (e) {
      setState(() {
        _hata = '$e';
        _sunucuOk = false;
      });
    } finally {
      setState(() => _yukleniyor = false);
    }
  }

  Future<void> _ayarlar() async {
    final kontrol = TextEditingController(text: sunucuUrl);
    String? durum;
    await showDialog(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setD) => AlertDialog(
          shape:
              RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
          title: const Text('Sunucu adresi'),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(
              controller: kontrol,
              keyboardType: TextInputType.url,
              decoration: InputDecoration(
                hintText: 'http://192.168.1.110:8000',
                helperText: 'Laptopun IP\'si (ipconfig → IPv4)',
                border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(14)),
              ),
            ),
            if (durum != null)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Text(durum!),
              ),
          ]),
          actions: [
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Kapat')),
            FilledButton(
              style: FilledButton.styleFrom(minimumSize: const Size(0, 44)),
              onPressed: () async {
                await sunucuUrlKaydet(kontrol.text);
                setD(() => durum = 'Deneniyor...');
                final ok = await sunucuyuDene();
                setD(() => durum = ok
                    ? '✅ Sunucuya bağlandı'
                    : '❌ Ulaşılamadı (IP / Wi-Fi / sunucu açık mı?)');
              },
              child: const Text('Kaydet ve dene'),
            ),
          ],
        ),
      ),
    );
    _sunucuKontrol();
  }

  @override
  Widget build(BuildContext context) {
    final sonuclar = _sonuclar;
    final uyari = sonuclar
            ?.where((t) => alerjenBilinir(t) && t.uyari.isNotEmpty)
            .map((t) => t.uyari)
            .firstOrNull ??
        _varsayilanUyari;

    return Scaffold(
      body: Column(children: [
        UstBaslik(
            sunucuOk: _sunucuOk, onAyar: _ayarlar, onYenile: _sunucuKontrol),
        Expanded(
          child: Center(
            child: ConstrainedBox(
              // Geniş ekranda (PC/tablet) telefon genişliğinde kalsın
              constraints: const BoxConstraints(maxWidth: 560),
              child: ListView(
                controller: _kaydirma,
                padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
                children: [
                  Row(children: [
                    Expanded(
                      child: FilledButton.icon(
                        onPressed: _yukleniyor
                            ? null
                            : () => _secVeAnaliz(ImageSource.camera),
                        icon: const Icon(Icons.photo_camera),
                        label: const Text('Fotoğraf çek'),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: _yukleniyor
                            ? null
                            : () => _secVeAnaliz(ImageSource.gallery),
                        icon: const Icon(Icons.photo_library_outlined),
                        label: const Text('Galeriden'),
                      ),
                    ),
                  ]),
                  Center(
                    child: TextButton.icon(
                      onPressed: _yukleniyor ? null : _ornekDene,
                      icon: const Icon(Icons.auto_awesome, size: 18),
                      label: const Text('Örnek tepsiyle dene'),
                    ),
                  ),
                  const SizedBox(height: 6),
                  if (_foto == null) const BosEkran(),
                  if (_foto != null)
                    FotoKutulari(
                      foto: _foto!,
                      oran: _oran,
                      tespitler: sonuclar ?? const [],
                      yukleniyor: _yukleniyor,
                    ),
                  if (_hata != null) ...[
                    const SizedBox(height: 14),
                    HataKarti(mesaj: _hata!, onAyar: _ayarlar),
                  ],
                  if (sonuclar != null) ...[
                    const SizedBox(height: 14),
                    if (sonuclar.isEmpty)
                      const Card(
                        child: Padding(
                          padding: EdgeInsets.all(16),
                          child: Text(
                              'Fotoğrafta yemek bulunamadı. Tepsiyi yukarıdan, '
                              'tek başına ve iyi ışıkta çekmeyi deneyin.'),
                        ),
                      )
                    else ...[
                      TepsiOzeti(sonuclar),
                      const SizedBox(height: 18),
                      BolumBasligi('Tabaklar', sayi: sonuclar.length),
                      for (var i = 0; i < sonuclar.length; i++) ...[
                        TespitKarti(no: i + 1, t: sonuclar[i]),
                        const SizedBox(height: 12),
                      ],
                      UyariNotu(uyari),
                    ],
                    if (_model != null) ...[
                      const SizedBox(height: 10),
                      ModelNotu(model: _model!, sureMs: _sureMs ?? 0),
                    ],
                  ],
                ],
              ),
            ),
          ),
        ),
      ]),
    );
  }
}
