// Alerjen türetme + eşik mantığı — alerjen_hesapla.py ve sunucu/main.py'nin
// Dart karşılığı. Cihazda (internet olmadan) çalışır; bundled JSON'lardan
// okur. Kurallar BİREBİR aynı kalmalı (md.4/md.8/md.9): alerjen reçeteden
// türetilir, uydurulmaz; "alerjen içermez" denmez; tanınamayan/"_diger"
// yemekte alerjen üretilmez.
import 'dart:convert';
import 'package:flutter/services.dart' show rootBundle;
import 'model_calistir.dart';

const double tau1 = 0.60; // alt sınıf güven eşiği
const double tau2 = 0.30; // kategori güven eşiği
const double delta = 0.15; // top1/top2 farkı bundan küçükse "kararsız"

const String uyariMetni =
    'Bu bilgi reçeteden türetilmiştir; kesin içerik için yemekhane '
    'personeline danışınız. Alerjeniniz varsa personele doğrulatınız.';

const List<String> _kategoriOnekleri = [
  'yardimci_yemek', 'ana_yemek', 'yan_urun', 'tatli', 'corba',
];

String _kategori(String sinifAdi) {
  for (final k in _kategoriOnekleri) {
    if (sinifAdi.startsWith(k)) return k;
  }
  final i = sinifAdi.lastIndexOf('_');
  return i > 0 ? sinifAdi.substring(0, i) : sinifAdi;
}

class AlerjenMotoru {
  Map<String, dynamic>? _gruplar;
  Map<String, dynamic>? _icerikAlerjen;
  Map<String, dynamic>? _yemekler;
  Map<String, dynamic>? _ekGruplar;
  Map<String, dynamic>? _ekEslestirme;

  bool get hazir => _yemekler != null;

  Future<void> yukle() async {
    if (hazir) return;
    final g = jsonDecode(await rootBundle.loadString('assets/veritabani/alerjen_gruplari.json'));
    final i = jsonDecode(await rootBundle.loadString('assets/veritabani/icerik_alerjen.json'));
    final y = jsonDecode(await rootBundle.loadString('assets/veritabani/yemekler.json'));
    final e = jsonDecode(await rootBundle.loadString('assets/veritabani/ek_duyarliliklar.json'));
    _gruplar = g['gruplar'] as Map<String, dynamic>;
    _icerikAlerjen = i['eslestirme'] as Map<String, dynamic>;
    _yemekler = y['yemekler'] as Map<String, dynamic>;
    _ekGruplar = e['gruplar'] as Map<String, dynamic>;
    _ekEslestirme = e['eslestirme'] as Map<String, dynamic>;
  }

  /// alerjen_hesapla.py alerjen_turet'in karşılığı. Yemek veritabanında
  /// yoksa (diğer/tanınamadı) null döner.
  Map<String, dynamic>? _alerjenBlogu(String yemekAnahtari) {
    final yemek = _yemekler![yemekAnahtari] as Map<String, dynamic>?;
    if (yemek == null) return null;

    final icerik = (yemek['icerik'] as List).map((e) => e.toString()).toList();
    final kodMalzeme = <String, List<String>>{};
    for (final malzeme in icerik) {
      final anahtar = malzeme.trim().toLowerCase();
      final kodlar = _icerikAlerjen![anahtar] as List?;
      if (kodlar == null) continue;
      for (final kod in kodlar) {
        final liste = kodMalzeme.putIfAbsent(kod as String, () => []);
        if (!liste.contains(malzeme)) liste.add(malzeme);
      }
    }
    final alerjenler = kodMalzeme.entries
        .map((e) => {
              'kod': e.key,
              'ad': _gruplar![e.key]['ad'],
              'malzemeler': e.value,
            })
        .toList();

    final olasi = <Map<String, dynamic>>[];
    for (final giris in (yemek['olasi_alerjenler'] as List? ?? [])) {
      final anahtar = (giris['malzeme'] as String).trim().toLowerCase();
      final kodlar = _icerikAlerjen![anahtar] as List? ?? [];
      for (final kod in kodlar) {
        olasi.add({
          'kod': kod,
          'ad': _gruplar![kod]['ad'],
          'malzeme': giris['malzeme'],
          'kosul': giris['kosul'] ?? '',
        });
      }
    }

    final bilgiMap = <String, List<String>>{};
    for (final malzeme in icerik) {
      final anahtar = malzeme.trim().toLowerCase();
      final gruplar = _ekEslestirme![anahtar] as List? ?? [];
      for (final grup in gruplar) {
        final liste = bilgiMap.putIfAbsent(grup as String, () => []);
        if (!liste.contains(malzeme)) liste.add(malzeme);
      }
    }
    final bilgiNotlari = bilgiMap.entries
        .map((e) => {
              'ad': _ekGruplar![e.key]['ad'],
              'aciklama': _ekGruplar![e.key]['aciklama'],
              'malzemeler': e.value,
            })
        .toList();

    return {
      'yemek': yemek['ad'],
      'icerik': icerik,
      'alerjenler': alerjenler,
      'olasi_alerjenler': olasi,
      'bilgi_notlari': bilgiNotlari,
    };
  }

