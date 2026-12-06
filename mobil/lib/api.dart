// Sunucu iletişimi + veri modelleri (API_SOZLESMESI.md ile birebir).
import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

// ---------------------------------------------------------------------------
// SUNUCU ADRESİ — laptopun yerel IP'si. Uygulamadaki ⚙ (ayarlar) butonundan
// değiştirilir ve telefonda kalıcı saklanır; yeniden derlemek gerekmez.
// IP seçenekleri (ipconfig ile teyit et, değişebilir):
//   Aynı Wi-Fi ağındayken      -> laptop = 192.168.1.110   (şu anki varsayılan)
//   LAPTOP hotspot açarsa      -> laptop = 192.168.137.1
//   TELEFON hotspot açarsa     -> laptop = 192.168.43.x    (ipconfig'e bak)
//   Android emülatörü          -> laptop = 10.0.2.2
// Yanlışsa uygulamayı silme: ⚙ ayarlar ekranından değiştir, telefonda saklanır.
// ---------------------------------------------------------------------------
const String varsayilanSunucuUrl = 'http://192.168.1.110:8000';
String sunucuUrl = varsayilanSunucuUrl;
const String _anahtar = 'sunucu_url';

Future<void> sunucuUrlYukle() async {
  final p = await SharedPreferences.getInstance();
  sunucuUrl = p.getString(_anahtar) ?? varsayilanSunucuUrl;
}

Future<void> sunucuUrlKaydet(String url) async {
  var u = url.trim();
  if (!u.startsWith('http')) u = 'http://$u';
  if (u.endsWith('/')) u = u.substring(0, u.length - 1);
  sunucuUrl = u;
  final p = await SharedPreferences.getInstance();
  await p.setString(_anahtar, u);
}

/// Sunucu ayakta mı? (/saglik uç noktası)
Future<bool> sunucuyuDene() async {
  try {
    final y = await http
        .get(Uri.parse('$sunucuUrl/saglik'))
        .timeout(const Duration(seconds: 4));
    return y.statusCode == 200;
  } catch (_) {
    return false;
  }
}

class Alerjen {
  final String kod;
  final String ad;
  final List<String> malzemeler; // alerjeni tetikleyen malzemeler
  Alerjen(this.kod, this.ad, this.malzemeler);
  factory Alerjen.json(Map<String, dynamic> j) => Alerjen(
        j['kod'] ?? '',
        j['ad'] ?? '',
        (j['malzemeler'] as List? ?? []).map((e) => e.toString()).toList(),
      );

  /// "Süt (tereyağı nedeniyle)" — kaynağı şeffaf göster
  String get etiket =>
      malzemeler.isEmpty ? ad : '$ad (${malzemeler.join(", ")} nedeniyle)';
}

class OlasiAlerjen {
  final String ad;
  final String kosul;
  OlasiAlerjen(this.ad, this.kosul);
  factory OlasiAlerjen.json(Map<String, dynamic> j) =>
      OlasiAlerjen(j['ad'] ?? '', j['kosul'] ?? '');
}

class BilgiNotu {
  final String ad;
  final String aciklama;
  BilgiNotu(this.ad, this.aciklama);
  factory BilgiNotu.json(Map<String, dynamic> j) =>
      BilgiNotu(j['ad'] ?? '', j['aciklama'] ?? '');
}

class Alternatif {
  final String yemek;
  final List<Alerjen> alerjenler;
  Alternatif(this.yemek, this.alerjenler);
  factory Alternatif.json(Map<String, dynamic> j) => Alternatif(
        j['yemek'] ?? '',
        (j['alerjenler'] as List? ?? [])
            .map((a) => Alerjen.json(a))
            .toList(),
      );
}

/// Tespit kutusu — sunucudan normalize (0-1) gelir: merkez x,y + genişlik,yükseklik.
/// (API'de yükseklik alanının adı 'y2'; bkz. sunucu/main.py tespiti_isle.)
class Kutu {
  final double x, y, g, h;
  const Kutu(this.x, this.y, this.g, this.h);
  static Kutu? json(dynamic j) {
    if (j is! Map) return null;
    double d(dynamic v) => (v as num? ?? 0).toDouble();
    return Kutu(d(j['x']), d(j['y']), d(j['g']), d(j['y2']));
  }
}

