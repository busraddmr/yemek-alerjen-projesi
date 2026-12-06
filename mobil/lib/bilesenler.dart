// Ekran parçaları: başlık, boş ekran, fotoğraf + kutular, tepsi özeti, tabak kartı.
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'api.dart';
import 'tema.dart';

// ---------------------------------------------------------------------------
// Üst başlık — marka + sunucu durumu
// ---------------------------------------------------------------------------
class UstBaslik extends StatelessWidget {
  final bool? modelHazir; // null = yükleniyor; cihaz üzerinde çalışır, internet gerekmez
  final VoidCallback onYenile;
  const UstBaslik({super.key, required this.modelHazir, required this.onYenile});

  @override
  Widget build(BuildContext context) {
    final (nokta, metin) = switch (modelHazir) {
      true => (const Color(0xFF4ADE80), 'Model hazır · cihazda çalışıyor'),
      false => (
          const Color(0xFFFCA5A5),
          'Model yüklenemedi · dokun, tekrar dene'
        ),
      null => (Colors.white70, 'Model yükleniyor...'),
    };
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          colors: [Renk.marka, Renk.markaKoyu],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.vertical(bottom: Radius.circular(28)),
      ),
      child: SafeArea(
        bottom: false,
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 14, 12, 20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(children: [
                    Container(
                      width: 46,
                      height: 46,
                      decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.16),
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: const Icon(Icons.restaurant_menu,
                          color: Colors.white, size: 26),
                    ),
                    const SizedBox(width: 14),
                    const Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Yemek & Alerjen',
                              style: TextStyle(
                                  color: Colors.white,
                                  fontSize: 22,
                                  fontWeight: FontWeight.w800,
                                  letterSpacing: -0.3)),
                          SizedBox(height: 2),
                          Text('Tepsini çek, alerjenleri gör',
                              style: TextStyle(
                                  color: Colors.white70, fontSize: 13.5)),
                        ],
                      ),
                    ),
                  ]),
                  const SizedBox(height: 16),
                  InkWell(
                    onTap: onYenile,
                    borderRadius: BorderRadius.circular(20),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 12, vertical: 7),
                      decoration: BoxDecoration(
                        color: Colors.white.withValues(alpha: 0.14),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Row(mainAxisSize: MainAxisSize.min, children: [
                        Container(
                          width: 8,
                          height: 8,
                          decoration: BoxDecoration(
                              color: nokta, shape: BoxShape.circle),
                        ),
                        const SizedBox(width: 8),
                        Flexible(
                          child: Text(metin,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12.5,
                                  fontWeight: FontWeight.w500)),
                        ),
                      ]),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Boş ekran — ne yapılacağını 3 adımda anlatır
// ---------------------------------------------------------------------------
class BosEkran extends StatelessWidget {
  const BosEkran({super.key});

  @override
  Widget build(BuildContext context) {
    return const Card(
      child: Padding(
        padding: EdgeInsets.fromLTRB(20, 28, 20, 24),
        child: Column(children: [
          _Daire(),
          SizedBox(height: 16),
          Text('Tepsinin fotoğrafını çek',
              style: TextStyle(
                  fontSize: 19,
                  fontWeight: FontWeight.w700,
                  color: Renk.murekkep)),
          SizedBox(height: 6),
          Text(
            'Her yemeğin adını fotoğrafın üstüne yazar, alerjen uyarılarını '
            'altta gösteririz.',
            textAlign: TextAlign.center,
            style: TextStyle(color: Renk.soluk, height: 1.4),
          ),
          SizedBox(height: 22),
          Row(children: [
            Expanded(child: _Adim(Icons.photo_camera_outlined, 'Çek')),
            Icon(Icons.chevron_right, color: Renk.cizgi),
            Expanded(child: _Adim(Icons.center_focus_strong_outlined, 'Tanı')),
            Icon(Icons.chevron_right, color: Renk.cizgi),
            Expanded(child: _Adim(Icons.health_and_safety_outlined, 'Alerjen')),
          ]),
        ]),
      ),
    );
  }
}

