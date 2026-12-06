import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:yemek_alerjen/api.dart';
import 'package:yemek_alerjen/bilesenler.dart';
import 'package:yemek_alerjen/main.dart';
import 'package:yemek_alerjen/tema.dart';

Tespit _tespit(Map<String, dynamic> j) => Tespit.json(j);

Widget _sar(Widget w) => MaterialApp(
    theme: uygulamaTemasi(),
    home: Scaffold(body: SingleChildScrollView(child: w)));

void main() {
  testWidgets(
      'Karşılama -> Ana iskelet -> Tara sekmesi (kamera, galeri, örnek)',
      (tester) async {
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(const YemekApp());
    await tester.pumpAndSettle();
    // İlk açılış: karşılama ekranı
    expect(find.text('Analize Başla'), findsOneWidget);
    await tester.tap(find.text('Analize Başla'));
    await tester.pumpAndSettle();
    // Ana iskelet açıldı, "Tara" sekmesine geç
    await tester.tap(find.text('Tara'));
    await tester.pumpAndSettle();
    expect(find.text('Tepsinin fotoğrafını çek'), findsOneWidget);
    // Boş-ekran kartı viewport'u doldurduğu için butonlar aşağıda kalabilir.
    await tester.drag(find.byType(ListView), const Offset(0, -400));
    await tester.pumpAndSettle();
    expect(find.text('Fotoğraf Çek'), findsOneWidget);
    expect(find.text('Galeriden Seç'), findsOneWidget);
    expect(find.text('Örnek Tepsiyle Dene'), findsOneWidget);
  });

  test('Sunucu JSON\'u 3 katmanı ve kutuyla doğru okunuyor', () {
    final t = _tespit({
      'durum': 'tanindi',
      'kategori': 'ana_yemek',
      'yemek': 'Et Döner',
      'guven': 0.91,
      'kutu': {'x': 0.5, 'y': 0.4, 'g': 0.2, 'y2': 0.3},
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
    // API'de yükseklik alanının adı 'y2'
    expect(t.kutu!.h, 0.3);
    expect(t.kutu!.x, 0.5);
  });

  test('Kutu yoksa çökmez', () {
    final t = _tespit({'durum': 'taninamadi', 'guven': 0.1});
    expect(t.kutu, isNull);
  });

  test('Başlıklar duruma göre doğru', () {
    final belirsiz =
        _tespit({'durum': 'kategori_belirsiz', 'kategori': 'ana_yemek'});
    expect(kartBasligi(belirsiz), 'Diğer Ana Yemek');
    expect(alerjenBilinir(belirsiz), isFalse);
    expect(etiketAdi(_tespit({'durum': 'tanindi', 'yemek': 'Pilav'})), 'Pilav');
  });

  testWidgets('Tabak kartı: alerjen + açılır bilgilendirme', (tester) async {
    final t = _tespit({
      'durum': 'tanindi',
      'kategori': 'ana_yemek',
      'yemek': 'Et Döner',
      'guven': 0.8,
      'alerjenler': [
        {'kod': 'sut', 'ad': 'Süt', 'malzemeler': ['tereyağı']}
      ],
      'bilgi_notlari': [
        {'ad': 'Sığır eti', 'aciklama': 'alfa-gal'}
      ],
      'icerik': ['dana eti'],
    });
    await tester.pumpWidget(_sar(TespitKarti(no: 1, t: t)));
    expect(find.text('Et Döner'), findsOneWidget);
    expect(find.text('Alerjenler'), findsOneWidget);
    expect(find.text('İçindekiler ve bilgilendirme'), findsOneWidget);
  });

  testWidgets('KURAL: tanınmayan yemekte alerjen gösterilmez, personel uyarısı var',
      (tester) async {
    final t = _tespit({
      'durum': 'kategori_belirsiz',
      'kategori': 'tatli',
      'guven': 0.5,
      // sunucu boş gönderir; boş olmasa bile kart göstermemeli
      'alerjenler': [],
    });
    await tester.pumpWidget(_sar(TespitKarti(no: 2, t: t)));
    expect(find.text('Alerjenler'), findsNothing);
    expect(find.textContaining('personeline'), findsOneWidget);
  });

  testWidgets('KURAL: "alerjen içermez" denmez', (tester) async {
    final t = _tespit({
      'durum': 'tanindi',
      'kategori': 'ana_yemek',
      'yemek': 'Taze Fasulye',
      'guven': 0.9,
      'alerjenler': [],
    });
    await tester.pumpWidget(_sar(Column(children: [
      TepsiOzeti([t]),
      TespitKarti(no: 1, t: t),
    ])));
    expect(find.textContaining('içermez'), findsNothing);
    expect(find.textContaining('içermediği anlamına gelmez'), findsOneWidget);
  });

  testWidgets('Tepsi özeti alerjenleri tabak numarasıyla birleştirir',
      (tester) async {
    final a = _tespit({
      'durum': 'tanindi',
      'yemek': 'Puding',
      'guven': 0.9,
      'alerjenler': [
        {'kod': 'sut', 'ad': 'Süt'},
        {'kod': 'gluten', 'ad': 'Glüten'}
      ],
    });
    final b = _tespit({
      'durum': 'tanindi',
      'yemek': 'Makarna',
      'guven': 0.9,
      'alerjenler': [
        {'kod': 'gluten', 'ad': 'Glüten'}
      ],
    });
    await tester.pumpWidget(_sar(TepsiOzeti([a, b])));
    expect(find.text('Bu tepside 2 alerjen grubu var'), findsOneWidget);
  });
}
