"""AI Asistanı sekmesi: isteği alır, asistanı arka plan iş parçacığında çalıştırır, sonucu bildirir.

Asistanı (Adapter, Command, Tool Use, Guardrail) yalnızca DonanimOneriAsistani üzerinden kullanır.
Sonuç ana pencereye `oneri_geldi` geri çağrısıyla iletilir; sekme ana pencerenin iç yapısını bilmez.
"""
from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
from decimal import Decimal
from tkinter import ttk
from typing import Callable

from .ai import DilModeliHatasi, DonanimOneriAsistani, IDilModeli, OneriHatasi, OneriSonucu, varsayilan_dil_modeli
from .fabrika import BilgisayarFabrikasi
from .katalog import DonanimKatalogu
from .pencere_stil import YAZI

MODEL_BILINMIYOR = "Model, ilk öneride seçilir."


class AiAsistanSekmesi(ttk.Frame):
    # Bileşenler __init__ içinden çağrılan _kur() içinde oluşturulur.
    istek_metni: tk.Text
    butce_var: tk.StringVar
    dugme: ttk.Button
    gerekce_var: tk.StringVar
    model_var: tk.StringVar

    def __init__(self, ebeveyn, kok: tk.Misc, fabrika: BilgisayarFabrikasi, katalog: DonanimKatalogu,
                 oneri_geldi: Callable[[OneriSonucu], None], durum: Callable[..., None],
                 dil_modeli: IDilModeli | None = None, senkron: bool = False) -> None:
        super().__init__(ebeveyn, padding=10)
        self._kok, self._fabrika, self._katalog = kok, fabrika, katalog
        self._oneri_geldi, self._durum = oneri_geldi, durum
        self._dil_modeli = dil_modeli
        self._senkron = senkron  # testlerde iş parçacığı olmadan yürütülür
        self._kuyruk: queue.Queue = queue.Queue()
        self._baslangic = 0.0
        self._kur()

    def _kur(self) -> None:
        ttk.Label(self, text="İhtiyacınızı anlatın:").pack(anchor="w")
        self.istek_metni = tk.Text(self, height=5, wrap="word", font=YAZI, relief="solid", bd=1)
        self.istek_metni.insert("1.0", "Video kurgu yapıp oyun oynayacağım, sessiz olsun.")
        self.istek_metni.pack(fill="x", pady=(2, 8))
        satir = ttk.Frame(self)
        satir.pack(fill="x")
        ttk.Label(satir, text="Bütçe (TL):").pack(side="left")
        self.butce_var = tk.StringVar(value="50000")
        ttk.Entry(satir, textvariable=self.butce_var, width=12).pack(side="left", padx=6)
        self.dugme = ttk.Button(self, text="Öneri Al", style="Vurgu.TButton", command=self._dugmeye_basildi)
        self.dugme.pack(anchor="w", pady=10)
        self.gerekce_var = tk.StringVar(value="")
        gerekce = ttk.Label(self, textvariable=self.gerekce_var, wraplength=300, foreground="#444")
        gerekce.pack(anchor="w", fill="x")
        self.model_var = tk.StringVar(value=MODEL_BILINMIYOR)
        model = ttk.Label(self, textvariable=self.model_var, wraplength=300, foreground="#777",
                          font=("Segoe UI", 9, "italic"))
        model.pack(anchor="w", side="bottom", fill="x")
        # Metinler sütun genişliğine göre satır kaydırır; pencere daraltılsa da kesilmez.
        self.bind("<Configure>", lambda e: [et.configure(wraplength=max(e.width - 24, 150)) for et in (gerekce, model)])

    def _dugmeye_basildi(self) -> None:
        metin = self.butce_var.get().strip().replace(".", "").replace(",", "")
        butce = Decimal(metin) if metin.isdigit() else None
        self.oneri_al(self.istek_metni.get("1.0", "end").strip(), butce)

    def oneri_al(self, istek: str, butce: Decimal | int | None) -> None:
        if self._dil_modeli is None:
            self._dil_modeli, aciklama = varsayilan_dil_modeli()
            self.model_var.set(aciklama)
        elif self.model_var.get() == MODEL_BILINMIYOR:
            self.model_var.set(f"Model: {type(self._dil_modeli).__name__}")
        asistan = DonanimOneriAsistani(self._dil_modeli, self._fabrika, self._katalog)
        self.dugme.configure(state="disabled")
        self.gerekce_var.set("")
        self._baslangic = time.monotonic()
        self._durum("Asistan düşünüyor...")

        def calis() -> None:
            try:
                self._kuyruk.put(("tamam", asistan.oner(istek, butce)))
            except (OneriHatasi, DilModeliHatasi) as e:
                self._kuyruk.put(("hata", str(e)))
            except Exception as e:  # pencere hiçbir hatada "düşünüyor" durumunda takılı kalmamalı
                self._kuyruk.put(("hata", f"Beklenmeyen hata ({type(e).__name__}): {e}"))

        if self._senkron:
            calis()
            self._kuyrugu_isle()
        else:
            threading.Thread(target=calis, daemon=True).start()
            self._kok.after(100, self._kuyrugu_isle)

    def _kuyrugu_isle(self) -> None:
        """İş parçacığından gelen sonucu ana iş parçacığında uygular (tkinter iş parçacığı güvenli değildir)."""
        try:
            tur, veri = self._kuyruk.get_nowait()
        except queue.Empty:
            gecen = int(time.monotonic() - self._baslangic)
            self._durum(f"Asistan düşünüyor... {gecen} sn (model katalogu inceliyor, fiyatları hesaplıyor)")
            self._kok.after(250, self._kuyrugu_isle)
            return
        self.dugme.configure(state="normal")
        if tur == "hata":
            self.gerekce_var.set("")
            self._durum(f"Öneri alınamadı: {veri}", hata=True)
            return
        sure = time.monotonic() - self._baslangic
        self.gerekce_var.set(f"Gerekçe: {veri.gerekce}\n\nAsistanın adımları: {veri.adimlar_metni()}")
        self._oneri_geldi(veri)
        self._durum(f"Asistan önerisi hazır ({veri.adim_sayisi} adım, {sure:.1f} sn). "
                    "İsterseniz donanım ekleyip sipariş verin.")
