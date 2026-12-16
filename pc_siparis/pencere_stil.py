"""Pencere arayüzünün renkleri, yazı tipleri ve ttk teması (tek yerde)."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

RENK_ARKA = "#F4F6FA"
RENK_VURGU = "#1F3864"
RENK_BASARI = "#2E7D32"
RENK_HATA = "#C62828"
RENK_PASIF = "#B0B7C3"
YAZI = ("Segoe UI", 10)
YAZI_KALIN = ("Segoe UI", 10, "bold")
YAZI_BASLIK = ("Segoe UI", 15, "bold")
YAZI_KUCUK = ("Segoe UI", 9)


def stil_kur(kok: tk.Misc) -> None:
    stil = ttk.Style(kok)
    stil.theme_use("clam")
    # Tema değişikliği olayını hemen işle; pencere erken kapanırsa tkinter uyarı basmasın.
    kok.update_idletasks()
    stil.configure(".", font=YAZI, background=RENK_ARKA)
    stil.configure("TLabelframe", background=RENK_ARKA)
    stil.configure("TLabelframe.Label", font=YAZI_KALIN, foreground=RENK_VURGU, background=RENK_ARKA)
    stil.configure("TNotebook.Tab", font=YAZI_KALIN, padding=(12, 4))
    stil.configure("Vurgu.TButton", font=YAZI_KALIN, foreground="white", background=RENK_VURGU, padding=8)
    stil.map("Vurgu.TButton", background=[("active", "#2B4C86"), ("disabled", RENK_PASIF)])
    stil.configure("Fiyat.TLabel", font=("Segoe UI", 13, "bold"), foreground=RENK_VURGU)
