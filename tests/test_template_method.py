"""Template Method kalıbı testleri: SiparisBelgesi iskeleti, sipariş fişi ve montaj iş emri."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from pc_siparis import (
    HavaleOdemeStratejisi,
    KrediKartiOdemeStratejisi,
    MontajIsEmri,
    OfisKasasi,
    OyunKasasi,
    SiparisBelgesi,
    SiparisFisi,
    SiparisIsleyici,
    SiparisKaydi,
    SiparisKayitDefteri,
    SiparisTakipMerkezi,
    SistemGrubu,
    belge_turleri,
)


def kayit_olustur(kalem, odeme=None, musteri="Ayşe") -> SiparisKaydi:
    SiparisIsleyici(odeme or HavaleOdemeStratejisi(), SiparisTakipMerkezi()).siparisi_tamamla(kalem, musteri)
    return SiparisKayitDefteri.ornek().tum_siparisler()[-1]


class BelgeTestTemeli(unittest.TestCase):
    def setUp(self):
        SiparisKayitDefteri._sifirla()
        self.addCleanup(SiparisKayitDefteri._sifirla)
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.klasor = Path(klasor.name)


class SablonMetotTestleri(BelgeTestTemeli):
    def test_soyut_sinif_ve_eksik_adimli_belge_olusturulamaz(self):
        class EksikBelge(SiparisBelgesi):
            def _baslik(self):
                return "EKSİK"

        kayit = kayit_olustur(OfisKasasi())
        for sinif in (SiparisBelgesi, EksikBelge):
            with self.assertRaises(TypeError):
                sinif(kayit)
        self.assertNotIn(EksikBelge, belge_turleri().values())

    def test_iskelet_adimlari_sabit_sirayla_cagirir(self):
        cagrilar = []

        class IzlenenBelge(SiparisFisi):
            def _baslik(self):
                cagrilar.append("başlık")
                return super()._baslik()

            def _siparis_bilgileri(self):
                cagrilar.append("sipariş bilgileri")
                return super()._siparis_bilgileri()

            def _icerik(self):
                cagrilar.append("içerik")
                return super()._icerik()

            def _alt_not(self):
                cagrilar.append("alt not")
                return super()._alt_not()

        IzlenenBelge(kayit_olustur(OfisKasasi())).olustur()
        self.assertEqual(cagrilar, ["başlık", "sipariş bilgileri", "içerik", "alt not"])

    def test_somut_belgeler_iskeleti_override_etmez(self):
        for sinif in (SiparisFisi, MontajIsEmri):
            self.assertNotIn("olustur", vars(sinif))

    def test_kanca_bos_kalirsa_bolum_yazilmaz(self):
        kayit = kayit_olustur(OfisKasasi())
        self.assertNotIn("_alt_not", vars(MontajIsEmri))
        self.assertEqual(MontajIsEmri(kayit)._alt_not(), [])
        self.assertTrue(MontajIsEmri(kayit).olustur().rstrip().endswith("____________"))
        self.assertIn("fatura yerine geçmez", SiparisFisi(kayit).olustur())

    def test_belge_turleri_somut_siniflari_verir(self):
        turler = belge_turleri()
        self.assertIs(turler["siparis_fisi"], SiparisFisi)
        self.assertIs(turler["montaj_is_emri"], MontajIsEmri)


class SiparisBelgeleriTestleri(BelgeTestTemeli):
    def test_fis_urun_odeme_ve_tutarlari_gosterir(self):
        metin = SiparisFisi(kayit_olustur(OyunKasasi())).olustur()
        self.assertTrue(metin.startswith("SİPARİŞ FİŞİ\n"))
        for beklenen in ("1001", "Ayşe", "Oyun Kasası", "Havale", "40.000,00 TL", "İndirim", "-2.000,00 TL",
                         "38.000,00 TL"):
            self.assertIn(beklenen, metin)

    def test_fis_taksitte_vade_farki_tek_cekimde_fark_satiri_yok(self):
        taksitli = SiparisFisi(kayit_olustur(OfisKasasi(), KrediKartiOdemeStratejisi(6))).olustur()
        self.assertIn("Vade farkı   : 1.500,00 TL", taksitli)
        tek_cekim = SiparisFisi(kayit_olustur(OfisKasasi(), KrediKartiOdemeStratejisi(1))).olustur()
        self.assertNotIn("Vade farkı", tek_cekim)
        self.assertNotIn("İndirim", tek_cekim)

    def test_is_emrinde_parcalar_var_fiyat_ve_odeme_yok(self):
        metin = MontajIsEmri(kayit_olustur(OyunKasasi())).olustur()
        for parca in OyunKasasi().parca_listesi():
            self.assertIn(f"[ ] 1 x {parca}", metin)
        for gizli in ("TL", "Havale", "indirim", "38.000"):
            self.assertNotIn(gizli, metin)

    def test_toplu_sipariste_ayni_parcalar_adetle_birlesir(self):
        grup = SistemGrubu("Okul")
        grup.ekle(OfisKasasi(), 5)
        metin = MontajIsEmri(kayit_olustur(grup)).olustur()
        self.assertEqual(metin.count("[ ]"), len(OfisKasasi().parca_listesi()))
        self.assertIn("[ ] 5 x Depolama: 256 GB SSD", metin)

    def test_belge_dosyaya_turkce_karakterlerle_kaydedilir(self):
        belge = SiparisFisi(kayit_olustur(OfisKasasi()))
        yol = belge.kaydet(self.klasor / "yeni" / belge.dosya_adi())
        self.assertEqual(yol.name, "siparis_fisi_1001.txt")
        self.assertEqual(yol.read_text(encoding="utf-8"), belge.olustur())

    def test_eski_surum_kayit_dosyasindan_belge_uretilir(self):
        """İlk sürümün dosyası (tutarlar float) okunur ve belgeye kuruşlu tutarla yansır."""
        dosya = self.klasor / "siparisler.json"
        dosya.write_text(json.dumps({"son_numara": 1001, "siparisler": [{
            "siparis_no": 1001, "tarih": "15.12.2026 10:00", "musteri": "Eski Müşteri", "urun": "Ofis Kasası",
            "parcalar": ["RAM: 8 GB"], "odeme_yontemi": "Havale", "liste_fiyati": 15000.0,
            "odenen_tutar": 14250.0, "odeme_aciklamasi": "%5 havale indirimi uygulandı."}]}), encoding="utf-8")
        defter = SiparisKayitDefteri.ornek()
        defter.dosyaya_bagla(dosya)
        kayit = defter.tum_siparisler()[0]
        self.assertEqual(kayit.odenen_tutar, Decimal("14250.00"))
        self.assertIn("14.250,00 TL", SiparisFisi(kayit).olustur())
        self.assertIn("[ ] 1 x RAM: 8 GB", MontajIsEmri(kayit).olustur())


if __name__ == "__main__":
    unittest.main()
