"""Observer — pencere arayüzünün sipariş takip gözlemcileri (ConcreteObserver'lar).

Takip merkezi (SiparisTakipMerkezi) bu sınıfları tanımaz; yalnızca ISiparisGozlemcisi
arayüzünü bilir. Pencere arayüzü eklenirken sipariş akışında değişiklik yapılmamış,
yalnızca bu yeni gözlemciler yazılıp abone edilmiştir.
"""
from __future__ import annotations

import time
import tkinter as tk
from typing import Callable

from .pencere_stil import RENK_BASARI, RENK_PASIF
from .takip import ISiparisGozlemcisi, SiparisDurumu


class _MetinPaneli(ISiparisGozlemcisi):
    """Bildirimleri salt okunur bir Text bileşenine yazan ortak taban."""

    def __init__(self, metin: tk.Text) -> None:
        self._metin = metin
        self.kayitlar: list[str] = []

    def _yaz(self, satir: str) -> None:
        self.kayitlar.append(satir)
        self._metin.configure(state="normal")
        self._metin.insert("end", satir + "\n")
        self._metin.see("end")
        self._metin.configure(state="disabled")


# [Observer: ConcreteObserver]
class PencereMusteriPaneli(_MetinPaneli):
    def __init__(self, metin: tk.Text, ad_getir: Callable[[], str]) -> None:
        super().__init__(metin)
        self._ad_getir = ad_getir

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        self._yaz(f"Sayın {self._ad_getir()}, #{siparis_no} numaralı siparişiniz: {durum.value}")


# [Observer: ConcreteObserver]
class PencereTeknikServisPaneli(_MetinPaneli):
    ILGILI_DURUMLAR = {SiparisDurumu.MONTAJDA, SiparisDurumu.TESTTE}

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        if durum in self.ILGILI_DURUMLAR:
            self._yaz(f"#{siparis_no} → {durum.name}" + (f" | {detay}" if detay else ""))


# [Observer: ConcreteObserver]
class SiparisDurumGostergesi(ISiparisGozlemcisi):
    """Aşama göstergesi: ulaşılan aşamaları yeşile boyar."""

    def __init__(self, etiketler: dict[SiparisDurumu, tk.Label]) -> None:
        self._etiketler = etiketler
        self.son_durum: SiparisDurumu | None = None

    def sifirla(self) -> None:
        self.son_durum = None
        for etiket in self._etiketler.values():
            etiket.configure(bg=RENK_PASIF)

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        if durum == SiparisDurumu.ODEME_ALINDI:
            self.sifirla()
        self.son_durum = durum
        self._etiketler[durum].configure(bg=RENK_BASARI)


# [Observer: ConcreteObserver]
class SiraliGosterimGozlemcisi(ISiparisGozlemcisi):
    """Takip merkezine abone olan tek gözlemci; bildirimleri pencere panellerine
    aşama aşama, belirli aralıklarla iletir. Böylece montaj → test → kargo akışı
    ekranda adım adım izlenir. Takip merkezi ve sipariş akışı bundan habersizdir.
    """

    def __init__(self, kok: tk.Misc, paneller: list[ISiparisGozlemcisi], aralik_ms: int) -> None:
        self._kok = kok
        self._paneller = paneller
        self._aralik_ms = aralik_ms
        self._sonraki_ms = 0.0

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        def ilet() -> None:
            for panel in self._paneller:
                panel.guncelle(siparis_no, durum, detay)

        if self._aralik_ms <= 0:
            return ilet()
        simdi = time.monotonic() * 1000
        baslangic = max(simdi, self._sonraki_ms)
        self._sonraki_ms = baslangic + self._aralik_ms
        self._kok.after(int(baslangic - simdi), ilet)
