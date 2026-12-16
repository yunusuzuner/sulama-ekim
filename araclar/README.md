# Veri hazırlama betikleri

`data.json` bu betiklerle üretildi. Betikler **başvuru amaçlıdır**: ilk üretimde bulut çalışma ortamındaki ara dosyaları (`*.pkl`, MicroStation döküm JSON'ları) okuyorlardı. Yeniden kullanmak için dosya yollarını kendi klasörüne göre düzeltmen gerekir.

## Kaynaklar (MicroStation)
- **Kadastro:** `2027_BORU_ÇALIŞMASI.dgn` dosyasına referanslı `KANDIRA.DGN` ve İzmit kadastro DGN'i. Parsel poligonları (Shape) ve ada/parsel yazıları (Text).
- **Sulama hatları:** `MSUYU_*` tabakaları (DF, PE, ÇELİK, KORUGE, O-PVC, B, BA, PVC; tabaka adında çap).
- **Sulama alanı:** kullanıcının çizdiği `SULAMA_ALANI` sınırı.
- **Kırsal yerleşim alanları:** imar planından alınan kırsal yerleşim poligonları.
- **Mahalle sınırları ve adları:** `BEL_MAH_SıNıRı`, `KÖY_SıNıRı` tabakaları ve mahalle ad yazıları.

Dökümler MicroStation MCP köprüsüyle (`ms_elemanlar`, `ayrinti:true`) JSON olarak alındı (`C:\ma\_izgaz_metraj\`).

## Akış
1. `eski/1_parsel_secimi_a.py`: İki referanstaki aynı parselleri ayıklar (alan farkı <%1 ve örtüşme >%98). Ada/parsel etiketlerini ve mahalleyi bağlar.
2. `eski/2_parsel_secimi_b.py`: Sulama alanı ile parsel kesişimi.
3. `eski/3_kirsal_haric_b3.py`: **Bölmeden seçim.** Parsel alanının ≥%50'si sulama alanındaysa parsel bütünüyle seçilir. Kırsal yerleşim içindekiler hariç tutulur (`durum=2`).
4. `prep.py`: `data.json` üretir. Sulama alanına 5 km'den uzak parseller ve kuzey uçtaki Sakarya tarafı atılır. Koordinatlar EPSG:5254 → WGS84 dönüştürülür ve fark kodlanır (bkz. `docs/VERI_FORMATI.md`).
5. `eski/mk_local.py`: Veriyi `index.html` içine gömerek tek dosya yerel sürüm (`yerel/SULAMA_EKIM_PLANI_HIBRIT.html`) üretir.
6. `eski/mk_fire.py`: Firebase sürümünü (`index.html`) üretmek için kullanılan dönüştürücü. Artık `index.html` doğrudan düzenleniyor; bu betik yalnız tarihçe için duruyor.

Gerekli paketler: `shapely`, `pyproj`.

## Veriyi güncelleme
1. Yeni `data.json` üret.
2. **Kimlik sürekliliğini kontrol et.** `p[i][6]` (`K…`/`I…` + eleman id) eski veriyle aynı kalmalı. DGN yeniden çizildiyse id'ler değişir; o durumda eski kimlik → yeni kimlik eşleme tablosu üretip `kayit/s*` belgelerini taşıyan bir betik yazılmalı.
3. Uygulamada **Yönetim → Parsel verisi → Yükle**.
