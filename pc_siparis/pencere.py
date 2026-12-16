"""Pencere arayüzü (tkinter) — kalıpların ikinci istemcisi.

Konsol arayüzüyle aynı soyutlamaları kullanır; çekirdek sınıflarda hiçbir
değişiklik yapılmadan eklenmiştir:
  - Ürün her zaman bir BilgisayarFabrikasi'ndan alınır (Factory Method),
  - donanımlar DonanimKatalogu ile sarmalanır (Decorator),
  - ödeme IOdemeStratejisi olarak seçilir (Strategy),
  - sipariş aşamalarını yeni pencere panelleri gösterir (Observer: yeni ConcreteObserver'lar),
  - AI sekmesi DonanimOneriAsistani'nı kullanır (Adapter, Command, Tool Use, Guardrail).
"""
from __future__ import annotations

import queue
import threading
import time
from decimal import Decimal
import tkinter as tk
from tkinter import ttk
from typing import Callable

from .ai import DilModeliHatasi, DonanimOneriAsistani, IDilModeli, OneriHatasi, varsayilan_dil_modeli
from .fabrika import BilgisayarFabrikasi, HazirPaketFabrikasi, StandartSistemFabrikasi
from .katalog import DonanimKatalogu
from .kayit import SiparisKayitDefteri
from .para import tl
from .platformlar import platformlar
from .odeme import HavaleOdemeStratejisi, IOdemeStratejisi, KrediKartiOdemeStratejisi
from .siparis import SiparisIsleyici
from .takip import ISiparisGozlemcisi, SiparisDurumu, SiparisTakipMerkezi
from .urunler import IBilgisayar

RENK_ARKA = "#F4F6FA"
RENK_VURGU = "#1F3864"
RENK_BASARI = "#2E7D32"
RENK_HATA = "#C62828"
RENK_PASIF = "#B0B7C3"
YAZI = ("Segoe UI", 10)
YAZI_KALIN = ("Segoe UI", 10, "bold")
YAZI_BASLIK = ("Segoe UI", 15, "bold")


# --------------------------------------------------------------------------- Observer

class _MetinPaneli(ISiparisGozlemcisi):
    """Bildirimleri salt okunur bir Text bileşenine yazan ortak taban."""

    def __init__(self, metin: tk.Text) -> None:
        self._metin = metin
        self.kayitlar: list[str] = []

    def _yaz(self, satir: str) -> None:
        self.kayitlar.append(satir)
        self._metin.configure(state="normal")
        self._metin.insert("end", satir + "\n")
        self._metin.see("end")
        self._metin.configure(state="disabled")


# [Observer: ConcreteObserver]
class PencereMusteriPaneli(_MetinPaneli):
    def __init__(self, metin: tk.Text, ad_getir: Callable[[], str]) -> None:
        super().__init__(metin)
        self._ad_getir = ad_getir

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        self._yaz(f"Sayın {self._ad_getir()}, #{siparis_no} numaralı siparişiniz: {durum.value}")


# [Observer: ConcreteObserver]
class PencereTeknikServisPaneli(_MetinPaneli):
    ILGILI_DURUMLAR = {SiparisDurumu.MONTAJDA, SiparisDurumu.TESTTE}

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        if durum in self.ILGILI_DURUMLAR:
            self._yaz(f"#{siparis_no} → {durum.name}" + (f" | {detay}" if detay else ""))


# [Observer: ConcreteObserver]
class SiparisDurumGostergesi(ISiparisGozlemcisi):
    """Aşama göstergesi: ulaşılan aşamaları yeşile boyar."""

    def __init__(self, etiketler: dict[SiparisDurumu, tk.Label]) -> None:
        self._etiketler = etiketler
        self.son_durum: SiparisDurumu | None = None

    def sifirla(self) -> None:
        self.son_durum = None
        for etiket in self._etiketler.values():
            etiket.configure(bg=RENK_PASIF)

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        if durum == SiparisDurumu.ODEME_ALINDI:
            self.sifirla()
        self.son_durum = durum
        self._etiketler[durum].configure(bg=RENK_BASARI)


