// Tasarım raporunu (docs/Tasarim_Raporu.docx) üretir.
// Kurulum:  npm install docx@9      Çalıştırma (proje kökünden):  node docs/arac/rapor_olustur.js
// UML görselleri docs/uml/*.png dosyalarından okunur (Kalıp Haritası'ndaki Mermaid kaynaklarından üretilir).
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, ImageRun, PageBreak, Footer, PageNumber, LevelFormat, BorderStyle, TableOfContents,
} = require("docx");

const PROJE = path.resolve(__dirname, "..", "..");
const UML = path.join(PROJE, "docs", "uml");
const CIKTI = process.argv[2] || path.join(PROJE, "docs", "Tasarim_Raporu.docx");
const FONT = "Arial";
const ICERIK_GENISLIGI = 9638; // A4 (11906) - 2 x 1134
const MAVI = "1F3864";
const ACIK = "DCE6F2";
const TARIH = "29 Aralık 2026";
const TEST_SAYISI = 155;

// ----------------------------------------------------------------- yardımcılar
function pngBoyutu(dosya) {
  const b = fs.readFileSync(dosya);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), veri: b };
}

function metin(t) {
  const runs = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let son = 0, m;
  while ((m = re.exec(t)) !== null) {
    if (m.index > son) runs.push(new TextRun(t.slice(son, m.index)));
    const p = m[0];
    if (p.startsWith("**")) runs.push(new TextRun({ text: p.slice(2, -2), bold: true }));
    else runs.push(new TextRun({ text: p.slice(1, -1), font: "Consolas", size: 19 }));
    son = m.index + p.length;
  }
  if (son < t.length) runs.push(new TextRun(t.slice(son)));
  return runs;
}

const P = (t) => new Paragraph({ children: metin(t), spacing: { after: 120 } });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const madde = (t) => new Paragraph({ numbering: { reference: "madde", level: 0 }, children: metin(t), spacing: { after: 60 } });
const sayfaSonu = () => new Paragraph({ children: [new PageBreak()] });

function hucre(t, genislik, baslik = false) {
  return new TableCell({
    width: { size: genislik, type: WidthType.DXA },
    shading: baslik ? { fill: ACIK, type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: baslik ? [new TextRun({ text: t, bold: true })] : metin(t) })],
  });
}

function tablo(basliklar, satirlar, oranlar) {
  const toplam = oranlar.reduce((a, b) => a + b, 0);
  const g = oranlar.map((o) => Math.floor((ICERIK_GENISLIGI * o) / toplam));
  g[g.length - 1] += ICERIK_GENISLIGI - g.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: ICERIK_GENISLIGI, type: WidthType.DXA },
    columnWidths: g,
    rows: [
      new TableRow({ tableHeader: true, children: basliklar.map((b, i) => hucre(b, g[i], true)) }),
      ...satirlar.map((s) => new TableRow({ children: s.map((h, i) => hucre(h, g[i])) })),
    ],
  });
}

function sekil(dosya, aciklama, maksG = 600, maksY = 450, dizin = UML) {
  const { w, h, veri } = pngBoyutu(path.join(dizin, dosya));
  let gw = maksG, gh = Math.round((h / w) * gw);
  if (gh > maksY) { gh = maksY; gw = Math.round((w / h) * gh); }
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: veri, transformation: { width: gw, height: gh },
        altText: { title: aciklama, description: aciklama, name: dosya } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
      children: [new TextRun({ text: aciklama, italics: true, size: 18, color: "555555" })] }),
  ];
}

