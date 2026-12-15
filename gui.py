"""Pencere arayüzü giriş noktası.

Çalıştırma:  python gui.py
(Konsol arayüzü için: python main.py)
"""
from pc_siparis.kayit import SiparisKayitDefteri
from pc_siparis.pencere import calistir

if __name__ == "__main__":
    # Siparişler oturumlar arasında saklanır (~/.pc_siparis/siparisler.json).
    SiparisKayitDefteri.ornek().dosyaya_bagla()
    calistir()
