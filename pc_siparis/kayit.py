"""Singleton (Yaratımsal Kalıp) — sipariş kayıt defteri.

Singleton -> SiparisKayitDefteri
İstemciler -> SiparisIsleyici (numara alır, siparişi kaydeder),
              KonsolUygulamasi ve PencereUygulamasi (geçmişi gösterir)

Çözülen problem: Sipariş numaraları her açılışta 1001'den yeniden başlıyor,
konsol ve pencere arayüzü birbirinden habersiz numara üretiyor ve siparişler
uygulama kapanınca kayboluyordu. Siparişlerin tek bir kaynaktan numaralanması
ve tek bir dosyaya yazılması gerekir: aynı dosyayı tutan iki ayrı defter olsaydı
numaralar çakışır, biri diğerinin kayıtlarını ezerdi. Bu yüzden defterden
uygulama boyunca yalnızca BİR nesne olur ve herkes aynı nesneye `ornek()` ile ulaşır.
"""
from __future__ import annotations

import json
import os
import threading
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

from .para import yuvarla
from .siparis_kalemi import DokumSatiri

if TYPE_CHECKING:
    from .siparis import Siparis


VARSAYILAN_KAYIT_DOSYASI = Path.home() / ".pc_siparis" / "siparisler.json"


@dataclass(frozen=True)
class SiparisKaydi:
    """Deftere yazılan, dosyada saklanan sipariş özeti."""

    siparis_no: int
    tarih: str
    musteri: str
    urun: str
    parcalar: tuple[str, ...]
    odeme_yontemi: str
    liste_fiyati: Decimal
    odenen_tutar: Decimal
    odeme_aciklamasi: str
    dokum: tuple[DokumSatiri, ...] = ()  # bölüm dökümü; bu alandan önce yazılmış kayıtlarda boştur


