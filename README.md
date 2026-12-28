# Modüler Bilgisayar Toplama ve Sipariş Sistemi

EBLG443 Tasarım Kalıpları — Dönem Projesi · Python 3.10+ (`abc.ABC`)

Temel kasaları ve hazır paketleri fabrikalar üzerinden üreten, ek donanımları çalışma
anında sarmalayan, ödeme algoritmalarını değiştirilebilir kılan, montaj/kargo aşamalarını
ilgili panellere bildiren ve müşteriye AI destekli donanım önerisi sunan bir sipariş sistemi.

## Kullanılan Kalıplar

| Kalıp | Grup | Dosya | Çözdüğü problem |
|---|---|---|---|
| Factory Method | Yaratımsal | `pc_siparis/fabrika.py` | İstemcinin somut kasa/paket sınıflarına bağımlılığı, ortak üretim sürecinin tekrarı |
| Decorator | Yapısal | `pc_siparis/dekoratorler.py` | Donanım kombinasyonlarında sınıf patlaması |
| Strategy | Davranışsal | `pc_siparis/odeme.py`, `pc_siparis/siparis.py` | Ödeme yöntemleri için if/else zinciri |
| Observer | Davranışsal | `pc_siparis/takip.py` | Sipariş akışının bildirim modüllerine bağımlılığı |
| Adapter | Yapısal | `pc_siparis/ai/dil_modeli.py` | Asistanın LLM SDK'sına bağımlılığı; Gemini ve Claude aynı arayüzle, anahtarsız test edilebilir |
| Command | Davranışsal | `pc_siparis/ai/araclar.py` | Modelin araç isteklerinin if/else ile karşılanması |
| Tool Use, Guardrail | LLM | `pc_siparis/ai/` | Modelin fiyat/parça uydurması, bütçe dışı öneri, prompt injection |
| Singleton | Yaratımsal | `pc_siparis/kayit.py` | Sipariş numaralarının çakışması ve siparişlerin kaybolması (1. kapsam değişikliği) |
| Abstract Factory | Yaratımsal | `pc_siparis/platformlar.py` | Uyumsuz işlemci/anakart/bellek kombinasyonları; Intel ve AMD aileleri (1. kapsam değişikliği) |
| Composite | Yapısal | `pc_siparis/siparis_kalemi.py` | Bölümlere ayrılmış, birden çok bilgisayarlı siparişin tek kalem gibi işlenmesi (2. kapsam değişikliği) |
| Template Method | Davranışsal | `pc_siparis/belgeler.py` | Aynı iskeletli sipariş belgelerinde (fiş, iş emri) sıra ve biçimin tekrarı (2. kapsam değişikliği) |

Kodda her rol, sınıfın üstünde `# [Kalıp: Rol]` yorumuyla işaretlidir.
Ayrıntılı rol tabloları, UML sınıf ve sıralama diyagramları: [docs/KALIP_HARITASI.md](docs/KALIP_HARITASI.md).
Tasarım raporu (Word): [docs/Tasarim_Raporu.docx](docs/Tasarim_Raporu.docx) · UML görselleri: [docs/uml/](docs/uml/).

**Dokümanlar:** [Kurulum ve çalıştırma](docs/KURULUM.md) · [Test dokümanı](docs/TEST.md) · [1. kapsam değişikliği açıklaması](docs/Proje_Degisikligi_1.docx) (Singleton + Abstract Factory, Git etiketi `degisiklik-1`) · [2. kapsam değişikliği açıklaması](docs/Proje_Degisikligi_2.pdf) (Composite + Template Method, Git etiketi `degisiklik-2`)

## Proje Yapısı

