"""Composite (Yapısal Kalıp) — toplu sipariş ağacı.

Component -> ISiparisKalemi
Leaf      -> IBilgisayar ürünleri (OfisKasasi, OyunKasasi ve donanım eklenmiş hâlleri; urunler.py)
Composite -> SistemGrubu
Client    -> SiparisIsleyici (siparis.py)

Çözülen problem: Bir siparişte yalnızca tek bilgisayar verilebiliyordu. Bir okul ya da ofis
"Muhasebe: 5 ofis kasası, Tasarım: 2 oyun kasası" gibi bölümlü bir sipariş verebilmeli.
SistemGrubu hem bilgisayar hem başka grup içerebilir; sipariş motoru tek bilgisayarla
gruplardan oluşan ağacı ayırt etmeden aynı arayüzle fiyatlar ve sipariş eder.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from .para import tl


# [Composite: Component]
class ISiparisKalemi(ABC):
    """Sipariş edilebilen her şeyin ortak arayüzü: tek bilgisayar ya da iç içe gruplar.

    Alt kalem ekleme/çıkarma burada değil yalnızca SistemGrubu'ndadır; böylece tek bir
    bilgisayara kalem eklemeye çalışmak mümkün olmaz (GoF'taki "güvenli" Composite).
    """

    @abstractmethod
    def aciklama(self) -> str:
        """Kısa, okunabilir açıklama."""

    @abstractmethod
    def maliyet(self) -> Decimal:
        """Toplam fiyat (TL)."""

    @abstractmethod
    def parca_listesi(self) -> list[str]:
        """Kalemdeki tüm parçalar."""

    @abstractmethod
    def sistem_sayisi(self) -> int:
        """Kalemin içerdiği bilgisayar sayısı."""

    def satirlar(self) -> tuple[GrupSatiri, ...]:
        """Alt kalemler; yaprakta boştur. İstemci ağacı tip sorgulamadan gezebilir."""
        return ()

    def icerir(self, aranan: ISiparisKalemi) -> bool:
        """Aranan kalem bu kalemin kendisi ya da herhangi bir düzeydeki alt kalemi mi?"""
        return aranan is self or any(s.kalem.icerir(aranan) for s in self.satirlar())

    def dokum(self) -> list[str]:
        """Ekranda gösterilecek girintili döküm; tek kalem için tek satır."""
        return [f"{self.aciklama()} — {tl(self.maliyet())}"]


@dataclass(frozen=True, eq=False)
class GrupSatiri:
    """Gruptaki bir satır: kalem ve adedi. Aynı ürün iki kez eklense de satırlar ayrı kalır."""

    kalem: ISiparisKalemi
    adet: int


# [Composite: Composite]
class SistemGrubu(ISiparisKalemi):
    """Bilgisayarları ve alt grupları bir arada tutar; her işlemi alt kalemlerine devreder."""

    def __init__(self, ad: str) -> None:
        self.ad = ad.strip() or "Grup"
        self._satirlar: list[GrupSatiri] = []

    # ------------------------------------------------- yalnızca Composite'e özgü işlemler

    def ekle(self, kalem: ISiparisKalemi, adet: int = 1) -> GrupSatiri:
        if adet < 1:
            raise ValueError("Adet en az 1 olmalıdır.")
        if kalem.icerir(self):
            raise ValueError("Bir grup kendi içine eklenemez.")
        satir = GrupSatiri(kalem, adet)
        self._satirlar.append(satir)
        return satir

    def cikar(self, satir: GrupSatiri) -> None:
        self._satirlar.remove(satir)

    # ------------------------------------------------- Component arayüzü (alt kalemlere devredilir)

    def satirlar(self) -> tuple[GrupSatiri, ...]:
        return tuple(self._satirlar)

    def aciklama(self) -> str:
        return f"{self.ad} ({self.sistem_sayisi()} sistem)"

    def maliyet(self) -> Decimal:
        return sum((s.kalem.maliyet() * s.adet for s in self._satirlar), Decimal("0"))

    def parca_listesi(self) -> list[str]:
        return [parca for s in self._satirlar for parca in s.kalem.parca_listesi() * s.adet]

    def sistem_sayisi(self) -> int:
        return sum(s.kalem.sistem_sayisi() * s.adet for s in self._satirlar)

    def dokum(self) -> list[str]:
        sonuc = super().dokum()
        for s in self._satirlar:
            ilk, *kalan = s.kalem.dokum()
            sonuc.append(f"  {s.adet} x {ilk}")
            sonuc.extend(f"  {satir}" for satir in kalan)
        return sonuc