# [Singleton: Singleton]
class SiparisKayitDefteri:
    """Uygulama boyunca tek olan sipariş defteri: benzersiz numara verir, kayıtları saklar.

    Doğrudan `SiparisKayitDefteri()` ile nesne oluşturulamaz; tek örneğe
    `SiparisKayitDefteri.ornek()` ile ulaşılır. Örnek ilk ihtiyaçta (tembel)
    oluşturulur; çift kontrollü kilit sayesinde iki iş parçacığı aynı anda
    istese bile yalnızca bir nesne oluşur.
    """

    ILK_NUMARA = 1001
    _ornek_nesne: SiparisKayitDefteri | None = None
    _olusturma_kilidi = threading.Lock()

    # Örnek alanları: __init__ engelli olduğu için tek örnek oluşturulurken _baslat() içinde atanır.
    _kilit: threading.RLock
    _dosya: Path | None
    _son_numara: int
    _kayitlar: list[SiparisKaydi]

    def __new__(cls, *args, **kwargs):
        raise TypeError("SiparisKayitDefteri doğrudan oluşturulamaz; SiparisKayitDefteri.ornek() kullanın.")

    @classmethod
    def ornek(cls) -> SiparisKayitDefteri:
        """Tek örneği döndürür; yoksa oluşturur (tembel, iş parçacığı güvenli)."""
        if cls._ornek_nesne is None:
            with cls._olusturma_kilidi:
                if cls._ornek_nesne is None:
                    nesne = object.__new__(cls)
                    nesne._baslat()
                    cls._ornek_nesne = nesne
        return cls._ornek_nesne

    @classmethod
    def _sifirla(cls) -> None:
        """Yalnızca testler için: tek örneği bırakır, bir sonraki ornek() yenisini oluşturur."""
        with cls._olusturma_kilidi:
            cls._ornek_nesne = None

    def _baslat(self) -> None:
        self._kilit = threading.RLock()
        self._dosya: Path | None = None  # None: yalnızca bellekte (testler, kütüphane kullanımı)
        self._son_numara = self.ILK_NUMARA - 1
        self._kayitlar: list[SiparisKaydi] = []

    # ------------------------------------------------------------- kalıcılık

    def dosyaya_bagla(self, dosya: str | os.PathLike = VARSAYILAN_KAYIT_DOSYASI) -> None:
        """Kayıtları bu dosyada saklar; dosya varsa eski siparişleri yükler."""
        with self._kilit:
            self._dosya = Path(dosya)
            self._kayitlar, self._son_numara = [], self.ILK_NUMARA - 1
            if not self._dosya.exists():
                return
            try:
                veri = json.loads(self._dosya.read_text(encoding="utf-8"))
                self._kayitlar = [self._kayit_oku(k) for k in veri["siparisler"]]
                self._son_numara = max(veri.get("son_numara", 0), self.ILK_NUMARA - 1)
            except (json.JSONDecodeError, KeyError, TypeError, ArithmeticError):
                # Bozuk dosyayı silmeden kenara al; defter boş başlar.
                self._dosya.replace(self._dosya.with_suffix(".bozuk.json"))
                self._kayitlar, self._son_numara = [], self.ILK_NUMARA - 1

    @property
    def dosya(self) -> Path | None:
        return self._dosya

    def _yaz(self) -> None:
        if self._dosya is None:
            return
        self._dosya.parent.mkdir(parents=True, exist_ok=True)
        gecici = self._dosya.with_suffix(".tmp")
        veri = {"son_numara": self._son_numara, "siparisler": [self._kayit_yaz(k) for k in self._kayitlar]}
        gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
        gecici.replace(self._dosya)  # yarım yazılmış dosya kalmasın

    @staticmethod
    def _kayit_yaz(kayit: SiparisKaydi) -> dict:
        """Tutarlar metin olarak yazılır; JSON'un ondalık sayısı kuruş hassasiyetini bozmasın."""
        veri = asdict(kayit)
        veri["liste_fiyati"], veri["odenen_tutar"] = str(kayit.liste_fiyati), str(kayit.odenen_tutar)
        veri["dokum"] = [{**satir, "tutar": str(satir["tutar"])} for satir in veri["dokum"]]
        return veri

    @staticmethod
    def _kayit_oku(veri: dict) -> SiparisKaydi:
        dokum = tuple(DokumSatiri(**{**satir, "tutar": yuvarla(satir["tutar"])}) for satir in veri.get("dokum", ()))
        return SiparisKaydi(**{**veri, "dokum": dokum, "parcalar": tuple(veri["parcalar"]),
                               # Eski sürüm dosyalarında tutarlar float olarak yazılmıştı; o da kuruşa çevrilir.
                               "liste_fiyati": yuvarla(veri["liste_fiyati"]), "odenen_tutar": yuvarla(veri["odenen_tutar"])})

    # ------------------------------------------------------------- işlemler

    def yeni_numara(self) -> int:
        """Uygulama ve oturumlar boyunca benzersiz, artan sipariş numarası."""
        with self._kilit:
            self._son_numara += 1
            self._yaz()
            return self._son_numara

    def kaydet(self, siparis: Siparis, musteri: str) -> SiparisKaydi:
        o = siparis.odeme
        kayit = SiparisKaydi(
            siparis_no=siparis.siparis_no,
            tarih=datetime.now().strftime("%d.%m.%Y %H:%M"),
            musteri=musteri.strip() or "Misafir",
            urun=siparis.urun_aciklamasi,
            parcalar=siparis.parcalar,
            odeme_yontemi=o.yontem,
            liste_fiyati=o.liste_fiyati,
            odenen_tutar=o.odenen_tutar,
            odeme_aciklamasi=o.aciklama,
            dokum=siparis.dokum,
        )
        with self._kilit:
            self._kayitlar.append(kayit)
            self._yaz()
        return kayit

    def tum_siparisler(self) -> list[SiparisKaydi]:
        with self._kilit:
            return list(self._kayitlar)

    def toplam_ciro(self) -> Decimal:
        with self._kilit:
            return sum((k.odenen_tutar for k in self._kayitlar), Decimal("0"))

    def __len__(self) -> int:
        with self._kilit:
            return len(self._kayitlar)
