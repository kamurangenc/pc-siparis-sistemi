"""Adetli siparişte her bilgisayarın kendi seri numarası: Factory Method ortak süreci + Composite."""
import unittest

from pc_siparis import (
    HavaleOdemeStratejisi,
    HazirPaketFabrikasi,
    IntelPlatformFabrikasi,
    OfisKasasi,
    RamYukseltmeDecorator,
    SiparisIsleyici,
    SiparisKayitDefteri,
    SiparisTakipMerkezi,
    SistemGrubu,
    StandartSistemFabrikasi,
)
from tests.test_konsol import calistir
from tests.test_pencere import GRAFIK_VAR, tk


class EsUretmeTestleri(unittest.TestCase):
    def setUp(self):
        self.fabrika = StandartSistemFabrikasi()

    def test_es_ayni_yapilandirmada_ama_kendi_seri_nosuyla(self):
        pc = RamYukseltmeDecorator(self.fabrika.siparis_icin_hazirla("oyun"))
        es = pc.esini_uret()
        self.assertEqual((pc.seri_no(), es.seri_no()), ("STD-0001", "STD-0002"))
        self.assertEqual(es.parca_listesi(), pc.parca_listesi())
        self.assertEqual(es.maliyet(), pc.maliyet())

    def test_paketin_donanimlari_iki_kez_takilmaz(self):
        pc = RamYukseltmeDecorator(HazirPaketFabrikasi().siparis_icin_hazirla("pro"))
        es = pc.esini_uret()
        self.assertEqual(es.parca_listesi(), pc.parca_listesi())
        self.assertEqual(es.seri_no(), "PKT-0002")

    def test_platform_sonradan_degisse_de_es_ilk_platformla_uretilir(self):
        paketler = HazirPaketFabrikasi(self.fabrika)
        for uretici, secim in ((self.fabrika, "oyun"), (paketler, "yayinci")):
            with self.subTest(secim=secim):
                self.fabrika.platform_sec(None)
                pc = uretici.siparis_icin_hazirla(secim)
                intel = IntelPlatformFabrikasi()
                self.fabrika.platform_sec(intel)
                self.assertEqual(pc.esini_uret().parca_listesi(), pc.parca_listesi())
                self.assertIs(self.fabrika.platform, intel)  # kullanıcının yeni seçimi korunur

    def test_es_de_kalite_kontrolden_gecer(self):
        pc = self.fabrika.siparis_icin_hazirla("ofis")
        kontrol_edilen = []
        self.fabrika._kalite_kontrol = kontrol_edilen.append
        es = pc.esini_uret()
        self.assertEqual(kontrol_edilen, [es])

    def test_fabrikadan_gecmeyen_urunun_esi_uretilemez(self):
        self.assertEqual(OfisKasasi().seri_numaralari(), [])
        with self.assertRaises(ValueError):
            RamYukseltmeDecorator(OfisKasasi()).esini_uret()
        with self.assertRaises(ValueError):
            self.fabrika.onizle("ofis").esini_uret()


class AdetliSiparisSeriNoTestleri(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()
        self.addCleanup(SiparisKayitDefteri._sifirla)

    def test_siparis_agactaki_tum_seri_numaralarini_tasir(self):
        fabrika, kok, alt = StandartSistemFabrikasi(), SistemGrubu("Okul"), SistemGrubu("Lab")
        pc = fabrika.siparis_icin_hazirla("ofis")
        satir = alt.birimleri_ekle([pc, pc.esini_uret(), pc.esini_uret()])
        kok.ekle(alt)
        kok.ekle(fabrika.siparis_icin_hazirla("oyun"))
        siparis = SiparisIsleyici(HavaleOdemeStratejisi(), SiparisTakipMerkezi()).siparisi_tamamla(kok)
        self.assertEqual(satir.adet, 3)
        self.assertEqual(siparis.seri_nolar, ("STD-0001", "STD-0002", "STD-0003", "STD-0004"))

    def test_bos_birim_listesi_reddedilir(self):
        with self.assertRaises(ValueError):
            SistemGrubu("G").birimleri_ekle([])

    def test_konsolda_bes_adet_bes_seri_no(self):
        uyg, cikti, _ = calistir(["Ali", "5", "1", "0", "ofis", "0", "5", "0", "1", "0"])
        self.assertEqual(uyg._siparisler[0].seri_nolar, tuple(f"STD-{i:04d}" for i in range(1, 6)))
        self.assertIn("STD-0001, STD-0002, STD-0003, STD-0004, STD-0005", cikti)

    @unittest.skipUnless(GRAFIK_VAR, "Grafik ortamı yok")
    def test_pencerede_ayni_sistem_iki_kez_eklense_de_numaralar_tekrarlanmaz(self):
        from pc_siparis.pencere import PencereUygulamasi

        kok = tk.Tk()
        kok.withdraw()
        self.addCleanup(kok.destroy)
        uyg = PencereUygulamasi(kok, senkron=True, asama_araligi_ms=0)
        uyg.kaynak_sec("standart", "ofis")
        toplu = uyg.toplu_siparis_ac()
        for adet in ("5", "2"):
            toplu.adet_var.set(adet)
            toplu.sistem_ekle()
        seri_nolar = toplu.sepet.seri_numaralari()
        self.assertEqual(len(seri_nolar), 7)
        self.assertEqual(len(set(seri_nolar)), 7)
        kok.update()


if __name__ == "__main__":
    unittest.main()
