import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'api.dart';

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
      theme: ThemeData(
          colorSchemeSeed: Colors.teal, useMaterial3: true),
      home: const AnaEkran(),
    );
  }
}

class AnaEkran extends StatefulWidget {
  const AnaEkran({super.key});
  @override
  State<AnaEkran> createState() => _AnaEkranState();
}

class _AnaEkranState extends State<AnaEkran> {
  Uint8List? _foto;   // dosya yolu değil bayt: web'de de çalışsın
  List<Tespit>? _sonuclar;
  bool _yukleniyor = false;
  String? _hata;

  Future<void> _secVeAnaliz(ImageSource kaynak) async {
    final secilen = await ImagePicker().pickImage(source: kaynak, imageQuality: 90);
    if (secilen == null) return;
    final baytlar = await secilen.readAsBytes();
    setState(() {
      _foto = baytlar;
      _sonuclar = null;
      _hata = null;
      _yukleniyor = true;
    });
    try {
      final sonuc = await analizEt(baytlar, dosyaAdi: secilen.name);
      setState(() => _sonuclar = sonuc);
    } catch (e) {
      setState(() => _hata = 'Sunucuya ulaşılamadı: $e');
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
          title: const Text('Sunucu adresi'),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(
              controller: kontrol,
              keyboardType: TextInputType.url,
              decoration: const InputDecoration(
                  hintText: 'http://192.168.43.10:8000',
                  helperText: 'Laptopun IP\'si (ipconfig → IPv4)'),
            ),
            if (durum != null)
              Padding(
                padding: const EdgeInsets.only(top: 10),
                child: Text(durum!),
              ),
          ]),
          actions: [
            TextButton(
              onPressed: () async {
                await sunucuUrlKaydet(kontrol.text);
                setD(() => durum = 'Deneniyor...');
                final ok = await sunucuyuDene();
                setD(() => durum =
                    ok ? '✅ Sunucuya bağlandı' : '❌ Ulaşılamadı (IP / wifi / sunucu açık mı?)');
              },
              child: const Text('Kaydet ve dene'),
            ),
            TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Kapat')),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Yemek Tanıma ve Alerjen'),
        actions: [
          IconButton(
              tooltip: 'Sunucu ayarı',
              onPressed: _ayarlar,
              icon: const Icon(Icons.settings)),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(children: [
              Expanded(
                child: FilledButton.icon(
                  onPressed: _yukleniyor
                      ? null
                      : () => _secVeAnaliz(ImageSource.camera),
                  icon: const Icon(Icons.camera_alt),
                  label: const Text('Kamera'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: _yukleniyor
                      ? null
                      : () => _secVeAnaliz(ImageSource.gallery),
                  icon: const Icon(Icons.photo_library),
                  label: const Text('Galeri'),
                ),
              ),
            ]),
            const SizedBox(height: 16),
            if (_foto != null)
              ClipRRect(
                borderRadius: BorderRadius.circular(12),
                child: Image.memory(_foto!, height: 220, fit: BoxFit.cover),
              ),
            if (_yukleniyor)
              const Padding(
                padding: EdgeInsets.all(24),
                child: Center(child: CircularProgressIndicator()),
              ),
            if (_hata != null)
              Padding(
                padding: const EdgeInsets.all(16),
                child: Text(_hata!, style: const TextStyle(color: Colors.red)),
              ),
            if (_sonuclar != null) ...[
              const SizedBox(height: 16),
              Text('Analiz Sonuçları',
                  style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 8),
              ..._sonuclar!.map((t) => TespitKarti(t)),
            ],
          ],
        ),
      ),
    );
  }
}

/// Tek bir tespiti, durumuna göre renklendirerek gösterir (md.7 + md.9/10).
class TespitKarti extends StatelessWidget {
  final Tespit t;
  const TespitKarti(this.t, {super.key});