class _Daire extends StatelessWidget {
  const _Daire();
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 84,
      height: 84,
      decoration: const BoxDecoration(
          color: Renk.adacayiZemin, shape: BoxShape.circle),
      child: const Icon(Icons.ramen_dining, size: 42, color: Renk.marka),
    );
  }
}

class _Adim extends StatelessWidget {
  final IconData ikon;
  final String metin;
  const _Adim(this.ikon, this.metin);
  @override
  Widget build(BuildContext context) {
    return Column(children: [
      Container(
        width: 44,
        height: 44,
        decoration: BoxDecoration(
            color: Renk.zemin, borderRadius: BorderRadius.circular(14)),
        child: Icon(ikon, color: Renk.marka, size: 22),
      ),
      const SizedBox(height: 6),
      Text(metin,
          style: const TextStyle(
              fontSize: 12.5,
              fontWeight: FontWeight.w600,
              color: Renk.murekkep)),
    ]);
  }
}

// ---------------------------------------------------------------------------
// Fotoğraf + her yemeğin üstünde numaralı ad etiketi
// ---------------------------------------------------------------------------
class FotoKutulari extends StatelessWidget {
  final Uint8List foto;
  final double oran;
  final List<Tespit> tespitler;
  final bool yukleniyor;
  const FotoKutulari(
      {super.key,
      required this.foto,
      required this.oran,
      required this.tespitler,
      this.yukleniyor = false});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(children: [
          Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxHeight: 500),
              child: AspectRatio(
                // Kutu koordinatları fotoğrafa göre normalize (0-1). Resim
                // BoxFit.fill ile tam bu orana oturunca birebir eşleşir.
                aspectRatio: oran,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: LayoutBuilder(builder: (ctx, k) {
                    final w = k.maxWidth, h = k.maxHeight;
                    return Stack(children: [
                      Positioned.fill(
                          child: Image.memory(foto, fit: BoxFit.fill)),
                      // Önce tüm kutular, sonra tüm etiketler: etiket hiçbir
                      // kutunun altında kalmasın.
                      for (var i = 0; i < tespitler.length; i++)
                        if (tespitler[i].kutu != null)
                          _kutu(tespitler[i], w, h),
                      for (var i = 0; i < tespitler.length; i++)
                        if (tespitler[i].kutu != null)
                          _etiket(i + 1, tespitler[i], w, h),
                      if (yukleniyor)
                        Positioned.fill(
                          child: Container(
                            color: Colors.black.withValues(alpha: 0.42),
                            child: const Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                _TaramaEfekti(),
                                SizedBox(height: 18),
                                Text('Tepsi taranıyor...',
                                    style: TextStyle(
                                        color: Colors.white,
                                        fontSize: 15.5,
                                        fontWeight: FontWeight.w700)),
                                SizedBox(height: 4),
                                Text('Yemekler ve olası alerjenler tespit ediliyor',
                                    style: TextStyle(
                                        color: Colors.white70, fontSize: 12.5)),
                              ],
                            ),
                          ),
                        ),
                    ]);
                  }),
                ),
              ),
            ),
          ),
          if (tespitler.isNotEmpty)
            const Padding(
              padding: EdgeInsets.fromLTRB(6, 10, 6, 4),
              child: Wrap(spacing: 14, runSpacing: 6, children: [
                _Lejant(Renk.tanindi, 'Tanındı'),
                _Lejant(Renk.kararsiz, 'Emin değil'),
                _Lejant(Renk.belirsiz, 'Tanınamadı'),
              ]),
            ),
        ]),
      ),
    );
  }

  (double, double, double, double) _konum(Tespit t, double w, double h) {
    final b = t.kutu!;
    final sol = ((b.x - b.g / 2) * w).clamp(0.0, w);
    final ust = ((b.y - b.h / 2) * h).clamp(0.0, h);
    final gen = (b.g * w).clamp(0.0, w - sol);
    final yuk = (b.h * h).clamp(0.0, h - ust);
    return (sol, ust, gen, yuk);
  }

  Widget _kutu(Tespit t, double w, double h) {
    final (sol, ust, gen, yuk) = _konum(t, w, h);
    final renk = durumRengi(t.durum);
    return Positioned(
      left: sol,
      top: ust,
      width: gen,
      height: yuk,
      child: IgnorePointer(
        child: Container(
          decoration: BoxDecoration(
            color: renk.withValues(alpha: 0.05),
            border: Border.all(color: renk.withValues(alpha: 0.85), width: 1.8),
            borderRadius: BorderRadius.circular(16),
          ),
        ),
      ),
    );
  }

  /// Etiket kutunun sol üstüne oturur ama genişliği kutuyla SINIRLI DEĞİL:
  /// dar kutularda (ör. puding kabı) ad kesilip kaybolmasın.
  Widget _etiket(int no, Tespit t, double w, double h) {
    final (sol, ust, _, _) = _konum(t, w, h);
    const minGen = 150.0;
    var x = sol + 5;
    if (w - x < minGen) x = (w - minGen).clamp(0.0, w);
    final renk = durumRengi(t.durum);

    return Positioned(
      left: x,
      top: (ust + 5).clamp(0.0, h),
      child: ConstrainedBox(
        constraints: BoxConstraints(maxWidth: (w - x - 4).clamp(40.0, w)),
        child: Container(
          padding: const EdgeInsets.fromLTRB(3, 3, 10, 3),
          decoration: BoxDecoration(
            color: renk,
            borderRadius: BorderRadius.circular(20),
            boxShadow: const [
              BoxShadow(
                  color: Colors.black38, blurRadius: 6, offset: Offset(0, 2))
            ],
          ),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Container(
              width: 20,
              height: 20,
              alignment: Alignment.center,
              decoration: const BoxDecoration(
                  color: Colors.white, shape: BoxShape.circle),
              child: Text('$no',
                  style: TextStyle(
                      color: renk,
                      fontSize: 11.5,
                      fontWeight: FontWeight.w800)),
            ),
            const SizedBox(width: 6),
            Flexible(
              child: Text(etiketAdi(t),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.w700,
                      fontSize: 12.5)),
            ),
          ]),
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Tarama efekti — fotoğraf analiz edilirken radar/sonar tarzı nabız animasyonu
// ---------------------------------------------------------------------------
class _TaramaEfekti extends StatefulWidget {
  const _TaramaEfekti();
  @override
  State<_TaramaEfekti> createState() => _TaramaEfektiState();
}

class _TaramaEfektiState extends State<_TaramaEfekti>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c;
  @override
  void initState() {
    super.initState();
    _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 1800))
      ..repeat();
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 96,
      height: 96,
      child: AnimatedBuilder(
        animation: _c,
        builder: (context, _) {
          return Stack(alignment: Alignment.center, children: [
            for (final gecikme in [0.0, 0.33, 0.66])
              _nabizDairesi((_c.value + gecikme) % 1.0),
            Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.95),
                shape: BoxShape.circle,
              ),
              child: const Icon(Icons.center_focus_strong_rounded,
                  color: Renk.marka, size: 24),
            ),
          ]);
        },
      ),
    );
  }

  Widget _nabizDairesi(double t) {
    final boyut = 44 + t * 52;
    final opaklik = (1 - t).clamp(0.0, 1.0) * 0.8;
    return Container(
      width: boyut,
      height: boyut,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(
            color: Renk.adacayi.withValues(alpha: opaklik), width: 2),
      ),
    );
  }
}

