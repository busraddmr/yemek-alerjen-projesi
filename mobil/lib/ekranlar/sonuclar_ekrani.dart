// Ekran 4 — Analiz sonuçları: fotoğraf+kutular, 3 istatistik kartı, alerjen
// özeti, kompakt tabak listesi (dokununca detay alt sayfası açılır).
import 'dart:typed_data';
import 'package:flutter/material.dart';
import '../api.dart';
import '../bilesenler.dart';
import '../tema.dart';

const _varsayilanUyari =
    'Bu bilgiler reçeteden türetilmiştir; kesin içerik için yemekhane '
    'personeline danışınız.';

class SonuclarEkrani extends StatelessWidget {
  final Uint8List? foto;
  final double oran;
  final List<Tespit>? sonuclar;
  final String? model;
  final int? sureMs;
  final String? hata;
  final VoidCallback onYeniTarama;
  final VoidCallback onYenile;

  const SonuclarEkrani({
    super.key,
    required this.foto,
    required this.oran,
    required this.sonuclar,
    required this.model,
    required this.sureMs,
    required this.hata,
    required this.onYeniTarama,
    required this.onYenile,
  });

  @override
  Widget build(BuildContext context) {
    final sonuclar = this.sonuclar;
    final uyari = sonuclar
            ?.where((t) => alerjenBilinir(t) && t.uyari.isNotEmpty)
            .map((t) => t.uyari)
            .firstOrNull ??
        _varsayilanUyari;

    if (foto == null) {
      return SafeArea(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(28),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              const Icon(Icons.image_search_outlined, size: 48, color: Renk.soluk),
              const SizedBox(height: 14),
              const Text('Henüz analiz yok',
                  style: TextStyle(
                      fontSize: 17, fontWeight: FontWeight.w800, color: Renk.murekkep)),
              const SizedBox(height: 6),
              const Text('"Tara" sekmesinden bir tepsi fotoğrafı analiz et.',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 13, color: Renk.soluk)),
              const SizedBox(height: 18),
              FilledButton.icon(
                onPressed: onYeniTarama,
                icon: const Icon(Icons.center_focus_strong_rounded),
                label: const Text('Tepsini Tara'),
              ),
            ]),
          ),
        ),
      );
    }

    return SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 18, 16, 28),
            children: [
              Row(children: [
                const Expanded(
                  child: Text('Analiz Sonuçları',
                      style: TextStyle(
                          fontSize: 21, fontWeight: FontWeight.w800, color: Renk.murekkep)),
                ),
                IconButton(
                  tooltip: 'Yeni tarama',
                  onPressed: onYeniTarama,
                  icon: const Icon(Icons.center_focus_strong_outlined, color: Renk.marka),
                ),
              ]),
              const SizedBox(height: 8),
              FotoKutulari(foto: foto!, oran: oran, tespitler: sonuclar ?? const []),
              if (hata != null) ...[
                const SizedBox(height: 14),
                HataKarti(mesaj: hata!, onYenile: onYenile),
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
                  _IstatistikSatiri(sonuclar),
                  const SizedBox(height: 16),
                  TepsiOzeti(sonuclar),
                  const SizedBox(height: 18),
                  BolumBasligi('Tabaklar', sayi: sonuclar.length),
                  for (var i = 0; i < sonuclar.length; i++) ...[
                    TabakSatiri(no: i + 1, t: sonuclar[i]),
                    const SizedBox(height: 10),
                  ],
                  UyariNotu(uyari),
                ],
                if (model != null) ...[
                  const SizedBox(height: 10),
                  ModelNotu(model: model!, sureMs: sureMs ?? 0),
                ],
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class _IstatistikSatiri extends StatelessWidget {
  final List<Tespit> sonuclar;
  const _IstatistikSatiri(this.sonuclar);

  @override
  Widget build(BuildContext context) {
    final tanindi = sonuclar
        .where((t) => t.durum == 'tanindi' || t.durum == 'kararsiz')
        .length;
    final taninamadi = sonuclar.length - tanindi;
    return Row(children: [
      Expanded(child: _kutu('${sonuclar.length}', 'Tespit edilen', Renk.murekkep)),
      const SizedBox(width: 10),
      Expanded(child: _kutu('$tanindi', 'Tanınan', Renk.tanindi)),
      const SizedBox(width: 10),
      Expanded(child: _kutu('$taninamadi', 'Tanınamayan', Renk.dikkat)),
    ]);
  }

  Widget _kutu(String sayi, String etiket, Color renk) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 14),
        child: Column(children: [
          Text(sayi,
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: renk)),
          const SizedBox(height: 2),
          Text(etiket,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 11, color: Renk.soluk)),
        ]),
      ),
    );
  }
}
