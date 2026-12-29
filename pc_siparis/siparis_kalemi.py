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
from typing import Sequence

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

    @abstractmethod
    def seri_numaralari(self) -> list[str]:
        """Kalemdeki bilgisayarların seri numaraları (fabrikadan geçmemiş üründe yoktur)."""

    def satirlar(self) -> tuple[GrupSatiri, ...]:
        """Alt kalemler; yaprakta boştur. İstemci ağacı tip sorgulamadan gezebilir."""
        return ()

    def grup_olarak(self) -> SistemGrubu | None:
        """Kaleme alt kalem eklenebiliyorsa kendisi, yaprakta None (GoF'taki GetComposite); istemci tip sorgulamaz."""
        return None

    def icerir(self, aranan: ISiparisKalemi) -> bool:
        """Aranan kalem bu kalemin kendisi ya da herhangi bir düzeydeki alt kalemi mi?"""
        return aranan is self or any(s.kalem.icerir(aranan) for s in self.satirlar())

    def dokum(self) -> list[str]:
        """Ekranda gösterilecek girintili döküm; tek kalem için tek satır."""
        return [f"{self.aciklama()} — {tl(self.maliyet())}"]


@dataclass(frozen=True, eq=False)
class GrupSatiri:
    """Gruptaki bir satır: aynı yapılandırmadaki birimler. Aynı ürün iki kez eklense de satırlar ayrı kalır."""

    birimler: tuple[ISiparisKalemi, ...]

    @property
    def kalem(self) -> ISiparisKalemi:
        """Satırı temsil eden birim; açıklama, fiyat ve parçalar bütün birimlerde aynıdır."""
        return self.birimler[0]

    @property
    def adet(self) -> int:
        return len(self.birimler)


# [Composite: Composite]
class SistemGrubu(ISiparisKalemi):
    """Bilgisayarları ve alt grupları bir arada tutar; her işlemi alt kalemlerine devreder."""

    def __init__(self, ad: str) -> None:
        self.ad = ad.strip() or "Grup"
        self._satirlar: list[GrupSatiri] = []

    # ------------------------------------------------- yalnızca Composite'e özgü işlemler

    def ekle(self, kalem: ISiparisKalemi, adet: int = 1) -> GrupSatiri:
        """Aynı kalemi adet kadar ekler."""
        return self.birimleri_ekle([kalem] * adet)

    def birimleri_ekle(self, birimler: Sequence[ISiparisKalemi]) -> GrupSatiri:
        """Aynı yapılandırmada ama ayrı ayrı üretilmiş (kendi seri numaralı) bilgisayarları tek satırda toplar."""
        if not birimler:
            raise ValueError("Adet en az 1 olmalıdır.")
        if any(b.icerir(self) for b in birimler):
            raise ValueError("Bir grup kendi içine eklenemez.")
        satir = GrupSatiri(tuple(birimler))
        self._satirlar.append(satir)
        return satir

    def cikar(self, satir: GrupSatiri) -> None:
        self._satirlar.remove(satir)

    # ------------------------------------------------- Component arayüzü (alt kalemlere devredilir)

    def satirlar(self) -> tuple[GrupSatiri, ...]:
        return tuple(self._satirlar)

    def grup_olarak(self) -> SistemGrubu:
        return self

    def aciklama(self) -> str:
        return f"{self.ad} ({self.sistem_sayisi()} sistem)"

    def maliyet(self) -> Decimal:
        return sum((s.kalem.maliyet() * s.adet for s in self._satirlar), Decimal("0"))

    def parca_listesi(self) -> list[str]:
        return [parca for s in self._satirlar for parca in s.kalem.parca_listesi() * s.adet]

    def sistem_sayisi(self) -> int:
        return sum(s.kalem.sistem_sayisi() * s.adet for s in self._satirlar)

    def seri_numaralari(self) -> list[str]:
        return [seri_no for s in self._satirlar for b in s.birimler for seri_no in b.seri_numaralari()]

    def dokum(self) -> list[str]:
        sonuc = super().dokum()
        for s in self._satirlar:
            ilk, *kalan = s.kalem.dokum()
            sonuc.append(f"  {s.adet} x {ilk}")
            sonuc.extend(f"  {satir}" for satir in kalan)
        return sonuc
