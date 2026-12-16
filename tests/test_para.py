"""Para hesapları testleri: Decimal, kuruş yuvarlaması ve Türkçe yazım."""
import unittest
from decimal import Decimal

from pc_siparis import HavaleOdemeStratejisi, KrediKartiOdemeStratejisi, OfisKasasi, RamYukseltmeDecorator
from pc_siparis.para import json_sayi, para, tl, yuvarla


class ParaTestleri(unittest.TestCase):
    def test_float_ikili_hata_tasimadan_cevrilir(self):
        self.assertEqual(para(0.1), Decimal("0.1"))
        self.assertNotEqual(0.1 + 0.2, 0.3)  # float'ın sorunu
        self.assertEqual(para(0.1) + para(0.2), Decimal("0.3"))

    def test_yarim_yukari_yuvarlama(self):
        self.assertEqual(yuvarla("2.675"), Decimal("2.68"))  # float ile round(2.675, 2) = 2.67 olurdu
        self.assertEqual(yuvarla("0.005"), Decimal("0.01"))

    def test_turkce_yazim(self):
        self.assertEqual(tl(Decimal("46500")), "46.500,00 TL")
        self.assertEqual(tl(Decimal("1234567.891"), 0), "1.234.568 TL")
        self.assertEqual(tl(19800), "19.800,00 TL")

    def test_json_sayi(self):
        self.assertEqual(json_sayi(Decimal("40000.00")), 40000)
        self.assertEqual(json_sayi(Decimal("8525.50")), 8525.5)

    def test_tutarlar_her_zaman_decimal_ve_kurus_hassasiyetinde(self):
        pc = RamYukseltmeDecorator(OfisKasasi())
        self.assertIsInstance(pc.maliyet(), Decimal)
        for strateji in (HavaleOdemeStratejisi(), KrediKartiOdemeStratejisi(6)):
            with self.subTest(strateji=type(strateji).__name__):
                tutar = strateji.odeme_tutari_hesapla(pc.maliyet())
                self.assertIsInstance(tutar, Decimal)
                self.assertEqual(tutar, tutar.quantize(Decimal("0.01")))

    def test_kesirli_fiyatta_dogru_taksit(self):
        sonuc = KrediKartiOdemeStratejisi(3).ode(Decimal("33333.33"))
        self.assertEqual(sonuc.odenen_tutar, Decimal("34666.66"))  # 33333,33 × 1,04 = 34666,6632
        self.assertIn("11.555,55 TL", sonuc.aciklama)

    def test_havale_aciklamasi_orani_dogru_yazar(self):
        self.assertIn("%5 havale", HavaleOdemeStratejisi().ode(Decimal("1000")).aciklama)
        self.assertIn("%7.5 havale", HavaleOdemeStratejisi("0.075").ode(Decimal("1000")).aciklama)


if __name__ == "__main__":
    unittest.main()