# [Observer: ConcreteObserver]
class SiraliGosterimGozlemcisi(ISiparisGozlemcisi):
    """Takip merkezine abone olan tek gözlemci; bildirimleri pencere panellerine
    aşama aşama, belirli aralıklarla iletir. Böylece montaj → test → kargo akışı
    ekranda adım adım izlenir. Takip merkezi ve sipariş akışı bundan habersizdir.
    """

    def __init__(self, kok: tk.Misc, paneller: list[ISiparisGozlemcisi], aralik_ms: int) -> None:
        self._kok = kok
        self._paneller = paneller
        self._aralik_ms = aralik_ms
        self._sonraki_ms = 0.0

    def guncelle(self, siparis_no: int, durum: SiparisDurumu, detay: str) -> None:
        def ilet() -> None:
            for panel in self._paneller:
                panel.guncelle(siparis_no, durum, detay)

        if self._aralik_ms <= 0:
            return ilet()
        simdi = time.monotonic() * 1000
        baslangic = max(simdi, self._sonraki_ms)
        self._sonraki_ms = baslangic + self._aralik_ms
        self._kok.after(int(baslangic - simdi), ilet)


# --------------------------------------------------------------------------- Uygulama

class PencereUygulamasi:
    TAKSITLER = ("1", "3", "6", "9", "12")

    def __init__(self, kok: tk.Tk, dil_modeli: IDilModeli | None = None, senkron: bool = False,
                 asama_araligi_ms: int = 800) -> None:
        self.kok = kok
        self._dil_modeli = dil_modeli
        self._senkron = senkron  # testlerde AI çağrısı iş parçacığı olmadan yürütülür
        self._asama_araligi_ms = asama_araligi_ms  # 0: aşamalar beklemeden gösterilir (testler)
        self._katalog = DonanimKatalogu()
        self._fabrikalar: dict[str, BilgisayarFabrikasi] = {}
        self._fabrikalar["standart"] = StandartSistemFabrikasi()
        self._fabrikalar["paket"] = HazirPaketFabrikasi()  # paketler her zaman önerilen platformla gelir
        self._takip = SiparisTakipMerkezi()
        self._temel: IBilgisayar | None = None
        self._bilgisayar: IBilgisayar | None = None
        self._kuyruk: queue.Queue = queue.Queue()
        self.siparisler: list = []
        self._gecmis_penceresi: tk.Toplevel | None = None

        kok.title("Modüler Bilgisayar Toplama ve Sipariş Sistemi")
        kok.geometry("1240x740")
        kok.minsize(1100, 660)
        kok.configure(bg=RENK_ARKA)
        self._stil_kur()
        self._arayuzu_kur()

        self.musteri_paneli = PencereMusteriPaneli(self._musteri_metni, lambda: self.ad_var.get().strip() or "Müşteri")
        self.servis_paneli = PencereTeknikServisPaneli(self._servis_metni)
        self.durum_gostergesi = SiparisDurumGostergesi(self._asama_etiketleri)
        self._takip.abone_ekle(SiraliGosterimGozlemcisi(
            kok, [self.durum_gostergesi, self.musteri_paneli, self.servis_paneli], self._asama_araligi_ms
        ))
        self._odeme_onizle()

    # ----------------------------------------------------------- kurulum

    def _stil_kur(self) -> None:
        stil = ttk.Style(self.kok)
        stil.theme_use("clam")
        # Tema değişikliği olayını hemen işle; pencere erken kapanırsa tkinter uyarı basmasın.
        self.kok.update_idletasks()
        stil.configure(".", font=YAZI, background=RENK_ARKA)
        stil.configure("TLabelframe", background=RENK_ARKA)
        stil.configure("TLabelframe.Label", font=YAZI_KALIN, foreground=RENK_VURGU, background=RENK_ARKA)
        stil.configure("TNotebook.Tab", font=YAZI_KALIN, padding=(12, 4))
        stil.configure("Vurgu.TButton", font=YAZI_KALIN, foreground="white", background=RENK_VURGU, padding=8)
        stil.map("Vurgu.TButton", background=[("active", "#2B4C86"), ("disabled", RENK_PASIF)])
        stil.configure("Fiyat.TLabel", font=("Segoe UI", 13, "bold"), foreground=RENK_VURGU)

    def _arayuzu_kur(self) -> None:
        ust = tk.Frame(self.kok, bg=RENK_VURGU)
        ust.pack(fill="x")
        tk.Label(ust, text="Modüler Bilgisayar Toplama ve Sipariş Sistemi", font=YAZI_BASLIK,
                 fg="white", bg=RENK_VURGU).pack(side="left", padx=16, pady=10)
        self.ad_var = tk.StringVar(value="")
        self._ad_girdisi = tk.Entry(ust, textvariable=self.ad_var, font=YAZI, width=22)
        self._ad_girdisi.pack(side="right", padx=(4, 16))
        self.ad_var.trace_add("write", lambda *_: self._ad_girdisi.configure(bg="white"))
        tk.Label(ust, text="Müşteri adı:", font=YAZI, fg="white", bg=RENK_VURGU).pack(side="right")

        govde = ttk.Frame(self.kok, padding=12)
        govde.pack(fill="both", expand=True)
        for i, agirlik in enumerate((4, 4, 5)):
            govde.columnconfigure(i, weight=agirlik, uniform="sutun")
        govde.rowconfigure(0, weight=1)

        self._urun_sutunu(govde).grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._sistem_sutunu(govde).grid(row=0, column=1, sticky="nsew", padx=8)
        self._takip_sutunu(govde).grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        self.durum_var = tk.StringVar(value="Bir kasa, hazır paket seçin ya da AI asistanından öneri alın.")
        self._durum_cubugu = tk.Label(self.kok, textvariable=self.durum_var, anchor="w", font=YAZI,
                                      bg="#E3E8F0", fg="#333", padx=12, pady=6)
        self._durum_cubugu.pack(fill="x", side="bottom")

    def _urun_sutunu(self, ebeveyn) -> ttk.Frame:
        cerceve = ttk.LabelFrame(ebeveyn, text="1. Ürün Seçimi", padding=8)
        defter = self._defter = ttk.Notebook(cerceve)
        defter.pack(fill="both", expand=True)
        self._secim_vars: dict[str, tk.StringVar] = {}
        self._secenek_dugmeleri: dict[str, dict[str, ttk.Radiobutton]] = {}
        for tur, baslik in (("standart", "Temel Kasa"), ("paket", "Hazır Paket")):
            defter.add(self._fabrika_sekmesi(defter, tur), text=baslik)
        defter.add(self._ai_sekmesi(defter), text="AI Asistanı")
        return cerceve

    def _fabrika_sekmesi(self, ebeveyn, tur: str) -> ttk.Frame:
        """Factory Method istemcisi: her fabrika için aynı sekme kodu çalışır."""
        sekme = ttk.Frame(ebeveyn, padding=10)
        fabrika = self._fabrikalar[tur]
        secenekler = fabrika.secenekler()
        var = tk.StringVar(value="")  # başta hiçbir seçenek işaretli değil
        self._secim_vars[tur] = var
        if tur == "standart":
            self._platform_bolumu(sekme)
        dugmeler = self._secenek_dugmeleri[tur] = {}
        for kod, aciklama in secenekler.items():
            dugmeler[kod] = ttk.Radiobutton(sekme, text=aciklama, value=kod, variable=var)
            dugmeler[kod].pack(anchor="w", pady=4)
        ttk.Button(sekme, text="Seç ve Üret", style="Vurgu.TButton",
                   command=lambda: self.kaynak_sec(tur, var.get())).pack(anchor="w", pady=(12, 0))
        return sekme

    def _platform_bolumu(self, sekme) -> None:
        """Abstract Factory seçimi: kasanın işlemci, anakart ve belleği bu aileden üretilir."""
        cerceve = ttk.LabelFrame(sekme, text="Platform (uyumlu parça ailesi)", padding=6)
        cerceve.pack(fill="x", pady=(0, 8))
        self.platform_var = tk.StringVar(value="")
        secenekler = {"": "Önerilen (ofis: Intel, oyun: AMD)"}
        secenekler.update({kod: f.AD for kod, f in platformlar().items()})
        for kod, ad in secenekler.items():
            ttk.Radiobutton(cerceve, text=ad, value=kod, variable=self.platform_var,
                            command=lambda: self.platform_sec(self.platform_var.get())).pack(anchor="w")

    def platform_sec(self, kod: str) -> None:
        """Seçili platformu Factory Method fabrikasına verir; kasa fiyatları yeniden hesaplanır."""
        self.platform_var.set(kod)
        fabrika = self._fabrikalar["standart"]
        fabrika.platform_sec(platformlar().get(kod))
        for kasa_kodu, aciklama in fabrika.secenekler().items():
            self._secenek_dugmeleri["standart"][kasa_kodu].configure(text=aciklama)
        ad = platformlar()[kod].AD if kod else "önerilen platform"
        self._durum(f"Platform: {ad}. Yeni üretilecek kasalar bu aileden parça alacak.")

    def _ai_sekmesi(self, ebeveyn) -> ttk.Frame:
        sekme = ttk.Frame(ebeveyn, padding=10)
        ttk.Label(sekme, text="İhtiyacınızı anlatın:").pack(anchor="w")
        self._istek_metni = tk.Text(sekme, height=5, wrap="word", font=YAZI, relief="solid", bd=1)
        self._istek_metni.insert("1.0", "Video kurgu yapıp oyun oynayacağım, sessiz olsun.")
        self._istek_metni.pack(fill="x", pady=(2, 8))
        satir = ttk.Frame(sekme)
        satir.pack(fill="x")
        ttk.Label(satir, text="Bütçe (TL):").pack(side="left")
        self.butce_var = tk.StringVar(value="50000")
        ttk.Entry(satir, textvariable=self.butce_var, width=12).pack(side="left", padx=6)
        self._ai_dugmesi = ttk.Button(sekme, text="Öneri Al", style="Vurgu.TButton",
                                      command=self._ai_dugmesine_basildi)
        self._ai_dugmesi.pack(anchor="w", pady=10)
        self.gerekce_var = tk.StringVar(value="")
        gerekce = ttk.Label(sekme, textvariable=self.gerekce_var, wraplength=300, foreground="#444")
        gerekce.pack(anchor="w", fill="x")
        self.model_var = tk.StringVar(value="Model, ilk öneride seçilir.")
        model = ttk.Label(sekme, textvariable=self.model_var, wraplength=300, foreground="#777",
                          font=("Segoe UI", 9, "italic"))
        model.pack(anchor="w", side="bottom", fill="x")
        # Metinler sütun genişliğine göre satır kaydırır; pencere daraltılsa da kesilmez.
        sekme.bind("<Configure>", lambda e: [et.configure(wraplength=max(e.width - 24, 150)) for et in (gerekce, model)])
        return sekme

    def _sistem_sutunu(self, ebeveyn) -> ttk.Frame:
        cerceve = ttk.Frame(ebeveyn)
        sistem = ttk.LabelFrame(cerceve, text="2. Sistem ve Ek Donanım", padding=8)
        sistem.pack(fill="both", expand=True)
        self.aciklama_var = tk.StringVar(value="Henüz ürün seçilmedi")
        ttk.Label(sistem, textvariable=self.aciklama_var, font=YAZI_KALIN, wraplength=330).pack(anchor="w")
        self._parca_listesi = tk.Listbox(sistem, height=8, font=YAZI, relief="solid", bd=1, activestyle="none")
        self._parca_listesi.pack(fill="both", expand=True, pady=6)
        self.fiyat_var = tk.StringVar(value="Liste fiyatı: —")
        ttk.Label(sistem, textvariable=self.fiyat_var, style="Fiyat.TLabel").pack(anchor="w", pady=(0, 6))
        for bilgi in self._katalog.tum_bilgiler():
            ttk.Button(sistem, text=f"+ {bilgi.aciklama}  ({tl(bilgi.fiyat)})",
                       command=lambda k=bilgi.kod: self.donanim_ekle(k)).pack(fill="x", pady=2)
        ttk.Button(sistem, text="Ek donanımları kaldır", command=self.donanimlari_sifirla).pack(fill="x", pady=(6, 0))

        odeme = ttk.LabelFrame(cerceve, text="3. Ödeme", padding=8)
        odeme.pack(fill="x", pady=(10, 0))
        self.yontem_var = tk.StringVar(value="havale")
        self.taksit_var = tk.StringVar(value="1")
        ttk.Radiobutton(odeme, text="Havale / EFT (%5 indirim)", value="havale", variable=self.yontem_var,
                        command=self._odeme_onizle).pack(anchor="w")
        kart = ttk.Frame(odeme)
        kart.pack(anchor="w", fill="x")
        ttk.Radiobutton(kart, text="Kredi kartı — taksit:", value="kart", variable=self.yontem_var,
                        command=self._odeme_onizle).pack(side="left")
        self._taksit_kutusu = ttk.Combobox(kart, textvariable=self.taksit_var, values=self.TAKSITLER,
                                           width=4, state="readonly")
        self._taksit_kutusu.pack(side="left", padx=6)
        self._taksit_kutusu.bind("<<ComboboxSelected>>", lambda _e: self._odeme_onizle())
        self.odenecek_var = tk.StringVar(value="")
        ttk.Label(odeme, textvariable=self.odenecek_var, font=YAZI_KALIN).pack(anchor="w", pady=6)
        ttk.Button(odeme, text="Siparişi Tamamla", style="Vurgu.TButton",
                   command=self.siparisi_tamamla).pack(fill="x")
        return cerceve

    def _takip_sutunu(self, ebeveyn) -> ttk.Frame:
        cerceve = ttk.LabelFrame(ebeveyn, text="4. Sipariş Takibi", padding=8)
        asamalar = tk.Frame(cerceve, bg=RENK_ARKA)
        asamalar.pack(fill="x", pady=(0, 8))
        self._asama_etiketleri: dict[SiparisDurumu, tk.Label] = {}
        for i, (durum, ad) in enumerate(zip(SiparisDurumu, ("Ödeme", "Montaj", "Test", "Kargo"))):
            asamalar.columnconfigure(i, weight=1)
            etiket = tk.Label(asamalar, text=ad, font=YAZI_KALIN, fg="white", bg=RENK_PASIF, pady=6)
            etiket.grid(row=0, column=i, sticky="ew", padx=2)
            self._asama_etiketleri[durum] = etiket

        def metin_kutusu(baslik: str) -> tk.Text:
            ttk.Label(cerceve, text=baslik, font=YAZI_KALIN, foreground=RENK_VURGU).pack(anchor="w", pady=(6, 2))
            metin = tk.Text(cerceve, height=8, wrap="word", font=("Segoe UI", 9), relief="solid", bd=1,
                            state="disabled", bg="white")
            metin.pack(fill="both", expand=True)
            return metin

        self._musteri_metni = metin_kutusu("Müşteri Bildirimleri")
        self._servis_metni = metin_kutusu("Teknik Servis Paneli")
        alt = ttk.Frame(cerceve)
        alt.pack(fill="x", pady=(6, 0))
        ttk.Button(alt, text="Sipariş Geçmişi", command=self.gecmisi_ac).pack(side="left")
        self.siparis_sayisi_var = tk.StringVar(value="")
        ttk.Label(alt, textvariable=self.siparis_sayisi_var, font=YAZI_KALIN).pack(side="right")
        self._sayaci_guncelle()
        return cerceve

    # ----------------------------------------------------------- işlemler

    def kaynak_sec(self, tur: str, kod: str) -> None:
        if not kod:
            return self._durum("Önce listeden bir seçenek işaretleyin.", hata=True)
        fabrika = self._fabrikalar[tur]
        bilgisayar = fabrika.siparis_icin_hazirla(kod)
        self._sistemi_ayarla(bilgisayar, temel=True)
        self._secimleri_isaretle(tur, kod)
        self._durum(f"Üretildi: {bilgisayar.aciklama()} (seri no: {fabrika.son_seri_no})")

    def _secimleri_isaretle(self, tur: str | None = None, kod: str = "") -> None:
        """Yalnızca ekrandaki sistemin geldiği seçenek işaretli kalır (AI önerisinde hiçbiri)."""
        for t, var in self._secim_vars.items():
            var.set(kod if t == tur else "")

    def donanim_ekle(self, kod: str) -> None:
        if self._bilgisayar is None:
            return self._durum("Önce bir kasa veya paket seçin.", hata=True)
        self._sistemi_ayarla(self._katalog.ekle(self._bilgisayar, kod))
        self._durum(f"Eklendi: {self._katalog.bilgi(kod).aciklama}")

    def donanimlari_sifirla(self) -> None:
        if self._temel is not None:
            self._sistemi_ayarla(self._temel)
            self._durum("Ek donanımlar kaldırıldı.")

    def odeme_ayarla(self, yontem: str, taksit: int = 1) -> None:
        self.yontem_var.set(yontem)
        self.taksit_var.set(str(taksit))
        self._odeme_onizle()

    def odeme_stratejisi(self) -> IOdemeStratejisi:
        """Strategy seçimi: Context (SiparisIsleyici) yalnızca arayüzü görür."""
        stratejiler: dict[str, Callable[[], IOdemeStratejisi]] = {
            "havale": lambda: HavaleOdemeStratejisi(0.05),
            "kart": lambda: KrediKartiOdemeStratejisi(int(self.taksit_var.get())),
        }
        return stratejiler[self.yontem_var.get()]()

    def siparisi_tamamla(self) -> None:
        if self._bilgisayar is None:
            return self._durum("Sipariş için önce bir sistem seçin.", hata=True)
        if not self.ad_var.get().strip():
            self._ad_girdisi.configure(bg="#FDECEA")
            self._ad_girdisi.focus_set()
            return self._durum("Sipariş için sağ üstteki alana müşteri adını yazın.", hata=True)
        isleyici = SiparisIsleyici(self.odeme_stratejisi(), self._takip)
        siparis = isleyici.siparisi_tamamla(self._bilgisayar, self.ad_var.get())
        isleyici.montaj_surecini_yurut(siparis)
        self.siparisler.append(siparis)
        self._sayaci_guncelle()
        if self._gecmis_penceresi is not None and self._gecmis_penceresi.winfo_exists():
            self._gecmisi_doldur()
        o = siparis.odeme
        self._durum(f"Sipariş #{siparis.siparis_no} alındı — {o.yontem}: {tl(o.odenen_tutar)} ({o.aciklama}). "
                    "Aşamalar takip panelinde.")

    def ai_oneri_al(self, istek: str, butce: Decimal | int | None) -> None:
        if self._dil_modeli is None:
            self._dil_modeli, aciklama = varsayilan_dil_modeli()
            self.model_var.set(aciklama)
        elif self.model_var.get() == "Model, ilk öneride seçilir.":
            self.model_var.set(f"Model: {type(self._dil_modeli).__name__}")
        asistan = DonanimOneriAsistani(self._dil_modeli, self._fabrikalar["standart"], self._katalog)
        self._ai_dugmesi.configure(state="disabled")
        self.gerekce_var.set("")
        self._ai_baslangic = time.monotonic()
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
            self.kok.after(100, self._kuyrugu_isle)

    # ----------------------------------------------------------- sipariş geçmişi (Singleton istemcisi)

    def _sayaci_guncelle(self) -> None:
        toplam = len(SiparisKayitDefteri.ornek())
        self.siparis_sayisi_var.set(f"Bu oturum: {len(self.siparisler)} · Toplam: {toplam}")

    def gecmisi_ac(self) -> tk.Toplevel:
        """Tüm oturumların siparişlerini tek defterden (Singleton) okuyup tabloda gösterir."""
        if self._gecmis_penceresi is not None and self._gecmis_penceresi.winfo_exists():
            self._gecmis_penceresi.lift()
            return self._gecmis_penceresi
        pencere = self._gecmis_penceresi = tk.Toplevel(self.kok)
        pencere.title("Sipariş Geçmişi")
        pencere.geometry("980x420")
        pencere.configure(bg=RENK_ARKA)
        kolonlar = (("no", "No", 70), ("tarih", "Tarih", 130), ("musteri", "Müşteri", 140),
                    ("urun", "Ürün", 360), ("odeme", "Ödeme", 110), ("tutar", "Tutar", 120))
        tablo = self._gecmis_tablosu = ttk.Treeview(pencere, columns=[k[0] for k in kolonlar], show="headings")
        for kod, baslik, genislik in kolonlar:
            tablo.heading(kod, text=baslik)
            tablo.column(kod, width=genislik, anchor="e" if kod in ("no", "tutar") else "w")
        tablo.pack(fill="both", expand=True, padx=12, pady=(12, 6))
        self.gecmis_ozet_var = tk.StringVar()
        ttk.Label(pencere, textvariable=self.gecmis_ozet_var, font=YAZI_KALIN).pack(anchor="e", padx=12, pady=(0, 10))
        self._gecmisi_doldur()
        pencere.update_idletasks()  # bekleyen tema olaylarını işle (erken kapatmada tkinter uyarısı olmasın)
        return pencere

    def _gecmisi_doldur(self) -> None:
        defter = SiparisKayitDefteri.ornek()
        tablo = self._gecmis_tablosu
        tablo.delete(*tablo.get_children())
        for k in reversed(defter.tum_siparisler()):  # en yeni üstte
            tablo.insert("", "end", values=(k.siparis_no, k.tarih, k.musteri, k.urun, k.odeme_yontemi, tl(k.odenen_tutar)))
        yer = f" · Kayıt dosyası: {defter.dosya}" if defter.dosya else " · Kayıt: yalnızca bellekte"
        self.gecmis_ozet_var.set(f"{len(defter)} sipariş · Toplam ciro: {tl(defter.toplam_ciro())}{yer}")

    # ----------------------------------------------------------- yardımcılar

    def _ai_dugmesine_basildi(self) -> None:
        metin = self.butce_var.get().strip().replace(".", "").replace(",", "")
        butce = Decimal(metin) if metin.isdigit() else None
        self.ai_oneri_al(self._istek_metni.get("1.0", "end").strip(), butce)

    def _kuyrugu_isle(self) -> None:
        """İş parçacığından gelen sonucu ana iş parçacığında arayüze uygular (tkinter iş parçacığı güvenli değildir)."""
        try:
            tur, veri = self._kuyruk.get_nowait()
        except queue.Empty:
            # Bekleme süresi gösterilir; kullanıcı pencerenin donmadığını görür.
            gecen = int(time.monotonic() - self._ai_baslangic)
            self._durum(f"Asistan düşünüyor... {gecen} sn (model katalogu inceliyor, fiyatları hesaplıyor)")
            self.kok.after(250, self._kuyrugu_isle)
            return
        self._ai_dugmesi.configure(state="normal")
        sure = time.monotonic() - self._ai_baslangic
        if tur == "hata":
            self.gerekce_var.set("")
            self._durum(f"Öneri alınamadı: {veri}", hata=True)
            return
        self._sistemi_ayarla(veri.bilgisayar, temel=True)
        self._secimleri_isaretle()
        self.gerekce_var.set(f"Gerekçe: {veri.gerekce}\n\nAsistanın adımları: {veri.adimlar_metni()}")
        self._durum(f"Asistan önerisi hazır ({veri.adim_sayisi} adım, {sure:.1f} sn). İsterseniz donanım ekleyip sipariş verin.")

    def _sistemi_ayarla(self, bilgisayar: IBilgisayar, temel: bool = False) -> None:
        if temel:
            self._temel = bilgisayar
        self._bilgisayar = bilgisayar
        self.aciklama_var.set(bilgisayar.aciklama())
        self._parca_listesi.delete(0, "end")
        for parca in bilgisayar.parca_listesi():
            self._parca_listesi.insert("end", f"  {parca}")
        self.fiyat_var.set(f"Liste fiyatı: {tl(bilgisayar.maliyet())}")
        self._odeme_onizle()

    def _odeme_onizle(self) -> None:
        self._taksit_kutusu.configure(state="readonly" if self.yontem_var.get() == "kart" else "disabled")
        if self._bilgisayar is None:
            self.odenecek_var.set("Ödenecek tutar: —")
            return
        tutar = self.odeme_stratejisi().odeme_tutari_hesapla(self._bilgisayar.maliyet())
        self.odenecek_var.set(f"Ödenecek tutar: {tl(tutar)}")

    def _durum(self, mesaj: str, hata: bool = False) -> None:
        self.durum_var.set(mesaj)
        self._durum_cubugu.configure(fg=RENK_HATA if hata else "#333")


def calistir() -> None:
    kok = tk.Tk()
    PencereUygulamasi(kok)
    kok.mainloop()