// ----------------------------------------------------------------- kalıplar
const kaliplar = [
  {
    baslik: "Factory Method (Yaratımsal)",
    problem: "Sistem iki tür ürün sunar: temel kasalar ve önceden yapılandırılmış hazır paketler. İstemci (konsol, pencere, AI asistanı) bunları somut sınıflarla oluşturursa her yeni model veya paket türünde istemci kodu değişir; kalite kontrol ve seri numarası verme gibi ortak üretim adımları da her ürün türü için tekrar yazılır.",
    cozum: "`BilgisayarFabrikasi.siparis_icin_hazirla` ortak süreci (üret → kalite kontrol → seri no) bir kez tanımlar; yalnızca hangi ürünün üretileceği (`bilgisayar_olustur`) alt sınıflara bırakılır. İstemciler factory method'u doğrudan çağırmaz: gerçek üretim `siparis_icin_hazirla`, fiyat ve katalog bilgisi `onizle` (kalite kontrol yapılır, seri numarası verilmez) ile alınır; hazır paket fabrikası da kasayı temel fabrikadan `onizle` ile alır. `StandartSistemFabrikasi` ürettiği kasaya seçili platform fabrikasını (Abstract Factory) verir.",
    roller: [
      ["Creator", "`BilgisayarFabrikasi`", "pc_siparis/fabrika.py"],
      ["ConcreteCreator", "`StandartSistemFabrikasi`, `HazirPaketFabrikasi`", "pc_siparis/fabrika.py"],
      ["Product", "`IBilgisayar`", "pc_siparis/urunler.py"],
      ["ConcreteProduct", "`OfisKasasi`, `OyunKasasi` (+ dekore edilmiş paketler)", "pc_siparis/urunler.py"],
      ["İstemci", "Konsol, pencere, AI araçları (`_sistem_kur`)", "konsol.py, pencere.py, ai/araclar.py"],
    ],
    uml: "1_factory_method.png", maksY: 380,
    alternatif: "Simple Factory (tek bir `if/else` fonksiyonu) veya istemcide doğrudan nesne oluşturma.",
    bedel: "Ek soyut sınıf ve dolaylılık katmanı; fabrika ve ürün hiyerarşileri birlikte büyür.",
  },
  {
    baslik: "Decorator (Yapısal)",
    problem: "RAM, sıvı soğutma, ek SSD gibi opsiyonların her kombinasyonu için alt sınıf açmak (`OyunKasasiRamSogutma` vb.) sınıf patlamasına yol açar; n opsiyon için 2ⁿ sınıf gerekir.",
    cozum: "Her donanım, bir `IBilgisayar` nesnesini sarmalayan ve maliyet/parça listesine kendi katkısını ekleyen bir dekoratördür; çalışma anında istenen sırada iç içe eklenir. Python'ın `@` fonksiyon dekoratörü değil, saf GoF nesne kompozisyonu kullanılmıştır. Ek RAM dekoratörü sarmaladığı sistemin bellek tipini (`bellek_tipi()`) sorar ve aynı tipte bellek ekler; böylece platform uyumu korunur.",
    roller: [
      ["Component", "`IBilgisayar`", "pc_siparis/urunler.py"],
      ["ConcreteComponent", "`OfisKasasi`, `OyunKasasi`", "pc_siparis/urunler.py"],
      ["Decorator", "`DonanimDecorator`", "pc_siparis/dekoratorler.py"],
      ["ConcreteDecorator", "`RamYukseltmeDecorator`, `SiviSogutmaDecorator`, `EkSsdDecorator`", "pc_siparis/dekoratorler.py"],
    ],
    uml: "2_decorator.png",
    alternatif: "Kalıtımla her kombinasyon için alt sınıf; ya da kasada boolean bayraklar (`ram_var`, `sogutma_var`).",
    bedel: "Çok sayıda küçük nesne; sarmalama sırası hata ayıklamayı zorlaştırabilir; `isinstance(pc, OyunKasasi)` gibi tip kontrolleri dekore edilmiş nesnede çalışmaz.",
  },
  {
    baslik: "Strategy (Davranışsal)",
    problem: "Havale indirimi, kredi kartı taksiti gibi ödeme kuralları `SiparisIsleyici` içinde `if/else` ile yazılırsa her yeni ödeme yöntemi bu sınıfın değiştirilmesini gerektirir.",
    cozum: "Her ödeme algoritması `IOdemeStratejisi` arayüzünü uygulayan ayrı bir sınıftır. `SiparisIsleyici` ödemeyi kendisine verilen stratejiye devreder; strateji çalışma anında değiştirilebilir. Tutarlar `Decimal` ile hesaplanır ve kuruşa yuvarlanır. Konsol ve pencere stratejiyi ortak `odeme_stratejisi_olustur` ile seçer.",
    roller: [
      ["Context", "`SiparisIsleyici`", "pc_siparis/siparis.py"],
      ["Strategy", "`IOdemeStratejisi`", "pc_siparis/odeme.py"],
      ["ConcreteStrategy", "`HavaleOdemeStratejisi`, `KrediKartiOdemeStratejisi`", "pc_siparis/odeme.py"],
    ],
    uml: "3_strategy.png",
    alternatif: "`if odeme_tipi == \"havale\": ...` zinciri; veya strateji yerine lambda (dile gömülü karşılık).",
    bedel: "İstemcinin hangi stratejiyi seçeceğini bilmesi gerekir; her yöntem için ek sınıf.",
  },
  {
    baslik: "Observer (Davranışsal)",
    problem: "Montaj, test ve kargo aşamaları değiştiğinde sipariş akışı müşteri ekranını ve teknik servis panelini doğrudan çağırırsa her yeni bildirim kanalı sipariş kodunu değiştirir.",
    cozum: "`SiparisTakipMerkezi` gözlemci listesini tutar ve durum değişikliğinde tümüne `guncelle` çağrısı yapar; yalnızca `ISiparisGozlemcisi` arayüzünü bilir. Pencere arayüzü eklenirken sipariş akışı ve takip merkezi değiştirilmemiş; yalnızca yeni ConcreteObserver'lar yazılıp kaydedilmiştir. Aşamaların ekranda sırayla canlandırılması da yalnızca yeni bir gözlemciyle (`SiraliGosterimGozlemcisi`) sağlanmıştır.",
    roller: [
      ["Subject", "`SiparisTakipMerkezi`", "pc_siparis/takip.py"],
      ["Observer", "`ISiparisGozlemcisi`", "pc_siparis/takip.py"],
      ["ConcreteObserver", "`MusteriBildirimPaneli`, `TeknikServisPaneli`", "pc_siparis/takip.py"],
      ["ConcreteObserver (pencere)", "`SiraliGosterimGozlemcisi`, `PencereMusteriPaneli`, `PencereTeknikServisPaneli`, `SiparisDurumGostergesi`", "pc_siparis/pencere_gozlemcileri.py"],
    ],
    uml: "4_observer.png",
    alternatif: "Sipariş akışında panellerin doğrudan çağrılması; veya bir kütüphanenin hazır olay sistemi (müfredat gereği kalıp sayısına dahil edilmez).",
    bedel: "Bildirim sırası garanti değildir; çok sayıda gözlemcide hata ayıklama zorlaşır; abonelikten çıkılmazsa nesneler bellekte tutulur.",
  },
  {
    baslik: "Adapter (Yapısal) — AI asistanı",
    problem: "Asistan bir LLM sağlayıcısının SDK'sına (mesaj/blok formatı, hata sınıfları) doğrudan bağlı olursa SDK değişikliğinde veya başka bir modele geçişte asistan kodu değişir; ayrıca API anahtarı olmadan çalıştırılamaz ve test edilemez.",
    cozum: "Asistan yalnızca `IDilModeli` arayüzünü ve sağlayıcıdan bağımsız veri tiplerini bilir. `GeminiAdapter` (varsayılan) bu arayüzü Google Gen AI SDK'sına, `ClaudeAdapter` Anthropic SDK'sına çevirir; `CevrimdisiDilModeli` anahtarsız kullanımda ve testlerde devreye girer. Varsayılan model Claude'dan Gemini'ye çevrilirken yalnızca `GeminiAdapter` eklenmiş, asistan ve arayüzler değişmemiştir.",
    roller: [
      ["Target", "`IDilModeli`", "pc_siparis/ai/dil_modeli.py"],
      ["Adapter", "`GeminiAdapter` (varsayılan), `ClaudeAdapter`", "pc_siparis/ai/dil_modeli.py"],
      ["Adaptee", "`google.genai.Client`, `anthropic.Anthropic`", "harici kütüphaneler"],
      ["Client", "`DonanimOneriAsistani`", "pc_siparis/ai/asistan.py"],
    ],
    uml: "6_adapter.png",
    alternatif: "Asistanın SDK'yı doğrudan çağırması.",
    bedel: "Çeviri katmanı ve bağımsız veri tipleri bakım gerektirir; SDK'nın yeni özellikleri arayüze eklenene kadar kullanılamaz.",
  },
  {
    baslik: "Command (Davranışsal) — AI araçları",
    problem: "Dil modeli adı ve JSON girdisi olan istekler (`katalog_listele`, `fiyat_hesapla`, `oneri_sun`) üretir. Bunları `if ad == ...` zinciriyle karşılamak asistanı her yeni araçta değiştirmeyi gerektirir ve isteği, onu yerine getiren nesneye sıkı bağlar.",
    cozum: "Her araç `IArac` arayüzünü uygulayan bir komut nesnesidir ve alıcısını (fabrika, katalog) kendisi tutar. `AracYurutucu` komutları adlarına göre çağırır ve yürüttüğü her komutu `KomutKaydi` olarak geçmişe yazar; arayüz bu geçmişi \"asistanın adımları\" olarak gösterir. İsteğin saklanabilen bir nesne olması Command'ı Strategy'den ayırır.",
    roller: [
      ["Command", "`IArac`", "pc_siparis/ai/araclar.py"],
      ["ConcreteCommand", "`KatalogListeleAraci`, `FiyatHesaplaAraci`, `OneriSunAraci`", "pc_siparis/ai/araclar.py"],
      ["Invoker", "`AracYurutucu` (komut geçmişiyle)", "pc_siparis/ai/araclar.py"],
      ["Receiver", "`BilgisayarFabrikasi`, `DonanimKatalogu`", "fabrika.py, katalog.py"],
      ["Client", "`DonanimOneriAsistani`", "pc_siparis/ai/asistan.py"],
    ],
    uml: "7_command.png",
    alternatif: "Asistanda araç adına göre `if/elif` ile dallanma.",
    bedel: "Her araç için ayrı sınıf; komutun JSON şeması ile kodu ayrı yerlerde tutarlı tutulmalıdır.",
  },
  {
    baslik: "Singleton (Yaratımsal) — 1. kapsam değişikliği",
    problem: "Sipariş numaraları her açılışta 1001'den yeniden başlıyor, konsol ve pencere arayüzü birbirinden habersiz numara üretiyor ve siparişler uygulama kapanınca kayboluyordu. Numaraları ve kayıt dosyasını yöneten defterden iki nesne olursa numaralar çakışır, kayıtlar birbirini ezer.",
    cozum: "`SiparisKayitDefteri` doğrudan oluşturulamaz; tek örneğe `SiparisKayitDefteri.ornek()` ile ulaşılır. Örnek ilk ihtiyaçta oluşturulur ve çift kontrollü kilitle iş parçacığı güvenlidir. Defter siparişleri JSON dosyasında saklar (tutarlar metin olarak, kuruş kaybı olmadan); pencerede Sipariş Geçmişi penceresi ve konsolda geçmiş menüsü bu defterden okur.",
    roller: [
      ["Singleton", "`SiparisKayitDefteri`", "pc_siparis/kayit.py"],
      ["İstemciler", "`SiparisIsleyici`, `KonsolUygulamasi`, `SiparisGecmisiPenceresi`", "siparis.py, konsol.py, pencere_gecmis.py"],
    ],
    uml: "9_singleton.png", maksY: 400,
    alternatif: "Defteri `main.py`'de oluşturup tüm sınıflara parametre olarak geçirmek (bağımlılık enjeksiyonu). Global değişken tekliği garanti etmez; statik metotlu sınıf yaşam döngüsünü yönetemez; fabrikalar her çağrıda yeni nesne üretir.",
    bedel: "Global erişim gizli bir bağımlılık yaratır ve test yalıtımını zorlaştırır; bu yüzden testlere özel `_sifirla()` eklendi ve defter varsayılan olarak bellekte çalışıp dosyaya yalnızca uygulama başlarken bağlanır.",
  },
  {
    baslik: "Abstract Factory (Yaratımsal) — 1. kapsam değişikliği",
    problem: "Bir bilgisayarda işlemci, anakart ve bellek birbiriyle uyumlu olmalıdır: Intel işlemci AMD anakarta, DDR4 bellek DDR5 yuvasına takılamaz. Parçalar kasa sınıflarında sabit metin olarak yazılıydı ve aralarında uyumluluk bağı yoktu.",
    cozum: "Her platform fabrikası birbiriyle uyumlu bir ürün **ailesi** üretir. Kasa (`TemelKasa`) işlemci, anakart ve belleği yalnızca `IPlatformFabrikasi` arayüzünden ister; aileyi bir kez seçmek parçaların uyumlu olmasını garanti eder. Ofis kasası giriş, oyun kasası performans seviyesinde parça alır. Pencerede ve konsolda platform seçilir; fiyatlar seçime göre güncellenir. Factory Method kasayı üretir, kasa içindeki parça ailesini Abstract Factory'den alır.",
    roller: [
      ["AbstractFactory", "`IPlatformFabrikasi`", "pc_siparis/platformlar.py"],
      ["ConcreteFactory", "`IntelPlatformFabrikasi` (LGA1700 · DDR4), `AmdPlatformFabrikasi` (AM5 · DDR5)", "pc_siparis/platformlar.py"],
      ["AbstractProduct", "`IIslemci`, `IAnakart`, `IBellek`", "pc_siparis/platformlar.py"],
      ["ConcreteProduct", "`IntelIslemci`, `IntelAnakart`, `Ddr4Bellek`, `AmdIslemci`, `AmdAnakart`, `Ddr5Bellek`", "pc_siparis/platformlar.py"],
      ["Client", "`TemelKasa` (`OfisKasasi`, `OyunKasasi`)", "pc_siparis/urunler.py"],
    ],
    uml: "10_abstract_factory.png", maksY: 420,
    alternatif: "Factory Method tek ürün üretir (kalıtım); Simple Factory tek fonksiyonda if/else'tir; Builder tek karmaşık nesneyi adım adım kurar. Burada ilişkili bir ürün ailesi gerektiği için Abstract Factory seçildi.",
    bedel: "Aileye yeni bir parça türü (ör. ekran kartı) eklemek arayüze ve tüm fabrikalara yeni metot eklemeyi gerektirir; yeni bir platform eklemek ise yalnızca yeni bir fabrika sınıfıdır.",
  },
  {
    baslik: "Composite (Yapısal) — 2. kapsam değişikliği",
    problem: "Bir siparişte yalnızca tek bilgisayar verilebiliyordu. Bir okul ya da ofis \"Muhasebe: 5 ofis kasası, Tasarım: 2 oyun kasası\" gibi bölümlü bir siparişi tek seferde verebilmeli; fiyat, parça listesi ve döküm bölümler iç içe olsa da doğru hesaplanmalı.",
    cozum: "Tek bilgisayar (yaprak) ve `SistemGrubu` (bileşik) aynı `ISiparisKalemi` arayüzünü uygular; grup sonuçları alt kalemlerinden toplar. `SiparisIsleyici` karşısındakinin tek bilgisayar mı bölümlü bir ağaç mı olduğunu sormaz. Adetli eklemede her bilgisayar `esini_uret()` ile fabrikanın ortak sürecinden ayrıca geçer ve kendi seri numarasını alır. `dokum_satirlari()` ağacı düz satırlara çevirir; bu döküm siparişle birlikte saklanır, bölümler geçmişte kaybolmaz.",
    roller: [
      ["Component", "`ISiparisKalemi`", "pc_siparis/siparis_kalemi.py"],
      ["Leaf", "`IBilgisayar` ürünleri (`OfisKasasi`, `OyunKasasi`, donanım eklenmiş hâlleri)", "pc_siparis/urunler.py"],
      ["Composite", "`SistemGrubu` (satırları `GrupSatiri`, dökümü `DokumSatiri`)", "pc_siparis/siparis_kalemi.py"],
      ["Client", "`SiparisIsleyici`; ağacı kuran konsol ve `TopluSiparisPenceresi`", "siparis.py, konsol.py, pencere_toplu.py"],
    ],
    uml: "11_composite.png", maksY: 380,
    alternatif: "Düz sipariş listesi iç içe bölümleri ifade edemez. Decorator tek nesneyi sarıp ona özellik ekler; Composite birden çok nesneyi bir arada tutup sonuçlarını toplar. Iterator topluluğu gezer, ağaç yapısını kurmaz.",
    bedel: "`ekle`/`cikar` yalnızca grupta bulunur; ekleme yapan kod grubun kendisini bilmek zorundadır. Bir grubun kendi içine eklenmesi ayrıca denetlenir. Seri numaraları fabrikanın oturum içi sayacından gelir, kayıt dosyasında saklanmaz.",
  },
  {
    baslik: "Template Method (Davranışsal) — 2. kapsam değişikliği",
    problem: "Kayıtlı bir sipariş için müşteriye sipariş fişi, teknik servise montaj iş emri gerekir. İçerikleri farklıdır ama iskeletleri aynıdır: başlık → sipariş bilgileri → içerik → alt not. Her belge bunu kendisi yazsaydı sıra ve biçim tekrarlanırdı.",
    cozum: "Sıra, soyut `SiparisBelgesi` sınıfındaki `olustur()` şablon metodunda bir kez yazılır; alt sınıflar yalnızca adımları doldurur. Alt not, boş varsayılanlı bir kancadır (hook): fiş doldurur, iş emri kullanmaz. İş emrinde fiyat yoktur; toplu siparişte aynı parçalar adediyle tek satırda gösterilir. Toplu siparişin bölümleri fişte tutarlarıyla, iş emrinde fiyatsız yazılır. Belge, sipariş geçmişinden seçilen siparişten üretilip dosyaya kaydedilir.",
    roller: [
      ["AbstractClass", "`SiparisBelgesi` (şablon metot `olustur`, kanca `_alt_not`)", "pc_siparis/belgeler.py"],
      ["ConcreteClass", "`SiparisFisi`, `MontajIsEmri`", "pc_siparis/belgeler.py"],
      ["İstemci", "`KonsolUygulamasi`, `SiparisGecmisiPenceresi`", "konsol.py, pencere_gecmis.py"],
    ],
    uml: "12_template_method.png", maksY: 380,
    alternatif: "Her belge için bağımsız fonksiyon (ortak bölümler tekrarlanır). Strategy algoritmanın tamamını kompozisyonla değiştirir; Template Method iskeleti sabit tutup bazı adımları kalıtımla değiştirir. Factory Method'da alt sınıfa bırakılan adım nesne üretimidir.",
    bedel: "Alt sınıflar üst sınıfın iskeletine bağımlıdır; adım sırasını değiştirmek tüm belgeleri etkiler. Yeni bir belge türü ise yalnızca yeni bir alt sınıftır.",
  },
];

