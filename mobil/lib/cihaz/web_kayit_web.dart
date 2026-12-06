// SADECE WEB: bu Flutter sürümünde flutter_onnxruntime'ın web eklentisi
// otomatik kod üretimine (web_plugin_registrant.dart) dahil olmuyor —
// MissingPluginException("createSession") veriyordu. Elle kaydediyoruz.
// Android/iOS/masaüstünde bu dosya hiç derlenmez (bkz. web_kayit.dart'taki
// koşullu import), oralarda native eklenti zaten otomatik çalışıyor.
import 'package:flutter_onnxruntime/web/flutter_onnxruntime_web_plugin.dart';
import 'package:flutter_web_plugins/flutter_web_plugins.dart';

void webPluginKaydiniYap() {
  FlutterOnnxruntimeWebPlugin.registerWith(webPluginRegistrar);
}