class _Lejant extends StatelessWidget {
  final Color renk;
  final String metin;
  const _Lejant(this.renk, this.metin);
  @override
  Widget build(BuildContext context) {
    return Row(mainAxisSize: MainAxisSize.min, children: [
      Container(
        width: 10,
        height: 10,
        decoration:
            BoxDecoration(color: renk, borderRadius: BorderRadius.circular(3)),
      ),
      const SizedBox(width: 6),
      Text(metin, style: const TextStyle(fontSize: 12, color: Renk.soluk)),
    ]);
  }
}

// ---------------------------------------------------------------------------
// Tepsi özeti — tüm tepsideki kesin alerjenler tek bakışta
// ---------------------------------------------------------------------------
class TepsiOzeti extends StatelessWidget {
  final List<Tespit> tespitler;
  const TepsiOzeti(this.tespitler, {super.key});

  @override
  Widget build(BuildContext context) {
    // alerjen kodu -> (ad, tabak numaraları); sıra ilk görülüşe göre
    final harita = <String, (String, Set<int>)>{};
    for (var i = 0; i < tespitler.length; i++) {
      final t = tespitler[i];
      if (!alerjenBilinir(t)) continue;
      for (final a in [
        ...t.alerjenler,
        for (final alt in t.alternatifler) ...alt.alerjenler,
      ]) {
        harita.putIfAbsent(a.kod, () => (a.ad, <int>{})).$2.add(i + 1);
      }
    }
    final bilinmeyen = tespitler.where((t) => !alerjenBilinir(t)).length;
    final uyariVar = harita.isNotEmpty;

    return Container(
      decoration: BoxDecoration(
        color: uyariVar ? Renk.tehlikeZemin : Renk.yuzey,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
            color:
                uyariVar ? Renk.tehlike.withValues(alpha: 0.25) : Renk.cizgi),
      ),
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(children: [
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: uyariVar ? Renk.tehlike : Renk.notrZemin,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(
                  uyariVar
                      ? Icons.warning_amber_rounded
                      : Icons.fact_check_outlined,
                  color: uyariVar ? Colors.white : Renk.soluk),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                      uyariVar
                          ? 'Bu tepside ${harita.length} alerjen grubu var'
                          : 'Kesin alerjen eşleşmesi yok',
                      style: TextStyle(
                          fontSize: 16.5,
                          fontWeight: FontWeight.w800,
                          color: uyariVar ? Renk.tehlikeKoyu : Renk.murekkep)),
                  const SizedBox(height: 2),
                  Text(
                      // "Alerjen içermez" DENMEZ (proje kuralı)
                      uyariVar
                          ? 'Numaralar fotoğraftaki tabaklarla eşleşir'
                          : 'Bu, alerjen içermediği anlamına gelmez',
                      style:
                          const TextStyle(fontSize: 12.5, color: Renk.soluk)),
                ],
              ),
            ),
          ]),
          if (uyariVar) ...[
            const SizedBox(height: 14),
            Wrap(spacing: 8, runSpacing: 8, children: [
              for (final e in harita.entries)
                _OzetCipi(
                    simge: alerjenSimgesi(e.key),
                    ad: e.value.$1,
                    numaralar: e.value.$2.toList()..sort()),
            ]),
          ],
          if (bilinmeyen > 0) ...[
            const SizedBox(height: 14),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Renk.dikkatZemin,
                borderRadius: BorderRadius.circular(14),
              ),
              child:
                  Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Icon(Icons.help_outline, size: 18, color: Renk.dikkat),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    '$bilinmeyen yemek tanınamadı. Bu yemekler için alerjen '
                    'bilgisi verilemiyor, lütfen yemekhane personeline danışın.',
                    style: const TextStyle(
                        fontSize: 13, color: Renk.dikkat, height: 1.35),
                  ),
                ),
              ]),
            ),
          ],
        ],
      ),
    );
  }
}

