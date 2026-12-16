"""Singleton (SiparisKayitDefteri) testleri — 1. kapsam değişikliği."""
import json
from decimal import Decimal
import tempfile
import threading
import unittest
from pathlib import Path

from pc_siparis import HavaleOdemeStratejisi, OfisKasasi, OyunKasasi, SiparisIsleyici, SiparisTakipMerkezi
from pc_siparis.kayit import SiparisKayitDefteri

try:
    import tkinter as tk

    _kok = tk.Tk()
    _kok.destroy()
    GRAFIK_VAR = True
except Exception:
    GRAFIK_VAR = False


def siparis_ver(bilgisayar, musteri="Test"):
    return SiparisIsleyici(HavaleOdemeStratejisi(), SiparisTakipMerkezi()).siparisi_tamamla(bilgisayar, musteri)


class SingletonTemelTestleri(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()

    def tearDown(self):
        SiparisKayitDefteri._sifirla()

    def test_her_cagrida_ayni_ornek_doner(self):
        self.assertIs(SiparisKayitDefteri.ornek(), SiparisKayitDefteri.ornek())

    def test_dogrudan_olusturulamaz(self):
        with self.assertRaises(TypeError):
            SiparisKayitDefteri()

    def test_es_zamanli_ilk_cagrilarda_tek_ornek_olusur(self):
        gorulen, bariyer = [], threading.Barrier(20)

        def al():
            bariyer.wait()
            gorulen.append(id(SiparisKayitDefteri.ornek()))

        is_parcaciklari = [threading.Thread(target=al) for _ in range(20)]
        for t in is_parcaciklari:
            t.start()
        for t in is_parcaciklari:
            t.join()
        self.assertEqual(len(set(gorulen)), 1)

    def test_es_zamanli_numaralar_cakismaz(self):
        defter, numaralar = SiparisKayitDefteri.ornek(), []
        kilit = threading.Lock()

        def numara_al():
            for _ in range(50):
                n = defter.yeni_numara()
                with kilit:
                    numaralar.append(n)

        is_parcaciklari = [threading.Thread(target=numara_al) for _ in range(8)]
        for t in is_parcaciklari:
            t.start()
        for t in is_parcaciklari:
            t.join()
        self.assertEqual(len(numaralar), 400)
        self.assertEqual(len(set(numaralar)), 400)

    def test_farkli_isleyiciler_ayni_defteri_paylasir(self):
        s1 = siparis_ver(OfisKasasi(), "Ayşe")
        s2 = siparis_ver(OyunKasasi(), "Ali")
        self.assertEqual(s2.siparis_no, s1.siparis_no + 1)
        kayitlar = SiparisKayitDefteri.ornek().tum_siparisler()
        self.assertEqual([k.musteri for k in kayitlar], ["Ayşe", "Ali"])
        self.assertEqual(SiparisKayitDefteri.ornek().toplam_ciro(), Decimal("52250.00"))

    def test_bos_musteri_adi_misafir_olur(self):
        siparis_ver(OfisKasasi(), "   ")
        self.assertEqual(SiparisKayitDefteri.ornek().tum_siparisler()[0].musteri, "Misafir")


class SingletonKaliciligiTestleri(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()
        self.klasor = tempfile.TemporaryDirectory()
        self.dosya = Path(self.klasor.name) / "siparisler.json"

    def tearDown(self):
        SiparisKayitDefteri._sifirla()
        self.klasor.cleanup()

    def test_siparisler_yeni_oturumda_geri_yuklenir_ve_numara_devam_eder(self):
        SiparisKayitDefteri.ornek().dosyaya_bagla(self.dosya)
        ilk = siparis_ver(OyunKasasi(), "Kamuran")
        SiparisKayitDefteri._sifirla()  # uygulama kapandı, yeniden açıldı

        defter = SiparisKayitDefteri.ornek()
        defter.dosyaya_bagla(self.dosya)
        self.assertEqual(len(defter), 1)
        self.assertEqual(defter.tum_siparisler()[0].musteri, "Kamuran")
        ikinci = siparis_ver(OfisKasasi())
        self.assertEqual(ikinci.siparis_no, ilk.siparis_no + 1)

    def test_dosya_okunabilir_json_olarak_yazilir(self):
        SiparisKayitDefteri.ornek().dosyaya_bagla(self.dosya)
        siparis_ver(OfisKasasi(), "Ayşe")
        veri = json.loads(self.dosya.read_text(encoding="utf-8"))
        self.assertEqual(veri["son_numara"], 1001)
        self.assertEqual(veri["siparisler"][0]["musteri"], "Ayşe")
        self.assertEqual(veri["siparisler"][0]["odenen_tutar"], "14250.00")  # metin: kuruş kaybı olmaz

    def test_yeniden_yuklenen_tutarlar_decimal_kalir(self):
        SiparisKayitDefteri.ornek().dosyaya_bagla(self.dosya)
        siparis_ver(OfisKasasi())
        SiparisKayitDefteri._sifirla()
        defter = SiparisKayitDefteri.ornek()
        defter.dosyaya_bagla(self.dosya)
        self.assertEqual(defter.tum_siparisler()[0].odenen_tutar, Decimal("14250.00"))
        self.assertIsInstance(defter.toplam_ciro(), Decimal)

    def test_bozuk_dosya_kenara_alinir_ve_defter_bos_baslar(self):
        self.dosya.write_text("{bozuk json", encoding="utf-8")
        defter = SiparisKayitDefteri.ornek()
        defter.dosyaya_bagla(self.dosya)
        self.assertEqual(len(defter), 0)
        self.assertTrue(self.dosya.with_suffix(".bozuk.json").exists())
        self.assertEqual(siparis_ver(OfisKasasi()).siparis_no, SiparisKayitDefteri.ILK_NUMARA)


class ArayuzlerAyniDefteriKullanirTestleri(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()

    def tearDown(self):
        SiparisKayitDefteri._sifirla()

    def test_konsol_gecmisi_defterden_gosterir(self):
        from pc_siparis.konsol import KonsolUygulamasi
        import io
        from contextlib import redirect_stdout

        siparis_ver(OyunKasasi(), "Önceki Oturum")
        girdiler = iter(["Can", "4", "0"])
        cikti = []
        uyg = KonsolUygulamasi(girdi=lambda _s: next(girdiler), cikti=cikti.append)
        with redirect_stdout(io.StringIO()):
            uyg.calistir()
        metin = "\n".join(cikti)
        self.assertIn("Sipariş Geçmişi (1 sipariş)", metin)
        self.assertIn("Önceki Oturum", metin)

    @unittest.skipUnless(GRAFIK_VAR, "Grafik ortamı yok")
    def test_pencere_gecmis_tablosu_ve_sayac(self):
        from pc_siparis.ai import CevrimdisiDilModeli
        from pc_siparis.pencere import PencereUygulamasi

        siparis_ver(OfisKasasi(), "Önceki Oturum")
        kok = tk.Tk()
        kok.withdraw()
        try:
            uyg = PencereUygulamasi(kok, dil_modeli=CevrimdisiDilModeli(), senkron=True, asama_araligi_ms=0)
            uyg.ad_var.set("Ayşe")
            uyg.kaynak_sec("standart", "oyun")
            uyg.siparisi_tamamla()
            self.assertEqual(uyg.siparis_sayisi_var.get(), "Bu oturum: 1 · Toplam: 2")
            uyg.gecmisi_ac()
            satirlar = [uyg._gecmis_tablosu.item(i)["values"] for i in uyg._gecmis_tablosu.get_children()]
            self.assertEqual([s[2] for s in satirlar], ["Ayşe", "Önceki Oturum"])  # en yeni üstte
            self.assertIn("2 sipariş", uyg.gecmis_ozet_var.get())
        finally:
            kok.update()
            kok.destroy()


if __name__ == "__main__":
    unittest.main()
