"""Abstract Factory (Yaratımsal Kalıp) — uyumlu donanım platformu aileleri.

AbstractFactory  -> IPlatformFabrikasi
ConcreteFactory  -> IntelPlatformFabrikasi, AmdPlatformFabrikasi
AbstractProduct  -> IIslemci, IAnakart, IBellek
ConcreteProduct  -> IntelIslemci, IntelAnakart, Ddr4Bellek (Intel ailesi)
                    AmdIslemci, AmdAnakart, Ddr5Bellek (AMD ailesi)
Client           -> TemelKasa (urunler.py): parçalarını yalnızca fabrika arayüzünden ister

Çözülen problem: Bir bilgisayarda işlemci, anakart ve bellek birbiriyle uyumlu olmalıdır
(Intel işlemci AMD anakarta, DDR4 bellek DDR5 yuvasına takılamaz). Parçalar tek tek
seçilseydi her istemci uyumluluğu kendisi denetlemek zorunda kalırdı. Burada her
platform fabrikası birbiriyle uyumlu bir ürün AİLESİ üretir; istemci aileyi bir kez
seçer ve parçaların uyumlu olması garanti olur. Yeni bir platform eklemek, mevcut
koda dokunmadan yeni bir fabrika sınıfı yazmaktan ibarettir.

Factory Method'dan farkı: Factory Method (fabrika.py) TEK bir ürünü (kasa) üretir ve
hangisinin üretileceğine alt sınıf karar verir. Abstract Factory ise birbiriyle ilişkili
BİRDEN ÇOK ürünü (işlemci + anakart + bellek) üreten bir fabrika nesnesidir ve istemciye
kompozisyonla verilir. Bu projede ikisi birlikte çalışır: Factory Method kasayı üretir,
kasa da içindeki uyumlu parça ailesini kendisine verilen Abstract Factory'den alır.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from enum import Enum


class Seviye(Enum):
    """Kasanın hedeflediği performans seviyesi; fabrika parçayı buna göre seçer."""

    GIRIS = "giriş"
    PERFORMANS = "performans"


class UyumsuzlukHatasi(Exception):
    """Parçalar aynı platform ailesinden değilse (soket veya bellek tipi uyuşmuyorsa)."""


# --------------------------------------------------------------------------- ürünler

class _Parca(ABC):
    """Ortak alanlar: model adı ve fiyat seviyeye göre tablodan okunur."""

    MODELLER: dict[Seviye, tuple[str, Decimal]] = {}

    def __init__(self, seviye: Seviye) -> None:
        self.seviye = seviye
        self.ad, self.fiyat = self.MODELLER[seviye]


# [Abstract Factory: AbstractProduct]
class IIslemci(_Parca, ABC):
    SOKET: str

    @property
    def soket(self) -> str:
        return self.SOKET


# [Abstract Factory: AbstractProduct]
class IAnakart(_Parca, ABC):
    SOKET: str
    BELLEK_TIPI: str

    @property
    def soket(self) -> str:
        return self.SOKET

    @property
    def bellek_tipi(self) -> str:
        return self.BELLEK_TIPI


# [Abstract Factory: AbstractProduct]
class IBellek(_Parca, ABC):
    TIP: str

    @property
    def tip(self) -> str:
        return self.TIP


# [Abstract Factory: ConcreteProduct] — Intel ailesi
class IntelIslemci(IIslemci):
    SOKET = "LGA1700"
    MODELLER = {Seviye.GIRIS: ("Intel Core i3-14100", Decimal("3000")),
                Seviye.PERFORMANS: ("Intel Core i7-14700", Decimal("12500"))}


# [Abstract Factory: ConcreteProduct] — Intel ailesi
class IntelAnakart(IAnakart):
    SOKET, BELLEK_TIPI = "LGA1700", "DDR4"
    MODELLER = {Seviye.GIRIS: ("B760 (LGA1700, DDR4)", Decimal("1500")),
                Seviye.PERFORMANS: ("Z790 (LGA1700, DDR4)", Decimal("5500"))}


# [Abstract Factory: ConcreteProduct] — Intel ailesi
class Ddr4Bellek(IBellek):
    TIP = "DDR4"
    MODELLER = {Seviye.GIRIS: ("8 GB DDR4", Decimal("700")),
                Seviye.PERFORMANS: ("16 GB DDR4", Decimal("1500"))}


# [Abstract Factory: ConcreteProduct] — AMD ailesi
class AmdIslemci(IIslemci):
    SOKET = "AM5"
    MODELLER = {Seviye.GIRIS: ("AMD Ryzen 5 8500G", Decimal("3200")),
                Seviye.PERFORMANS: ("AMD Ryzen 7 7800X3D", Decimal("14000"))}


# [Abstract Factory: ConcreteProduct] — AMD ailesi
class AmdAnakart(IAnakart):
    SOKET, BELLEK_TIPI = "AM5", "DDR5"
    MODELLER = {Seviye.GIRIS: ("A620 (AM5, DDR5)", Decimal("1800")),
                Seviye.PERFORMANS: ("B650 (AM5, DDR5)", Decimal("4000"))}


# [Abstract Factory: ConcreteProduct] — AMD ailesi
class Ddr5Bellek(IBellek):
    TIP = "DDR5"
    MODELLER = {Seviye.GIRIS: ("8 GB DDR5", Decimal("900")),
                Seviye.PERFORMANS: ("16 GB DDR5", Decimal("2000"))}


# --------------------------------------------------------------------------- fabrikalar

# [Abstract Factory: AbstractFactory]
class IPlatformFabrikasi(ABC):
    """Birbiriyle uyumlu işlemci, anakart ve bellek ailesini üreten fabrika arayüzü."""

    KOD: str
    AD: str

    @abstractmethod
    def islemci_olustur(self, seviye: Seviye) -> IIslemci: ...

    @abstractmethod
    def anakart_olustur(self, seviye: Seviye) -> IAnakart: ...

    @abstractmethod
    def bellek_olustur(self, seviye: Seviye) -> IBellek: ...

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


# [Abstract Factory: ConcreteFactory]
class IntelPlatformFabrikasi(IPlatformFabrikasi):
    KOD, AD = "intel", "Intel (LGA1700 · DDR4)"

    def islemci_olustur(self, seviye: Seviye) -> IIslemci:
        return IntelIslemci(seviye)

    def anakart_olustur(self, seviye: Seviye) -> IAnakart:
        return IntelAnakart(seviye)

    def bellek_olustur(self, seviye: Seviye) -> IBellek:
        return Ddr4Bellek(seviye)


# [Abstract Factory: ConcreteFactory]
class AmdPlatformFabrikasi(IPlatformFabrikasi):
    KOD, AD = "amd", "AMD (AM5 · DDR5)"

    def islemci_olustur(self, seviye: Seviye) -> IIslemci:
        return AmdIslemci(seviye)

    def anakart_olustur(self, seviye: Seviye) -> IAnakart:
        return AmdAnakart(seviye)

    def bellek_olustur(self, seviye: Seviye) -> IBellek:
        return Ddr5Bellek(seviye)


def platformlar() -> dict[str, IPlatformFabrikasi]:
    """Seçilebilir platformlar: {kod: fabrika}. Yeni platform buraya eklenir."""
    return {f.KOD: f for f in (IntelPlatformFabrikasi(), AmdPlatformFabrikasi())}


def uyumlulugu_dogrula(islemci: IIslemci, anakart: IAnakart, bellek: IBellek) -> None:
    """Savunma amaçlı son kontrol; aynı fabrikadan gelen parçalar her zaman geçer."""
    if islemci.soket != anakart.soket:
        raise UyumsuzlukHatasi(f"{islemci.ad} ({islemci.soket}) {anakart.ad} anakarta takılamaz.")
    if bellek.tip != anakart.bellek_tipi:
        raise UyumsuzlukHatasi(f"{bellek.ad} bellek {anakart.ad} anakartla uyumsuz.")
