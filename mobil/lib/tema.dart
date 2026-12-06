// Renk paleti, tema ve görünüm yardımcıları — tasarım tek yerden değişir.
//
// Tasarım dili: koyu orman yeşili zemin + adaçayı vurgu rengi,
// Plus Jakarta Sans tipografi, ferah boşluklu yuvarlatılmış kartlar.
import 'package:flutter/material.dart';
import 'api.dart';

/// Tipografi ailesi — assets/fonts altında GÖMÜLÜ (pubspec.yaml), internet
/// gerektirmez. google_fonts paketi bunun yerine çalışma anında CDN'den
/// indirirdi; offline demo/APK için uygun değildi, bu yüzden tercih edilmedi.
const String yaziAilesi = 'Plus Jakarta Sans';

class Renk {
  // Marka — parlak orman yeşili (birincil, koyu zeminde kontrast için
  // aydınlatıldı) + adaçayı yeşili (ikincil/vurgu)
  static const marka = Color(0xFF4F9574);
  static const markaKoyu = Color(0xFF0D1B13);
  static const adacayi = Color(0xFFAEC7A6);
  static const adacayiZemin = Color(0xFF1E3528);

  static const zemin = Color(0xFF11201A); // koyu orman yeşili zemin
  static const yuzey = Color(0xFF1A2B22); // kart yüzeyi, zeminden bir ton açık
  static const murekkep = Color(0xFFEFF3EC);
  static const soluk = Color(0xFFA3B29E);
  static const cizgi = Color(0xFF2B3D32);

  static const tehlike = Color(0xFFE2897E); // yumuşak kırmızı (koyu zeminde)
  static const tehlikeKoyu = Color(0xFFF0A79D);
  static const tehlikeZemin = Color(0xFF3B211D);
  static const dikkat = Color(0xFFE3A862); // pastel turuncu (metin tonu)
  static const dikkatZemin = Color(0xFF3A2C16); // pastel turuncu zemin
  static const bilgi = Color(0xFF7FB0CE);
  static const bilgiZemin = Color(0xFF1C2E36);
  static const notrZemin = Color(0xFF1E2A21);

  // Tespit durumları
  static const tanindi = Color(0xFF55A67D);
  static const kararsiz = Color(0xFFE3A862);
  static const belirsiz = Color(0xFF8E9A8A);
  static const taninamadi = Color(0xFF6B766A);
}

ThemeData uygulamaTemasi() {
  final sema = ColorScheme.fromSeed(
      seedColor: Renk.marka,
      brightness: Brightness.dark,
      primary: Renk.marka,
      secondary: Renk.adacayi,
      surface: Renk.yuzey);
  final yuvarlak = RoundedRectangleBorder(borderRadius: BorderRadius.circular(18));
  const yazi = TextStyle(
      fontFamily: yaziAilesi, fontSize: 15, fontWeight: FontWeight.w600);
  return ThemeData(
    useMaterial3: true,
    colorScheme: sema,
    scaffoldBackgroundColor: Renk.zemin,
    fontFamily: yaziAilesi,
    cardTheme: CardThemeData(
      color: Renk.yuzey,
      elevation: 3,
      shadowColor: Renk.markaKoyu.withValues(alpha: 0.10),
      surfaceTintColor: Colors.transparent,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(24),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
          minimumSize: const Size.fromHeight(56), shape: yuvarlak, textStyle: yazi),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size.fromHeight(56),
        shape: yuvarlak,
        textStyle: yazi,
        side: const BorderSide(color: Renk.marka, width: 1.4),
      ),
    ),
  );
}

// ---------------------------------------------------------------------------
// Tespit -> metin / renk
// ---------------------------------------------------------------------------
const _kategoriAdi = {
  'ana_yemek': 'Ana yemek',
  'yardimci_yemek': 'Yardımcı yemek',
  'tatli': 'Tatlı',
  'corba': 'Çorba',
  'yan_urun': 'Yan ürün',
};

