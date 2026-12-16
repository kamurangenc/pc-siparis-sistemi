// Proje Değişikliği 1 — tek sayfalık açıklama belgesini üretir.
// Kurulum: npm install docx@9   Çalıştırma (proje kökünden): node docs/arac/degisiklik1_belge.js
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, BorderStyle, LevelFormat,
} = require("docx");

const path = require("path");
const CIKTI = process.argv[2] || path.resolve(__dirname, "..", "Proje_Degisikligi_1.docx");
const FONT = "Calibri";
const MAVI = "1F3864";
const GENISLIK = 10466; // A4 (11906) - 2 x 720 kenar boşluğu

function runs(metin, temel = {}) {
  const sonuc = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let son = 0, m;
  while ((m = re.exec(metin)) !== null) {
    if (m.index > son) sonuc.push(new TextRun({ text: metin.slice(son, m.index), ...temel }));
    const p = m[0];
    if (p.startsWith("**")) sonuc.push(new TextRun({ text: p.slice(2, -2), bold: true, ...temel }));
    else sonuc.push(new TextRun({ text: p.slice(1, -1), font: "Consolas", size: 17, ...temel }));
    son = m.index + p.length;
  }
  if (son < metin.length) sonuc.push(new TextRun({ text: metin.slice(son), ...temel }));
  return sonuc;
}

const P = (t, after = 60) => new Paragraph({ children: runs(t), spacing: { after }, alignment: AlignmentType.JUSTIFIED });
const madde = (t) => new Paragraph({ numbering: { reference: "m", level: 0 }, children: runs(t), spacing: { after: 30 },
  alignment: AlignmentType.JUSTIFIED });
const baslik = (t) => new Paragraph({
  children: [new TextRun({ text: t, bold: true, size: 23, color: MAVI })],
  spacing: { before: 120, after: 50 }, keepNext: true,
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: MAVI, space: 2 } },
});
const altBaslik = (t) => new Paragraph({ children: [new TextRun({ text: t, bold: true, color: MAVI })],
  spacing: { before: 50, after: 20 }, keepNext: true });

function hucre(t, w, kalin = false, dolgu) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: dolgu ? { fill: dolgu, type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 30, bottom: 30, left: 80, right: 80 },
    children: [new Paragraph({ children: runs(t, kalin ? { bold: true } : {}) })],
  });
}
function tablo(satirlar, oranlar) {
  const top = oranlar.reduce((a, b) => a + b, 0);
  const g = oranlar.map((o) => Math.floor((GENISLIK * o) / top));
  g[g.length - 1] += GENISLIK - g.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: GENISLIK, type: WidthType.DXA }, columnWidths: g,
    rows: satirlar.map((s, i) => new TableRow({ children: s.map((h, j) => hucre(h, g[j], i === 0, i === 0 ? "DCE6F2" : undefined)) })),
  });
}

