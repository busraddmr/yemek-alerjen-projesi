import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:yemek_alerjen/api.dart';
import 'package:yemek_alerjen/main.dart';

void main() {
  testWidgets('Ana ekran açılıyor (kamera + galeri butonları)', (tester) async {
    await tester.pumpWidget(const YemekApp());
    expect(find.text('Kamera'), findsOneWidget);
    expect(find.text('Galeri'), findsOneWidget);
  });

  test('Sunucu JSON\'u 3 katmanıyla doğru okunuyor', () {
    final t = Tespit.json({
      'durum': 'tanindi',
      'kategori': 'ana_yemek',
      'yemek': 'Et Döner',
      'guven': 0.91,
      'icerik': ['dana eti', 'tereyağı'],
      'alerjenler': [
        {'kod': 'sut', 'ad': 'Süt', 'malzemeler': ['tereyağı']}
      ],
      'olasi_alerjenler': [
        {'ad': 'Soya', 'kosul': 'hazır dönerse'}
      ],
      'bilgi_notlari': [
        {'ad': 'Sığır eti', 'aciklama': 'alfa-gal'}
      ],
      'alternatifler': [],
      'uyari': 'Reçeteden türetilmiştir.',
    });
    expect(t.alerjenler.first.etiket, 'Süt (tereyağı nedeniyle)');
    expect(t.olasiAlerjenler.length, 1);
    expect(t.bilgiNotlari.first.ad, 'Sığır eti');
  });

  testWidgets('Tespit kartı 3 katmanı gösteriyor', (tester) async {
    final t = Tespit.json({
      'durum': 'tanindi',
      'yemek': 'Etli Bezelye',
      'guven': 0.8,
      'alerjenler': [],
      'bilgi_notlari': [
        {'ad': 'Baklagil', 'aciklama': 'bezelye'}
      ],
      'uyari': 'Personele danışın.',
    });
    await tester.pumpWidget(
        MaterialApp(home: Scaffold(body: TespitKarti(t))));
    expect(find.text('Etli Bezelye'), findsOneWidget);
    expect(find.textContaining('Bilgilendirme'), findsOneWidget);
  });
}
