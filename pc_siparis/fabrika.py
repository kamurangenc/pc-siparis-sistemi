"""Factory Method (Yaratımsal Kalıp).

Creator          -> BilgisayarFabrikasi
ConcreteCreator  -> StandartSistemFabrikasi, HazirPaketFabrikasi
Product          -> IBilgisayar
ConcreteProduct  -> OfisKasasi, OyunKasasi (ve dekore edilmiş paketler)

İstemci (konsol arayüzü, AI asistanı) yalnızca BilgisayarFabrikasi ve
IBilgisayar soyutlamalarını bilir. Hangi fabrika verilirse verilsin aynı
akışla seçenekleri listeler ve ürün alır; somut sınıflara bağımlı değildir.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Callable, Iterator

from .dekoratorler import DonanimDecorator, EkSsdDecorator, RamYukseltmeDecorator, SiviSogutmaDecorator
from .platformlar import IPlatformFabrikasi
from .urunler import IBilgisayar, OfisKasasi, OyunKasasi, TemelKasa, UretimKaydi
from .para import tl


class UretimHatasi(Exception):
    """Üretilen ürün kalite kontrolünden geçemediğinde fırlatılır."""


# [Factory Method: Creator]
class BilgisayarFabrikasi(ABC):
    """Creator: üretim sürecini tanımlar, hangi ürünün üretileceğini alt sınıfa bırakır.

    `siparis_icin_hazirla` tüm fabrikalar için ortak süreçtir (üret → kalite
    kontrol → seri numarası). Değişen tek adım `bilgisayar_olustur`'dur.
    İstemciler factory method'u doğrudan çağırmaz; ya `siparis_icin_hazirla`
    (gerçek üretim) ya da `onizle` (fiyat/bilgi için, seri numarası almaz) kullanır.
    """

    SERI_ON_EKI = "PC"

    def __init__(self) -> None:
        self._seri_sayaci = 0
        self.son_seri_no: str | None = None

    @abstractmethod
    def bilgisayar_olustur(self, secim: str) -> IBilgisayar:
        """Factory Method: seçime göre ürün üretir."""

    @abstractmethod
    def secenekler(self) -> dict[str, str]:
        """Bu fabrikanın üretebildiği seçenekler: {kod: açıklama}."""

    def onizle(self, secim: str) -> IBilgisayar:
        """Fiyat/bilgi için ürün: factory method + kalite kontrol, seri numarası verilmez."""
        bilgisayar = self.bilgisayar_olustur(secim)
        self._kalite_kontrol(bilgisayar)
        return bilgisayar

    def siparis_icin_hazirla(self, secim: str) -> IBilgisayar:
        """Ortak üretim süreci: ürün (factory method) → kalite kontrol → seri numarası."""
        bilgisayar = self.onizle(secim)
        self._seri_sayaci += 1
        self.son_seri_no = f"{self.SERI_ON_EKI}-{self._seri_sayaci:04d}"
        bilgisayar.uretim_kaydi = UretimKaydi(self.son_seri_no, self._tekrar_uretici(secim))
        return bilgisayar

    def _tekrar_uretici(self, secim: str) -> Callable[[], IBilgisayar]:
        """Aynı ürünü ortak süreçten yeniden geçiren işlev; üretimi değiştiren ayarı olan fabrika bunu genişletir."""
        return lambda: self.siparis_icin_hazirla(secim)

    @staticmethod
    def _kalite_kontrol(bilgisayar: IBilgisayar) -> None:
        if bilgisayar.maliyet() <= 0:
            raise UretimHatasi(f"{bilgisayar.aciklama()}: geçersiz fiyat.")
        if not bilgisayar.parca_listesi():
            raise UretimHatasi(f"{bilgisayar.aciklama()}: parça listesi boş.")


# [Factory Method: ConcreteCreator]
class StandartSistemFabrikasi(BilgisayarFabrikasi):
    """Kullanım amacına göre temel (donanımsız) kasa üretir.

    if/else yerine kayıt tablosu kullanılır; yeni bir model eklemek için
    yalnızca `kasa_kaydet` çağrılması yeterlidir (Open-Closed).
    Ürettiği kasaya seçili platform fabrikasını (Abstract Factory) verir; platform
    seçilmemişse her kasa kendisine uygun varsayılan platformu kullanır.
    """

    SERI_ON_EKI = "STD"

    def __init__(self, platform: IPlatformFabrikasi | None = None) -> None:
        super().__init__()
        self.platform = platform
        self._modeller: dict[str, type[IBilgisayar]] = {
            "ofis": OfisKasasi,
            "oyun": OyunKasasi,
        }

    def kasa_kaydet(self, kod: str, kasa_sinifi: type[IBilgisayar]) -> None:
        self._modeller[kod.lower()] = kasa_sinifi

    def platform_sec(self, platform: IPlatformFabrikasi | None) -> None:
        """Bundan sonra üretilecek kasaların platform ailesi (None: kasaya göre önerilen)."""
        self.platform = platform

    @contextmanager
    def platform_sabit(self, platform: IPlatformFabrikasi | None) -> Iterator[None]:
        """Blok boyunca verilen platformla üretir, sonra kullanıcının seçimine döner."""
        onceki, self.platform = self.platform, platform
        try:
            yield
        finally:
            self.platform = onceki

    def _tekrar_uretici(self, secim: str) -> Callable[[], IBilgisayar]:
        """Platform seçimi sonradan değişse de eş, ilk bilgisayarın platformuyla üretilir."""
        platform = self.platform

        def uret() -> IBilgisayar:
            with self.platform_sabit(platform):
                return self.siparis_icin_hazirla(secim)

        return uret

    def secenekler(self) -> dict[str, str]:
        secenekler = {}
        for kod in self._modeller:
            pc = self.onizle(kod)
            secenekler[kod] = f"{pc.aciklama()} ({tl(pc.maliyet(), 0)})"
        return secenekler

    def bilgisayar_olustur(self, secim: str) -> IBilgisayar:
        try:
            kasa_sinifi = self._modeller[secim.lower()]
        except KeyError:
            raise ValueError(
                f"Bilinmeyen kasa tipi: '{secim}'. Desteklenenler: {', '.join(self._modeller)}"
            ) from None
        if issubclass(kasa_sinifi, TemelKasa):
            return kasa_sinifi(self.platform)
        return kasa_sinifi()


@dataclass(frozen=True)
class PaketTarifi:
    aciklama: str
    temel_kasa: str
    donanimlar: tuple[type[DonanimDecorator], ...]


# [Factory Method: ConcreteCreator]
class HazirPaketFabrikasi(BilgisayarFabrikasi):
    """Önceden yapılandırılmış paketler üretir (temel kasa + donanım dekoratörleri).

    Ürettiği nesne yine bir IBilgisayar'dır; istemci standart kasa mı yoksa
    dekore edilmiş paket mi aldığını bilmek zorunda değildir.
    """

    SERI_ON_EKI = "PKT"

    def __init__(self, temel_fabrika: StandartSistemFabrikasi | None = None) -> None:
        super().__init__()
        self._temel_fabrika = temel_fabrika or StandartSistemFabrikasi()
        self._paketler: dict[str, PaketTarifi] = {
            "ogrenci": PaketTarifi("Öğrenci Paketi", "ofis", (EkSsdDecorator,)),
            "yayinci": PaketTarifi("Yayıncı Paketi", "oyun", (RamYukseltmeDecorator, SiviSogutmaDecorator)),
            "pro": PaketTarifi(
                "Pro Paket", "oyun", (RamYukseltmeDecorator, SiviSogutmaDecorator, EkSsdDecorator)
            ),
        }

    def paket_kaydet(self, kod: str, tarif: PaketTarifi) -> None:
        self._paketler[kod.lower()] = tarif

    def _tekrar_uretici(self, secim: str) -> Callable[[], IBilgisayar]:
        """Paketin kasası temel fabrikadan gelir; onun platformu da ilk üretimdeki gibi kalır."""
        platform = self._temel_fabrika.platform

        def uret() -> IBilgisayar:
            with self._temel_fabrika.platform_sabit(platform):
                return self.siparis_icin_hazirla(secim)

        return uret

    def secenekler(self) -> dict[str, str]:
        secenekler = {}
        for kod, tarif in self._paketler.items():
            pc = self.onizle(kod)
            secenekler[kod] = f"{tarif.aciklama} ({tl(pc.maliyet(), 0)}): {pc.aciklama()}"
        return secenekler

    def bilgisayar_olustur(self, secim: str) -> IBilgisayar:
        try:
            tarif = self._paketler[secim.lower()]
        except KeyError:
            raise ValueError(f"Bilinmeyen paket: '{secim}'. Desteklenenler: {', '.join(self._paketler)}") from None
        # Temel fabrikanın istemcisi olarak onun da kalite kontrolünden geçmiş kasa alınır; yoksa donanımın
        # fiyatı ve parçaları hatalı kasayı gizlerdi. Seri numarasını paket kendi fabrikasından alır.
        bilgisayar = self._temel_fabrika.onizle(tarif.temel_kasa)
        for donanim in tarif.donanimlar:
            bilgisayar = donanim(bilgisayar)
        return bilgisayar
