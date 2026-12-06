// Ekran — Bilgi: uygulamanın nasıl çalıştığı + sınırlılıkları.
import 'package:flutter/material.dart';
import '../tema.dart';

class BilgiEkrani extends StatelessWidget {
  const BilgiEkrani({super.key});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 28, 20, 28),
            children: const [
              Text('Nasıl çalışır?',
                  style: TextStyle(
                      fontSize: 24, fontWeight: FontWeight.w800, color: Renk.murekkep)),
              SizedBox(height: 18),
              _AdimKarti(
                no: '1',
                baslik: 'Fotoğraf çekilir',
                metin: 'Tepsinin fotoğrafı telefon kamerasından veya galeriden alınır.',
              ),
              SizedBox(height: 12),
              _AdimKarti(
                no: '2',
                baslik: 'Yemekler tanınır',
                metin: 'Cihazda çalışan bir makine görmesi modeli (YOLO) tepsideki '
                    'yemekleri ve konumlarını tespit eder. İnternete veya bir '
                    'sunucuya ihtiyaç duymaz.',
              ),
              SizedBox(height: 12),
              _AdimKarti(
                no: '3',
                baslik: 'Alerjen bilgisi türetilir',
                metin: 'Tanınan her yemek için, önceden doğrulanmış bir reçete '
                    'veritabanından olası alerjenler çıkarılır.',
              ),
              SizedBox(height: 28),
              Text('Sınırlılıklar',
                  style: TextStyle(
                      fontSize: 18, fontWeight: FontWeight.w800, color: Renk.murekkep)),
              SizedBox(height: 10),
              _SinirlilikSatiri(
                  'Fotoğraftan kesin alerjen tespiti yapılamaz; bilgi reçeteden '
                  'türetilir, doğrulanmamış olabilir.'),
              _SinirlilikSatiri(
                  'Tanınamayan bir yemek için alerjen bilgisi ASLA uydurulmaz — '
                  'yemekhane personeline danışılması istenir.'),
              _SinirlilikSatiri(
                  '"Alerjen eşleşmesi yok" ifadesi, yemeğin alerjen içermediği '
                  'anlamına gelmez.'),
              _SinirlilikSatiri(
                  'Gizli içerik ve çapraz bulaşma görüntüden tespit edilemez.'),
              SizedBox(height: 28),
              _VersiyonNotu(),
            ],
          ),
        ),
      ),
    );
  }
}

class _AdimKarti extends StatelessWidget {
  final String no, baslik, metin;
  const _AdimKarti({required this.no, required this.baslik, required this.metin});
  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Container(
            width: 30,
            height: 30,
            alignment: Alignment.center,
            decoration: const BoxDecoration(color: Renk.marka, shape: BoxShape.circle),
            child: Text(no,
                style: const TextStyle(
                    color: Colors.white, fontWeight: FontWeight.w800, fontSize: 13)),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(baslik,
                    style: const TextStyle(
                        fontSize: 15, fontWeight: FontWeight.w700, color: Renk.murekkep)),
                const SizedBox(height: 4),
                Text(metin,
                    style: const TextStyle(fontSize: 12.5, color: Renk.soluk, height: 1.4)),
              ],
            ),
          ),
        ]),
      ),
    );
  }
}

class _SinirlilikSatiri extends StatelessWidget {
  final String metin;
  const _SinirlilikSatiri(this.metin);
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Icon(Icons.info_outline, size: 16, color: Renk.dikkat),
        const SizedBox(width: 8),
        Expanded(
            child: Text(metin,
                style: const TextStyle(fontSize: 12.5, color: Renk.murekkep, height: 1.4))),
      ]),
    );
  }
}

class _VersiyonNotu extends StatelessWidget {
  const _VersiyonNotu();
  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Text('Yemek & Alerjen · İstanbul Sabahattin Zaim Üniversitesi',
          style: TextStyle(fontSize: 11.5, color: Renk.soluk)),
    );
  }
}