class _OzetCipi extends StatelessWidget {
  final String simge;
  final String ad;
  final List<int> numaralar;
  const _OzetCipi(
      {required this.simge, required this.ad, required this.numaralar});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(10, 6, 6, 6),
      decoration: BoxDecoration(
        color: Renk.yuzey,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: Renk.tehlike.withValues(alpha: 0.3)),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Text(simge, style: const TextStyle(fontSize: 15)),
        const SizedBox(width: 6),
        Flexible(
          child: Text(ad,
              style: const TextStyle(
                  fontWeight: FontWeight.w700, color: Renk.tehlikeKoyu)),
        ),
        const SizedBox(width: 6),
        for (final n in numaralar)
          Container(
            margin: const EdgeInsets.only(left: 3),
            width: 22,
            height: 22,
            alignment: Alignment.center,
            decoration: BoxDecoration(
              color: Renk.tehlike.withValues(alpha: 0.12),
              shape: BoxShape.circle,
            ),
            child: Text('$n',
                style: const TextStyle(
                    fontSize: 11.5,
                    fontWeight: FontWeight.w800,
                    color: Renk.tehlikeKoyu)),
          ),
      ]),
    );
  }
}

// ---------------------------------------------------------------------------
// Tabak kartı — fotoğraftaki numarayla eşleşir, önce alerjenler
// ---------------------------------------------------------------------------
/// Dairesel "tanıma güveni" göstergesi — yüzde ortada, halka renk kodlu.
class _GuvenHalkasi extends StatelessWidget {
  final double guven;
  final Color renk;
  const _GuvenHalkasi({required this.guven, required this.renk});

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 52,
      height: 52,
      child: Stack(alignment: Alignment.center, children: [
        SizedBox(
          width: 52,
          height: 52,
          child: CircularProgressIndicator(
            value: guven.clamp(0.0, 1.0),
            strokeWidth: 5,
            strokeCap: StrokeCap.round,
            color: renk,
            backgroundColor: renk.withValues(alpha: 0.14),
          ),
        ),
        Text('%${(guven * 100).round()}',
            style: TextStyle(
                fontSize: 13.5, fontWeight: FontWeight.w800, color: renk)),
      ]),
    );
  }
}

