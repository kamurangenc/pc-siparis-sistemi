"""Strategy (Davranışsal Kalıp) — ödeme algoritmaları.

Context           -> SiparisIsleyici (siparis.py)
Strategy          -> IOdemeStratejisi
ConcreteStrategy  -> HavaleOdemeStratejisi, KrediKartiOdemeStratejisi

Her ödeme yöntemi kendi sınıfında kapsüllenir; SiparisIsleyici if/else
kullanmadan, kendisine verilen stratejiye ödemeyi devreder.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from .para import SayiBenzeri, para, tl, yuvarla


@dataclass(frozen=True)
class OdemeSonucu:
    """Bir ödeme işleminin sonucu (değer nesnesi)."""

    yontem: str
    liste_fiyati: Decimal
    odenen_tutar: Decimal
    aciklama: str


# [Strategy: Strategy]
class IOdemeStratejisi(ABC):
    """Tüm ödeme algoritmalarının ortak arayüzü."""

    @abstractmethod
    def odeme_tutari_hesapla(self, liste_fiyati: Decimal) -> Decimal:
        """Ödeme yöntemine göre müşterinin ödeyeceği tutar."""

    @abstractmethod
    def ode(self, liste_fiyati: Decimal) -> OdemeSonucu:
        """Ödemeyi gerçekleştirir ve sonucu döndürür."""


# [Strategy: ConcreteStrategy]
class HavaleOdemeStratejisi(IOdemeStratejisi):
    """Havale/EFT ile ödeme: liste fiyatı üzerinden indirim uygulanır."""

    def __init__(self, indirim_orani: SayiBenzeri = "0.05") -> None:
        oran = para(indirim_orani)
        if not 0 <= oran < 1:
            raise ValueError("İndirim oranı 0 ile 1 arasında olmalıdır.")
        self._indirim_orani = oran

    def odeme_tutari_hesapla(self, liste_fiyati: Decimal) -> Decimal:
        return yuvarla(para(liste_fiyati) * (1 - self._indirim_orani))

    def ode(self, liste_fiyati: Decimal) -> OdemeSonucu:
        tutar = self.odeme_tutari_hesapla(liste_fiyati)
        return OdemeSonucu(
            yontem="Havale",
            liste_fiyati=yuvarla(liste_fiyati),
            odenen_tutar=tutar,
            aciklama=f"%{(self._indirim_orani * 100).normalize():f} havale indirimi uygulandı.",
        )


# [Strategy: ConcreteStrategy]
class KrediKartiOdemeStratejisi(IOdemeStratejisi):
    """Kredi kartı ile ödeme: taksit sayısına göre vade farkı eklenebilir."""

    def __init__(self, taksit_sayisi: int = 1, aylik_vade_farki: SayiBenzeri = "0.02") -> None:
        if taksit_sayisi < 1:
            raise ValueError("Taksit sayısı en az 1 olmalıdır.")
        self._taksit_sayisi = taksit_sayisi
        self._aylik_vade_farki = para(aylik_vade_farki)

    def odeme_tutari_hesapla(self, liste_fiyati: Decimal) -> Decimal:
        # Tek çekimde vade farkı yoktur; her ek taksit için vade farkı eklenir.
        oran = self._aylik_vade_farki * (self._taksit_sayisi - 1)
        return yuvarla(para(liste_fiyati) * (1 + oran))

    def ode(self, liste_fiyati: Decimal) -> OdemeSonucu:
        tutar = self.odeme_tutari_hesapla(liste_fiyati)
        if self._taksit_sayisi == 1:
            detay = "Tek çekim."
        else:
            aylik = yuvarla(tutar / self._taksit_sayisi)
            detay = f"{self._taksit_sayisi} taksit x {tl(aylik, 2)}."
        return OdemeSonucu(
            yontem="Kredi Kartı",
            liste_fiyati=yuvarla(liste_fiyati),
            odenen_tutar=tutar,
            aciklama=detay,
        )


# --------------------------------------------------------------------------- seçim yardımcıları
# Konsol ve pencere arayüzü ödeme seçeneklerini ve strateji oluşturmayı buradan alır;
# böylece yeni bir yöntem tek yerden eklenir ve iki arayüz aynı kuralları kullanır.

ODEME_YONTEMLERI: dict[str, str] = {
    "havale": "Havale / EFT (%5 indirim)",
    "kart": "Kredi kartı",
}
TAKSIT_SECENEKLERI: tuple[int, ...] = (1, 3, 6, 9, 12)


def taksit_aciklamasi(taksit: int) -> str:
    return "Tek çekim" if taksit == 1 else f"{taksit} taksit (aylık %2 vade farkı)"


def odeme_stratejisi_olustur(yontem: str, taksit: int = 1) -> IOdemeStratejisi:
    """Seçilen yöntem koduna göre stratejiyi oluşturur (Context yalnızca arayüzü görür)."""
    ureticiler = {
        "havale": HavaleOdemeStratejisi,
        "kart": lambda: KrediKartiOdemeStratejisi(taksit),
    }
    try:
        return ureticiler[yontem]()
    except KeyError:
        raise ValueError(f"Bilinmeyen ödeme yöntemi: '{yontem}'. Geçerli: {', '.join(ureticiler)}") from None
