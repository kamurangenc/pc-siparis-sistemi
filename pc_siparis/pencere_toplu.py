"""Toplu Sipariş penceresi — Composite (SistemGrubu) istemcisi.

Ana pencerede hazırlanan sistemler buradaki gruplara adetli eklenir. Grup ağacı tek bir
sipariş kalemi gibi ana pencerenin ödeme ve sipariş akışına verilir.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from .para import tl
from .pencere_stil import RENK_ARKA, RENK_HATA, YAZI_KALIN
from .siparis_kalemi import GrupSatiri, ISiparisKalemi, SistemGrubu
from .urunler import IBilgisayar


class TopluSiparisPenceresi:
    """`sistem_al` ana penceredeki sistemi verir; `siparis_ver` grubu sipariş eder, başarılıysa True döner."""

    def __init__(self, ana_pencere: tk.Misc, sistem_al: Callable[[], IBilgisayar | None],
                 siparis_ver: Callable[[ISiparisKalemi], bool]) -> None:
        self._sistem_al = sistem_al
        self._siparis_ver = siparis_ver
        self.sepet = SistemGrubu("Toplu Sipariş")
        # Ağaçtaki satır kimliği -> (içinde bulunduğu grup, satır); kök satırının üst grubu yoktur.
        self._dugumler: dict[str, tuple[SistemGrubu, GrupSatiri]] = {}

        self.pencere = tk.Toplevel(ana_pencere)
        self.pencere.title("Toplu Sipariş")
        self.pencere.geometry("820x460")
        self.pencere.configure(bg=RENK_ARKA)
        self.adet_var = tk.StringVar(value="1")
        self.grup_adi_var = tk.StringVar(value="")
        self.ozet_var = tk.StringVar(value="")
        self.mesaj_var = tk.StringVar(value="Ana pencerede bir sistem hazırlayıp buraya ekleyin.")

        ust = ttk.Frame(self.pencere, padding=(12, 12, 12, 4))
        ust.pack(fill="x")
        ttk.Label(ust, text="Adet:").pack(side="left")
        ttk.Spinbox(ust, from_=1, to=999, width=5, textvariable=self.adet_var).pack(side="left", padx=(4, 8))
        ttk.Button(ust, text="Hazırlanan sistemi ekle", command=self.sistem_ekle).pack(side="left")
        ttk.Button(ust, text="Grup aç", command=self.grup_ekle).pack(side="right")
        ttk.Entry(ust, textvariable=self.grup_adi_var, width=20).pack(side="right", padx=(4, 8))
        ttk.Label(ust, text="Yeni grup adı:").pack(side="right")

        self.agac = ttk.Treeview(self.pencere, columns=("adet", "tutar"), selectmode="browse")
        for kod, baslik, genislik, yasla in (("#0", "Kalem", 520, "w"), ("adet", "Adet", 70, "e"),
                                             ("tutar", "Tutar", 140, "e")):
            self.agac.heading(kod, text=baslik)
            self.agac.column(kod, width=genislik, anchor=yasla)

        alt = ttk.Frame(self.pencere, padding=(12, 4, 12, 12))
        alt.pack(fill="x", side="bottom")
        ttk.Button(alt, text="Siparişi Tamamla", style="Vurgu.TButton", command=self.siparisi_tamamla).pack(side="right")
        ttk.Button(alt, text="Seçileni çıkar", command=self.secileni_cikar).pack(side="left")
        ttk.Label(alt, textvariable=self.ozet_var, font=YAZI_KALIN).pack(side="right", padx=12)
        self._mesaj = ttk.Label(self.pencere, textvariable=self.mesaj_var, padding=(12, 0))
        self._mesaj.pack(fill="x", side="bottom")
        self.agac.pack(fill="both", expand=True, padx=12, pady=4)
        self._ciz(self.sepet)
        self.pencere.update_idletasks()

    def acik_mi(self) -> bool:
        return bool(self.pencere.winfo_exists())

    def one_getir(self) -> None:
        self.pencere.lift()

    # ----------------------------------------------------------- işlemler

    def sistem_ekle(self) -> None:
        """Hazırlanan sistemi seçili gruba ekler.

        Ana penceredeki sistem örnektir (yeniden eklenebilir ya da tek başına sipariş edilebilir);
        siparişe giren her bilgisayar onun fabrikada ayrıca üretilen, kendi seri numaralı eşidir.
        """
        sistem = self._sistem_al()
        if sistem is None:
            return self._bildir("Önce ana pencerede bir kasa veya paket seçin.", hata=True)
        if not self.adet_var.get().isdecimal() or int(self.adet_var.get()) < 1:
            return self._bildir("Adet 1 veya daha büyük bir tam sayı olmalıdır.", hata=True)
        hedef = self._secili_grup()
        satir = hedef.birimleri_ekle([sistem.esini_uret() for _ in range(int(self.adet_var.get()))])
        self._ciz(hedef)
        self._bildir(f"{hedef.ad} grubuna eklendi: {satir.adet} x {sistem.aciklama()} "
                     f"(seri no: {satir.birimler[0].seri_no()} – {satir.birimler[-1].seri_no()})")

    def grup_ekle(self) -> None:
        """Seçili grubun içine yeni bir alt grup açar."""
        ad = self.grup_adi_var.get().strip()
        if not ad:
            return self._bildir("Grup için bir ad yazın (ör. Muhasebe).", hata=True)
        yeni = SistemGrubu(ad)
        self._secili_grup().ekle(yeni)
        self.grup_adi_var.set("")
        self._ciz(yeni)
        self._bildir(f"Grup açıldı: {ad}. Eklenecek sistemler bu gruba girer.")

    def secileni_cikar(self) -> None:
        secim = self.agac.selection()
        if not secim or secim[0] not in self._dugumler:
            return self._bildir("Çıkarmak için bir sistem ya da alt grup seçin.", hata=True)
        ust_grup, satir = self._dugumler[secim[0]]
        ust_grup.cikar(satir)
        self._ciz(ust_grup)
        self._bildir(f"Çıkarıldı: {satir.kalem.aciklama()}")

    def siparisi_tamamla(self) -> None:
        if self.sepet.sistem_sayisi() == 0:
            return self._bildir("Sipariş için en az bir sistem ekleyin.", hata=True)
        if not self._siparis_ver(self.sepet):
            return self._bildir("Sipariş verilemedi; ana penceredeki uyarıya bakın.", hata=True)
        self.sepet = SistemGrubu("Toplu Sipariş")
        self._ciz(self.sepet)
        self._bildir("Sipariş alındı. Aşamalar ana pencerede.")

    # ----------------------------------------------------------- yardımcılar

    def _secili_grup(self) -> SistemGrubu:
        """Seçili grup; bir sistem seçiliyse onun grubu, seçim yoksa kök."""
        secim = self.agac.selection()
        if not secim or secim[0] not in self._dugumler:
            return self.sepet
        ust_grup, satir = self._dugumler[secim[0]]
        return satir.kalem if isinstance(satir.kalem, SistemGrubu) else ust_grup

    def _ciz(self, secilecek: SistemGrubu) -> None:
        self.agac.delete(*self.agac.get_children())
        self._dugumler = {}
        kok = self.agac.insert("", "end", text=self.sepet.aciklama(), open=True,
                               values=("", tl(self.sepet.maliyet())))
        self.agac.selection_set(kok)
        self._dallari_ciz(kok, self.sepet, secilecek)
        self.ozet_var.set(f"{self.sepet.sistem_sayisi()} sistem · Liste fiyatı: {tl(self.sepet.maliyet())}")

    def _dallari_ciz(self, dugum: str, grup: ISiparisKalemi, secilecek: SistemGrubu) -> None:
        for satir in grup.satirlar():
            alt = self.agac.insert(dugum, "end", text=satir.kalem.aciklama(), open=True,
                                   values=(satir.adet, tl(satir.kalem.maliyet() * satir.adet)))
            self._dugumler[alt] = (grup, satir)  # satırı olan kalem her zaman bir gruptur
            if satir.kalem is secilecek:
                self.agac.selection_set(alt)
            self._dallari_ciz(alt, satir.kalem, secilecek)  # yaprakta alt satır yoktur, kendiliğinden durur

    def _bildir(self, mesaj: str, hata: bool = False) -> None:
        self.mesaj_var.set(mesaj)
        self._mesaj.configure(foreground=RENK_HATA if hata else "#333")