/// Kompakt tabak satırı — Sonuçlar ekranında liste hâlinde kullanılır.
/// Dokununca TespitKarti'nin TAMAMI alt sayfada (bottom sheet) açılır; uzun
/// alerjen detayları artık her zaman açık durmaz (Nazenin'in geri bildirimi).
class TabakSatiri extends StatelessWidget {
  final int no;
  final Tespit t;
  const TabakSatiri({super.key, required this.no, required this.t});

  @override
  Widget build(BuildContext context) {
    final renk = durumRengi(t.durum);
    final bilinir = alerjenBilinir(t);
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(24),
        onTap: () => showModalBottomSheet(
          context: context,
          isScrollControlled: true,
          backgroundColor: Colors.transparent,
          builder: (ctx) => DraggableScrollableSheet(
            initialChildSize: 0.75,
            minChildSize: 0.4,
            maxChildSize: 0.94,
            expand: false,
            builder: (ctx, kaydirma) => Container(
              decoration: const BoxDecoration(
                color: Renk.zemin,
                borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
              ),
              child: Column(children: [
                const Padding(
                  padding: EdgeInsets.only(top: 10),
                  child: _SurukleTutamaci(),
                ),
                Expanded(
                  child: ListView(
                    controller: kaydirma,
                    padding: const EdgeInsets.fromLTRB(14, 10, 14, 24),
                    children: [TespitKarti(no: no, t: t)],
                  ),
                ),
              ]),
            ),
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Row(children: [
            Container(
              width: 32,
              height: 32,
              alignment: Alignment.center,
              decoration: BoxDecoration(color: renk, shape: BoxShape.circle),
              child: Text('$no',
                  style: const TextStyle(
                      color: Colors.white, fontWeight: FontWeight.w800, fontSize: 13.5)),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(kartBasligi(t),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                          fontSize: 15, fontWeight: FontWeight.w700, color: Renk.murekkep)),
                  const SizedBox(height: 2),
                  Text(kartAltBasligi(t),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(fontSize: 11.5, color: Renk.soluk)),
                ],
              ),
            ),
            if (bilinir) ...[
              _GuvenHalkasi(guven: t.guven, renk: renk),
              const SizedBox(width: 6),
            ],
            const Icon(Icons.chevron_right, color: Renk.soluk),
          ]),
        ),
      ),
    );
  }
}

