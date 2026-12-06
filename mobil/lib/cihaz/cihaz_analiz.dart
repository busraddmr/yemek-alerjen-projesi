// Cihaz üzerinde analiz — sunucu/main.py'nin "/analiz" uç noktasının yerel
// karşılığı. Aynı AnalizSonucu/Tespit sözleşmesini üretir; UI katmanı
// (main.dart, bilesenler.dart) sunucu modundan hiç farkı olmadığını bilir.
import 'dart:typed_data';
import '../api.dart';
import 'alerjen_motoru.dart';
import 'model_calistir.dart';

class CihazMotoru {
  final CihazModeli _model = CihazModeli();
  final AlerjenMotoru _alerjen = AlerjenMotoru();
  bool _yuklendi = false;
  String? sonHata;

  bool get hazir => _yuklendi;

  Future<void> hazirla() async {
    if (_yuklendi) return;
    try {
      await Future.wait([_model.yukle(), _alerjen.yukle()]);
      _yuklendi = true;
      sonHata = null;
    } catch (e) {
      sonHata = '$e';
      rethrow;
    }
  }

  Future<AnalizSonucu> analizEt(Uint8List baytlar) async {
    if (!_yuklendi) await hazirla();
    final bas = DateTime.now();
    final ham = await _model.tahmin(baytlar);
    final tespitler = ham.map(_alerjen.tespitiIsle).map(Tespit.json).toList();
    final sureMs = DateTime.now().difference(bas).inMilliseconds;
    return AnalizSonucu(
      tespitler: tespitler,
      model: 'yolo11m_arttırılmıs (cihazda)',
      sureMs: sureMs,
    );
  }
}
