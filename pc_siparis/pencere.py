"""Pencere arayüzü (tkinter) — kalıpların ikinci istemcisi.

Konsol arayüzüyle aynı soyutlamaları kullanır; çekirdek sınıflarda değişiklik yapılmadan eklenmiştir:
  - Ürün her zaman bir BilgisayarFabrikasi'ndan alınır (Factory Method), kasanın parça ailesi
    seçilen platform fabrikasından gelir (Abstract Factory),
  - donanımlar DonanimKatalogu ile sarmalanır (Decorator),
  - ödeme IOdemeStratejisi olarak seçilir (Strategy),
  - sipariş aşamalarını pencere gözlemcileri gösterir (Observer, pencere_gozlemcileri.py),
  - sipariş geçmişi tek kayıt defterinden okunur, belgeler oradan üretilir (Singleton, Template Method; pencere_gecmis.py),
  - birden çok sistem tek ağaçta toplanıp sipariş edilir (Composite, pencere_toplu.py),
  - AI sekmesi DonanimOneriAsistani'nı kullanır (Adapter, Command, Tool Use, Guardrail; pencere_ai.py).
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .ai import IDilModeli, OneriSonucu
from .fabrika import BilgisayarFabrikasi, HazirPaketFabrikasi, StandartSistemFabrikasi
from .katalog import DonanimKatalogu
from .kayit import SiparisKayitDefteri
from .odeme import ODEME_YONTEMLERI, TAKSIT_SECENEKLERI, IOdemeStratejisi, odeme_stratejisi_olustur
from .para import tl
from .pencere_ai import AiAsistanSekmesi
from .pencere_gecmis import SiparisGecmisiPenceresi
from .pencere_gozlemcileri import (
    PencereMusteriPaneli,
    PencereTeknikServisPaneli,
    SiparisDurumGostergesi,
    SiraliGosterimGozlemcisi,
)
from .pencere_stil import RENK_ARKA, RENK_HATA, RENK_PASIF, RENK_VURGU, YAZI, YAZI_BASLIK, YAZI_KALIN, YAZI_KUCUK, stil_kur
from .pencere_toplu import TopluSiparisPenceresi
from .platformlar import platformlar
from .siparis import SiparisIsleyici
from .siparis_kalemi import ISiparisKalemi
from .takip import SiparisDurumu, SiparisTakipMerkezi
from .urunler import IBilgisayar


class PencereUygulamasi:
    # Arayüz bileşenleri: __init__ içinden çağrılan _arayuzu_kur() ve sütun kurucularında oluşturulur.
    ad_var: tk.StringVar
    durum_var: tk.StringVar
    platform_var: tk.StringVar
    aciklama_var: tk.StringVar
    fiyat_var: tk.StringVar
    yontem_var: tk.StringVar
    taksit_var: tk.StringVar
    odenecek_var: tk.StringVar
    siparis_sayisi_var: tk.StringVar
    ai_sekmesi: AiAsistanSekmesi
    _ad_girdisi: tk.Entry
    _durum_cubugu: tk.Label
    _defter: ttk.Notebook
    _parca_listesi: tk.Listbox
    _taksit_kutusu: ttk.Combobox
    _asama_etiketleri: dict[SiparisDurumu, tk.Label]
    _musteri_metni: tk.Text
    _servis_metni: tk.Text

    def __init__(self, kok: tk.Tk, dil_modeli: IDilModeli | None = None, senkron: bool = False,
                 asama_araligi_ms: int = 800) -> None:
        self.kok = kok
        self._dil_modeli = dil_modeli
        self._senkron = senkron  # testlerde AI çağrısı iş parçacığı olmadan yürütülür
        self._katalog = DonanimKatalogu()
        self._fabrikalar: dict[str, BilgisayarFabrikasi] = {
            "standart": StandartSistemFabrikasi(),
            "paket": HazirPaketFabrikasi(),  # paketler her zaman önerilen platformla gelir
        }
        self._takip = SiparisTakipMerkezi()
        self._temel: IBilgisayar | None = None
        self._bilgisayar: IBilgisayar | None = None
        self.siparisler: list = []
        self._gecmis: SiparisGecmisiPenceresi | None = None
        self._toplu: TopluSiparisPenceresi | None = None
        self._secim_vars: dict[str, tk.StringVar] = {}
        self._secenek_dugmeleri: dict[str, dict[str, ttk.Radiobutton]] = {}

        kok.title("Modüler Bilgisayar Toplama ve Sipariş Sistemi")
        kok.geometry("1240x740")
        kok.minsize(1100, 660)
        kok.configure(bg=RENK_ARKA)
        stil_kur(kok)
        self._arayuzu_kur()

        self.musteri_paneli = PencereMusteriPaneli(self._musteri_metni, lambda: self.ad_var.get().strip() or "Müşteri")
        self.servis_paneli = PencereTeknikServisPaneli(self._servis_metni)
        self.durum_gostergesi = SiparisDurumGostergesi(self._asama_etiketleri)
        self._takip.abone_ekle(SiraliGosterimGozlemcisi(
            kok, [self.durum_gostergesi, self.musteri_paneli, self.servis_paneli], asama_araligi_ms))
        self._odeme_onizle()

    # ----------------------------------------------------------- kurulum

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
        self._defter = ttk.Notebook(cerceve)
        self._defter.pack(fill="both", expand=True)
        for tur, baslik in (("standart", "Temel Kasa"), ("paket", "Hazır Paket")):
            self._defter.add(self._fabrika_sekmesi(self._defter, tur), text=baslik)
        self.ai_sekmesi = AiAsistanSekmesi(self._defter, self.kok, self._fabrikalar["standart"], self._katalog,
                                           self._oneri_geldi, self._durum, self._dil_modeli, self._senkron)
        self._defter.add(self.ai_sekmesi, text="AI Asistanı")
        return cerceve

    def _fabrika_sekmesi(self, ebeveyn, tur: str) -> ttk.Frame:
        """Factory Method istemcisi: her fabrika için aynı sekme kodu çalışır."""
        sekme = ttk.Frame(ebeveyn, padding=10)
        var = self._secim_vars[tur] = tk.StringVar(value="")  # başta hiçbir seçenek işaretli değil
        if tur == "standart":
            self._platform_bolumu(sekme)
        dugmeler = self._secenek_dugmeleri[tur] = {}
        for kod, aciklama in self._fabrikalar[tur].secenekler().items():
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
        secenekler = {"": "Önerilen (ofis: Intel, oyun: AMD)", **{k: f.AD for k, f in platformlar().items()}}
        for kod, ad in secenekler.items():
            ttk.Radiobutton(cerceve, text=ad, value=kod, variable=self.platform_var,
                            command=lambda: self.platform_sec(self.platform_var.get())).pack(anchor="w")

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
        ttk.Radiobutton(odeme, text=ODEME_YONTEMLERI["havale"], value="havale", variable=self.yontem_var,
                        command=self._odeme_onizle).pack(anchor="w")
        kart = ttk.Frame(odeme)
        kart.pack(anchor="w", fill="x")
        ttk.Radiobutton(kart, text=f"{ODEME_YONTEMLERI['kart']} — taksit:", value="kart", variable=self.yontem_var,
                        command=self._odeme_onizle).pack(side="left")
        self._taksit_kutusu = ttk.Combobox(kart, textvariable=self.taksit_var, width=4, state="readonly",
                                           values=[str(t) for t in TAKSIT_SECENEKLERI])
        self._taksit_kutusu.pack(side="left", padx=6)
        self._taksit_kutusu.bind("<<ComboboxSelected>>", lambda _e: self._odeme_onizle())
        self.odenecek_var = tk.StringVar(value="")
        ttk.Label(odeme, textvariable=self.odenecek_var, font=YAZI_KALIN).pack(anchor="w", pady=6)
        ttk.Button(odeme, text="Siparişi Tamamla", style="Vurgu.TButton", command=self.siparisi_tamamla).pack(fill="x")
        ttk.Button(odeme, text="Toplu Sipariş (birden çok sistem)", command=self.toplu_siparis_ac).pack(fill="x", pady=(6, 0))
        return cerceve

    def _takip_sutunu(self, ebeveyn) -> ttk.Frame:
        cerceve = ttk.LabelFrame(ebeveyn, text="4. Sipariş Takibi", padding=8)
        asamalar = tk.Frame(cerceve, bg=RENK_ARKA)
        asamalar.pack(fill="x", pady=(0, 8))
        self._asama_etiketleri = {}
        for i, (durum, ad) in enumerate(zip(SiparisDurumu, ("Ödeme", "Montaj", "Test", "Kargo"))):
            asamalar.columnconfigure(i, weight=1)
            etiket = tk.Label(asamalar, text=ad, font=YAZI_KALIN, fg="white", bg=RENK_PASIF, pady=6)
            etiket.grid(row=0, column=i, sticky="ew", padx=2)
            self._asama_etiketleri[durum] = etiket

        def metin_kutusu(baslik: str) -> tk.Text:
            ttk.Label(cerceve, text=baslik, font=YAZI_KALIN, foreground=RENK_VURGU).pack(anchor="w", pady=(6, 2))
            metin = tk.Text(cerceve, height=8, wrap="word", font=YAZI_KUCUK, relief="solid", bd=1,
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

    def platform_sec(self, kod: str) -> None:
        """Seçili platformu Factory Method fabrikasına verir; kasa fiyatları yeniden hesaplanır."""
        self.platform_var.set(kod)
        fabrika = self._fabrikalar["standart"]
        fabrika.platform_sec(platformlar().get(kod))
        for kasa_kodu, aciklama in fabrika.secenekler().items():
            self._secenek_dugmeleri["standart"][kasa_kodu].configure(text=aciklama)
        ad = platformlar()[kod].AD if kod else "önerilen platform"
        self._durum(f"Platform: {ad}. Yeni üretilecek kasalar bu aileden parça alacak.")

    def kaynak_sec(self, tur: str, kod: str) -> None:
        if not kod:
            return self._durum("Önce listeden bir seçenek işaretleyin.", hata=True)
        fabrika = self._fabrikalar[tur]
        bilgisayar = fabrika.siparis_icin_hazirla(kod)
        self._sistemi_ayarla(bilgisayar, temel=True)
        self._secimleri_isaretle(tur, kod)
        self._durum(f"Üretildi: {bilgisayar.aciklama()} (seri no: {fabrika.son_seri_no})")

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
        return odeme_stratejisi_olustur(self.yontem_var.get(), int(self.taksit_var.get()))

    def siparisi_tamamla(self) -> None:
        if self._bilgisayar is None:
            return self._durum("Sipariş için önce bir sistem seçin.", hata=True)
        self.siparis_ver(self._bilgisayar)

    def siparis_ver(self, kalem: ISiparisKalemi) -> bool:
        """Tek bilgisayar ya da sistem grubu aynı akışla sipariş edilir (Composite)."""
        if not self.ad_var.get().strip():
            self._ad_girdisi.configure(bg="#FDECEA")
            self._ad_girdisi.focus_set()
            self._durum("Sipariş için sağ üstteki alana müşteri adını yazın.", hata=True)
            return False
        isleyici = SiparisIsleyici(self.odeme_stratejisi(), self._takip)
        siparis = isleyici.siparisi_tamamla(kalem, self.ad_var.get())
        isleyici.montaj_surecini_yurut(siparis)
        self.siparisler.append(siparis)
        self._sayaci_guncelle()
        if self._gecmis is not None and self._gecmis.acik_mi():
            self._gecmis.doldur()
        o = siparis.odeme
        self._durum(f"Sipariş #{siparis.siparis_no} alındı — {o.yontem}: {tl(o.odenen_tutar)} ({o.aciklama}). "
                    "Aşamalar takip panelinde.")
        return True

    def toplu_siparis_ac(self) -> TopluSiparisPenceresi:
        if self._toplu is not None and self._toplu.acik_mi():
            self._toplu.one_getir()
        else:
            self._toplu = TopluSiparisPenceresi(self.kok, lambda: self._bilgisayar, self.siparis_ver)
        return self._toplu

    def ai_oneri_al(self, istek: str, butce) -> None:
        self.ai_sekmesi.oneri_al(istek, butce)

    def gecmisi_ac(self) -> SiparisGecmisiPenceresi:
        """Singleton istemcisi: tüm oturumların siparişleri tek defterden okunur."""
        if self._gecmis is not None and self._gecmis.acik_mi():
            self._gecmis.one_getir()
        else:
            self._gecmis = SiparisGecmisiPenceresi(self.kok)
        return self._gecmis

    # ----------------------------------------------------------- yardımcılar

    def _oneri_geldi(self, oneri: OneriSonucu) -> None:
        self._sistemi_ayarla(oneri.bilgisayar, temel=True)
        self._secimleri_isaretle()

    def _secimleri_isaretle(self, tur: str | None = None, kod: str = "") -> None:
        """Yalnızca ekrandaki sistemin geldiği seçenek işaretli kalır (AI önerisinde hiçbiri)."""
        for t, var in self._secim_vars.items():
            var.set(kod if t == tur else "")

    def _sayaci_guncelle(self) -> None:
        toplam = len(SiparisKayitDefteri.ornek())
        self.siparis_sayisi_var.set(f"Bu oturum: {len(self.siparisler)} · Toplam: {toplam}")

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