  /// sunucu/main.py tespiti_isle'nin karşılığı: ham tespiti API_SOZLESMESI
  /// formatında bir Map'e çevirir (Tespit.json ile doğrudan okunabilir).
  Map<String, dynamic> tespitiIsle(HamTespit t) {
    final sinifAdi = cihazSiniflari[t.sinifId];
    final kategori = _kategori(sinifAdi);
    final (cx, cy, g, h) = t.kutu;

    final temel = <String, dynamic>{
      'kategori': kategori,
      'yemek': null,
      'guven': t.guven,
      'kutu': {'x': cx, 'y': cy, 'g': g, 'y2': h},
      'icerik': [],
      'alerjenler': [],
      'olasi_alerjenler': [],
      'bilgi_notlari': [],
      'alternatifler': [],
      'uyari': uyariMetni,
    };

    // 1) 'diğer' sınıfı: kategori biliniyor ama yemek adı yok (md.9)
    if (sinifAdi.endsWith('_diger')) {
      temel['durum'] = 'kategori_belirsiz';
      temel['uyari'] = 'Yemek tanınamadı. Lütfen yemekhane personeline danışınız.';
      return temel;
    }

    // 2) Çok düşük güven: kategori bile söylenemiyor
    if (t.guven < tau2) {
      temel['durum'] = 'taninamadi';
      temel['kategori'] = null;
      temel['uyari'] = 'Yemek tanınamadı. Lütfen yemekhane personeline danışınız.';
      return temel;
    }

    // 3) Kararsız: top-1 ile top-2 yakın -> iki yemeği birlikte göster (md.10)
    final fark = t.guven - t.guvenTop2;
    if (fark < delta && t.top2SinifId != null) {
      final top2Adi = cihazSiniflari[t.top2SinifId!];
      if (!top2Adi.endsWith('_diger')) {
        temel['durum'] = 'kararsiz';
        final a1 = _alerjenBlogu(sinifAdi);
        if (a1 != null) {
          temel['yemek'] = a1['yemek'];
          temel['icerik'] = a1['icerik'];
          temel['alerjenler'] = a1['alerjenler'];
          temel['olasi_alerjenler'] = a1['olasi_alerjenler'];
          temel['bilgi_notlari'] = a1['bilgi_notlari'];
        }
        final a2 = _alerjenBlogu(top2Adi);
        if (a2 != null) {
          (temel['alternatifler'] as List).add({
            'yemek': a2['yemek'],
            'guven': t.guvenTop2,
            'icerik': a2['icerik'],
            'alerjenler': a2['alerjenler'],
          });
        }
        return temel;
      }
    }

    // 4) Alt sınıf güveni eşik altı ama kategori biliniyor -> kategori_belirsiz
    if (t.guven < tau1) {
      temel['durum'] = 'kategori_belirsiz';
      temel['uyari'] = '$kategori — yemek tanınamadı. Lütfen yemekhane personeline danışınız.';
      return temel;
    }

    // 5) Güvenle tanındı
    final a = _alerjenBlogu(sinifAdi);
    temel['durum'] = 'tanindi';
    if (a != null) {
      temel['yemek'] = a['yemek'];
      temel['icerik'] = a['icerik'];
      temel['alerjenler'] = a['alerjenler'];
      temel['olasi_alerjenler'] = a['olasi_alerjenler'];
      temel['bilgi_notlari'] = a['bilgi_notlari'];
    }
    return temel;
  }
}
