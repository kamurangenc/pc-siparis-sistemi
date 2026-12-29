"""Sipariş motoru: Strategy kalıbının Context rolü.

SiparisIsleyici; ödemeyi kendisine verilen IOdemeStratejisi'ne devreder
(Strategy) ve aşama değişikliklerini SiparisTakipMerkezi üzerinden yayınlar
(Observer). Sipariş numarasını ve kaydı tek SiparisKayitDefteri'nden alır (Singleton).
Hangi kasa/donanım olduğunu, tek bilgisayar mı grup mu geldiğini bilmez; yalnızca
ISiparisKalemi ile çalışır (Composite istemcisi).
"""
from __future__ import annotations

from dataclasses import dataclass

from .kayit import SiparisKayitDefteri
from .odeme import IOdemeStratejisi, OdemeSonucu
from .siparis_kalemi import DokumSatiri, ISiparisKalemi
from .takip import SiparisDurumu, SiparisTakipMerkezi
from .para import tl


@dataclass(frozen=True)
class Siparis:
    """Tamamlanmış bir siparişin özeti."""

    siparis_no: int
    urun_aciklamasi: str
    parcalar: tuple[str, ...]
    odeme: OdemeSonucu
    seri_nolar: tuple[str, ...] = ()
    dokum: tuple[DokumSatiri, ...] = ()


# [Strategy: Context] [Composite: Client]
class SiparisIsleyici:
    """Siparişi tamamlar: ödeme (Strategy) + aşama bildirimleri (Observer)."""

    def __init__(self, odeme_stratejisi: IOdemeStratejisi, takip_merkezi: SiparisTakipMerkezi) -> None:
        self._odeme_stratejisi = odeme_stratejisi
        self._takip_merkezi = takip_merkezi

    def odeme_stratejisi_degistir(self, strateji: IOdemeStratejisi) -> None:
        """Strateji çalışma anında değiştirilebilir."""
        self._odeme_stratejisi = strateji

    def siparisi_tamamla(self, kalem: ISiparisKalemi, musteri: str = "Misafir") -> Siparis:
        if kalem.sistem_sayisi() == 0:
            raise ValueError("Boş bir grup sipariş edilemez.")
        # Singleton: numara ve kayıt, uygulamadaki tek defterden gelir.
        defter = SiparisKayitDefteri.ornek()
        siparis_no = defter.yeni_numara()
        odeme = self._odeme_stratejisi.ode(kalem.maliyet())
        siparis = Siparis(
            siparis_no=siparis_no,
            urun_aciklamasi=kalem.aciklama(),
            parcalar=tuple(kalem.parca_listesi()),
            odeme=odeme,
            seri_nolar=tuple(kalem.seri_numaralari()),
            dokum=tuple(kalem.dokum_satirlari()),
        )
        defter.kaydet(siparis, musteri)
        self._takip_merkezi.durum_guncelle(
            siparis_no, SiparisDurumu.ODEME_ALINDI, f"{odeme.yontem}: {tl(odeme.odenen_tutar, 2)}"
        )
        return siparis

    def montaj_surecini_yurut(self, siparis: Siparis) -> None:
        """Montaj → test → kargo aşamalarını sırayla yayınlar."""
        self._takip_merkezi.durum_guncelle(
            siparis.siparis_no, SiparisDurumu.MONTAJDA, f"{len(siparis.parcalar)} parça monte ediliyor"
        )
        self._takip_merkezi.durum_guncelle(
            siparis.siparis_no, SiparisDurumu.TESTTE, "Stres ve sıcaklık testleri"
        )
        self._takip_merkezi.durum_guncelle(siparis.siparis_no, SiparisDurumu.KARGODA)
