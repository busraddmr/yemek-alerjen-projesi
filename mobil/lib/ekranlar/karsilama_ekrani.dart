// Ekran 1 — Karşılama (onboarding). Yalnızca ilk açılışta gösterilir
// (bkz. main.dart: SharedPreferences bayrağı).
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import '../tema.dart';

class KarsilamaEkrani extends StatelessWidget {
  final VoidCallback onBaslat;
  const KarsilamaEkrani({super.key, required this.onBaslat});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(fit: StackFit.expand, children: [
        FutureBuilder(
          future: rootBundle.load('assets/ornek_tepsi.jpg'),
          builder: (context, veri) {
            if (!veri.hasData) return Container(color: Renk.markaKoyu);
            return Image.memory(
              veri.data!.buffer.asUint8List(),
              fit: BoxFit.cover,
            );
          },
        ),
        Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [
                Renk.markaKoyu.withValues(alpha: 0.55),
                Renk.markaKoyu.withValues(alpha: 0.78),
                Renk.markaKoyu.withValues(alpha: 0.96),
              ],
              stops: const [0.0, 0.55, 1.0],
            ),
          ),
        ),
        SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(28, 24, 28, 32),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 52,
                  height: 52,
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: 0.14),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: const Icon(Icons.restaurant_menu,
                      color: Colors.white, size: 28),
                ),
                const Spacer(),
                RichText(
                  text: const TextSpan(
                    style: TextStyle(
                        fontSize: 34,
                        fontWeight: FontWeight.w800,
                        height: 1.18,
                        color: Colors.white),
                    children: [
                      TextSpan(text: 'Tabağını tanı.\n'),
                      TextSpan(
                          text: 'İçeriğini keşfet.',
                          style: TextStyle(color: Renk.adacayi)),
                    ],
                  ),
                ),
                const SizedBox(height: 14),
                const Text(
                  'Yapay zekâ ile yemeklerini tanı, olası alerjenleri '
                  'keşfet ve bilinçli seçimler yap.',
                  style: TextStyle(
                      color: Colors.white70, fontSize: 15.5, height: 1.4),
                ),
                const SizedBox(height: 28),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                      backgroundColor: Colors.white,
                      foregroundColor: Renk.markaKoyu,
                      minimumSize: const Size.fromHeight(56),
                      shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(18)),
                    ),
                    onPressed: onBaslat,
                    child: const Text('Analize Başla',
                        style: TextStyle(
                            fontSize: 16, fontWeight: FontWeight.w800)),
                  ),
                ),
                const SizedBox(height: 12),
                const Center(
                  child: Text('Makine görmesi destekli yemek analizi · cihazda çalışır',
                      style: TextStyle(color: Colors.white54, fontSize: 12)),
                ),
              ],
            ),
          ),
        ),
      ]),
    );
  }
}
