# Kalıp Haritası

Her kalıp için: çözülen problem, katılımcı roller ve karşılayan sınıf/dosya,
UML sınıf diyagramı, değerlendirilen alternatif ve seçilen çözümün bedeli.

---

## 1. Factory Method (Yaratımsal)

**Problem:** Sistem iki farklı türde ürün sunar: temel kasalar ve önceden yapılandırılmış
hazır paketler. İstemci (konsol arayüzü, AI asistanı) bunları somut sınıflarla oluşturursa
her yeni model veya paket türünde istemci kodu değişir. Ayrıca kalite kontrol ve seri
numarası verme gibi üretim adımlarının her ürün türü için tekrar yazılması gerekir.

**Çözüm:** `BilgisayarFabrikasi.siparis_icin_hazirla` ortak süreci (üret → kalite kontrol →
seri no) bir kez tanımlar; yalnızca "ne üretileceği" (`bilgisayar_olustur`) alt sınıflara
bırakılır. İstemciler factory method'u doğrudan çağırmaz: gerçek üretim için
`siparis_icin_hazirla`, fiyat/katalog bilgisi için `onizle` (kalite kontrol yapılır, seri numarası
verilmez) kullanılır. Üretilen her bilgisayar bir `UretimKaydi` taşır; `esini_uret()` aynı yapılandırmayı ortak
süreçten yeniden geçirir, böylece adetli siparişte her bilgisayar kendi seri numarasını alır.
`HazirPaketFabrikasi` da temel fabrikanın istemcisidir: paketin kasasını `onizle` ile, yani kalite kontrolünden
geçmiş olarak alır; hatalı bir kasa üstüne takılan donanımın fiyatıyla gizlenemez. Konsol, pencere ve AI araçları hangi fabrika verilirse verilsin aynı kodu
çalıştırır. `StandartSistemFabrikasi` ürettiği kasaya seçili platform fabrikasını (Abstract Factory,
bkz. bölüm 9) verir.

| Rol | Sınıf | Dosya |
|---|---|---|
| Creator | `BilgisayarFabrikasi` | `pc_siparis/fabrika.py` |
| ConcreteCreator | `StandartSistemFabrikasi`, `HazirPaketFabrikasi` | `pc_siparis/fabrika.py` |
| Product | `IBilgisayar` | `pc_siparis/urunler.py` |
| ConcreteProduct | `OfisKasasi`, `OyunKasasi` (+ dekore edilmiş paketler) | `pc_siparis/urunler.py` |
| İstemci | `KonsolUygulamasi._fabrikadan_al`, `PencereUygulamasi.kaynak_sec`, AI araçları (`_sistem_kur`: öneri `siparis_icin_hazirla`, fiyat `onizle`) | `konsol.py`, `pencere.py`, `ai/araclar.py` |

```mermaid
classDiagram
    class BilgisayarFabrikasi {
        <<abstract>>
        +son_seri_no: str
        +bilgisayar_olustur(secim)* IBilgisayar
        +secenekler()* dict
        +siparis_icin_hazirla(secim) IBilgisayar
        +onizle(secim) IBilgisayar
        -_kalite_kontrol(bilgisayar)
    }
    class StandartSistemFabrikasi {
        -_modeller: dict
        +platform: IPlatformFabrikasi
        +bilgisayar_olustur(secim) IBilgisayar
        +kasa_kaydet(kod, sinif)
        +platform_sec(platform)
    }
    class HazirPaketFabrikasi {
        -_paketler: dict~str, PaketTarifi~
        +bilgisayar_olustur(secim) IBilgisayar
        +paket_kaydet(kod, tarif)
    }
    class IBilgisayar {
        <<abstract>>
        +aciklama()* str
        +maliyet()* Decimal
        +parca_listesi()* list
        +uretim_kaydi: UretimKaydi
        +seri_no() str
        +esini_uret() IBilgisayar
    }
    BilgisayarFabrikasi <|-- StandartSistemFabrikasi
    BilgisayarFabrikasi <|-- HazirPaketFabrikasi
    HazirPaketFabrikasi o--> StandartSistemFabrikasi : temel kasa için
    StandartSistemFabrikasi o--> IPlatformFabrikasi : kasaya verir
    IBilgisayar <|.. OfisKasasi
    IBilgisayar <|.. OyunKasasi
    BilgisayarFabrikasi ..> IBilgisayar : üretir
    KonsolUygulamasi ..> BilgisayarFabrikasi : kullanır
    FiyatHesaplaAraci ..> BilgisayarFabrikasi : onizle
```

**Alternatif:** Simple Factory (tek bir `if/else` fonksiyonu) veya istemcide doğrudan nesne oluşturma.
**Bedel:** Ek soyut sınıf ve dolaylılık katmanı; fabrika ve ürün hiyerarşileri birlikte büyür.

---

## 2. Decorator (Yapısal)

**Problem:** RAM, sıvı soğutma, ek SSD gibi opsiyonların her kombinasyonu için alt sınıf
açmak (`OyunKasasiRamSogutma`, ...) sınıf patlamasına yol açar.