class _SurukleTutamaci extends StatelessWidget {
  const _SurukleTutamaci();
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 40,
      height: 4,
      decoration: BoxDecoration(
          color: Renk.cizgi, borderRadius: BorderRadius.circular(4)),
    );
  }
}

class TespitKarti extends StatelessWidget {
  final int no;
  final Tespit t;
  const TespitKarti({super.key, required this.no, required this.t});

  @override
  Widget build(BuildContext context) {
    final renk = durumRengi(t.durum);
    final bilinir = alerjenBilinir(t);
    final hicKesinYok = bilinir &&
        t.alerjenler.isEmpty &&
        t.alternatifler.every((a) => a.alerjenler.isEmpty);
    final detayVar = t.icerik.isNotEmpty || t.bilgiNotlari.isNotEmpty;

    return Card(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              Container(
                width: 34,
                height: 34,
                alignment: Alignment.center,
                decoration: BoxDecoration(color: renk, shape: BoxShape.circle),
                child: Text('$no',
                    style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.w800,
                        fontSize: 15)),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(kartBasligi(t),
                        style: const TextStyle(
                            fontSize: 17,
                            fontWeight: FontWeight.w800,
                            color: Renk.murekkep)),
                    const SizedBox(height: 2),
                    Text(kartAltBasligi(t),
                        style:
                            const TextStyle(fontSize: 12.5, color: Renk.soluk)),
                  ],
                ),
              ),
              if (bilinir)
                Column(crossAxisAlignment: CrossAxisAlignment.end, children: [
                  _GuvenHalkasi(guven: t.guven, renk: renk),
                  const SizedBox(height: 3),
                  const Text('tanıma güveni',
                      style: TextStyle(fontSize: 10.5, color: Renk.soluk)),
                ]),
            ]),
            if (!bilinir) ...[
              const SizedBox(height: 12),
              const _Kutucuk(
                zemin: Renk.notrZemin,
                ikon: Icons.do_not_disturb_on_outlined,
                renk: Renk.belirsiz,
                metin: 'Bu yemeğin adı belirlenemediği için alerjen bilgisi '
                    'verilemiyor. Lütfen yemekhane personeline danışınız.',
              ),
            ],
            if (t.alerjenler.isNotEmpty) ...[
              const SizedBox(height: 14),
              const _AltBaslik(
                  Icons.warning_amber_rounded, 'Alerjenler', Renk.tehlike),
              const SizedBox(height: 4),
              const Text(
                  'Yemek adının doğruluğundan bağımsız: reçeteden türetilir.',
                  style: TextStyle(fontSize: 11, color: Renk.soluk)),
              const SizedBox(height: 8),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final a in t.alerjenler) AlerjenCipi(a),
              ]),
            ],
            for (final alt in t.alternatifler)
              if (alt.alerjenler.isNotEmpty) ...[
                const SizedBox(height: 12),
                _AltBaslik(Icons.alt_route, '${alt.yemek} ise', Renk.dikkat),
                const SizedBox(height: 8),
                Wrap(spacing: 8, runSpacing: 8, children: [
                  for (final a in alt.alerjenler) AlerjenCipi(a),
                ]),
              ],
            // "Alerjen içermez" DENMEZ (proje kuralı) — yalnızca eşleşme yok denir.
            if (hicKesinYok) ...[
              const SizedBox(height: 12),
              const Text(
                  'Reçetede yasal 14 alerjen grubundan kesin eşleşme yok.',
                  style: TextStyle(fontSize: 13, color: Renk.soluk)),
            ],
            if (t.olasiAlerjenler.isNotEmpty) ...[
              const SizedBox(height: 12),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                    color: Renk.dikkatZemin,
                    borderRadius: BorderRadius.circular(14)),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const _AltBaslik(Icons.help_outline,
                        'Hazırlamaya göre olası', Renk.dikkat),
                    const SizedBox(height: 6),
                    for (final o in t.olasiAlerjenler)
                      Padding(
                        padding: const EdgeInsets.only(top: 2),
                        child: Text('• ${o.ad} — ${o.kosul}',
                            style: const TextStyle(
                                fontSize: 13,
                                color: Renk.murekkep,
                                height: 1.35)),
                      ),
                  ],
                ),
              ),
            ],
            if (detayVar)
              Theme(
                data: Theme.of(context)
                    .copyWith(dividerColor: Colors.transparent),
                child: ExpansionTile(
                  tilePadding: EdgeInsets.zero,
                  childrenPadding: const EdgeInsets.only(bottom: 10),
                  expandedCrossAxisAlignment: CrossAxisAlignment.start,
                  iconColor: Renk.marka,
                  collapsedIconColor: Renk.soluk,
                  title: const Text('İçindekiler ve bilgilendirme',
                      style: TextStyle(
                          fontSize: 13.5,
                          fontWeight: FontWeight.w600,
                          color: Renk.marka)),
                  children: [
                    if (t.icerik.isNotEmpty)
                      Wrap(spacing: 6, runSpacing: 6, children: [
                        for (final m in t.icerik)
                          Container(
                            padding: const EdgeInsets.symmetric(
                                horizontal: 10, vertical: 5),
                            decoration: BoxDecoration(
                              color: Renk.notrZemin,
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(m,
                                style: const TextStyle(
                                    fontSize: 12.5, color: Renk.murekkep)),
                          ),
                      ]),
                    for (final b in t.bilgiNotlari) ...[
                      const SizedBox(height: 10),
                      _Kutucuk(
                        zemin: Renk.bilgiZemin,
                        ikon: Icons.info_outline,
                        renk: Renk.bilgi,
                        baslik: '${b.ad} · yasal 14 alerjen dışı',
                        metin: b.aciklama,
                      ),
                    ],
                  ],
                ),
              )
            else
              const SizedBox(height: 8),
          ],
        ),
      ),
    );
  }
}

