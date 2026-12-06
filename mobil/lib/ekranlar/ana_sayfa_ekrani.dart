// Ekran 2 — Ana sayfa: karşılama metni + büyük tarama kartına kısayol.
import 'package:flutter/material.dart';
import '../tema.dart';

class AnaSayfaEkrani extends StatelessWidget {
  final bool? modelHazir;
  final VoidCallback onTaraSekmesineGec;
  const AnaSayfaEkrani(
      {super.key, required this.modelHazir, required this.onTaraSekmesineGec});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 28, 20, 28),
            children: [
              Row(children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: Renk.marka,
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: const Icon(Icons.restaurant_menu,
                      color: Colors.white, size: 24),
                ),
                const SizedBox(width: 12),
                const Text('Yemek & Alerjen',
                    style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w800,
                        color: Renk.murekkep)),
                const Spacer(),
                _DurumRozeti(hazir: modelHazir),
              ]),
              const SizedBox(height: 34),
              const Text('Bugün tabağında ne var?',
                  style: TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.w800,
                      color: Renk.murekkep,
                      height: 1.2)),
              const SizedBox(height: 8),
              const Text(
                  'Tepsini tara, yemeklerini ve olası alerjenlerini keşfet.',
                  style: TextStyle(fontSize: 14.5, color: Renk.soluk, height: 1.4)),
              const SizedBox(height: 28),
              InkWell(
                borderRadius: BorderRadius.circular(28),
                onTap: onTaraSekmesineGec,
                child: Container(
                  height: 220,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(28),
                    gradient: const LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: [Renk.marka, Renk.markaKoyu],
                    ),
                  ),
                  child: Stack(children: [
                    Positioned(
                      right: -30,
                      top: -30,
                      child: Container(
                        width: 140,
                        height: 140,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          color: Colors.white.withValues(alpha: 0.06),
                        ),
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.all(22),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Container(
                            width: 52,
                            height: 52,
                            decoration: BoxDecoration(
                              color: Colors.white.withValues(alpha: 0.16),
                              borderRadius: BorderRadius.circular(16),
                            ),
                            child: const Icon(Icons.center_focus_strong_rounded,
                                color: Colors.white, size: 28),
                          ),
                          const Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text('Tepsini Tara',
                                  style: TextStyle(
                                      color: Colors.white,
                                      fontSize: 21,
                                      fontWeight: FontWeight.w800)),
                              SizedBox(height: 4),
                              Text('Fotoğrafını çek ve analizi başlat',
                                  style: TextStyle(
                                      color: Colors.white70, fontSize: 13)),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ]),
                ),
              ),
              const SizedBox(height: 20),
              const _BilgiSatiri(
                  ikon: Icons.photo_camera_outlined, metin: 'Fotoğraf çek veya galeriden seç'),
              const SizedBox(height: 10),
              const _BilgiSatiri(
                  ikon: Icons.auto_awesome_outlined, metin: 'Yapay zekâ yemekleri tanır'),
              const SizedBox(height: 10),
              const _BilgiSatiri(
                  ikon: Icons.health_and_safety_outlined,
                  metin: 'Olası alerjenleri reçeteden türetir'),
            ],
          ),
        ),
      ),
    );
  }
}

class _DurumRozeti extends StatelessWidget {
  final bool? hazir;
  const _DurumRozeti({required this.hazir});
  @override
  Widget build(BuildContext context) {
    final (renk, metin) = switch (hazir) {
      true => (Renk.tanindi, 'Cihazda hazır'),
      false => (Renk.tehlike, 'Model hatası'),
      null => (Renk.soluk, 'Yükleniyor'),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: renk.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Container(
            width: 7, height: 7, decoration: BoxDecoration(color: renk, shape: BoxShape.circle)),
        const SizedBox(width: 6),
        Text(metin, style: TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: renk)),
      ]),
    );
  }
}

class _BilgiSatiri extends StatelessWidget {
  final IconData ikon;
  final String metin;
  const _BilgiSatiri({required this.ikon, required this.metin});
  @override
  Widget build(BuildContext context) {
    return Row(children: [
      Container(
        width: 36,
        height: 36,
        alignment: Alignment.center,
        decoration:
            BoxDecoration(color: Renk.adacayiZemin, borderRadius: BorderRadius.circular(12)),
        child: Icon(ikon, size: 18, color: Renk.marka),
      ),
      const SizedBox(width: 12),
      Expanded(
          child: Text(metin, style: const TextStyle(fontSize: 13.5, color: Renk.murekkep))),
    ]);
  }
}