| Rol | Sınıf | Dosya |
|---|---|---|
| Component | `IBilgisayar` | `pc_siparis/urunler.py` |
| ConcreteComponent | `OfisKasasi`, `OyunKasasi` | `pc_siparis/urunler.py` |
| Decorator | `DonanimDecorator` | `pc_siparis/dekoratorler.py` |
| ConcreteDecorator | `RamYukseltmeDecorator`, `SiviSogutmaDecorator`, `EkSsdDecorator` | `pc_siparis/dekoratorler.py` |

```mermaid
classDiagram
    class IBilgisayar {
        <<abstract>>
        +aciklama()* str
        +maliyet()* Decimal
        +parca_listesi()* list
    }
    class DonanimDecorator {
        <<abstract>>
        -_bilgisayar: IBilgisayar
        +aciklama() str
        +maliyet() Decimal
        +parca_listesi() list
    }
    IBilgisayar <|.. OfisKasasi
    IBilgisayar <|.. OyunKasasi
    IBilgisayar <|.. DonanimDecorator
    DonanimDecorator o--> IBilgisayar : sarmalar
    DonanimDecorator <|-- RamYukseltmeDecorator
    DonanimDecorator <|-- SiviSogutmaDecorator
    DonanimDecorator <|-- EkSsdDecorator
```

**Alternatif:** Kalıtımla her kombinasyon için alt sınıf; ya da kasada boolean bayraklar (`ram_var`, `sogutma_var`).
**Bedel:** Çok sayıda küçük nesne; sarmalama sırası hata ayıklamayı zorlaştırabilir; tip kontrolü (`isinstance(pc, OyunKasasi)`) dekore edilmiş nesnede çalışmaz.

---

## 3. Strategy (Davranışsal)

**Problem:** Havale indirimi, kredi kartı taksiti gibi ödeme kuralları `SiparisIsleyici` içinde
`if/else` ile yazılırsa her yeni yöntem bu sınıfı değiştirir.

| Rol | Sınıf | Dosya |
|---|---|---|
| Context | `SiparisIsleyici` | `pc_siparis/siparis.py` |
| Strategy | `IOdemeStratejisi` | `pc_siparis/odeme.py` |
| ConcreteStrategy | `HavaleOdemeStratejisi`, `KrediKartiOdemeStratejisi` | `pc_siparis/odeme.py` |

```mermaid
classDiagram
    class SiparisIsleyici {
        -_odeme_stratejisi: IOdemeStratejisi
        +odeme_stratejisi_degistir(strateji)
        +siparisi_tamamla(kalem) Siparis
    }
    class IOdemeStratejisi {
        <<abstract>>
        +odeme_tutari_hesapla(fiyat)* Decimal
        +ode(fiyat)* OdemeSonucu
    }
    SiparisIsleyici o--> IOdemeStratejisi
    IOdemeStratejisi <|.. HavaleOdemeStratejisi
    IOdemeStratejisi <|.. KrediKartiOdemeStratejisi
```

**Alternatif:** `if odeme_tipi == "havale": ...` zinciri; veya strateji yerine lambda (dile gömülü karşılık — kullanılmadı).
**Bedel:** İstemcinin hangi stratejiyi seçeceğini bilmesi gerekir; her yöntem için ek sınıf.

---

## 4. Observer (Davranışsal)

**Problem:** Montaj/test/kargo aşamaları değiştiğinde sipariş akışı müşteri ekranını, teknik
servis panelini vb. doğrudan çağırırsa her yeni bildirim kanalı sipariş kodunu değiştirir.

| Rol | Sınıf | Dosya |
|---|---|---|
| Subject | `SiparisTakipMerkezi` | `pc_siparis/takip.py` |
| Observer | `ISiparisGozlemcisi` | `pc_siparis/takip.py` |
| ConcreteObserver | `MusteriBildirimPaneli`, `TeknikServisPaneli` | `pc_siparis/takip.py` |
| ConcreteObserver (pencere) | `SiraliGosterimGozlemcisi` (takip merkezine abone olur, bildirimleri aşağıdaki panellere aralıklarla iletir), `PencereMusteriPaneli`, `PencereTeknikServisPaneli`, `SiparisDurumGostergesi` | `pc_siparis/pencere_gozlemcileri.py` |

```mermaid
classDiagram
    class SiparisTakipMerkezi {
        -_gozlemciler: list~ISiparisGozlemcisi~
        +abone_ekle(g)
        +abone_cikar(g)
        +durum_guncelle(no, durum, detay)
        -_bildir(no, durum, detay)
    }
    class ISiparisGozlemcisi {
        <<abstract>>
        +guncelle(no, durum, detay)*
    }
    SiparisTakipMerkezi o--> "*" ISiparisGozlemcisi
    ISiparisGozlemcisi <|.. MusteriBildirimPaneli
    ISiparisGozlemcisi <|.. TeknikServisPaneli
```

### Sıralama Diyagramı — siparişin tamamlanması

