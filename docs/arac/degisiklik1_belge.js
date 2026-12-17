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

  P("Projeyi listedeki kalıplardan **Singleton** ve **Factory** (Abstract Factory biçiminde) ile genişletmeyi seçtim. " +
    "**Command** ve **Adapter** projede yapay zekâ asistanı için zaten kullanıldığından, projeye yeni bir yetenek kazandıracak ve " +
    "henüz karşılanmamış iki ihtiyacı çözecek kalıpları tercih ettim. " +
    "Factory ailesinden projede yalnızca tek ürün üreten **Factory Method** vardı; bu değişiklikte ilişkili ürün ailesini birlikte üreten " +
    "**Abstract Factory** eklenecek. Her iki özellik de mevcut sınıflara en az dokunarak, yeni sınıflarla eklenecek."),

  baslik("1. Singleton — Sipariş Kayıt Defteri"),
  P("**Eklenecek özellik:** Siparişlerin uygulama kapansa da saklanması ve sipariş numaralarının oturumlar boyunca benzersiz verilmesi. " +
    "Tüm siparişleri tutan tek bir `SiparisKayitDefteri` olacak; pencere arayüzünde **Sipariş Geçmişi** tablosu ve toplam ciro, " +
    "konsolda sipariş geçmişi menüsü bu defterden okuyacak."),
  P("**Neden Singleton:** Mevcut sistemde sipariş numaraları her açılışta 1001'den yeniden başlıyor ve siparişler kayboluyor. " +
    "Numaraları ve kayıt dosyasını yöneten defterden iki nesne olursa numaralar çakışır, biri diğerinin kayıtlarını ezer. Bu yüzden " +
    "defterden uygulama boyunca **yalnızca bir nesne** olmalı ve sipariş işleyici, konsol ve pencere arayüzü ona parametre zinciri " +
    "olmadan aynı noktadan (`ornek()`) ulaşmalı. Doğrudan nesne oluşturma engellenecek; yapay zekâ asistanı ayrı iş parçacığında " +
    "çalıştığı için tek örnek iş parçacığı güvenli biçimde oluşturulacak."),
  altBaslik("Benzer kalıplardan ayrımı"),
  madde("**Global değişken:** Tek nesneyi garanti etmez, yeniden atanabilir. Singleton ise nesne oluşturmayı sınıfın kendisinde denetler."),
  madde("**Yalnızca statik metotlu sınıf:** Durum, tembel oluşturma ve dosyaya bağlanma gibi yaşam döngüsünü yönetemez; Singleton gerçek bir nesnedir."),
  madde("**Factory Method / Abstract Factory:** Her çağrıda yeni nesne üretir; Singleton her çağrıda aynı nesneyi döndürür."),
  madde("**Bağımlılık enjeksiyonu:** Tekliği dışarıdaki bir çatı sağlar; Singleton'da tekliği sınıfın kendisi garanti eder."),
  P("**Bedeli:** Her yerden erişilebildiği için gizli bir bağımlılık oluşturur ve test yalıtımını zorlaştırır; bu yüzden testler için " +
    "tek örneği sıfırlayabilmek ve defteri varsayılan olarak bellekte çalıştırıp dosyaya yalnızca uygulama başlarken bağlamak gerekir.", 40),

  baslik("2. Factory (Abstract Factory) — Uyumlu Platform Aileleri"),
  P("**Eklenecek özellik:** Kasa üretilirken **Intel** veya **AMD** platformunun seçilebilmesi. Seçilen platform fabrikası " +
    "**işlemci, anakart ve bellek** parçalarını birbiriyle uyumlu bir aile olarak birlikte üretecek; böylece Intel işlemcinin AMD " +
    "anakarta ya da DDR4 belleğin DDR5 yuvasına konduğu bir sistem oluşamayacak. Fiyatlar seçilen platforma göre hesaplanacak; " +
    "sonradan eklenen ek RAM de sistemin bellek tipine uyacak."),
  P("**Neden Abstract Factory:** Burada tek bir ürün değil, birbiriyle tutarlı olması gereken bir **ürün ailesi** üretiliyor. Kasa " +
    "yalnızca fabrika arayüzünü bilir; aileyi bir kez seçmek, tüm parçaların uyumlu olmasını garanti eder. İleride yeni bir platform " +
    "eklemek mevcut koda dokunmadan yeni bir fabrika sınıfı yazmaktan ibaret olur."),
  altBaslik("Benzer kalıplardan ayrımı"),
  tablo([
    ["Kalıp", "Ne üretir", "Nasıl", "Projedeki yeri"],
    ["**Factory Method**", "Tek ürün (kasa)", "Hangi sınıfın üretileceğine alt sınıf karar verir (kalıtım)", "Kasa üretimi (mevcut)"],
    ["**Abstract Factory**", "İlişkili ürün ailesi", "Aile başına bir fabrika nesnesi, istemciye verilir (kompozisyon)", "Platform parçaları (yeni)"],
    ["Simple Factory", "Tek ürün", "Tek fonksiyonda if/else; GoF kalıbı değil, yeni tür fonksiyonu değiştirir", "Kullanılmayacak"],
    ["Builder", "Tek karmaşık nesne", "Adım adım kurar; Abstract Factory aileyi tek seferde üretir", "Kullanılmayacak"],
  ], [2, 2.2, 5, 2.6]),
  P("İki kalıp birlikte çalışacak: Factory Method kasayı üretecek, kasa içindeki uyumlu parça ailesini Abstract Factory'den alacak. " +
    "**Bedeli:** Aileye yeni bir parça türü (ör. ekran kartı) eklemek, arayüze ve tüm fabrikalara yeni metot eklemeyi gerektirir.", 0),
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
