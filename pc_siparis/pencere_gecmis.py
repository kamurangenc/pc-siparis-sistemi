"""Sipariş Geçmişi penceresi — Singleton (SiparisKayitDefteri) ve Template Method (SiparisBelgesi) istemcisi.

Tüm oturumların siparişlerini, uygulamadaki tek kayıt defterinden okuyup tabloda gösterir;
seçilen siparişin fişini ya da montaj iş emrini dosyaya kaydeder.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, ttk
from typing import Callable

from .belgeler import SiparisBelgesi, belge_turleri
from .kayit import SiparisKaydi, SiparisKayitDefteri
from .para import tl
from .pencere_stil import RENK_ARKA, RENK_HATA, YAZI_KALIN

KOLONLAR = (("no", "No", 70), ("tarih", "Tarih", 130), ("musteri", "Müşteri", 140),
            ("urun", "Ürün", 360), ("odeme", "Ödeme", 110), ("tutar", "Tutar", 120))


class SiparisGecmisiPenceresi:
    """`yol_sor` önerilen dosya adını alıp kaydedilecek yolu döndürür (vazgeçilirse boş); testlerde değiştirilir."""

    def __init__(self, ana_pencere: tk.Misc, yol_sor: Callable[[str], str] | None = None) -> None:
        self._yol_sor = yol_sor or self._kayit_yeri_sor
        self._kayitlar: dict[str, SiparisKaydi] = {}  # tablo satırı -> sipariş
        self.pencere = tk.Toplevel(ana_pencere)
        self.pencere.title("Sipariş Geçmişi")
        self.pencere.geometry("980x420")
        self.pencere.configure(bg=RENK_ARKA)
        self.tablo = ttk.Treeview(self.pencere, columns=[k[0] for k in KOLONLAR], show="headings",
                                  selectmode="browse")
        for kod, baslik, genislik in KOLONLAR:
            self.tablo.heading(kod, text=baslik)
            self.tablo.column(kod, width=genislik, anchor="e" if kod in ("no", "tutar") else "w")
        self.ozet_var = tk.StringVar()
        self.mesaj_var = tk.StringVar(value="Belge üretmek için tablodan bir sipariş seçin.")
        ttk.Label(self.pencere, textvariable=self.ozet_var, font=YAZI_KALIN).pack(side="bottom", anchor="e", padx=12,
                                                                                  pady=(0, 10))
        belgeler = ttk.Frame(self.pencere, padding=(12, 0, 12, 6))
        belgeler.pack(side="bottom", fill="x")
        for kod, tur in belge_turleri().items():
            ttk.Button(belgeler, text=tur.AD, command=lambda k=kod: self.belge_kaydet(k)).pack(side="left", padx=(0, 8))
        self._mesaj = ttk.Label(belgeler, textvariable=self.mesaj_var)
        self._mesaj.pack(side="left")
        self.tablo.pack(fill="both", expand=True, padx=12, pady=(12, 6))
        self.doldur()
        self.pencere.update_idletasks()  # bekleyen tema olaylarını işle (erken kapatmada tkinter uyarısı olmasın)

    def acik_mi(self) -> bool:
        return bool(self.pencere.winfo_exists())

    def one_getir(self) -> None:
        self.pencere.lift()

    def satirlar(self) -> list[list]:
        return [self.tablo.item(i)["values"] for i in self.tablo.get_children()]

    def doldur(self) -> None:
        defter = SiparisKayitDefteri.ornek()
        self.tablo.delete(*self.tablo.get_children())
        self._kayitlar = {}
        for k in reversed(defter.tum_siparisler()):  # en yeni üstte
            satir = self.tablo.insert("", "end", values=(k.siparis_no, k.tarih, k.musteri, k.urun, k.odeme_yontemi,
                                                         tl(k.odenen_tutar)))
            self._kayitlar[satir] = k
        yer = f" · Kayıt dosyası: {defter.dosya}" if defter.dosya else " · Kayıt: yalnızca bellekte"
        self.ozet_var.set(f"{len(defter)} sipariş · Toplam ciro: {tl(defter.toplam_ciro())}{yer}")

    # ----------------------------------------------------------- belgeler

    def belge_kaydet(self, kod: str) -> None:
        """Template Method istemcisi: seçilen siparişin belgesini, türünü bilmeden üretip kaydeder."""
        secim = self.tablo.selection()
        if not secim:
            return self._bildir("Önce tablodan bir sipariş seçin.", hata=True)
        belge: SiparisBelgesi = belge_turleri()[kod](self._kayitlar[secim[0]])
        yol = self._yol_sor(belge.dosya_adi())
        if not yol:
            return self._bildir("Belge kaydedilmedi.")
        try:
            self._bildir(f"Kaydedildi: {belge.kaydet(yol)}")
        except OSError as e:
            self._bildir(f"Belge kaydedilemedi: {e}", hata=True)

    def _kayit_yeri_sor(self, dosya_adi: str) -> str:
        return filedialog.asksaveasfilename(parent=self.pencere, title="Belgeyi kaydet", initialfile=dosya_adi,
                                            defaultextension=".txt", filetypes=[("Metin belgesi", "*.txt")])

    def _bildir(self, mesaj: str, hata: bool = False) -> None:
        self.mesaj_var.set(mesaj)
        self._mesaj.configure(foreground=RENK_HATA if hata else "#333")