// ----------------------------------------------------------------- belge
const icerik = [];
icerik.push(
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 1200, after: 120 }, children: [new TextRun({ text: "T.C. İSTANBUL NİŞANTAŞI ÜNİVERSİTESİ", bold: true, size: 28 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [new TextRun({ text: "Mühendislik-Mimarlık Fakültesi · Bilgisayar Mühendisliği Bölümü", size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1000 }, children: [new TextRun({ text: "EBLG443 Tasarım Kalıpları", size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "Modüler Bilgisayar Toplama ve Sipariş Sistemi", bold: true, size: 40, color: MAVI })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1400 }, children: [new TextRun({ text: "Tasarım Raporu (3. Sürüm) — Kalıp Haritası", size: 28 })] }),
  tablo(["Bilgi", "Değer"], [
    ["Öğrenci", "Kamuran Genç (20262013046)"],
    ["Çalışma şekli", "Bireysel proje"],
    ["Öğretim üyesi", "Dr. Ulaş Vural"],
    ["Geliştirme dili", "Python 3.10+ (arayüzler `abc.ABC` ile)"],
    ["Git deposu", "https://github.com/kamurangenc/pc-siparis-sistemi"],
    ["Sürüm", "3. sürüm: 1. kapsam değişikliği (Singleton + Abstract Factory) ve 2. kapsam değişikliği (Composite + Template Method) dahil"],
    ["Tarih", TARIH],
  ], [1, 2]),
  sayfaSonu(),
  new Paragraph({ children: [new TextRun({ text: "İçindekiler", bold: true, size: 32, color: MAVI })], spacing: { after: 200 } }),
  new TableOfContents("İçindekiler", { hyperlink: true, headingStyleRange: "1-2" }),
  sayfaSonu(),
);

icerik.push(H1("1. Problemin Tanımı"));
icerik.push(P("Bilgisayar satış ve toplama sistemlerinde temel bir kasanın üzerine gelebilecek ek donanımlar (ekstra RAM, sıvı soğutma, ek SSD vb.) kalıtım yoluyla çözülmeye çalışıldığında her kombinasyon için ayrı alt sınıf açılması gerekir; bu da sınıf patlamasına yol açar. Ayrıca kasa ve paket üretimi, uyumlu parça seçimi, ödeme yöntemleri, sipariş kaydı ve montaj/kargo takibinin tek bir monolitik akışa yazılması kodun bakımını zorlaştırır ve Open-Closed prensibini ihlal eder."));
icerik.push(P("Projenin amacı; temel kasaları ve hazır paketleri esnekçe üreten, uyumlu platform aileleri sunan, bileşenleri çalışma anında dinamik olarak ekleyen, ödeme algoritmalarını bağımsızlaştıran, siparişleri kalıcı olarak kaydeden, montaj aşamalarını ilgili birimlere bildiren ve müşteriye yapay zekâ destekli donanım önerisi sunan nesne yönelimli bir sipariş sistemi geliştirmektir."));
icerik.push(H2("1.1 Gereksinimler"));
[
  "Kullanıcı temel kasa (ofis/oyun) veya hazır paket (öğrenci/yayıncı/pro) seçebilmeli; temel kasa için platform (Intel/AMD) seçilebilmeli ve parçalar birbiriyle uyumlu olmalı.",
  "Seçilen sisteme ek donanımlar istenen sayıda ve sırada eklenebilmeli; fiyat ve parça listesi otomatik hesaplanmalı.",
  "Ödeme havale (indirimli) veya kredi kartı (taksitli, vade farklı) ile yapılabilmeli; tutarlar kuruş hassasiyetinde hesaplanmalı.",
  "Sipariş numaraları oturumlar boyunca benzersiz olmalı; siparişler saklanmalı ve geçmiş görüntülenebilmeli.",
  "Birden çok bilgisayar bölümlere ayrılarak tek siparişte verilebilmeli; her bilgisayarın kendi seri numarası olmalı.",
  "Kayıtlı bir sipariş için sipariş fişi ve montaj iş emri üretilip dosyaya kaydedilebilmeli.",
  "Sipariş aşamaları (ödeme, montaj, test, kargo) müşteri ve teknik servis panellerine bildirilmeli.",
  "Müşteri ihtiyacını serbest metinle yazıp bütçesine uygun bir öneri alabilmeli; öneri yalnızca katalogdaki parçalardan oluşmalı.",
  "Uygulama konsol ve pencere arayüzüyle kullanılabilmeli; sistem otomatik testlerle doğrulanmalı.",
].forEach((t) => icerik.push(madde(t)));

icerik.push(H1("2. Genel Mimari"));
icerik.push(P("Kod `pc_siparis` paketinde, her kalıp ayrı bir modülde olacak şekilde düzenlenmiştir. Konsol ve pencere arayüzleri kalıpların istemcileridir ve yalnızca soyutlamalara bağımlıdır."));
icerik.push(tablo(["Modül", "İçerik", "Kalıp"], [
  ["urunler.py", "`IBilgisayar`, `TemelKasa`, `OfisKasasi`, `OyunKasasi`", "Factory Method / Decorator / Composite yaprağı / Abstract Factory istemcisi"],
  ["fabrika.py", "`BilgisayarFabrikasi`, `StandartSistemFabrikasi`, `HazirPaketFabrikasi`", "Factory Method"],
  ["platformlar.py", "`IPlatformFabrikasi`, Intel/AMD fabrikaları ve parçaları", "Abstract Factory"],
  ["dekoratorler.py, katalog.py", "`DonanimDecorator`, somut dekoratörler, `DonanimKatalogu`", "Decorator"],
  ["odeme.py, siparis.py, para.py", "Ödeme stratejileri, `SiparisIsleyici`, Decimal para hesapları", "Strategy"],
  ["takip.py", "`SiparisTakipMerkezi`, gözlemciler", "Observer"],
  ["kayit.py", "`SiparisKayitDefteri`, `SiparisKaydi`", "Singleton"],
  ["siparis_kalemi.py", "`ISiparisKalemi`, `SistemGrubu`, `GrupSatiri`, `DokumSatiri`", "Composite"],
  ["belgeler.py", "`SiparisBelgesi`, `SiparisFisi`, `MontajIsEmri`", "Template Method"],
  ["ai/dil_modeli.py", "`IDilModeli`, `GeminiAdapter`, `ClaudeAdapter`, `CevrimdisiDilModeli`", "Adapter"],
  ["ai/araclar.py", "`IArac`, araçlar, `AracYurutucu`, `KomutKaydi`", "Command, Tool Use"],
  ["ai/guardrail.py, ai/asistan.py", "Denetimler, `DonanimOneriAsistani`", "Guardrail, Tool Use"],
  ["konsol.py, pencere*.py", "Konsol ve pencere arayüzleri (ana pencere, AI sekmesi, geçmiş ve belgeler, toplu sipariş, gözlemciler, tema)", "İstemci, Observer"],
], [2.2, 4.3, 2.3]));

icerik.push(H1("3. Kalıp Haritası — Özet"));
icerik.push(P("Yaratımsal, yapısal ve davranışsal grupların her birinden en az bir kalıp vardır; toplam on GoF kalıbı kullanılmıştır. Hiçbir kalıp için dile gömülü karşılık (lambda, `@` dekoratörü) veya hazır kütüphane yapısı kullanılmamıştır. Kodda her rol, sınıfın üstünde `# [Kalıp: Rol]` yorumuyla işaretlidir."));
icerik.push(tablo(["Kalıp", "Grup", "Çözülen problem", "Dosya"], [
  ["Factory Method", "Yaratımsal", "İstemcinin somut ürünlere bağımlılığı, ortak üretim sürecinin tekrarı", "fabrika.py"],
  ["Abstract Factory", "Yaratımsal", "Uyumsuz işlemci/anakart/bellek kombinasyonları", "platformlar.py"],
  ["Singleton", "Yaratımsal", "Sipariş numaralarının çakışması, siparişlerin kaybolması", "kayit.py"],
  ["Decorator", "Yapısal", "Donanım kombinasyonlarında sınıf patlaması", "dekoratorler.py"],
  ["Adapter", "Yapısal", "Asistanın LLM SDK'sına bağımlılığı", "ai/dil_modeli.py"],
  ["Composite", "Yapısal", "Bölümlü, birden çok bilgisayarlı siparişin tek kalem gibi işlenmesi", "siparis_kalemi.py"],
  ["Strategy", "Davranışsal", "Ödeme yöntemleri için if/else zinciri", "odeme.py, siparis.py"],
  ["Observer", "Davranışsal", "Sipariş akışının bildirim modüllerine bağımlılığı", "takip.py"],
  ["Command", "Davranışsal", "Model araç isteklerinin if/else ile karşılanması", "ai/araclar.py"],
  ["Template Method", "Davranışsal", "Aynı iskeletli sipariş belgelerinde sıra ve biçimin tekrarı", "belgeler.py"],
], [2, 1.5, 4.5, 2]));

icerik.push(sayfaSonu());
icerik.push(H1("4. Kalıpların Ayrıntılı Açıklaması"));
kaliplar.forEach((k, i) => {
  if (i > 0) icerik.push(sayfaSonu());
  icerik.push(H2(`4.${i + 1} ${k.baslik}`));
  icerik.push(P(`**Çözülen problem:** ${k.problem}`));
  icerik.push(P(`**Çözüm:** ${k.cozum}`));
  icerik.push(tablo(["Rol", "Sınıf", "Dosya"], k.roller, [2, 4.2, 3]));
  icerik.push(...sekil(k.uml, `Şekil ${i + 1}: ${k.baslik.split(" (")[0]} UML sınıf diyagramı`, 600, k.maksY || 450));
  icerik.push(P(`**Değerlendirilen alternatif:** ${k.alternatif}`));
  icerik.push(P(`**Seçilen çözümün bedeli:** ${k.bedel}`));
});

icerik.push(sayfaSonu());
icerik.push(H1("5. LLM Kalıpları (Ek Puan Kapsamı)"));
icerik.push(P("Müşteri ihtiyacını serbest metinle yazar; `DonanimOneriAsistani` katalogdan bütçeye uygun bir sistem önerir. Varsayılan model Google `gemini-3.5-flash-lite`'tır (alternatif olarak Claude kullanılabilir); API anahtarı tanımlı değilse aynı arayüzü uygulayan çevrimdışı kural tabanlı model devreye girer. Asistanın önerdiği sistem sıradan bir `IBilgisayar` olduğundan sipariş akışı (Strategy, Observer) değiştirilmeden kullanılır."));
icerik.push(tablo(["Kalıp", "Nerede", "Çözdüğü problem"], [
  ["Tool Use / Function Calling", "ai/araclar.py, ai/asistan.py", "Model fiyat ve parça bilgisini uydurmak yerine gerçek kataloğu araçlarla sorgular; fiyatlar Factory Method + Decorator ile hesaplanır. Nihai öneri `oneri_sun` aracıyla yapılandırılmış (strict JSON Schema) teslim edilir."],
  ["ReAct benzeri döngü", "`DonanimOneriAsistani.oner`", "Model düşünür → araç çağırır → sonucu gözlemler → karar verir; en fazla 8 adım. Adımlar komut geçmişi olarak gösterilir."],
  ["Guardrail", "ai/guardrail.py", "Girdi: istek normalleştirilir (Türkçe küçük harf, aksansız) ve prompt-injection kalıpları modele gitmeden reddedilir. Çıktı: katalogda olmayan parça veya bütçe aşımı kabul edilmez; hata modele geri bildirilir ve model önerisini düzeltir."],
], [2, 2.2, 5]));

icerik.push(sayfaSonu());
icerik.push(H1("6. Sıralama Diyagramları"));
icerik.push(H2("6.1 Siparişin tamamlanması"));
icerik.push(P("Fabrikadan alınan kasa dekoratörlerle sarmalanır, ödeme stratejisiyle ödenir ve her aşama takip merkezi üzerinden gözlemcilere bildirilir."));
icerik.push(...sekil("5_siparis_sirasi.png", "Şekil 11: Sipariş akışı (Factory Method, Decorator, Strategy, Observer)", 640, 420));
icerik.push(H2("6.2 AI önerisi"));
icerik.push(P("Asistan girdiyi denetler, modelle araç çağırma döngüsünü yürütür, öneriyi çıktı denetiminden geçirir ve sonucu sipariş akışına verir."));
icerik.push(...sekil("8_ai_oneri_sirasi.png", "Şekil 12: AI önerisi akışı (Adapter, Command, Tool Use, Guardrail)", 640, 460));

icerik.push(sayfaSonu());
icerik.push(H1("7. Değişikliklere Hazırlık ve Kapsam Değişiklikleri"));
icerik.push(P("Aşağıdaki genişletmelerin hiçbiri mevcut sınıfların değiştirilmesini gerektirmez; yalnızca yeni sınıf eklenir (Open-Closed)."));
icerik.push(tablo(["Olası değişiklik", "Yapılacak iş", "Sağlayan kalıp"], [
  ["Yeni kasa modeli", "`TemelKasa` alt sınıfı + `kasa_kaydet`", "Factory Method"],
  ["Yeni platform (ör. ARM)", "`IPlatformFabrikasi` uygulayan yeni fabrika ve parçalar", "Abstract Factory"],
  ["Yeni donanım", "`DonanimDecorator` alt sınıfı + katalog kaydı", "Decorator"],
  ["Yeni ödeme yöntemi", "`IOdemeStratejisi` uygulaması + `odeme_stratejisi_olustur` kaydı", "Strategy"],
  ["Yeni sipariş belgesi", "`SiparisBelgesi` alt sınıfı", "Template Method"],
  ["Yeni bildirim kanalı (SMS, e-posta)", "`ISiparisGozlemcisi` uygulaması + `abone_ekle`", "Observer"],
  ["Başka bir LLM sağlayıcısı", "`IDilModeli` uygulayan yeni adapter", "Adapter"],
  ["Asistana yeni yetenek", "`IArac` uygulaması", "Command"],
], [3, 4.2, 2.3]));
icerik.push(H2("7.1 Kapsam/Kural Değişiklikleri"));
icerik.push(tablo(["Değişiklik", "Eklenen sınıflar", "Değiştirilen sınıflar", "Kalıp", "Git etiketi"], [
  ["1. değişiklik: Singleton + Factory ile genişletme (15–16 Aralık 2026)",
   "`SiparisKayitDefteri`, `SiparisKaydi`, `SiparisGecmisiPenceresi`; `IPlatformFabrikasi`, Intel/AMD fabrikaları, `IIslemci`, `IAnakart`, `IBellek` ve altı somut parça, `TemelKasa`",
   "`SiparisIsleyici` (numara ve kayıt defterden), `OfisKasasi`/`OyunKasasi` (parçalar platformdan), `StandartSistemFabrikasi` (`platform_sec`), konsol ve pencere (platform, geçmiş)",
   "Singleton, Abstract Factory", "`degisiklik-1`"],
  ["2. değişiklik: Composite + Template Method ile genişletme (26–29 Aralık 2026)",
   "`ISiparisKalemi`, `SistemGrubu`, `GrupSatiri`, `DokumSatiri`, `TopluSiparisPenceresi`, `UretimKaydi`; `SiparisBelgesi`, `SiparisFisi`, `MontajIsEmri`",
   "`IBilgisayar`, `DonanimDecorator` ve fabrikalar (seri numaralı eş üretimi), `SiparisIsleyici`/`Siparis` (`ISiparisKalemi` ile çalışır, dökümü taşır), `SiparisKayitDefteri` (dökümü saklar), konsol, ana pencere ve `SiparisGecmisiPenceresi`",
   "Composite, Template Method", "`degisiklik-2`"],
], [2.2, 3, 3, 1.4, 1.2]));
icerik.push(P("`degisiklik-2` etiketi 28 Aralık 2026 hâlini gösterir; bölüm dökümünün saklanması, `grup_olarak()` ve paket kasasının kalite kontrolü 29 Aralık'ta etiketten sonra eklendi."));
icerik.push(P("1. değişiklikte ilk değerlendirmede işaret edilen noktalar da giderildi: AI araçları Factory Method'un ortak sürecini (`siparis_icin_hazirla` / `onizle`) kullanıyor, `son_seri_no` `__init__` içinde tanımlı, para hesapları `Decimal` ile yapılıyor, `pencere.py` sorumluluklarına göre dört modüle bölündü ve Command'a komut geçmişi eklendi."));

icerik.push(H1("8. Test ve Çalıştırma"));
icerik.push(P(`Testler Python'ın standart \`unittest\` çatısıyla yazılmıştır (pytest ile de çalışır). Toplam ${TEST_SAYISI} test; her kalıbın davranışını, konsol ve pencere arayüzlerini uçtan uca ve AI asistanını sahte modeller ile sahte bir SDK istemcisi üzerinden (ağ erişimi olmadan) doğrular. AI asistanı ayrıca gerçek Gemini modeliyle denenmiş; bütçeye uygun ve gerekçeli öneriler \`gemini-3.5-flash-lite\` ile 2–3 saniyede alınmıştır.`));
[
  "Pencere arayüzü: `python gui.py`",
  "Konsol arayüzü: `python main.py`",
  "Örnek senaryo: `python demo.py`",
  "Testler: `python -m unittest discover -s tests -v`",
  "Ayrıntılı kurulum ve test dokümanları: `docs/KURULUM.md`, `docs/TEST.md`",
  "AI asistanını gerçek modelle kullanmak için: `pip install -r requirements.txt` ve `GEMINI_API_KEY` ortam değişkeni",
].forEach((t) => icerik.push(madde(t)));
icerik.push(H2("8.1 Pencere Arayüzü"));
icerik.push(P("Ekran görüntüsünde Intel platformu seçilmiş, oyun kasasına RAM ve sıvı soğutma eklenmiş ve kredi kartıyla 6 taksitte sipariş verilmiştir. Platform ailesi parça listesinde görünür; ek RAM kasanın bellek tipinde (DDR4) eklenmiştir. Aşama göstergesi ve iki bildirim paneli pencere gözlemcileridir; sayaç tek kayıt defterinden (Singleton) okunur."));
icerik.push(...sekil("ekran_goruntusu.png", "Şekil 13: Pencere arayüzü — Intel platformlu, tamamlanmış bir sipariş", 640, 420, path.join(PROJE, "docs")));

icerik.push(H1("9. Kaynaklar ve Yapay Zekâ Kullanım Beyanı"));
icerik.push(P("Kullanılan harici kütüphaneler: `google-genai` (Google Gen AI SDK) ve `anthropic` (Anthropic SDK); yalnızca AI asistanı için, isteğe bağlı. Kaynak: Freeman & Robson, Head First Design Patterns (2. sürüm); Gamma vd., Design Patterns."));
icerik.push(P("Proje geliştirilirken yapay zekâ kod asistanından (Claude Code) yararlanılmıştır. Commit geçmişinde ilgili commit'ler ortak yazar satırıyla işaretlidir. Kalıp seçimleri ve uygulamaları öğrenci tarafından incelenmiş olup açıklanabilir durumdadır."));

const belge = new Document({
  creator: "Kamuran Genç",
  title: "Tasarım Raporu — Modüler Bilgisayar Toplama ve Sipariş Sistemi",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 30, bold: true, color: MAVI },
        paragraph: { spacing: { before: 320, after: 160 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: MAVI, space: 4 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 25, bold: true, color: MAVI },
        paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "madde", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: "EBLG443 Tasarım Kalıpları · Tasarım Raporu · Sayfa ", size: 16, color: "777777" }),
      new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "777777" }),
    ] })] }) },
    children: icerik,
  }],
});

Packer.toBuffer(belge).then((b) => { fs.writeFileSync(CIKTI, b); console.log("yazıldı:", CIKTI); });