const icerik = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 20 }, children: [
    new TextRun({ text: "Proje Değişikliği 1 — Singleton ve Factory ile Genişletme", bold: true, size: 30, color: MAVI })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({
    text: "EBLG443 Tasarım Kalıpları · Modüler Bilgisayar Toplama ve Sipariş Sistemi · Kamuran Genç (20262013046) · github.com/kamurangenc/pc-siparis-sistemi",
    size: 17, color: "555555" })] }),

  P("Listedeki dört kalıptan **Command** ve **Adapter** projede yapay zekâ asistanı için zaten kullanılıyordu. " +
    "Projeyi gerçekten genişletmek için, karşılanmamış iki ihtiyacı çözen **Singleton** ve **Factory** (Abstract Factory biçiminde) seçildi. " +
    "Değişiklikler mevcut sınıflara en az dokunarak, yeni sınıflar eklenerek yapıldı, 15 ve 16 Aralık 2026 tarihlerinde commit edildi ve `degisiklik-1` etiketiyle işaretlendi."),

  baslik("1. Singleton — Sipariş Kayıt Defteri"),
  P("**Eklenen özellik:** `SiparisKayitDefteri` (pc_siparis/kayit.py). Siparişler artık uygulama kapansa da saklanıyor (JSON dosyası), " +
    "sipariş numaraları oturumlar boyunca benzersiz ve artan şekilde veriliyor. Pencere arayüzüne **Sipariş Geçmişi** tablosu ve toplam ciro, " +
    "konsola \"Sipariş geçmişi\" menüsü eklendi; ekrandaki sayaç \"Bu oturum / Toplam\" sipariş sayısını gösteriyor."),
  P("**Neden Singleton:** Önceden numaralar her açılışta 1001'den başlıyor ve kayıtlar kayboluyordu. Numaraları ve kayıt dosyasını yöneten " +
    "defterden iki nesne olsaydı numaralar çakışır, biri diğerinin kayıtlarını ezerdi. Bu yüzden defterden yalnızca bir nesne olmalı ve " +
    "`SiparisIsleyici`, konsol ve pencere arayüzü ona parametre zinciri olmadan `SiparisKayitDefteri.ornek()` ile ulaşmalı. " +
    "Doğrudan `SiparisKayitDefteri()` çağrısı engellendi; örnek ilk ihtiyaçta oluşturuluyor ve AI asistanı ayrı iş parçacığında " +
    "çalıştığı için çift kontrollü kilitle iş parçacığı güvenli hâle getirildi."),
  altBaslik("Benzer kalıplardan ayrımı"),
  madde("**Global değişken:** Tek nesneyi garanti etmez, yeniden atanabilir. Singleton ise nesne oluşturmayı sınıfın kendisinde denetler."),
  madde("**Yalnızca statik metotlu sınıf:** Durum, tembel oluşturma ve dosyaya bağlanma gibi yaşam döngüsü yönetilemez; Singleton gerçek bir nesnedir."),
  madde("**Factory Method / Abstract Factory:** Her çağrıda yeni nesne üretir; Singleton her çağrıda aynı nesneyi döndürür."),
  madde("**Bağımlılık enjeksiyonu:** Tekliği dışarıdaki bir çatı sağlar; burada tekliği sınıfın kendisi garanti eder."),
  P("**Bedeli:** Her yerden erişilebildiği için gizli bir bağımlılık oluşturur ve test yalıtımını zorlaştırır; bu yüzden testlere özel " +
    "`_sifirla()` eklendi ve defter varsayılan olarak bellekte çalışıp dosyaya yalnızca uygulama başlarken bağlanıyor.", 40),

  baslik("2. Factory (Abstract Factory) — Uyumlu Platform Aileleri"),
  P("**Eklenen özellik:** `IPlatformFabrikasi` ile `IntelPlatformFabrikasi` ve `AmdPlatformFabrikasi` (pc_siparis/platformlar.py). " +
    "Kasa üretilirken Intel veya AMD platformu seçiliyor; seçilen fabrika **işlemci, anakart ve bellek** parçalarını birbiriyle uyumlu bir " +
    "aile olarak birlikte üretiyor. Böylece Intel işlemcinin AMD anakarta ya da DDR4 belleğin DDR5 yuvasına konduğu bir sistem oluşamıyor; ek RAM dekoratörü de kasanın bellek tipini sorup aynı tipte bellek ekliyor."),
  P("**Neden Abstract Factory:** Burada tek bir ürün değil, birbiriyle tutarlı olması gereken bir **ürün ailesi** üretiliyor. İstemci " +
    "yalnızca fabrika arayüzünü bilir; aileyi bir kez seçmek, tüm parçaların uyumlu olmasını garanti eder. Yeni bir platform eklemek " +
    "yeni bir fabrika sınıfı yazmaktan ibarettir."),
  altBaslik("Benzer kalıplardan ayrımı"),
  tablo([
    ["Kalıp", "Ne üretir", "Nasıl", "Projedeki yeri"],
    ["**Factory Method**", "Tek ürün (kasa)", "Hangi sınıfın üretileceğine alt sınıf karar verir (kalıtım)", "`BilgisayarFabrikasi` (mevcut)"],
    ["**Abstract Factory**", "İlişkili ürün ailesi", "Aile başına bir fabrika nesnesi, istemciye verilir (kompozisyon)", "`IPlatformFabrikasi` (yeni)"],
    ["Simple Factory", "Tek ürün", "Tek fonksiyonda if/else; GoF kalıbı değil, yeni tür fonksiyonu değiştirir", "Kullanılmadı"],
    ["Builder", "Tek karmaşık nesne", "Adım adım kurar; Abstract Factory aileyi tek seferde üretir", "Kullanılmadı"],
  ], [2, 2.2, 5, 2.6]),
  P("**Bedeli:** Aileye yeni bir parça türü (ör. ekran kartı) eklemek, arayüze ve tüm fabrikalara yeni metot eklemeyi gerektirir.", 0),
];

const belge = new Document({
  creator: "Kamuran Genç",
  title: "Proje Değişikliği 1",
  styles: { default: { document: { run: { font: FONT, size: 19 } } } },
  numbering: { config: [{ reference: "m", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 220 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 680, bottom: 620, left: 720, right: 720 } } },
    children: icerik }],
});
Packer.toBuffer(belge).then((b) => { fs.writeFileSync(CIKTI, b); console.log("yazıldı:", CIKTI); });