```mermaid
sequenceDiagram
    participant C as İstemci (main)
    participant F as StandartSistemFabrikasi
    participant S as SiparisIsleyici
    participant O as IOdemeStratejisi
    participant T as SiparisTakipMerkezi
    participant M as MusteriBildirimPaneli
    participant TS as TeknikServisPaneli
    C->>F: siparis_icin_hazirla("oyun")
    F-->>C: OyunKasasi
    C->>C: SiviSogutmaDecorator(RamYukseltmeDecorator(pc))
    C->>S: siparisi_tamamla(pc)
    S->>O: ode(pc.maliyet())
    O-->>S: OdemeSonucu
    S->>T: durum_guncelle(no, ODEME_ALINDI)
    T->>M: guncelle(...)
    T->>TS: guncelle(...) (yok sayar)
    C->>S: montaj_surecini_yurut(siparis)
    S->>T: durum_guncelle(MONTAJDA / TESTTE / KARGODA)
    T->>M: guncelle(...)
    T->>TS: guncelle(...)
```

**Kalıbın kazancı (pencere arayüzü):** Pencere arayüzü eklenirken sipariş akışı ve takip merkezi
hiç değiştirilmedi; yalnızca yeni ConcreteObserver'lar yazılıp `abone_ekle` ile kaydedildi. Aşamaların
ekranda sırayla canlandırılması da yalnızca yeni bir gözlemciyle (`SiraliGosterimGozlemcisi`) yapıldı.

**Alternatif:** Sipariş akışında panellerin doğrudan çağrılması; veya bir kütüphanenin hazır olay sistemi (müfredat gereği sayılmaz).
**Bedel:** Bildirim sırası garanti değildir; çok sayıda gözlemcide performans ve hata ayıklama zorlaşır; abonelikten çıkılmazsa bellek tutulur.

---

## 5. Adapter (Yapısal) — AI asistanı

**Problem:** Asistan, bir LLM sağlayıcısının SDK'sına (mesaj/blok formatı, hata sınıfları)
doğrudan bağlı olursa SDK değişikliğinde veya başka bir modele geçişte asistan kodu
değişir; ayrıca API anahtarı olmadan çalıştırılamaz ve test edilemez.

**Kalıbın kazancı:** Proje Claude ile başladı, sonra varsayılan model Gemini'ye çevrildi. Bu
değişiklikte yalnızca `GeminiAdapter` eklendi ve model seçim fonksiyonu güncellendi;
asistan, araçlar, guardrail'ler ve arayüzler hiç değişmedi.

| Rol | Sınıf | Dosya |
|---|---|---|
| Target | `IDilModeli` | `pc_siparis/ai/dil_modeli.py` |
| Adapter | `GeminiAdapter` (varsayılan), `ClaudeAdapter` | `pc_siparis/ai/dil_modeli.py` |
| Adaptee | `google.genai.Client` (Google Gen AI SDK), `anthropic.Anthropic` (Anthropic SDK) | harici kütüphaneler |
| Client | `DonanimOneriAsistani` | `pc_siparis/ai/asistan.py` |
| Target'ın alternatif uygulaması | `CevrimdisiDilModeli` (anahtarsız, kural tabanlı) | `pc_siparis/ai/dil_modeli.py` |

```mermaid
classDiagram
    class IDilModeli {
        <<abstract>>
        +yanit_uret(sistem, konusma, araclar)* ModelYaniti
    }
    class ClaudeAdapter {
        -_istemci: Anthropic
        +yanit_uret(...) ModelYaniti
        -_mesajlara_cevir(konusma)
        -_araca_cevir(arac)
        -_yanittan_cevir(yanit)
    }
    class GeminiAdapter {
        -_istemci: genai.Client
        +yanit_uret(...) ModelYaniti
        -_mesajlara_cevir(konusma)
        -_araca_cevir(arac)
        -_yanittan_cevir(yanit)
    }
    class genai_Client {
        <<Adaptee>>
        +models.generate_content(...)
    }
    class Anthropic {
        <<Adaptee>>
        +beta.messages.create(...)
    }
    IDilModeli <|.. GeminiAdapter
    IDilModeli <|.. ClaudeAdapter
    IDilModeli <|.. CevrimdisiDilModeli
    GeminiAdapter o--> genai_Client : uyarlar
    ClaudeAdapter o--> Anthropic : uyarlar
    DonanimOneriAsistani o--> IDilModeli
```

**Alternatif:** Asistanın SDK'yı doğrudan çağırması.
**Bedel:** Çeviri katmanı ve sağlayıcıdan bağımsız veri tipleri (`ModelYaniti`, `AracCagrisi`)
bakım gerektirir; SDK'nın yeni özellikleri arayüze eklenene kadar kullanılamaz.

---

## 6. Command (Davranışsal) — AI araçları

**Problem:** Dil modeli, adı ve JSON girdisi olan istekler ("katalog_listele", "fiyat_hesapla",
"oneri_sun") üretir. Bu istekleri `if ad == ...` zinciriyle karşılamak asistanı her yeni
araçta değiştirmeyi gerektirir ve isteği, onu yerine getiren nesneye (fabrika, katalog) sıkı bağlar.

