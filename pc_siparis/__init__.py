"""Modüler Bilgisayar Toplama ve Sipariş Sistemi.

Zorunlu GoF kalıpları:
    - Factory Method (yaratımsal) : fabrika.py
    - Decorator      (yapısal)    : dekoratorler.py
    - Strategy       (davranışsal): odeme.py + siparis.py
    - Observer       (davranışsal): takip.py
1. kapsam değişikliği:
    - Singleton      (yaratımsal) : kayit.py
    - Abstract Factory (yaratımsal): platformlar.py
2. kapsam değişikliği:
    - Composite      (yapısal)    : siparis_kalemi.py
    - Template Method (davranışsal): belgeler.py
AI asistanında ek kalıplar (ai/ paketi):
    - Adapter (yapısal), Command (davranışsal)
    - LLM kalıpları: Tool Use, Guardrail
"""
from .belgeler import MontajIsEmri, SiparisBelgesi, SiparisFisi, belge_turleri
from .dekoratorler import DonanimDecorator, EkSsdDecorator, RamYukseltmeDecorator, SiviSogutmaDecorator
from .fabrika import BilgisayarFabrikasi, HazirPaketFabrikasi, PaketTarifi, StandartSistemFabrikasi, UretimHatasi
from .katalog import DonanimBilgisi, DonanimKatalogu
from .kayit import SiparisKaydi, SiparisKayitDefteri
from .odeme import HavaleOdemeStratejisi, IOdemeStratejisi, KrediKartiOdemeStratejisi, OdemeSonucu
from .siparis import Siparis, SiparisIsleyici
from .siparis_kalemi import DokumSatiri, GrupSatiri, ISiparisKalemi, SistemGrubu
from .takip import (
    ISiparisGozlemcisi,
    MusteriBildirimPaneli,
    SiparisDurumu,
    SiparisTakipMerkezi,
    TeknikServisPaneli,
)
from .platformlar import (
    AmdPlatformFabrikasi,
    IntelPlatformFabrikasi,
    IPlatformFabrikasi,
    Seviye,
    UyumsuzlukHatasi,
    platformlar,
)
from .urunler import IBilgisayar, OfisKasasi, OyunKasasi, TemelKasa, UretimKaydi

__all__ = [
    "IBilgisayar", "TemelKasa", "OfisKasasi", "OyunKasasi", "UretimKaydi",
    "IPlatformFabrikasi", "IntelPlatformFabrikasi", "AmdPlatformFabrikasi", "Seviye", "UyumsuzlukHatasi", "platformlar",
    "BilgisayarFabrikasi", "StandartSistemFabrikasi", "HazirPaketFabrikasi", "PaketTarifi", "UretimHatasi",
    "DonanimDecorator", "RamYukseltmeDecorator", "SiviSogutmaDecorator", "EkSsdDecorator",
    "DonanimKatalogu", "DonanimBilgisi",
    "SiparisKayitDefteri", "SiparisKaydi",
    "IOdemeStratejisi", "HavaleOdemeStratejisi", "KrediKartiOdemeStratejisi", "OdemeSonucu",
    "SiparisIsleyici", "Siparis",
    "ISiparisKalemi", "SistemGrubu", "GrupSatiri", "DokumSatiri",
    "SiparisBelgesi", "SiparisFisi", "MontajIsEmri", "belge_turleri",
    "SiparisTakipMerkezi", "ISiparisGozlemcisi", "MusteriBildirimPaneli", "TeknikServisPaneli",
    "SiparisDurumu",
]
