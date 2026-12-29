"""Composite kalıbı testleri: SistemGrubu ağacı ve toplu sipariş akışı."""
import unittest
from decimal import Decimal

from pc_siparis import (
    HavaleOdemeStratejisi,
    ISiparisKalemi,
    OfisKasasi,
    OyunKasasi,
    RamYukseltmeDecorator,
    SiparisIsleyici,
    SiparisKayitDefteri,
    SiparisTakipMerkezi,
    SistemGrubu,
)
from tests.test_konsol import calistir
from tests.test_pencere import GRAFIK_VAR, tk


class SistemGrubuTestleri(unittest.TestCase):
    def setUp(self):
        self.kok = SistemGrubu("Okul")
        self.lab = SistemGrubu("Laboratuvar")
        self.lab.ekle(OfisKasasi(), 10)                         # 10 x 15.000
        self.lab.ekle(RamYukseltmeDecorator(OyunKasasi()), 2)  # 2 x 42.500
        self.kok.ekle(self.lab)
        self.kok.ekle(OyunKasasi())                             # 40.000

    def test_yaprak_ve_grup_ayni_arayuzu_uygular(self):
        for kalem in (OfisKasasi(), RamYukseltmeDecorator(OfisKasasi()), self.kok):
            self.assertIsInstance(kalem, ISiparisKalemi)

    def test_fiyat_ve_sayi_agac_boyunca_toplanir(self):
        self.assertEqual(self.lab.maliyet(), Decimal("235000"))
        self.assertEqual(self.kok.maliyet(), Decimal("275000"))
        self.assertEqual(self.kok.sistem_sayisi(), 13)

    def test_alt_grubun_adedi_icerigini_carpar(self):
        sube = SistemGrubu("Şubeler")
        sube.ekle(self.lab, 3)
        self.assertEqual(sube.sistem_sayisi(), 36)
        self.assertEqual(sube.maliyet(), Decimal("705000"))

    def test_parca_listesi_adet_kadar_tekrarlanir(self):
        grup = SistemGrubu("G")
        grup.ekle(OfisKasasi(), 3)
        self.assertEqual(grup.parca_listesi(), OfisKasasi().parca_listesi() * 3)

    def test_dokum_ic_ice_girintilidir(self):
        dokum = self.kok.dokum()
        self.assertTrue(dokum[0].startswith("Okul (13 sistem)"))
        self.assertTrue(dokum[1].startswith("  1 x Laboratuvar (12 sistem)"))
        self.assertEqual(dokum[2], "    10 x Ofis Kasası — 150.000,00 TL")  # adet dahil satır toplamı

    def test_dokum_satirlari_duzey_adet_ve_tutari_tasir(self):
        self.assertEqual([(s.duzey, s.adet, s.aciklama, s.tutar) for s in self.kok.dokum_satirlari()], [
            (0, 1, "Okul (13 sistem)", Decimal("275000")),
            (1, 1, "Laboratuvar (12 sistem)", Decimal("235000")),
            (2, 10, "Ofis Kasası", Decimal("150000")),
            (2, 2, "Oyun Kasası + 16 GB Ek RAM", Decimal("85000")),
            (1, 1, "Oyun Kasası", Decimal("40000")),
        ])
        self.assertEqual(len(OfisKasasi().dokum_satirlari()), 1)

    def test_satir_cikarma_yalnizca_o_satiri_siler(self):
        grup, pc = SistemGrubu("G"), OfisKasasi()
        grup.ekle(pc)
        ikinci = grup.ekle(pc, 4)
        grup.cikar(ikinci)
        self.assertEqual(grup.sistem_sayisi(), 1)

    def test_grup_kendi_icine_eklenemez(self):
        with self.assertRaises(ValueError):
            self.kok.ekle(self.kok)
        with self.assertRaises(ValueError):
            self.lab.ekle(self.kok)

    def test_gecersiz_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            self.kok.ekle(OfisKasasi(), 0)

    def test_agac_tip_sorgulamadan_gezilebilir(self):
        def yapraklar(kalem):
            alt = kalem.satirlar()
            return [y for s in alt for y in yapraklar(s.kalem)] if alt else [kalem.aciklama()]

        self.assertEqual(yapraklar(self.kok), ["Ofis Kasası", "Oyun Kasası + 16 GB Ek RAM", "Oyun Kasası"])
        self.assertEqual(OfisKasasi().satirlar(), ())

    def test_tek_bilgisayara_alt_kalem_eklenemez(self):
        self.assertFalse(hasattr(OfisKasasi(), "ekle"))

    def test_eklenebilir_kalem_tip_sorgulamadan_bulunur(self):
        self.assertIs(self.lab.grup_olarak(), self.lab)
        for yaprak in (OfisKasasi(), RamYukseltmeDecorator(OfisKasasi())):
            self.assertIsNone(yaprak.grup_olarak())


