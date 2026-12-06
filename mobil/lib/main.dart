// Uygulama girişi: karşılama (ilk açılış) -> alt navigasyonlu ana iskelet.
// Ekranlar lib/ekranlar/ altında; paylaşılan durum ana_iskelet.dart'ta.
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'cihaz/web_kayit.dart';
import 'ekranlar/ana_iskelet.dart';
import 'ekranlar/karsilama_ekrani.dart';
import 'tema.dart';

const _karsilamaAnahtari = 'karsilama_gosterildi';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  webPluginKaydiniYap();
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
      home: const _Baslangic(),
    );
  }
}

/// Karşılama ekranını yalnızca İLK açılışta gösterir (SharedPreferences).
class _Baslangic extends StatefulWidget {
  const _Baslangic();
  @override
  State<_Baslangic> createState() => _BaslangicState();
}

class _BaslangicState extends State<_Baslangic> {
  bool? _karsilamaGosterilsin; // null = kontrol ediliyor

  @override
  void initState() {
    super.initState();
    _kontrolEt();
  }

  Future<void> _kontrolEt() async {
    final p = await SharedPreferences.getInstance();
    final gosterildi = p.getBool(_karsilamaAnahtari) ?? false;
    if (mounted) setState(() => _karsilamaGosterilsin = !gosterildi);
  }

  Future<void> _karsilamaTamamlandi() async {
    final p = await SharedPreferences.getInstance();
    await p.setBool(_karsilamaAnahtari, true);
    if (mounted) setState(() => _karsilamaGosterilsin = false);
  }

  @override
  Widget build(BuildContext context) {
    if (_karsilamaGosterilsin == null) {
      return const Scaffold(
          backgroundColor: Renk.markaKoyu,
          body: Center(child: CircularProgressIndicator(color: Colors.white)));
    }
    if (_karsilamaGosterilsin == true) {
      return KarsilamaEkrani(onBaslat: _karsilamaTamamlandi);
    }
    return const AnaIskelet();
  }
}