class AlerjenCipi extends StatelessWidget {
  final Alerjen a;
  const AlerjenCipi(this.a, {super.key});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 7),
      decoration: BoxDecoration(
        color: Renk.tehlikeZemin,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: Renk.tehlike.withValues(alpha: 0.22)),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Text(alerjenSimgesi(a.kod), style: const TextStyle(fontSize: 15)),
        const SizedBox(width: 7),
        Flexible(
          child: Text.rich(
            TextSpan(children: [
              TextSpan(
                  text: a.ad,
                  style: const TextStyle(
                      fontWeight: FontWeight.w700, color: Renk.tehlikeKoyu)),
              // Alerjenin kaynağını şeffaf göster: "Süt · tereyağı"
              if (kaynakMalzemeler(a).isNotEmpty)
                TextSpan(
                    text: '  ·  ${kaynakMalzemeler(a).join(", ")}',
                    style: const TextStyle(fontSize: 12, color: Renk.soluk)),
            ]),
          ),
        ),
      ]),
    );
  }
}

class _AltBaslik extends StatelessWidget {
  final IconData ikon;
  final String metin;
  final Color renk;
  const _AltBaslik(this.ikon, this.metin, this.renk);
  @override
  Widget build(BuildContext context) {
    return Row(children: [
      Icon(ikon, size: 18, color: renk),
      const SizedBox(width: 6),
      Text(metin,
          style: TextStyle(
              fontWeight: FontWeight.w700, color: renk, fontSize: 13.5)),
    ]);
  }
}

class _Kutucuk extends StatelessWidget {
  final Color zemin, renk;
  final IconData ikon;
  final String? baslik;
  final String metin;
  const _Kutucuk(
      {required this.zemin,
      required this.ikon,
      required this.renk,
      this.baslik,
      required this.metin});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration:
          BoxDecoration(color: zemin, borderRadius: BorderRadius.circular(14)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(ikon, size: 18, color: renk),
        const SizedBox(width: 8),
        Expanded(
          child:
              Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            if (baslik != null) ...[
              Text(baslik!,
                  style: TextStyle(
                      fontWeight: FontWeight.w700, color: renk, fontSize: 13)),
              const SizedBox(height: 3),
            ],
            Text(metin,
                style: const TextStyle(
                    fontSize: 12.5, color: Renk.murekkep, height: 1.4)),
          ]),
        ),
      ]),
    );
  }
}

