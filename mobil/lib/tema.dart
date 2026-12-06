// Renk paleti, tema ve görünüm yardımcıları — tasarım tek yerden değişir.
import 'package:flutter/material.dart';
import 'api.dart';

class Renk {
  static const marka = Color(0xFF0F766E);
  static const markaKoyu = Color(0xFF134E4A);
  static const zemin = Color(0xFFF6F4EF); // sıcak kırık beyaz
  static const yuzey = Colors.white;
  static const murekkep = Color(0xFF1F2933);
  static const soluk = Color(0xFF6B7280);
  static const cizgi = Color(0xFFE7E3DA);

  static const tehlike = Color(0xFFC62828);
  static const tehlikeKoyu = Color(0xFF8E1B1B);
  static const tehlikeZemin = Color(0xFFFDECEC);
  static const dikkat = Color(0xFFB45309);
  static const dikkatZemin = Color(0xFFFFF4E5);
  static const bilgi = Color(0xFF1D4ED8);
  static const bilgiZemin = Color(0xFFEFF4FF);
  static const notrZemin = Color(0xFFF1F5F9);

  // Tespit durumları
  static const tanindi = Color(0xFF15803D);
  static const kararsiz = Color(0xFFD97706);
  static const belirsiz = Color(0xFF64748B);
  static const taninamadi = Color(0xFF9CA3AF);
}

ThemeData uygulamaTemasi() {
  final sema = ColorScheme.fromSeed(
      seedColor: Renk.marka, primary: Renk.marka, surface: Renk.yuzey);
  final yuvarlak = RoundedRectangleBorder(borderRadius: BorderRadius.circular(16));
  const yazi = TextStyle(fontSize: 15, fontWeight: FontWeight.w600);
  return ThemeData(
    useMaterial3: true,
    colorScheme: sema,
    scaffoldBackgroundColor: Renk.zemin,
    cardTheme: CardThemeData(
      color: Renk.yuzey,
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: const BorderSide(color: Renk.cizgi),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
          minimumSize: const Size.fromHeight(54), shape: yuvarlak, textStyle: yazi),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size.fromHeight(54),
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
      'kategori_belirsiz' => '${kategoriAdi(t.kategori)} ?',
      _ => '?',
    };

/// Kart başlığı.
String kartBasligi(Tespit t) => switch (t.durum) {
      'tanindi' => t.yemek ?? '—',
      'kararsiz' => '${t.yemek ?? "?"} ya da ${_alternatif(t)}',
      'kategori_belirsiz' => kategoriAdi(t.kategori),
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
