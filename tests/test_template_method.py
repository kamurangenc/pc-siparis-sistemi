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
from tests.test_konsol import calistir
from tests.test_pencere import GRAFIK_VAR, tk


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


class BolumDokumuTestleri(BelgeTestTemeli):
    """Toplu siparişin bölümleri siparişle saklanır ve iki belgede de görünür."""

    def setUp(self):
        super().setUp()
        self.dosya = self.klasor / "siparisler.json"
        SiparisKayitDefteri.ornek().dosyaya_bagla(self.dosya)

    def _okul_siparisi(self) -> SiparisKaydi:
        okul, muhasebe, tasarim = SistemGrubu("Toplu Sipariş"), SistemGrubu("Muhasebe"), SistemGrubu("Tasarım")
        muhasebe.ekle(OfisKasasi(), 5)
        tasarim.ekle(OyunKasasi(), 2)
        okul.ekle(muhasebe)
        okul.ekle(tasarim)
        return kayit_olustur(okul)

    def _yeni_oturum(self) -> SiparisKaydi:
        SiparisKayitDefteri._sifirla()
        SiparisKayitDefteri.ornek().dosyaya_bagla(self.dosya)
        return SiparisKayitDefteri.ornek().tum_siparisler()[-1]

    def test_dokum_dosyaya_yazilip_yeni_oturumda_aynen_okunur(self):
        kayit = self._okul_siparisi()
        self.assertEqual(len(kayit.dokum), 5)
        self.assertEqual(self._yeni_oturum(), kayit)
        self.assertIsInstance(SiparisKayitDefteri.ornek().tum_siparisler()[0].dokum[0].tutar, Decimal)

    def test_fis_bolumleri_tutarlariyla_gosterir(self):
        self._okul_siparisi()
        metin = SiparisFisi(self._yeni_oturum()).olustur()
        self.assertIn("Toplu Sipariş (7 sistem)\n"
                      "  1 x Muhasebe (5 sistem) — 75.000,00 TL\n    5 x Ofis Kasası — 75.000,00 TL\n"
                      "  1 x Tasarım (2 sistem) — 80.000,00 TL\n    2 x Oyun Kasası — 80.000,00 TL\n", metin)

    def test_is_emri_bolumleri_fiyatsiz_gosterir(self):
        self._okul_siparisi()
        metin = MontajIsEmri(self._yeni_oturum()).olustur()
        self.assertIn("  1 x Muhasebe (5 sistem)\n    5 x Ofis Kasası\n", metin)
        self.assertNotIn("TL", metin)

    def test_tek_bilgisayarda_bolum_dokumu_yazilmaz(self):
        kayit = kayit_olustur(OfisKasasi())
        for belge in (SiparisFisi(kayit), MontajIsEmri(kayit)):
            self.assertEqual(belge.olustur().count("Ofis Kasası"), 1)

    def test_dokumu_olmayan_eski_kayit_okunur_ve_dosya_kenara_alinmaz(self):
        self._okul_siparisi()
        veri = json.loads(self.dosya.read_text(encoding="utf-8"))
        del veri["siparisler"][0]["dokum"]  # döküm alanından önceki sürümün yazdığı dosya
        self.dosya.write_text(json.dumps(veri), encoding="utf-8")
        kayit = self._yeni_oturum()
        self.assertEqual(kayit.dokum, ())
        self.assertFalse(self.dosya.with_suffix(".bozuk.json").exists())
        self.assertIn("Toplu Sipariş (7 sistem)\nÖdeme", SiparisFisi(kayit).olustur())
        self.assertIn("[ ] 5 x Depolama: 256 GB SSD", MontajIsEmri(kayit).olustur())


class KonsoldanBelgeTestleri(BelgeTestTemeli):
    def test_gecmisten_secilen_siparisin_belgesi_kaydedilir(self):
        kayit_olustur(OfisKasasi())
        kayit_olustur(OyunKasasi(), musteri="Can")
        # menü=4, olmayan no, 1002, belge türü=2 (iş emri), çıkış
        _, cikti, _ = calistir(["Ali", "4", "9999", "1002", "2", "0"], belge_klasoru=self.klasor)
        self.assertIn("#9999 numaralı sipariş bulunamadı", cikti)
        metin = (self.klasor / "montaj_is_emri_1002.txt").read_text(encoding="utf-8")
        self.assertIn("Can", metin)
        self.assertIn(metin, cikti)

    def test_yazilamayan_klasor_uygulamayi_kapatmaz(self):
        kayit_olustur(OfisKasasi())
        engel = self.klasor / "dosya"
        engel.write_text("", encoding="utf-8")  # klasör yerine dosya
        _, cikti, _ = calistir(["Ali", "4", "1001", "1", "0"], belge_klasoru=engel)
        self.assertIn("Belge kaydedilemedi", cikti)
        self.assertIn("İyi günler", cikti)


@unittest.skipUnless(GRAFIK_VAR, "Grafik ortamı yok")
class PenceredenBelgeTestleri(BelgeTestTemeli):
    def setUp(self):
        from pc_siparis.pencere_gecmis import SiparisGecmisiPenceresi

        super().setUp()
        kayit_olustur(OfisKasasi())
        kayit_olustur(OyunKasasi(), musteri="Can")
        self.kok = tk.Tk()
        self.kok.withdraw()
        self.yol = ""
        self.gecmis = SiparisGecmisiPenceresi(self.kok, yol_sor=lambda ad: self.yol and str(self.klasor / ad))

    def tearDown(self):
        self.kok.update()
        self.kok.destroy()

    def test_secilen_siparisin_belgesi_kaydedilir(self):
        self.yol = "seçildi"
        eski_siparis = self.gecmis.tablo.get_children()[1]  # en yeni üstte; ikinci satır ilk sipariş
        self.gecmis.tablo.selection_set(eski_siparis)
        self.gecmis.belge_kaydet("siparis_fisi")
        self.assertIn("Ofis Kasası", (self.klasor / "siparis_fisi_1001.txt").read_text(encoding="utf-8"))
        self.assertIn("Kaydedildi", self.gecmis.mesaj_var.get())

    def test_secim_yoksa_uyarir_vazgecilirse_dosya_yazilmaz(self):
        self.gecmis.belge_kaydet("siparis_fisi")
        self.assertIn("Önce tablodan", self.gecmis.mesaj_var.get())
        self.gecmis.tablo.selection_set(self.gecmis.tablo.get_children()[0])
        self.gecmis.belge_kaydet("siparis_fisi")
        self.assertIn("kaydedilmedi", self.gecmis.mesaj_var.get())
        self.assertEqual(list(self.klasor.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
