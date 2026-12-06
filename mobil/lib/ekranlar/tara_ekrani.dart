// Ekran 2b / "Tara" sekmesi — fotoğraf çek / galeriden seç / örnek tepsiyle
// dene aksiyonları. Gerçek canlı kamera önizlemesi yok: image_picker native
// kamera uygulamasını açar (proje image_picker etrafında kurulu, bkz. md
// "mevcut teknik yapı korunsun").
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../bilesenler.dart';
import '../tema.dart';

class TaraEkrani extends StatelessWidget {
  final bool yukleniyor;
  final void Function(ImageSource kaynak) onSec;
  final VoidCallback onOrnek;
  const TaraEkrani(
      {super.key,
      required this.yukleniyor,
      required this.onSec,
      required this.onOrnek});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 28, 20, 28),
            children: [
              const Text('Tepsini Tara',
                  style: TextStyle(
                      fontSize: 24, fontWeight: FontWeight.w800, color: Renk.murekkep)),
              const SizedBox(height: 6),
              const Text('Tepsinin fotoğrafını üstten, tek başına ve iyi ışıkta çek.',
                  style: TextStyle(fontSize: 13.5, color: Renk.soluk)),
              const SizedBox(height: 22),
              const BosEkran(),
              const SizedBox(height: 22),
              SizedBox(
                width: double.infinity,
                child: FilledButton.icon(
                  onPressed: yukleniyor ? null : () => onSec(ImageSource.camera),
                  icon: const Icon(Icons.photo_camera),
                  label: const Text('Fotoğraf Çek'),
                ),
              ),
              const SizedBox(height: 10),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  onPressed: yukleniyor ? null : () => onSec(ImageSource.gallery),
                  icon: const Icon(Icons.photo_library_outlined),
                  label: const Text('Galeriden Seç'),
                ),
              ),
              const SizedBox(height: 14),
              Center(
                child: TextButton.icon(
                  onPressed: yukleniyor ? null : onOrnek,
                  icon: const Icon(Icons.auto_awesome, size: 18),
                  label: const Text('Örnek Tepsiyle Dene'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