String kategoriAdi(String? kod) => _kategoriAdi[kod] ?? 'Yemek';

/// Model "_diğer" alt sınıfını (ör. corba_diger) bulduğunda -> "Diğer Çorba".
/// Yemek adı UYDURULMAZ (md.9); yalnızca kategori + "diğer" söylenir.
const _digerAdi = {
  'ana_yemek': 'Diğer Ana Yemek',
  'yardimci_yemek': 'Diğer Yardımcı Yemek',
  'tatli': 'Diğer Tatlı',
  'corba': 'Diğer Çorba',
  'yan_urun': 'Diğer Yan Ürün',
};

String digerAdi(String? kod) => _digerAdi[kod] ?? 'Diğer Yemek';

/// Alerjen bilgisi yalnızca yemek tanındıysa verilebilir (md.8 / md.9).
bool alerjenBilinir(Tespit t) => t.durum == 'tanindi' || t.durum == 'kararsiz';

Color durumRengi(String durum) => switch (durum) {
      'tanindi' => Renk.tanindi,
      'kararsiz' => Renk.kararsiz,
      'kategori_belirsiz' => Renk.belirsiz,
      _ => Renk.taninamadi,
    };

String _alternatif(Tespit t) =>
    t.alternatifler.isNotEmpty ? t.alternatifler.first.yemek : '?';

/// "Puding (Çikolatalı)" -> "Puding": fotoğraf etiketi kısa olsun.
String _kisa(String? ad) {
  if (ad == null) return '?';
  final i = ad.indexOf(' (');
  return i > 0 ? ad.substring(0, i) : ad;
}

/// Fotoğraftaki kısa etiket.
String etiketAdi(Tespit t) => switch (t.durum) {
      'tanindi' => _kisa(t.yemek),
      'kararsiz' => '${_kisa(t.yemek)} / ${_kisa(_alternatif(t))}',
      'kategori_belirsiz' => digerAdi(t.kategori),
      _ => '?',
    };

/// Kart başlığı.
String kartBasligi(Tespit t) => switch (t.durum) {
      'tanindi' => t.yemek ?? '—',
      'kararsiz' => '${t.yemek ?? "?"} ya da ${_alternatif(t)}',
      'kategori_belirsiz' => digerAdi(t.kategori),
      _ => 'Tanınamayan yemek',
    };

/// Kart alt satırı.
String kartAltBasligi(Tespit t) => switch (t.durum) {
      'tanindi' => '${kategoriAdi(t.kategori)} · Tanındı',
      'kararsiz' => '${kategoriAdi(t.kategori)} · İki yemekten biri olabilir',
      'kategori_belirsiz' => 'Yemek adı belirlenemedi',
      _ => 'Kategori de belirlenemedi',
    };

/// Alerjen grubu simgesi (TGK Ek-1'in 14 grubu).
String alerjenSimgesi(String kod) => switch (kod) {
      'gluten' => '🌾',
      'sut' => '🥛',
      'yumurta' => '🥚',
      'balik' => '🐟',
      'kabuklu' => '🦐',
      'yumusakca' => '🦑',
      'yer_fistigi' => '🥜',
      'sert_kabuklu_yemis' => '🌰',
      'soya' => '🌱',
      'kereviz' => '🥬',
      'hardal' => '🟡',
      'susam' => '⚪',
      'sulfit' => '🍷',
      'acibakla' => '🌼',
      _ => '⚠️',
    };

/// Alerjeni tetikleyen malzemeler; alerjen adıyla aynı olanlar atılır
/// ("Süt · süt" yerine sadece "Süt", ama "Süt · tereyağı" kalır).
List<String> kaynakMalzemeler(Alerjen a) {
  final ad = a.ad.toLowerCase();
  return a.malzemeler.where((m) => !ad.startsWith(m.toLowerCase())).toList();
}
