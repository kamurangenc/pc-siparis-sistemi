"""Template Method (Davranışsal Kalıp) — sipariş belgeleri.

AbstractClass  -> SiparisBelgesi (şablon metot: olustur)
ConcreteClass  -> SiparisFisi (müşteriye), MontajIsEmri (teknik servise)
Client         -> KonsolUygulamasi, SiparisGecmisiPenceresi

Çözülen problem: Kayıtlı bir sipariş için farklı okurlara farklı belgeler gerekir, ama hepsinin
iskeleti aynıdır: başlık → sipariş bilgileri → içerik → alt not. Her belge bunu kendisi yazsaydı
sıra ve biçim tekrarlanır, zamanla birbirinden ayrılırdı. Sıra burada bir kez yazılır; alt sınıflar
yalnızca değişen adımları doldurur.
"""
from __future__ import annotations

import inspect
import os
from abc import ABC, abstractmethod
from collections import Counter
from pathlib import Path
from typing import final

from .kayit import SiparisKaydi
from .para import tl

VARSAYILAN_BELGE_KLASORU = Path.home() / ".pc_siparis" / "belgeler"


# [Template Method: AbstractClass]
class SiparisBelgesi(ABC):
    """Bir sipariş kaydından metin belgesi üretir; bölümlerin sırası alt sınıflarda değişmez."""

    KOD: str  # menü seçimi ve dosya adı
    AD: str   # arayüzde görünen ad

    def __init__(self, kayit: SiparisKaydi) -> None:
        self.kayit = kayit

    @final
    def olustur(self) -> str:
        """Şablon metot: belgenin değişmeyen iskeleti. Alt sınıflar bunu değil, adımları override eder."""
        baslik = self._baslik()
        bolumler = [
            [baslik, "=" * len(baslik)],
            self._siparis_bilgileri(),
            self._icerik(),
            self._alt_not(),
        ]
        return "\n\n".join("\n".join(bolum) for bolum in bolumler if bolum) + "\n"

    # ------------------------------------------------- adımlar

    @abstractmethod
    def _baslik(self) -> str:
        """Belgenin başlığı."""

    def _siparis_bilgileri(self) -> list[str]:
        """Tüm belgelerde aynı olan ortak adım."""
        k = self.kayit
        return [f"Sipariş No : {k.siparis_no}", f"Tarih      : {k.tarih}", f"Müşteri    : {k.musteri}"]

    @abstractmethod
    def _icerik(self) -> list[str]:
        """Belgeye özgü satırlar."""

    def _alt_not(self) -> list[str]:
        """Kanca (hook): isteğe bağlı adım. Varsayılanı boştur; boş kalırsa bölüm hiç yazılmaz."""
        return []

    # ------------------------------------------------- adımların kullandığı yardımcı

    def _bolum_dokumu(self, fiyatli: bool) -> list[str]:
        """Toplu siparişin bölümleri; tek bilgisayarda ve dökümü saklanmamış eski kayıtlarda boştur."""
        return [satir.metin(fiyatli) for satir in self.kayit.dokum if satir.duzey > 0]

    # ------------------------------------------------- dosya

    def dosya_adi(self) -> str:
        return f"{self.KOD}_{self.kayit.siparis_no}.txt"

    def kaydet(self, dosya: str | os.PathLike) -> Path:
        yol = Path(dosya)
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(self.olustur(), encoding="utf-8")
        return yol


# [Template Method: ConcreteClass]
class SiparisFisi(SiparisBelgesi):
    """Müşteriye verilen fiş: ürün (toplu siparişte bölümleriyle), ödeme ve tutarlar."""

    KOD = "siparis_fisi"
    AD = "Sipariş fişi (müşteri)"

    def _baslik(self) -> str:
        return "SİPARİŞ FİŞİ"

    def _icerik(self) -> list[str]:
        k = self.kayit
        fark = k.odenen_tutar - k.liste_fiyati
        satirlar = [f"Ürün         : {k.urun}", *self._bolum_dokumu(fiyatli=True),
                    f"Ödeme        : {k.odeme_yontemi} ({k.odeme_aciklamasi})", f"Liste fiyatı : {tl(k.liste_fiyati)}"]
        if fark:
            satirlar.append(f"{'İndirim' if fark < 0 else 'Vade farkı':<13}: {tl(fark)}")
        return [*satirlar, f"Ödenen tutar : {tl(k.odenen_tutar)}"]

    def _alt_not(self) -> list[str]:
        return ["Bizi tercih ettiğiniz için teşekkür ederiz.", "Bu belge bilgilendirme amaçlıdır; fatura yerine geçmez."]


# [Template Method: ConcreteClass]
class MontajIsEmri(SiparisBelgesi):
    """Teknik servise verilen iş emri: bölümler ve işaretlenecek parça listesi. Fiyat bilgisi içermez.

    Alt not kancasını kullanmaz; belgede o bölüm yer almaz.
    """

    KOD = "montaj_is_emri"
    AD = "Montaj iş emri (teknik servis)"

    def _baslik(self) -> str:
        return "MONTAJ İŞ EMRİ"

    def _icerik(self) -> list[str]:
        # Toplu siparişte aynı parça her bilgisayar için tekrarlanır; tek satırda adediyle gösterilir.
        parcalar = Counter(self.kayit.parcalar)
        return [f"Ürün       : {self.kayit.urun}", *self._bolum_dokumu(fiyatli=False), "", "Parça listesi (tamamlananı işaretleyin):",
                *(f"  [ ] {adet} x {parca}" for parca, adet in parcalar.items()),
                "", "Montajı yapan: ____________________   İmza: ____________"]


def belge_turleri() -> dict[str, type[SiparisBelgesi]]:
    """Tüm somut belgeler {kod: sınıf}; yeni bir alt sınıf yazmak menülerde görünmesi için yeterlidir."""
    return {sinif.KOD: sinif for sinif in SiparisBelgesi.__subclasses__() if not inspect.isabstract(sinif)}
