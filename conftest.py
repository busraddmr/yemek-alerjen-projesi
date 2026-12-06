import os
import sys
from pathlib import Path

# Proje kökünü yola ekle ki testler alerjen_hesapla / sunucu import edebilsin
sys.path.insert(0, str(Path(__file__).parent))

# Testler SAHTE modelle koşar: boru hattı mantığını (eşikler, dört durum,
# alerjen türetme) hangi ağırlığın modeller/ klasöründe durduğundan bağımsız
# doğrulamak için. Gerçek bir ağırlıkla koşmak istenirse:
#     YEMEK_MODEL=yolo11m_arttırılmıs python -m pytest -q
os.environ.setdefault("YEMEK_MODEL", "sahte")
