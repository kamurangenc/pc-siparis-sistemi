"""Abstract Factory (platform aileleri) testleri — 1. kapsam değişikliği."""
import unittest
from decimal import Decimal

from pc_siparis import (
    AmdPlatformFabrikasi,
    HazirPaketFabrikasi,
    IntelPlatformFabrikasi,
    IPlatformFabrikasi,
    OfisKasasi,
    OyunKasasi,
    RamYukseltmeDecorator,
    Seviye,
    StandartSistemFabrikasi,
    UyumsuzlukHatasi,
    platformlar,
)
from pc_siparis.platformlar import AmdAnakart, Ddr5Bellek, IntelIslemci, uyumlulugu_dogrula


class KarisikFabrika(IPlatformFabrikasi):
    """Kalıp kullanılmasaydı olabilecek durum: farklı ailelerden parça karıştıran bir fabrika."""

    KOD, AD = "karisik", "Karışık"

    def islemci_olustur(self, seviye):
        return IntelIslemci(seviye)

    def anakart_olustur(self, seviye):
        return AmdAnakart(seviye)

    def bellek_olustur(self, seviye):
        return Ddr5Bellek(seviye)


class PlatformAilesiTestleri(unittest.TestCase):
    def test_arayuz_dogrudan_orneklenemez(self):
        with self.assertRaises(TypeError):
            IPlatformFabrikasi()

    def test_her_fabrika_kendi_icinde_uyumlu_aile_uretir(self):
        for fabrika in platformlar().values():
            for seviye in Seviye:
                with self.subTest(fabrika=fabrika.KOD, seviye=seviye):
                    islemci = fabrika.islemci_olustur(seviye)
                    anakart = fabrika.anakart_olustur(seviye)
                    bellek = fabrika.bellek_olustur(seviye)
                    self.assertEqual(islemci.soket, anakart.soket)
                    self.assertEqual(bellek.tip, anakart.bellek_tipi)
                    uyumlulugu_dogrula(islemci, anakart, bellek)  # hata vermemeli

    def test_aileler_birbirinden_farkli(self):
        intel, amd = IntelPlatformFabrikasi(), AmdPlatformFabrikasi()
        self.assertEqual((intel.anakart_olustur(Seviye.GIRIS).soket, intel.bellek_olustur(Seviye.GIRIS).tip), ("LGA1700", "DDR4"))
        self.assertEqual((amd.anakart_olustur(Seviye.GIRIS).soket, amd.bellek_olustur(Seviye.GIRIS).tip), ("AM5", "DDR5"))

    def test_karisik_aile_kasa_olusturamaz(self):
        with self.assertRaisesRegex(UyumsuzlukHatasi, "takılamaz"):
            OyunKasasi(KarisikFabrika())


class KasaPlatformTestleri(unittest.TestCase):
    def test_varsayilan_platform_ve_fiyatlar_korunur(self):
        self.assertIsInstance(OfisKasasi().platform, IntelPlatformFabrikasi)
        self.assertIsInstance(OyunKasasi().platform, AmdPlatformFabrikasi)
        self.assertEqual(OfisKasasi().maliyet(), Decimal("15000"))
        self.assertEqual(OyunKasasi().maliyet(), Decimal("40000"))

    def test_platform_degisince_parcalar_ve_fiyat_degisir(self):
        pc = OyunKasasi(IntelPlatformFabrikasi())
        self.assertIn("İşlemci: Intel Core i7-14700", pc.parca_listesi())
        self.assertIn("RAM: 16 GB DDR4", pc.parca_listesi())
        self.assertEqual(pc.maliyet(), Decimal("39500"))
        self.assertEqual(OfisKasasi(AmdPlatformFabrikasi()).maliyet(), Decimal("15700"))

    def test_seviye_kasaya_gore_secilir(self):
        self.assertEqual(OfisKasasi().islemci.seviye, Seviye.GIRIS)
        self.assertEqual(OyunKasasi().islemci.seviye, Seviye.PERFORMANS)

    def test_ek_ram_kasanin_bellek_tipine_uyar(self):
        intel = RamYukseltmeDecorator(RamYukseltmeDecorator(OyunKasasi(IntelPlatformFabrikasi())))
        amd = RamYukseltmeDecorator(OyunKasasi(AmdPlatformFabrikasi()))
        self.assertEqual(intel.parca_listesi().count("Ek RAM: 16 GB DDR4"), 2)
        self.assertNotIn("DDR5", " ".join(intel.parca_listesi()))
        self.assertIn("Ek RAM: 16 GB DDR5", amd.parca_listesi())
        self.assertEqual(intel.bellek_tipi(), "DDR4")

    def test_decorator_platformlu_kasayi_sarmalar(self):
        pc = RamYukseltmeDecorator(OfisKasasi(AmdPlatformFabrikasi()))
        self.assertEqual(pc.maliyet(), Decimal("18200"))
        self.assertIn("Platform: AMD (AM5 · DDR5)", pc.parca_listesi())


class FactoryMethodIleBirlikteTestleri(unittest.TestCase):
    """Factory Method kasayı, Abstract Factory kasanın içindeki parça ailesini üretir."""

    def test_fabrika_secili_platformu_kasaya_verir(self):
        fabrika = StandartSistemFabrikasi()
        fabrika.platform_sec(IntelPlatformFabrikasi())
        pc = fabrika.siparis_icin_hazirla("oyun")
        self.assertIsInstance(pc.platform, IntelPlatformFabrikasi)
        self.assertEqual(fabrika.son_seri_no, "STD-0001")

    def test_secenekler_platforma_gore_fiyat_gosterir(self):
        fabrika = StandartSistemFabrikasi(AmdPlatformFabrikasi())
        self.assertIn("(15.700 TL)", fabrika.secenekler()["ofis"])
        fabrika.platform_sec(None)
        self.assertIn("(15.000 TL)", fabrika.secenekler()["ofis"])

    def test_hazir_paketler_onerilen_platformu_kullanir(self):
        paket = HazirPaketFabrikasi().siparis_icin_hazirla("ogrenci")
        self.assertIn("Platform: Intel (LGA1700 · DDR4)", paket.parca_listesi())


if __name__ == "__main__":
    unittest.main()