```
pc_siparis/
  urunler.py       IBilgisayar, TemelKasa, OfisKasasi, OyunKasasi
  platformlar.py   IPlatformFabrikasi (Abstract Factory): Intel/AMD uyumlu parça aileleri
  fabrika.py       BilgisayarFabrikasi, StandartSistemFabrikasi, HazirPaketFabrikasi
  dekoratorler.py  DonanimDecorator ve somut donanım dekoratörleri
  katalog.py       DonanimKatalogu (kod → dekoratör)
  kayit.py         SiparisKayitDefteri (Singleton): sipariş numaraları ve geçmişi
  odeme.py         IOdemeStratejisi, somut stratejiler, ortak ödeme seçenekleri
  para.py          Decimal tabanlı para hesapları ve Türkçe yazım
  takip.py         SiparisTakipMerkezi, ISiparisGozlemcisi, paneller
  siparis.py       SiparisIsleyici (Strategy Context)
  siparis_kalemi.py  ISiparisKalemi, SistemGrubu (Composite): toplu sipariş ağacı
  belgeler.py      SiparisBelgesi (Template Method): sipariş fişi, montaj iş emri
  konsol.py        Etkileşimli konsol arayüzü
  pencere.py       Pencere arayüzü (tkinter): ana pencere
  pencere_ai.py, pencere_gecmis.py, pencere_toplu.py, pencere_gozlemcileri.py, pencere_stil.py
                   AI sekmesi, sipariş geçmişi ve belgeler, toplu sipariş, Observer panelleri, tema
  ai/
    dil_modeli.py  IDilModeli, GeminiAdapter, ClaudeAdapter, CevrimdisiDilModeli
    araclar.py     IArac (Command), araçlar, AracYurutucu (komut geçmişiyle)
    guardrail.py   Girdi ve çıktı denetimi
    asistan.py     DonanimOneriAsistani (Tool Use döngüsü)
tests/             unittest testleri
main.py            Konsol uygulaması
gui.py             Pencere uygulaması
demo.py            Etkileşimsiz örnek senaryo
```

## Kurulum ve Çalıştırma

Uygulama yalnızca Python standart kütüphanesini kullanır (pencere arayüzü için tkinter,
Python ile birlikte gelir).

**Pencere arayüzü:**

```bash
python gui.py
```

![Pencere arayüzü](docs/ekran_goruntusu.png)

**Konsol arayüzü:**

```bash
python main.py
```

Her iki arayüzde de kendi sisteminizi toplayabilir, hazır paket seçebilir veya AI
asistanından öneri alabilir; birden çok bilgisayarı bölümlere ayırıp **toplu sipariş** verebilir,
sipariş geçmişinden seçtiğiniz siparişin **fişini ya da montaj iş emrini** dosyaya kaydedebilirsiniz.
Etkileşimsiz örnek senaryo için:

```bash
python demo.py
```

### AI asistanını gerçek modelle kullanmak (isteğe bağlı)

```bash
pip install -r requirements.txt
```

Ardından Google AI Studio'dan aldığınız anahtarı `GEMINI_API_KEY` ortam değişkeni olarak
tanımlayın (PowerShell: `$env:GEMINI_API_KEY = "..."`). Varsayılan model `gemini-3.5-flash-lite`
(`GEMINI_MODEL` ile değiştirilebilir). Alternatif olarak `ANTHROPIC_API_KEY` tanımlanırsa
Claude kullanılır. Hiçbir anahtar yoksa asistan, aynı arayüzü uygulayan çevrimdışı kural
tabanlı modelle çalışır. Ayrıntılar: [docs/KURULUM.md](docs/KURULUM.md).

## Testler

Standart `unittest` çatısıyla yazılmıştır (pytest ile de çalışır). AI testleri ağ
erişimi veya API anahtarı gerektirmez:

```bash
python -m unittest discover -s tests -v
```

## Genişletme Örnekleri

- **Yeni kasa modeli:** `IBilgisayar`'dan türet, `StandartSistemFabrikasi.kasa_kaydet(...)` ile kaydet.
- **Yeni hazır paket:** `HazirPaketFabrikasi.paket_kaydet(kod, PaketTarifi(...))`.
- **Yeni donanım:** `DonanimDecorator`'dan türet, `DonanimKatalogu.kaydet(...)` ile kaydet.
- **Yeni ödeme yöntemi:** `IOdemeStratejisi`'ni uygula.
- **Yeni bildirim kanalı:** `ISiparisGozlemcisi`'ni uygula, `abone_ekle(...)` ile kaydet.
- **Yeni sipariş belgesi:** `SiparisBelgesi`'nden türet, `_baslik` ve `_icerik` adımlarını yaz (menülerde kendiliğinden görünür).
- **Yeni AI aracı:** `IArac`'ı uygula, `AracYurutucu`'ya ekle.
- **Başka bir LLM:** `IDilModeli`'ni uygulayan yeni bir adapter yaz (Gemini desteği bu şekilde, asistana dokunmadan eklendi).

## Kaynaklar ve Beyan

- Harici kütüphaneler (yalnızca AI asistanı, isteğe bağlı): [google-genai](https://pypi.org/project/google-genai/), [anthropic](https://pypi.org/project/anthropic/).
- Geliştirme sürecinde yapay zekâ kod asistanından (Claude Code) yararlanılmıştır.
