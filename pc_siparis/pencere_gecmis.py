"""Sipariş Geçmişi penceresi — Singleton (SiparisKayitDefteri) istemcisi.

Tüm oturumların siparişlerini, uygulamadaki tek kayıt defterinden okuyup tabloda gösterir.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .kayit import SiparisKayitDefteri
from .para import tl
from .pencere_stil import RENK_ARKA, YAZI_KALIN

KOLONLAR = (("no", "No", 70), ("tarih", "Tarih", 130), ("musteri", "Müşteri", 140),
            ("urun", "Ürün", 360), ("odeme", "Ödeme", 110), ("tutar", "Tutar", 120))


class SiparisGecmisiPenceresi:
    def __init__(self, ana_pencere: tk.Misc) -> None:
        self.pencere = tk.Toplevel(ana_pencere)
        self.pencere.title("Sipariş Geçmişi")
        self.pencere.geometry("980x420")
        self.pencere.configure(bg=RENK_ARKA)
        self.tablo = ttk.Treeview(self.pencere, columns=[k[0] for k in KOLONLAR], show="headings")
        for kod, baslik, genislik in KOLONLAR:
            self.tablo.heading(kod, text=baslik)
            self.tablo.column(kod, width=genislik, anchor="e" if kod in ("no", "tutar") else "w")
        self.tablo.pack(fill="both", expand=True, padx=12, pady=(12, 6))
        self.ozet_var = tk.StringVar()
        ttk.Label(self.pencere, textvariable=self.ozet_var, font=YAZI_KALIN).pack(anchor="e", padx=12, pady=(0, 10))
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
        for k in reversed(defter.tum_siparisler()):  # en yeni üstte
            self.tablo.insert("", "end", values=(k.siparis_no, k.tarih, k.musteri, k.urun, k.odeme_yontemi,
                                                 tl(k.odenen_tutar)))
        yer = f" · Kayıt dosyası: {defter.dosya}" if defter.dosya else " · Kayıt: yalnızca bellekte"
        self.ozet_var.set(f"{len(defter)} sipariş · Toplam ciro: {tl(defter.toplam_ciro())}{yer}")
