"""Decorator (Yapısal Kalıp) — saf GoF nesne kompozisyonu (Python @ dekoratörü değil).

Component          -> IBilgisayar
ConcreteComponent  -> OfisKasasi, OyunKasasi
Decorator          -> DonanimDecorator
ConcreteDecorator  -> RamYukseltmeDecorator, SiviSogutmaDecorator, EkSsdDecorator

Her dekoratör bir IBilgisayar nesnesini sarmalar ve maliyet/parça listesine
kendi katkısını ekler. Böylece her kombinasyon için alt sınıf açmaya gerek kalmaz.
"""
from __future__ import annotations

from abc import ABC
from decimal import Decimal

from .urunler import IBilgisayar


# [Decorator: Decorator]
class DonanimDecorator(IBilgisayar, ABC):
    """Decorator: sarmalanan bileşene çağrıları iletir, alt sınıflar ekleme yapar.

    Alt sınıflar yalnızca EK_ACIKLAMA, EK_FIYAT ve EK_PARCA tanımlayarak
    yeni bir donanım ekleyebilir; parça sarmalanan sisteme bağlıysa ek_parca()'yı override eder.
    """

    EK_ACIKLAMA: str = ""
    EK_FIYAT: Decimal = Decimal("0")
    EK_PARCA: str = ""

    def __init__(self, bilgisayar: IBilgisayar) -> None:
        self._bilgisayar = bilgisayar

    def aciklama(self) -> str:
        return f"{self._bilgisayar.aciklama()} + {self.EK_ACIKLAMA}"

    def maliyet(self) -> Decimal:
        return self._bilgisayar.maliyet() + self.EK_FIYAT

    def bellek_tipi(self) -> str | None:
        return self._bilgisayar.bellek_tipi()

    def seri_no(self) -> str | None:
        return super().seri_no() or self._bilgisayar.seri_no()

    def esini_uret(self) -> IBilgisayar:
        """Fabrikadan bu hâliyle çıkan paket bütün olarak, sonradan eklenen donanım ise yeni kasaya takılarak üretilir."""
        if self.uretim_kaydi is not None:
            return super().esini_uret()
        return type(self)(self._bilgisayar.esini_uret())

    def ek_parca(self) -> str:
        return self.EK_PARCA

    def parca_listesi(self) -> list[str]:
        return [*self._bilgisayar.parca_listesi(), self.ek_parca()]


# [Decorator: ConcreteDecorator]
class RamYukseltmeDecorator(DonanimDecorator):
    EK_ACIKLAMA = "16 GB Ek RAM"
    EK_FIYAT = Decimal("2500")
    EK_PARCA = "Ek RAM: 16 GB (sistemle aynı bellek tipi)"

    def ek_parca(self) -> str:
        """Ek RAM sistemin bellek tipine uyar: Intel (DDR4) kasaya DDR4, AMD (DDR5) kasaya DDR5."""
        return f"Ek RAM: 16 GB {self.bellek_tipi() or 'DDR5'}"


# [Decorator: ConcreteDecorator]
class SiviSogutmaDecorator(DonanimDecorator):
    EK_ACIKLAMA = "Sıvı Soğutma"
    EK_FIYAT = Decimal("4000")
    EK_PARCA = "Soğutma: 240 mm AIO Sıvı Soğutma"


# [Decorator: ConcreteDecorator]
class EkSsdDecorator(DonanimDecorator):
    EK_ACIKLAMA = "1 TB Ek SSD"
    EK_FIYAT = Decimal("3000")
    EK_PARCA = "Ek Depolama: 1 TB NVMe SSD"
