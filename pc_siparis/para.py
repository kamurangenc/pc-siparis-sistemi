"""Para işlemleri: tutarlar `Decimal` ile tutulur, kuruşa yuvarlanır ve Türkçe yazımla gösterilir.

`float` ikili tabanda ondalık sayıları tam gösteremez (ör. 18000 * 1.10 = 19800.000000000004);
para hesaplarında bu yuvarlama hatalarına yol açar. Bu yüzden fiyatlar, oranlar ve tutarlar
baştan sona `Decimal` olarak taşınır ve tek bir yerde (yuvarla) kuruşa yuvarlanır.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

KURUS = Decimal("0.01")
SayiBenzeri = Decimal | int | float | str


def para(deger: SayiBenzeri) -> Decimal:
    """Sayıyı Decimal'a çevirir; float, ikili gösterim hatası taşımasın diye metin üzerinden çevrilir."""
    if isinstance(deger, Decimal):
        return deger
    if isinstance(deger, float):
        return Decimal(repr(deger))
    return Decimal(deger)


def yuvarla(tutar: SayiBenzeri) -> Decimal:
    """Kuruşa yuvarlar (yarım yukarı: 0,005 → 0,01)."""
    return para(tutar).quantize(KURUS, rounding=ROUND_HALF_UP)


def tl(tutar: SayiBenzeri, ondalik: int = 2) -> str:
    """Türkçe yazım: 46.500,00 TL (ondalik=0 ise 46.500 TL)."""
    deger = para(tutar).quantize(Decimal(1).scaleb(-ondalik), rounding=ROUND_HALF_UP)
    metin = f"{deger:,.{ondalik}f}"
    return metin.replace(",", "_").replace(".", ",").replace("_", ".") + " TL"


def json_sayi(tutar: SayiBenzeri) -> int | float:
    """JSON'a (ör. dil modeline gönderilen araç sonucu) yazmak için: tam sayıysa int, değilse float."""
    deger = para(tutar)
    return int(deger) if deger == deger.to_integral_value() else float(deger)