  @override
  Widget build(BuildContext context) {
    final (renk, baslik) = switch (t.durum) {
      'tanindi' => (Colors.teal, t.yemek ?? '—'),
      'kararsiz' => (
          Colors.orange,
          '${t.yemek} veya ${t.alternatifler.isNotEmpty ? t.alternatifler.first.yemek : "?"} olabilir'
        ),
      'kategori_belirsiz' => (
          Colors.blueGrey,
          '${t.kategori ?? "Yemek"} — tanınamadı'
        ),
      _ => (Colors.grey, 'Tanınamadı'),
    };

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              Icon(Icons.restaurant, color: renk, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(baslik,
                    style: TextStyle(
                        fontWeight: FontWeight.bold, fontSize: 16, color: renk)),
              ),
              if (t.durum == 'tanindi' || t.durum == 'kararsiz')
                Text('%${(t.guven * 100).round()}',
                    style: const TextStyle(color: Colors.black54)),
            ]),

            if (t.icerik.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text('İçindekiler: ${t.icerik.join(", ")}',
                  style: const TextStyle(color: Colors.black87)),
            ],

            // Alerjen uyarıları (yalnızca tanindi/kararsiz dolu gelir)
            if (t.alerjenler.isNotEmpty) ...[
              const SizedBox(height: 8),
              _AlerjenSatiri('Alerjen uyarısı', t.alerjenler),
            ],
            for (final alt in t.alternatifler)
              if (alt.alerjenler.isNotEmpty)
                _AlerjenSatiri('${alt.yemek} alerjenleri', alt.alerjenler),

            // Olası alerjenler — hazırlama şekline bağlı, kesin değil
            if (t.olasiAlerjenler.isNotEmpty) ...[
              const SizedBox(height: 8),
              Row(children: const [
                Icon(Icons.help_outline, color: Colors.orange, size: 18),
                SizedBox(width: 4),
                Text('Olası alerjenler (hazırlamaya göre)',
                    style: TextStyle(
                        fontWeight: FontWeight.w600, color: Colors.orange)),
              ]),
              for (final o in t.olasiAlerjenler)
                Padding(
                  padding: const EdgeInsets.only(left: 22, top: 2),
                  child: Text('• ${o.ad} — ${o.kosul}',
                      style:
                          const TextStyle(fontSize: 12, color: Colors.black87)),
                ),
            ],

            // Bilgilendirme — TGK 14 dışı duyarlılıklar (baklagil, sığır eti...)
            if (t.bilgiNotlari.isNotEmpty) ...[
              const SizedBox(height: 8),
              Row(children: const [
                Icon(Icons.info_outline, color: Colors.blue, size: 18),
                SizedBox(width: 4),
                Text('Bilgilendirme (yasal 14 alerjen dışı)',
                    style: TextStyle(
                        fontWeight: FontWeight.w600, color: Colors.blue)),
              ]),
              for (final b in t.bilgiNotlari)
                Padding(
                  padding: const EdgeInsets.only(left: 22, top: 2),
                  child: Text('• ${b.ad}: ${b.aciklama}',
                      style:
                          const TextStyle(fontSize: 11, color: Colors.black54)),
                ),
            ],

            const SizedBox(height: 10),
            Text(t.uyari,
                style: const TextStyle(
                    fontSize: 12,
                    fontStyle: FontStyle.italic,
                    color: Colors.black54)),
          ],
        ),
      ),
    );
  }
}

class _AlerjenSatiri extends StatelessWidget {
  final String baslik;
  final List<Alerjen> alerjenler;
  const _AlerjenSatiri(this.baslik, this.alerjenler);

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 6),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(children: [
            const Icon(Icons.warning_amber, color: Colors.red, size: 18),
            const SizedBox(width: 4),
            Text(baslik,
                style: const TextStyle(
                    fontWeight: FontWeight.w600, color: Colors.red)),
          ]),
          Wrap(
            spacing: 6,
            children: alerjenler
                .map((a) => Chip(
                      label: Text(a.etiket, style: const TextStyle(fontSize: 12)),
                      backgroundColor: Colors.red.shade50,
                      visualDensity: VisualDensity.compact,
                    ))
                .toList(),
          ),
        ],
      ),
    );
  }
}
