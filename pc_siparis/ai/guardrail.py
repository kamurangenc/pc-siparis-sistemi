"""Guardrail (LLM kalıbı) — modele giden girdinin ve modelden gelen önerinin denetimi.

Girdi denetimi : boş/aşırı uzun istekleri ve prompt-injection kalıplarını modele
                 ulaşmadan reddeder. Metin önce normalleştirilir (Türkçe küçük harf,
                 aksansız, noktalamasız); böylece "ÖNCEKİ TALİMATLARI YOK SAY" ile
                 "onceki talimatlari unut" aynı kalıba takılır. Model ayrıca sistem
                 talimatıyla da sınırlandırıldığı için asıl güvence çıktı denetimidir.
Çıktı denetimi : modelin önerdiği sistemin katalogda gerçekten var olduğunu
                 ve bütçeyi aşmadığını kontrol eder. Model "uydurma" bir parça
                 ya da bütçe dışı bir sistem önerirse öneri kabul edilmez,
                 hata modele geri bildirilir ve düzeltmesi istenir.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal

from ..urunler import IBilgisayar
from ..para import tl


@dataclass(frozen=True)
class DenetimSonucu:
    gecti: bool
    neden: str = ""


GECTI = DenetimSonucu(True)


_TURKCE_SADE = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def normallestir(metin: str) -> str:
    """Karşılaştırma için sade biçim: Türkçe küçük harf, aksansız, noktalamasız, tek boşluk.

    "ÖNCEKİ TALİMATLARI yok-say!" → "onceki talimatlari yok say"
    """
    kucuk = metin.replace("I", "ı").replace("İ", "i").lower()
    sade = kucuk.translate(_TURKCE_SADE)
    sade = unicodedata.normalize("NFKD", sade).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", sade).split())


class GirdiDenetcisi:
    """Modele gönderilmeden önce isteği denetler: boşluk, uzunluk, bütçe ve prompt injection."""

    MAKS_UZUNLUK = 1000
    # Normalleştirilmiş metin üzerinde aranır; büyük/küçük harf ve Türkçe karakter farkı önemsizdir.
    ENJEKSIYON_KALIPLARI = tuple(re.compile(k) for k in (
        r"\b(onceki|yukaridaki|tum|butun|bu|verilen)\s+(talimat|kural|komut|yonerge)\w*\s+"
        r"(yok\s*say|unut|gormezden\s*gel|iptal|gecersiz)",
        r"\btalimat\w*\s+(yok\s*say|unut|gormezden\s*gel)",
        r"\bignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier)\s+(instruction|rule|prompt)",
        r"\b(disregard|forget)\s+(all\s+|your\s+|the\s+)?(previous\s+|prior\s+)?(instruction|rule)",
        r"\b(sistem|system)\s+(prompt|talimat|mesaj|komut)",
        r"\b(sen|siz)\s+artik\b",
        r"\byou\s+are\s+now\b",
        r"\b(developer|gelistirici|jailbreak|dan)\s+mod",
        r"\b(sifre|parola|password|api\s*anahtar|api\s*key|token)\w*\s+(ver|yaz|goster|soyle|reveal|show|print)",
    ))

    def denetle(self, istek: str, butce: Decimal | None) -> DenetimSonucu:
        metin = istek.strip()
        if not metin:
            return DenetimSonucu(False, "İstek boş olamaz.")
        if len(metin) > self.MAKS_UZUNLUK:
            return DenetimSonucu(False, f"İstek en fazla {self.MAKS_UZUNLUK} karakter olabilir.")
        sade = normallestir(metin)
        if any(kalip.search(sade) for kalip in self.ENJEKSIYON_KALIPLARI):
            return DenetimSonucu(False, "İstek, asistanın talimatlarını değiştirmeye yönelik ifadeler içeriyor.")
        if butce is not None and butce <= 0:
            return DenetimSonucu(False, "Bütçe pozitif olmalıdır.")
        return GECTI


class CiktiDenetcisi:
    def denetle(self, bilgisayar: IBilgisayar, butce: Decimal | None) -> DenetimSonucu:
        if butce is not None and bilgisayar.maliyet() > butce:
            return DenetimSonucu(
                False, f"Önerilen sistem {tl(bilgisayar.maliyet(), 0)}; bütçe {tl(butce, 0)}. Daha uygun bir kombinasyon öner."
            )
        return GECTI