class Tespit {
  final String durum; // tanindi | kararsiz | kategori_belirsiz | taninamadi
  final String? kategori;
  final String? yemek;
  final double guven;
  final List<String> icerik;
  final List<Alerjen> alerjenler;
  final List<OlasiAlerjen> olasiAlerjenler;
  final List<BilgiNotu> bilgiNotlari;
  final List<Alternatif> alternatifler;
  final String uyari;
  final Kutu? kutu;

  Tespit({
    required this.durum,
    this.kategori,
    this.yemek,
    required this.guven,
    required this.icerik,
    required this.alerjenler,
    required this.olasiAlerjenler,
    required this.bilgiNotlari,
    required this.alternatifler,
    required this.uyari,
    this.kutu,
  });

  factory Tespit.json(Map<String, dynamic> j) => Tespit(
        durum: j['durum'] ?? 'taninamadi',
        kategori: j['kategori'],
        yemek: j['yemek'],
        guven: (j['guven'] ?? 0).toDouble(),
        icerik: (j['icerik'] as List? ?? []).map((e) => e.toString()).toList(),
        alerjenler: (j['alerjenler'] as List? ?? [])
            .map((a) => Alerjen.json(a))
            .toList(),
        olasiAlerjenler: (j['olasi_alerjenler'] as List? ?? [])
            .map((a) => OlasiAlerjen.json(a))
            .toList(),
        bilgiNotlari: (j['bilgi_notlari'] as List? ?? [])
            .map((b) => BilgiNotu.json(b))
            .toList(),
        alternatifler:(j['alternatifler'] as List? ?? [])
            .map((a) => Alternatif.json(a))
            .toList(),
        uyari: j['uyari'] ?? '',
        kutu: Kutu.json(j['kutu']),
      );
}

/// Bir analizin sonucu: tespitler + CEVABI HANGİ MODELİN verdiği.
///
/// Model adı sunucudan gelir (`modeller/aktif.txt`), uygulamaya gömülü DEĞİL.
/// Böylece laptoptan `python model_sec.py <ad>` ile model değiştirilince
/// telefon yeniden derlenmeden yeni modeli kullanır ve ekranda onun adını
/// gösterir — sunumda "hangi modeli görüyoruz" sorusunun cevabı budur.
class AnalizSonucu {
  final List<Tespit> tespitler;
  final String model;
  final int sureMs;

  const AnalizSonucu({
    required this.tespitler,
    required this.model,
    required this.sureMs,
  });
}

/// Fotoğrafı sunucuya gönderir, tespitleri ve kullanılan modeli döndürür.
///
/// Dosya YOLU yerine BAYT alır: `dart:io`/`File` yalnızca mobil ve masaüstünde
/// vardır, web'de yoktur. Baytla çalışınca aynı kod Android'de de tarayıcıda da
/// çalışır — arayüzü PC'de Chrome'da açıp geliştirebilmek için gerekli.
Future<AnalizSonucu> analizEt(Uint8List baytlar, {String dosyaAdi = 'tepsi.jpg'}) async {
  final istek = http.MultipartRequest('POST', Uri.parse('$sunucuUrl/analiz'));
  istek.files.add(http.MultipartFile.fromBytes('dosya', baytlar, filename: dosyaAdi));

  final yanit = await istek.send().timeout(const Duration(seconds: 30));
  final govde = await yanit.stream.bytesToString();
  final veri = jsonDecode(govde) as Map<String, dynamic>;

  if (veri['basarili'] != true) {
    throw Exception(veri['hata'] ?? 'Bilinmeyen sunucu hatası');
  }
  return AnalizSonucu(
    tespitler: (veri['tespitler'] as List).map((t) => Tespit.json(t)).toList(),
    model: (veri['model'] ?? '-').toString(),
    sureMs: (veri['sure_ms'] as num?)?.round() ?? 0,
  );
}