class TopluSiparisTestleri(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()
        self.addCleanup(SiparisKayitDefteri._sifirla)
        self.isleyici = SiparisIsleyici(HavaleOdemeStratejisi(), SiparisTakipMerkezi())

    def test_siparis_motoru_grubu_tek_bilgisayar_gibi_isler(self):
        grup = SistemGrubu("Ofis")
        grup.ekle(OfisKasasi(), 2)
        siparis = self.isleyici.siparisi_tamamla(grup, "Ali")
        self.assertEqual(siparis.odeme.odenen_tutar, Decimal("28500.00"))
        self.assertEqual(SiparisKayitDefteri.ornek().tum_siparisler()[0].urun, "Ofis (2 sistem)")

    def test_bos_grup_numara_harcamadan_reddedilir(self):
        with self.assertRaises(ValueError):
            self.isleyici.siparisi_tamamla(SistemGrubu("Boş"))
        self.assertEqual(SiparisKayitDefteri.ornek().yeni_numara(), SiparisKayitDefteri.ILK_NUMARA)

    def test_konsoldan_bolumlu_toplu_siparis(self):
        # menü=5, bölüm aç, sistem topla (önerilen, ofis, ek yok) x 5, paket (ogrenci) x 2, bitti, havale, çıkış
        uyg, cikti, _ = calistir(["Ali", "5", "3", "Muhasebe", "1", "0", "ofis", "0", "5",
                                  "2", "ogrenci", "0", "2", "0", "1", "0"])
        self.assertIn("1 x Muhasebe (7 sistem)", cikti)
        self.assertEqual(uyg._siparisler[0].odeme.liste_fiyati, Decimal("111000.00"))

    def test_konsolda_bos_siparis_ve_gecersiz_adet_uyarilir(self):
        uyg, cikti, _ = calistir(["Ali", "5", "0", "2", "ogrenci", "0", "x", "1", "9", "0"])
        self.assertIn("en az bir sistem", cikti)
        self.assertIn("Adet 1 veya daha", cikti)
        self.assertEqual(uyg._siparisler, [])


@unittest.skipUnless(GRAFIK_VAR, "Grafik ortamı yok")
class TopluSiparisPenceresiTestleri(unittest.TestCase):
    def setUp(self):
        from pc_siparis.pencere import PencereUygulamasi

        SiparisKayitDefteri._sifirla()
        self.addCleanup(SiparisKayitDefteri._sifirla)
        self.kok = tk.Tk()
        self.kok.withdraw()
        self.uyg = PencereUygulamasi(self.kok, senkron=True, asama_araligi_ms=0)
        self.toplu = self.uyg.toplu_siparis_ac()

    def tearDown(self):
        self.kok.update()
        self.kok.destroy()

    def _ekle(self, kasa, adet):
        self.uyg.kaynak_sec("standart", kasa)
        self.toplu.adet_var.set(str(adet))
        self.toplu.sistem_ekle()

    def test_gruba_ekleyip_siparis_verme(self):
        self.toplu.grup_adi_var.set("Muhasebe")
        self.toplu.grup_ekle()
        self._ekle("ofis", 5)
        self._ekle("oyun", 1)
        self.assertEqual(len(self.toplu.sepet.satirlar()), 1)  # ikisi de alt gruba girdi
        self.toplu.siparisi_tamamla()
        self.assertEqual(self.uyg.siparisler, [])              # müşteri adı yok: sepet korunur
        self.assertEqual(self.toplu.sepet.sistem_sayisi(), 6)
        self.uyg.ad_var.set("Ayşe")
        self.toplu.siparisi_tamamla()
        self.assertEqual(self.uyg.siparisler[0].odeme.liste_fiyati, Decimal("115000.00"))
        self.assertEqual(self.toplu.sepet.sistem_sayisi(), 0)

    def test_sistem_seciliyken_ekleme_onun_grubuna_gider(self):
        self.toplu.grup_adi_var.set("Muhasebe")
        self.toplu.grup_ekle()
        self._ekle("ofis", 1)
        grup_satiri = self.toplu.agac.get_children(self.toplu.agac.get_children()[0])[0]
        self.toplu.agac.selection_set(self.toplu.agac.get_children(grup_satiri)[0])
        self._ekle("oyun", 1)
        self.assertEqual(len(self.toplu.sepet.satirlar()), 1)
        self.assertEqual(len(self.toplu.sepet.satirlar()[0].kalem.satirlar()), 2)

    def test_secili_satiri_cikarma(self):
        self._ekle("ofis", 2)
        kok = self.toplu.agac.get_children()[0]
        self.toplu.agac.selection_set(self.toplu.agac.get_children(kok)[0])
        self.toplu.secileni_cikar()
        self.assertEqual(self.toplu.sepet.sistem_sayisi(), 0)

    def test_sistem_yoksa_ve_adet_gecersizse_uyarir(self):
        self.toplu.sistem_ekle()
        self.assertIn("Önce ana pencerede", self.toplu.mesaj_var.get())
        self._ekle("ofis", "abc")
        self.assertIn("Adet 1 veya", self.toplu.mesaj_var.get())
        self.assertEqual(self.toplu.sepet.sistem_sayisi(), 0)


if __name__ == "__main__":
    unittest.main()
