# Doküman üreteçleri

Word belgeleri bu betiklerle üretilir; elle düzenlenmez. UML görselleri `docs/KALIP_HARITASI.md`
içindeki Mermaid kaynaklarından (`docs/uml/*.mmd`) Mermaid CLI ile çizilir.

| Betik | Ürettiği belge |
|---|---|
| `rapor_olustur.js` | `docs/Tasarim_Raporu.docx` (tasarım raporu, Kalıp Haritası) |
| `degisiklik1_belge.js` | `docs/Proje_Degisikligi_1.docx` (1. kapsam değişikliği, 1 sayfa) |
| `degisiklik2_belge.js` | `docs/Proje_Degisikligi_2.docx` (2. kapsam değişikliği, 1 sayfa) |

```bash
npm install docx@9
node docs/arac/rapor_olustur.js
node docs/arac/degisiklik1_belge.js
node docs/arac/degisiklik2_belge.js
```

Word'de açtıktan sonra içindekiler tablosunu güncellemek için tabloya sağ tıklayıp **Alanı Güncelleştir** seçilir.