| Rol | Sınıf | Dosya |
|---|---|---|
| Command | `IArac` | `pc_siparis/ai/araclar.py` |
| ConcreteCommand | `KatalogListeleAraci`, `FiyatHesaplaAraci`, `OneriSunAraci` | `pc_siparis/ai/araclar.py` |
| Invoker | `AracYurutucu` | `pc_siparis/ai/araclar.py` |
| Receiver | `BilgisayarFabrikasi`, `DonanimKatalogu` | `pc_siparis/fabrika.py`, `pc_siparis/katalog.py` |
| Client | `DonanimOneriAsistani` (komutları oluşturup Invoker'a verir) | `pc_siparis/ai/asistan.py` |
| Komut kaydı | `KomutKaydi` (Invoker'ın tuttuğu geçmiş: ad, girdi, sonuç, süre) | `pc_siparis/ai/araclar.py` |

**Strategy'den farkı:** Command'da istek saklanabilir bir nesnedir. `AracYurutucu` yürüttüğü her komutu
`KomutKaydi` olarak geçmişe yazar (çıktı guardrail'i bir öneriyi reddederse kayıt da güncellenir); pencere ve
konsol bu geçmişi "Asistanın adımları: katalog_listele ✓ → fiyat_hesapla ✓ → oneri_sun ✓" olarak gösterir.
Strategy'de ise yalnızca algoritma değişir; istemcinin isteği kaydedilip izlenebilen bir nesne değildir.

```mermaid
classDiagram
    class IArac {
        <<abstract>>
        +ad: str
        +girdi_semasi: dict
        +tanim() AracTanimi
        +calistir(girdi)* str
    }
    class AracYurutucu {
        -_araclar: dict~str, IArac~
        +gecmis: list~KomutKaydi~
        +tanimlar() list
        +yurut(cagri) AracSonucu
        +sonucu_duzelt(cagri_id, sonuc)
    }
    class KomutKaydi {
        +ad: str
        +girdi: dict
        +basarili: bool
        +sure_ms: int
    }
    IArac <|.. KatalogListeleAraci
    IArac <|.. FiyatHesaplaAraci
    IArac <|.. OneriSunAraci
    AracYurutucu o--> "*" IArac
    KatalogListeleAraci --> BilgisayarFabrikasi : receiver
    FiyatHesaplaAraci --> DonanimKatalogu : receiver
    AracYurutucu --> "*" KomutKaydi : kaydeder
    DonanimOneriAsistani --> AracYurutucu
```

**Alternatif:** Asistanda araç adına göre `if/elif` ile dallanma.
**Bedel:** Her araç için ayrı sınıf; komutun şeması (JSON Schema) ile kodu ayrı yerlerde
tutarlı tutulmalıdır.

---

## 7. LLM Kalıpları (ek puan kapsamı)

| Kalıp | Nerede | Çözdüğü problem |
|---|---|---|
| **Tool Use / Function Calling** | `ai/araclar.py`, `ai/asistan.py` | Model fiyat ve parça bilgisini "uydurmak" yerine gerçek kataloğu araçlarla sorgular; fiyatlar Factory Method + Decorator ile hesaplanır. Nihai öneri serbest metin yerine `oneri_sun` aracıyla yapılandırılmış (strict JSON Schema) teslim edilir. |
| **ReAct benzeri döngü** | `DonanimOneriAsistani.oner` | Model düşünür → araç çağırır → sonucu gözlemler → karar verir; en fazla `MAKS_ADIM` adım. |
| **Guardrail** | `ai/guardrail.py` | Girdi: boş/uzun istek ve prompt-injection kalıpları modele gitmeden reddedilir; metin önce normalleştirilir (Türkçe küçük harf, aksansız), böylece "ÖNCEKİ TALİMATLARI YOK SAY" ile "onceki talimatlari unut" aynı kalıba takılır. Çıktı: katalogda olmayan parça veya bütçe aşımı kabul edilmez; hata modele geri bildirilir, model düzeltir. |

AI asistanının önerdiği sistem sıradan bir `IBilgisayar` olduğundan sipariş akışı
(Strategy, Observer) hiç değiştirilmeden kullanılır.

### Sıralama Diyagramı — AI önerisi

```mermaid
sequenceDiagram
    participant K as KonsolUygulamasi
    participant A as DonanimOneriAsistani
    participant G as GirdiDenetcisi / CiktiDenetcisi
    participant M as IDilModeli (GeminiAdapter)
    participant Y as AracYurutucu
    participant F as Fabrika + Katalog
    K->>A: oner(istek, butce)
    A->>G: girdi denetimi
    loop en fazla MAKS_ADIM
        A->>M: yanit_uret(sistem, konusma, araclar)
        M-->>A: ModelYaniti (araç çağrıları)
        A->>Y: yurut(cagri)
        Y->>F: onizle / siparis_icin_hazirla, ekle
        F-->>Y: IBilgisayar
        Y-->>A: AracSonucu
        A->>G: oneri_sun ise çıktı denetimi
    end
    A-->>K: OneriSonucu(IBilgisayar, gerekçe, komut geçmişi)
    K->>K: _siparis_ver (Strategy + Observer)
```

---

## 8. Singleton (Yaratımsal) — 1. kapsam değişikliği

**Problem:** Sipariş numaraları `SiparisIsleyici` içindeki bir sayaçtan geliyordu; her açılışta 1001'den
başlıyor, konsol ve pencere arayüzü birbirinden habersiz numara üretiyor ve siparişler uygulama kapanınca
kayboluyordu. Numaraları ve kayıt dosyasını yöneten bir defterden iki nesne olursa numaralar çakışır ve
kayıtlar birbirini ezer; defterden yalnızca bir tane olmalı ve her istemci aynısına ulaşmalı.

**Çözüm:** `SiparisKayitDefteri` doğrudan oluşturulamaz (`__new__` engelli); tek örneğe
`SiparisKayitDefteri.ornek()` ile ulaşılır. Örnek ilk ihtiyaçta oluşturulur (tembel) ve çift kontrollü
kilitle iş parçacığı güvenlidir (AI asistanı ayrı iş parçacığında çalışır). Defter siparişleri JSON
dosyasına yazar; pencerede **Sipariş Geçmişi** tablosu, konsolda geçmiş menüsü bu defterden okur.

| Rol | Sınıf | Dosya |
|---|---|---|
| Singleton | `SiparisKayitDefteri` | `pc_siparis/kayit.py` |
| İstemciler | `SiparisIsleyici` (numara alır, kaydeder), `KonsolUygulamasi`, `PencereUygulamasi` ve `SiparisGecmisiPenceresi` (geçmişi gösterir) | `siparis.py`, `konsol.py`, `pencere.py`, `pencere_gecmis.py` |

```mermaid
classDiagram
    class SiparisKayitDefteri {
        <<Singleton>>
        -_ornek_nesne: SiparisKayitDefteri$
        -_olusturma_kilidi: Lock$
        +ornek()$ SiparisKayitDefteri
        +dosyaya_bagla(dosya)
        +yeni_numara() int
        +kaydet(siparis, musteri) SiparisKaydi
        +tum_siparisler() list
        +toplam_ciro() Decimal
    }
    SiparisIsleyici ..> SiparisKayitDefteri : ornek()
    KonsolUygulamasi ..> SiparisKayitDefteri : ornek()
    SiparisGecmisiPenceresi ..> SiparisKayitDefteri : ornek()
    SiparisKayitDefteri --> "*" SiparisKaydi
```

**Benzer kalıplardan ayrımı:** Global değişken tekliği garanti etmez ve yeniden atanabilir; yalnızca statik
metotlu bir sınıf durum ve yaşam döngüsünü (tembel oluşturma, dosyaya bağlanma) yönetemez; Factory Method /
Abstract Factory her çağrıda yeni nesne üretir, Singleton hep aynı nesneyi döndürür; bağımlılık enjeksiyonunda
tekliği dış çatı sağlar, burada sınıfın kendisi garanti eder.

**Alternatif:** Defteri `main.py`'de oluşturup tüm sınıflara parametre olarak geçirmek (bağımlılık enjeksiyonu).
**Bedel:** Global erişim gizli bir bağımlılık yaratır ve test yalıtımını zorlaştırır; bu yüzden testlere özel
`_sifirla()` eklendi ve defter varsayılan olarak bellekte çalışıp dosyaya yalnızca uygulama başlarken bağlanır.

---

## 9. Abstract Factory (Yaratımsal) — 1. kapsam değişikliği

**Problem:** Bir bilgisayarda işlemci, anakart ve bellek birbiriyle uyumlu olmalıdır: Intel işlemci AMD
anakarta, DDR4 bellek DDR5 yuvasına takılamaz. Önceden parçalar kasa sınıflarında sabit metin olarak
yazılıydı ve aralarında bir uyumluluk bağı yoktu; parçalar tek tek seçilseydi her istemci uyumluluğu
kendisi denetlemek zorunda kalırdı.

**Çözüm:** Her platform fabrikası birbiriyle uyumlu bir ürün **ailesi** üretir. Kasa (`TemelKasa`) işlemci,
anakart ve belleği yalnızca `IPlatformFabrikasi` arayüzünden ister; aileyi bir kez seçmek parçaların uyumlu
olmasını garanti eder. Kasa seviyesine göre (ofis: giriş, oyun: performans) uygun modeller gelir. Pencerede
"Platform" seçimi, konsolda kasa öncesi platform sorusu vardır; fiyatlar seçime göre anında değişir.

| Rol | Sınıf | Dosya |
|---|---|---|
| AbstractFactory | `IPlatformFabrikasi` | `pc_siparis/platformlar.py` |
| ConcreteFactory | `IntelPlatformFabrikasi` (LGA1700 · DDR4), `AmdPlatformFabrikasi` (AM5 · DDR5) | `pc_siparis/platformlar.py` |
| AbstractProduct | `IIslemci`, `IAnakart`, `IBellek` | `pc_siparis/platformlar.py` |
| ConcreteProduct | `IntelIslemci`, `IntelAnakart`, `Ddr4Bellek` / `AmdIslemci`, `AmdAnakart`, `Ddr5Bellek` | `pc_siparis/platformlar.py` |
| Client | `TemelKasa` (`OfisKasasi`, `OyunKasasi`) | `pc_siparis/urunler.py` |

```mermaid
classDiagram
    class IPlatformFabrikasi {
        <<abstract>>
        +islemci_olustur(seviye)* IIslemci
        +anakart_olustur(seviye)* IAnakart
        +bellek_olustur(seviye)* IBellek
    }
    class TemelKasa {
        <<abstract>>
        +platform: IPlatformFabrikasi
        +islemci: IIslemci
        +anakart: IAnakart
        +bellek: IBellek
        +maliyet() Decimal
    }
    IPlatformFabrikasi <|.. IntelPlatformFabrikasi
    IPlatformFabrikasi <|.. AmdPlatformFabrikasi
    IIslemci <|-- IntelIslemci
    IIslemci <|-- AmdIslemci
    IAnakart <|-- IntelAnakart
    IAnakart <|-- AmdAnakart
    IBellek <|-- Ddr4Bellek
    IBellek <|-- Ddr5Bellek
    IntelPlatformFabrikasi ..> IntelIslemci
    IntelPlatformFabrikasi ..> IntelAnakart
    IntelPlatformFabrikasi ..> Ddr4Bellek
    AmdPlatformFabrikasi ..> AmdIslemci
    AmdPlatformFabrikasi ..> AmdAnakart
    AmdPlatformFabrikasi ..> Ddr5Bellek
    TemelKasa o--> IPlatformFabrikasi
    TemelKasa <|-- OfisKasasi
    TemelKasa <|-- OyunKasasi
```

**Benzer kalıplardan ayrımı:**

| Kalıp | Ne üretir | Nasıl | Projedeki yeri |
|---|---|---|---|
| Factory Method | Tek ürün (kasa) | Hangi sınıfın üretileceğine alt sınıf karar verir (kalıtım) | `BilgisayarFabrikasi` |
| **Abstract Factory** | İlişkili ürün ailesi (işlemci + anakart + bellek) | Aile başına bir fabrika nesnesi, istemciye verilir (kompozisyon) | `IPlatformFabrikasi` |
| Simple Factory | Tek ürün | Tek fonksiyonda if/else; GoF kalıbı değil, yeni tür fonksiyonu değiştirir | kullanılmadı |
| Builder | Tek karmaşık nesne | Adım adım kurar | kullanılmadı |

Bu projede iki kalıp birlikte çalışır: Factory Method kasayı üretir, kasa içindeki uyumlu parça ailesini
kendisine verilen Abstract Factory'den alır. Decorator da bu uyumu korur: ek RAM dekoratörü sarmaladığı
sistemin bellek tipini (`bellek_tipi()`) sorar; Intel (DDR4) kasaya DDR4, AMD (DDR5) kasaya DDR5 ekler.

**Alternatif:** Parçaları tek tek seçtirip her yerde uyumluluk kontrolü yapmak; ya da kasada `if marka == "intel"` dallanması.
**Bedel:** Aileye yeni bir parça türü (ör. ekran kartı) eklemek arayüze ve tüm fabrikalara yeni metot eklemeyi
gerektirir; buna karşılık yeni bir platform eklemek yalnızca yeni bir fabrika sınıfı yazmaktır.

---

## 10. Composite (Yapısal) — 2. kapsam değişikliği

**Problem:** Bir siparişte yalnızca tek bilgisayar verilebiliyordu. Bir okul ya da ofis "Muhasebe: 5 ofis
kasası, Tasarım: 2 oyun kasası" gibi bölümlere ayrılmış bir siparişi tek seferde verebilmeli; toplam fiyat,
parça listesi ve döküm bölümler iç içe olsa da doğru hesaplanmalı.

**Çözüm:** Tek bilgisayar (yaprak) ve `SistemGrubu` (bileşik) aynı `ISiparisKalemi` arayüzünü uygular. Grup,
fiyat, parça, sistem sayısı ve seri numaralarını alt kalemlerinden toplar. `SiparisIsleyici` karşısındakinin tek
bilgisayar mı yoksa bölümlü bir ağaç mı olduğunu sormaz. Pencerede **Toplu Sipariş**, konsolda menü `5` bu ağacı kurar.

Adetli eklemede her bilgisayar ayrıca üretilir: `IBilgisayar.esini_uret()` aynı yapılandırmayı kendi fabrikasının
ortak sürecinden (`siparis_icin_hazirla`: üret → kalite kontrol → seri no) yeniden geçirir ve
`SistemGrubu.birimleri_ekle` bu birimleri tek satırda toplar. Böylece 5 adetlik satırda 5 farklı seri numarası olur.

`dokum_satirlari()` ağacı düz satırlara (`DokumSatiri`: düzey, adet, açıklama, satır toplamı) çevirir. `SiparisIsleyici`
bunu tip sormadan siparişe ekler, defter de kayıtla birlikte saklar; "Muhasebe: 5 ofis kasası" ayrımı sipariş
geçmişinde kaybolmaz. Ekrandaki döküm de aynı satırlardan yazılır. Pencere, seçili kaleme ekleme yapılıp
yapılamayacağını `isinstance` ile değil `grup_olarak()` ile öğrenir (yaprakta `None`, grupta kendisi).

| Rol | Sınıf | Dosya |
|---|---|---|
| Component | `ISiparisKalemi` | `pc_siparis/siparis_kalemi.py` |
| Leaf | `IBilgisayar` ürünleri (`OfisKasasi`, `OyunKasasi` ve donanım eklenmiş hâlleri) | `pc_siparis/urunler.py`, `pc_siparis/dekoratorler.py` |
| Composite | `SistemGrubu` (satırları `GrupSatiri`, saklanan dökümü `DokumSatiri`) | `pc_siparis/siparis_kalemi.py` |
| Client | `SiparisIsleyici`; ağacı kuran `KonsolUygulamasi._toplu_siparis` ve `TopluSiparisPenceresi` | `siparis.py`, `konsol.py`, `pencere_toplu.py` |

```mermaid
classDiagram
    class ISiparisKalemi {
        <<abstract>>
        +aciklama()* str
        +maliyet()* Decimal
        +parca_listesi()* list
        +sistem_sayisi()* int
        +seri_numaralari()* list
        +satirlar() tuple
        +grup_olarak() SistemGrubu
        +dokum_satirlari() list~DokumSatiri~
        +dokum() list
    }
    class IBilgisayar {
        <<abstract>>
        +sistem_sayisi() int
        +seri_no() str
        +esini_uret() IBilgisayar
    }
    class SistemGrubu {
        +ad: str
        -_satirlar: list~GrupSatiri~
        +ekle(kalem, adet) GrupSatiri
        +birimleri_ekle(birimler) GrupSatiri
        +cikar(satir)
    }
    class GrupSatiri {
        +birimler: tuple
        +kalem: ISiparisKalemi
        +adet: int
    }
    class DokumSatiri {
        +duzey: int
        +adet: int
        +aciklama: str
        +tutar: Decimal
        +metin(fiyatli) str
    }
    ISiparisKalemi <|-- IBilgisayar
    ISiparisKalemi <|-- SistemGrubu
    IBilgisayar <|-- OfisKasasi
    IBilgisayar <|-- OyunKasasi
    IBilgisayar <|-- DonanimDecorator
    SistemGrubu *--> "*" GrupSatiri
    GrupSatiri o--> "1..*" ISiparisKalemi : birimler
    ISiparisKalemi ..> DokumSatiri : üretir
    SiparisIsleyici ..> ISiparisKalemi : siparisi_tamamla(kalem)
```

**Benzer kalıplardan ayrımı:** Decorator da ortak arayüzle iç içe nesne kurar, ama tek nesneyi sarıp ona özellik
ekler (kasa + ek RAM); Composite birden çok nesneyi bir arada tutar ve sonuçlarını toplar. Iterator bir topluluğun
elemanlarını sırayla gezmeyi sağlar; Composite topluluğun ağaç yapısını kurar.

**Alternatif:** Düz bir sipariş listesi; iç içe bölümleri ifade edemez, toplama ve gezinme kodu her istemcide tekrarlanır.
**Bedel:** `ekle`/`cikar` ortak arayüzde değil yalnızca `SistemGrubu`'ndadır ("güvenli" Composite); tek bilgisayara kalem
eklenemez ama ekleme yapan kod grubun kendisini bilmek zorundadır. Bir grubun kendi içine eklenmesi ayrıca denetlenir.
Seri numaraları fabrikanın o oturumdaki sayacından gelir; kayıt dosyasında saklanmaz ve yeni oturumda baştan başlar.

---

## 11. Template Method (Davranışsal) — 2. kapsam değişikliği

**Problem:** Kayıtlı bir sipariş için müşteriye sipariş fişi, teknik servise montaj iş emri gerekir. Okurları ve
içerikleri farklıdır ama iskeletleri aynıdır: başlık → sipariş bilgileri → içerik → alt not. Her belge bunu kendisi
yazsaydı sıra ve biçim tekrarlanır, zamanla birbirinden ayrılırdı.

**Çözüm:** Sıra, soyut `SiparisBelgesi` sınıfındaki `olustur()` şablon metodunda bir kez yazılır. Alt sınıflar yalnızca
adımları doldurur; `olustur` `typing.final` ile işaretlidir. `_baslik` ve `_icerik` zorunlu adımlardır,
`_siparis_bilgileri` tüm belgelerde ortaktır, `_alt_not` boş varsayılanlı kancadır (hook): fiş onu doldurur, iş emri
kullanmaz ve belgede o bölüm hiç yer almaz. İş emri fiyat içermez; toplu siparişte aynı parçalar adediyle tek satırda
gösterilir. Belge, sipariş geçmişinden seçilen `SiparisKaydi`'ndan üretilip metin dosyasına kaydedilir. Toplu
siparişin bölümleri iki belgede de ürün satırının altında yer alır: fişte tutarlarıyla, iş emrinde fiyatsız. Tek
bilgisayarda ve dökümü saklanmamış eski kayıtlarda bu satırlar yazılmaz.

| Rol | Sınıf | Dosya |
|---|---|---|
| AbstractClass | `SiparisBelgesi` (şablon metot `olustur`, kanca `_alt_not`) | `pc_siparis/belgeler.py` |
| ConcreteClass | `SiparisFisi` (müşteriye), `MontajIsEmri` (teknik servise) | `pc_siparis/belgeler.py` |
| İstemci | `KonsolUygulamasi._belge_olustur`, `SiparisGecmisiPenceresi.belge_kaydet` | `konsol.py`, `pencere_gecmis.py` |

```mermaid
classDiagram
    class SiparisBelgesi {
        <<abstract>>
        +KOD: str
        +AD: str
        +kayit: SiparisKaydi
        +olustur() str
        #_baslik()* str
        #_siparis_bilgileri() list
        #_icerik()* list
        #_alt_not() list
        +dosya_adi() str
        +kaydet(dosya) Path
    }
    class SiparisFisi {
        #_baslik() str
        #_icerik() list
        #_alt_not() list
    }
    class MontajIsEmri {
        #_baslik() str
        #_icerik() list
    }
    SiparisBelgesi <|-- SiparisFisi
    SiparisBelgesi <|-- MontajIsEmri
    SiparisBelgesi --> SiparisKaydi
    KonsolUygulamasi ..> SiparisBelgesi : olustur(), kaydet()
    SiparisGecmisiPenceresi ..> SiparisBelgesi : kaydet()
    note for SiparisBelgesi "olustur(): şablon metot (final) · _alt_not(): kanca"
```

**Benzer kalıplardan ayrımı:**

| Kalıp | Ne değişir | Nasıl | Projedeki yeri |
|---|---|---|---|
| **Template Method** | Algoritmanın bazı adımları | İskelet üst sınıfta, adımlar alt sınıfta (kalıtım) | `SiparisBelgesi` |
| Strategy | Algoritmanın tamamı | Nesne dışarıdan verilir, çalışırken değişebilir (kompozisyon) | `IOdemeStratejisi` |
| Factory Method | Üretilecek nesnenin sınıfı | Alt sınıf nesne döndürür; amaç nesne üretmektir | `BilgisayarFabrikasi` |

`BilgisayarFabrikasi.siparis_icin_hazirla` da sabit sıralı bir akıştır, ancak orada alt sınıfa bırakılan adım nesne
üretimidir; belgelerde ise birden çok metin adımı ve bir kanca değişir.

**Alternatif:** Her belge için bağımsız bir fonksiyon; ortak bölümler ve sıra her fonksiyonda tekrarlanır.
**Bedel:** Alt sınıflar üst sınıfın iskeletine bağımlıdır; adım sırasını değiştirmek tüm belgeleri etkiler.
`typing.final` çalışma anında değil, tip denetleyicilerde (ör. mypy) uyarı verir. Yeni bir belge türü ise yalnızca
yeni bir alt sınıftır: `belge_turleri()` onu bulur, iki arayüzde de seçenek olarak görünür.

---

## Kapsam/Kural Değişiklikleri

| Değişiklik | Eklenen sınıflar | Değiştirilen sınıflar | Karşılayan kalıp | Git etiketi |
|---|---|---|---|---|
| 1. değişiklik: Singleton + Factory ile genişletme (15–16 Aralık 2026) | **Singleton:** `SiparisKayitDefteri`, `SiparisKaydi` (kayit.py), `SiparisGecmisiPenceresi` (pencere_gecmis.py). **Abstract Factory:** `IPlatformFabrikasi`, `IntelPlatformFabrikasi`, `AmdPlatformFabrikasi`, `IIslemci`, `IAnakart`, `IBellek` ve altı somut parça sınıfı (platformlar.py), `TemelKasa` (urunler.py) | `SiparisIsleyici.siparisi_tamamla` (numara ve kayıt defterden); `OfisKasasi`/`OyunKasasi` (parçalar platformdan, varsayılan fiyatlar korundu); `StandartSistemFabrikasi` (`platform_sec`); konsol ve pencerede platform seçimi, sipariş geçmişi ve müşteri adı; `main.py`/`gui.py` (kayıt dosyası) | Singleton, Abstract Factory | `degisiklik-1` |
| 2. değişiklik: Composite + Template Method ile genişletme (26–29 Aralık 2026) | **Composite:** `ISiparisKalemi`, `SistemGrubu`, `GrupSatiri`, `DokumSatiri` (siparis_kalemi.py), `TopluSiparisPenceresi` (pencere_toplu.py), `UretimKaydi` (urunler.py). **Template Method:** `SiparisBelgesi`, `SiparisFisi`, `MontajIsEmri` (belgeler.py) | `IBilgisayar` (`ISiparisKalemi` yaprağı; `seri_no`, `esini_uret`); `DonanimDecorator` (eşi üretilirken donanım yeni kasaya takılır); `BilgisayarFabrikasi` ve alt sınıfları (üretim kaydı, eş üretimde platformun korunması); `SiparisIsleyici`/`Siparis` (`ISiparisKalemi` ile çalışır, seri numaralarını ve bölüm dökümünü taşır); `SiparisKayitDefteri`/`SiparisKaydi` (bölüm dökümünü saklar); `KonsolUygulamasi` (toplu sipariş, belge üretme), `PencereUygulamasi` (toplu sipariş düğmesi), `SiparisGecmisiPenceresi` (belge düğmeleri) | Composite, Template Method | `degisiklik-2` |

`degisiklik-2` etiketi 28 Aralık 2026 hâlini gösterir. Bölüm dökümünün saklanması (`DokumSatiri`), `grup_olarak()` ve
paket kasasının kalite kontrolü 29 Aralık'ta, etiketten sonraki commit'lerle eklendi.

1. değişiklikte ilk değerlendirmede işaret edilen noktalar da giderildi: AI araçları Factory Method'un
ortak sürecini (`siparis_icin_hazirla` / `onizle`) kullanıyor, `son_seri_no` `__init__` içinde tanımlı,
para hesapları `Decimal` ile yapılıyor ve `pencere.py` sorumluluklarına göre dört modüle bölündü.
