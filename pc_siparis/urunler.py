"""Ürün / Bileşen katmanı.

Factory Method   -> Product (IBilgisayar), ConcreteProduct (OfisKasasi, OyunKasasi)
Decorator        -> Component (IBilgisayar), ConcreteComponent (OfisKasasi, OyunKasasi)
Composite        -> Leaf (IBilgisayar): toplu siparişte ISiparisKalemi olarak yer alır
Abstract Factory -> Client (TemelKasa): işlemci, anakart ve belleği bir IPlatformFabrikasi'ndan alır

IBilgisayar her iki kalıpta da ortak arayüzdür: fabrika bu tipte nesne üretir,
dekoratörler de bu tipteki nesneleri sarmalar.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable

from .platformlar import (
    AmdPlatformFabrikasi,
    IntelPlatformFabrikasi,
    IPlatformFabrikasi,
    Seviye,
    uyumlulugu_dogrula,
)
from .siparis_kalemi import ISiparisKalemi


@dataclass(frozen=True)
class UretimKaydi:
    """Fabrikanın ürettiği bilgisayara iliştirdiği kayıt: seri numarası ve eşini üretme yolu."""

    seri_no: str
    tekrar_uret: Callable[[], IBilgisayar]


# [Factory Method: Product] [Decorator: Component] [Composite: Leaf]
class IBilgisayar(ISiparisKalemi, ABC):
    """Tüm kasaların ve donanım dekoratörlerinin uyduğu ortak arayüz."""

    # Yalnızca fabrikanın ortak sürecinden (siparis_icin_hazirla) geçen üründe doludur.
    uretim_kaydi: UretimKaydi | None = None

    @abstractmethod
    def aciklama(self) -> str:
        """Kısa, okunabilir ürün açıklaması."""

    @abstractmethod
    def maliyet(self) -> Decimal:
        """Toplam fiyat (TL)."""

    @abstractmethod
    def parca_listesi(self) -> list[str]:
        """Sistemdeki tüm parçaların listesi."""

    def sistem_sayisi(self) -> int:
        return 1

    def seri_no(self) -> str | None:
        return self.uretim_kaydi.seri_no if self.uretim_kaydi else None

    def seri_numaralari(self) -> list[str]:
        seri_no = self.seri_no()
        return [seri_no] if seri_no else []

    def esini_uret(self) -> IBilgisayar:
        """Aynı yapılandırmada yeni bir bilgisayar; kendi fabrikasının ortak sürecinden geçer, kendi seri nosunu alır."""
        if self.uretim_kaydi is None:
            raise ValueError(f"{self.aciklama()} bir fabrikadan sipariş için alınmamış; eşi üretilemez.")
        return self.uretim_kaydi.tekrar_uret()

    def bellek_tipi(self) -> str | None:
        """Sistemin bellek tipi (DDR4/DDR5); ek RAM aynı tipte olmalıdır. Bilinmiyorsa None."""
        return None


# [Abstract Factory: Client]
class TemelKasa(IBilgisayar, ABC):
    """Kasa = sabit parçalar (gövde, depolama, ekran kartı) + platform ailesi (işlemci, anakart, bellek).

    Platform parçalarını yalnızca IPlatformFabrikasi arayüzünden ister; hangi markanın
    sınıflarının kullanıldığını bilmez. Platform verilmezse kasaya uygun varsayılan seçilir.
    """

    AD: str
    SEVIYE: Seviye
    SABIT_FIYAT: Decimal
    SABIT_PARCALAR: tuple[str, ...]
    VARSAYILAN_PLATFORM: type[IPlatformFabrikasi]

    def __init__(self, platform: IPlatformFabrikasi | None = None) -> None:
        self.platform = platform or self.VARSAYILAN_PLATFORM()
        self.islemci = self.platform.islemci_olustur(self.SEVIYE)
        self.anakart = self.platform.anakart_olustur(self.SEVIYE)
        self.bellek = self.platform.bellek_olustur(self.SEVIYE)
        uyumlulugu_dogrula(self.islemci, self.anakart, self.bellek)

    def aciklama(self) -> str:
        return self.AD

    def maliyet(self) -> Decimal:
        return self.SABIT_FIYAT + self.islemci.fiyat + self.anakart.fiyat + self.bellek.fiyat

    def bellek_tipi(self) -> str:
        return self.bellek.tip

    def parca_listesi(self) -> list[str]:
        return [
            f"Platform: {self.platform.AD}",
            f"İşlemci: {self.islemci.ad}",
            f"Anakart: {self.anakart.ad}",
            f"RAM: {self.bellek.ad}",
            *self.SABIT_PARCALAR,
        ]


# [Factory Method: ConcreteProduct] [Decorator: ConcreteComponent]
class OfisKasasi(TemelKasa):
    """Ofis kullanımına yönelik temel kasa (varsayılan: Intel; Intel ile 15.000 TL)."""

    AD = "Ofis Kasası"
    SEVIYE = Seviye.GIRIS
    SABIT_FIYAT = Decimal("9800")
    SABIT_PARCALAR = ("Depolama: 256 GB SSD", "Ekran Kartı: Dahili")
    VARSAYILAN_PLATFORM = IntelPlatformFabrikasi


# [Factory Method: ConcreteProduct] [Decorator: ConcreteComponent]
class OyunKasasi(TemelKasa):
    """Oyun kullanımına yönelik temel kasa (varsayılan: AMD; AMD ile 40.000 TL)."""

    AD = "Oyun Kasası"
    SEVIYE = Seviye.PERFORMANS
    SABIT_FIYAT = Decimal("20000")
    SABIT_PARCALAR = ("Depolama: 1 TB NVMe SSD", "Ekran Kartı: RTX 4070")
    VARSAYILAN_PLATFORM = AmdPlatformFabrikasi
