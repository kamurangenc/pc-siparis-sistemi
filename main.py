"""Etkileşimli uygulama giriş noktası.

Çalıştırma:  python main.py
AI asistanı için (isteğe bağlı): GEMINI_API_KEY ortam değişkeni tanımlanmalı
ve `pip install -r requirements.txt` ile google-genai paketi kurulmalıdır.
"""
from pc_siparis.kayit import SiparisKayitDefteri
from pc_siparis.konsol import KonsolUygulamasi

if __name__ == "__main__":
    # Siparişler oturumlar arasında saklanır (~/.pc_siparis/siparisler.json).
    SiparisKayitDefteri.ornek().dosyaya_bagla()
    KonsolUygulamasi().calistir()