// ---------------------------------------------------------------------------
// Küçük parçalar
// ---------------------------------------------------------------------------
class BolumBasligi extends StatelessWidget {
  final String metin;
  final int? sayi;
  const BolumBasligi(this.metin, {super.key, this.sayi});
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 6, 4, 10),
      child: Row(children: [
        Text(metin,
            style: const TextStyle(
                fontSize: 15.5,
                fontWeight: FontWeight.w800,
                color: Renk.murekkep)),
        if (sayi != null) ...[
          const SizedBox(width: 8),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
            decoration: BoxDecoration(
                color: Renk.marka.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(10)),
            child: Text('$sayi',
                style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w800,
                    color: Renk.marka)),
          ),
        ],
      ]),
    );
  }
}

class HataKarti extends StatelessWidget {
  final String mesaj;
  final VoidCallback onYenile;
  const HataKarti({super.key, required this.mesaj, required this.onYenile});
  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Renk.tehlikeZemin,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Renk.tehlike.withValues(alpha: 0.25)),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Row(children: [
          Icon(Icons.error_outline, color: Renk.tehlike),
          SizedBox(width: 10),
          Text('Model çalıştırılamadı',
              style: TextStyle(
                  fontWeight: FontWeight.w800,
                  color: Renk.tehlikeKoyu,
                  fontSize: 15.5)),
        ]),
        const SizedBox(height: 6),
        const Text(
            'Cihazda model dosyası yüklenemedi veya fotoğraf çözümlenemedi. '
            'Tekrar deneyin; sorun sürerse uygulamayı yeniden başlatın.',
            style: TextStyle(fontSize: 13, color: Renk.murekkep, height: 1.35)),
        const SizedBox(height: 4),
        Text(mesaj, style: const TextStyle(fontSize: 11.5, color: Renk.soluk)),
        Align(
          alignment: Alignment.centerRight,
          child: TextButton.icon(
              onPressed: onYenile,
              icon: const Icon(Icons.refresh),
              label: const Text('Tekrar dene')),
        ),
      ]),
    );
  }
}

class UyariNotu extends StatelessWidget {
  final String metin;
  const UyariNotu(this.metin, {super.key});
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 6, 4, 0),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Icon(Icons.verified_user_outlined, size: 16, color: Renk.soluk),
        const SizedBox(width: 8),
        Expanded(
          child: Text(metin,
              style: const TextStyle(
                  fontSize: 12, color: Renk.soluk, height: 1.4)),
        ),
      ]),
    );
  }
}

/// Cevabı hangi ağırlığın verdiğini ve süresini gösteren küçük alt not.
///
/// Model adı SUNUCUDAN gelir (`modeller/aktif.txt`), uygulamaya gömülü değil.
/// Sunumda "şu an hangi modeli görüyoruz" sorusu bu satırdan cevaplanır;
/// laptoptan `python model_sec.py <ad>` ile model değişince burası da değişir.
class ModelNotu extends StatelessWidget {
  final String model;
  final int sureMs;
  const ModelNotu({super.key, required this.model, required this.sureMs});

  @override
  Widget build(BuildContext context) {
    final sure = sureMs >= 1000
        ? '${(sureMs / 1000).toStringAsFixed(1)} sn'
        : '$sureMs ms';
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 2, 4, 0),
      child: Row(children: [
        const Icon(Icons.memory_outlined, size: 14, color: Renk.soluk),
        const SizedBox(width: 6),
        Expanded(
          child: Text('Model: $model · $sure',
              style: const TextStyle(fontSize: 11, color: Renk.soluk)),
        ),
      ]),
    );
  }
}
