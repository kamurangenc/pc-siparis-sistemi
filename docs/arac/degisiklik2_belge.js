// Proje Değişikliği 2 — tek sayfalık açıklama belgesini üretir.
// Kurulum: npm install docx@9   Çalıştırma (proje kökünden): node docs/arac/degisiklik2_belge.js
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, BorderStyle, LevelFormat,
} = require("docx");

const path = require("path");
const CIKTI = process.argv[2] || path.resolve(__dirname, "..", "Proje_Degisikligi_2.docx");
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
    new TextRun({ text: "Proje Değişikliği 2 — Composite ve Template Method ile Genişletme", bold: true, size: 30, color: MAVI })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: [new TextRun({
    text: "EBLG443 Tasarım Kalıpları · Modüler Bilgisayar Toplama ve Sipariş Sistemi · Kamuran Genç (20262013046) · github.com/kamurangenc/pc-siparis-sistemi",
    size: 17, color: "555555" })] }),

  P("Projeyi listedeki kalıplardan **Composite** ve **Template Method** ile genişletmeyi seçtim. İkisi de projede henüz karşılanmayan birer ihtiyacı " +
    "çözüyor: birden çok bilgisayarı tek siparişte verebilmek ve siparişler için belge üretebilmek. **Iterator** Python'da dilin kendisinde hazır " +
    "bulunduğu, **Facade** ise yeni bir yetenek değil mevcut sınıflara daha kısa bir erişim yolu sağlayacağı için bu ikisini tercih etmedim."),

  baslik("1. Composite — Toplu Sipariş"),
  P("**Eklenecek özellik:** Bir okulun ya da ofisin \"Muhasebe: 5 ofis kasası, Tasarım: 2 oyun kasası\" gibi bölümlere ayrılmış bir siparişi tek seferde " +
    "verebilmesi. Bilgisayarlar adetleriyle gruplara eklenecek, gruplar başka grupları da içerebilecek; toplam fiyat, parça listesi ve döküm " +
    "tüm ağaç üzerinden hesaplanacak. Özellik hem pencere hem konsol arayüzünde kullanılabilecek."),
  P("**Neden Composite:** Mevcut sistemde bir sipariş yalnızca tek bilgisayar içerebiliyor. Bölümlü sipariş doğal olarak bir parça-bütün ağacıdır. " +
    "Tek bilgisayar (yaprak) ve `SistemGrubu` (bileşik) aynı `ISiparisKalemi` arayüzünü uygulayacak; sipariş ve ödeme kodu, karşısındakinin " +
    "bir bilgisayar mı yoksa yüz bilgisayarlık bir grup mu olduğunu sormadan aynı şekilde çalışacak."),
  altBaslik("Benzer kalıplardan ayrımı"),
  madde("**Decorator (projede ek donanım için var):** İkisi de ortak arayüzle iç içe nesne kurar. Decorator **tek** nesneyi sarar ve ona özellik ekler " +
    "(kasa + ek RAM); Composite **birden çok** nesneyi bir arada tutar ve sonuçlarını toplar."),
  madde("**Düz liste:** İç içe grupları ifade edemez; toplama ve gezinme kodu her istemcide tekrarlanır."),
  madde("**Iterator:** Bir topluluğun elemanlarını sırayla gezmeyi sağlar; Composite ise topluluğun ağaç yapısını kurar."),
  P("**Bedeli:** Ortak arayüz, tek bilgisayar için anlamsız olan ekle/çıkar işlemlerini içermemeli. Bu işlemler yalnızca grupta bulunacak; " +
    "karşılığında gruba ekleme yapan kod grubun kendisini bilmek zorunda. Bir grubun kendi içine eklenmesi de ayrıca engellenecek.", 40),

  baslik("2. Template Method — Sipariş Belgeleri"),
  P("**Eklenecek özellik:** Kayıtlı bir sipariş için **sipariş fişi** (müşteriye: ürün, ödeme ve tutarlar) ve **montaj iş emri** (teknik servise: " +
    "işaretlenecek parça listesi, fiyat yok) üretilmesi. Belge sipariş geçmişinden seçilen siparişe göre oluşturulup dosyaya kaydedilecek."),
  P("**Neden Template Method:** Tüm belgelerin iskeleti aynıdır: başlık → sipariş bilgileri → içerik → alt not. Bu sıra soyut `SiparisBelgesi` " +
    "sınıfındaki şablon metotta **bir kez** yazılacak; alt sınıflar yalnızca değişen adımları dolduracak, sırayı değiştiremeyecek. Alt not gibi " +
    "isteğe bağlı adımlar boş varsayılanlı kanca (hook) metotlar olacak. Yeni bir belge türü yalnızca yeni bir alt sınıf gerektirecek."),
  altBaslik("Benzer kalıplardan ayrımı"),
  tablo([
    ["Kalıp", "Ne değişir", "Nasıl", "Projedeki yeri"],
    ["**Template Method**", "Algoritmanın bazı adımları", "İskelet üst sınıfta, adımlar alt sınıfta (kalıtım)", "Sipariş belgeleri (yeni)"],
    ["**Strategy**", "Algoritmanın tamamı", "Nesne dışarıdan verilir, çalışırken değişebilir (kompozisyon)", "Ödeme yöntemleri (mevcut)"],
    ["**Factory Method**", "Üretilecek nesnenin sınıfı", "Alt sınıf nesne döndürür; amaç nesne üretmektir", "Kasa üretimi (mevcut)"],
  ], [2.2, 2.6, 5, 2.8]),
  P("Fabrikadaki ortak üretim süreci de sabit sıralı bir akıştır, ancak orada değişen tek adım nesne üretimidir; belgelerde ise birden çok " +
    "metin adımı ve kanca değişecek. **Bedeli:** Alt sınıflar üst sınıfın iskeletine bağımlıdır; adım sırasını değiştirmek tüm belgeleri etkiler.", 0),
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
