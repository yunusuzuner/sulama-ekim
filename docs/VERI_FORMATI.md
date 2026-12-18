# Veri formatı

## 1. `data.json` (parsel + hat verisi)

Tek bir JSON nesnesi, boşluksuz yazılır (~6,9 MB). Firestore'a `veri/p0..p{n-1}` parçaları olarak yüklenir (Yönetim → Parsel verisi).

```json
{ "mah": [...], "lv": [...], "p": [...], "l": [...], "sa": [...], "kr": [...] }
```

| Anahtar | Tip | Açıklama |
|---|---|---|
| `mah` | `string[]` | Mahalle/köy adları (32 adet). Parseller bu diziye indeksle bağlanır. |
| `lv` | `string[]` | Sulama hattı tabaka adları, `MSUYU_` öneki atılmış: `DF_600`, `PE_110`, `CELIK_400`, `KORUGE_300`, `O-PVC_160`, `B_300`, `BA_500`, `PVC_100` … (37 adet). Malzeme rengi önekten seçilir. |
| `p` | `array[]` | Parseller (40.450 adet), aşağıda. |
| `l` | `array[]` | Sulama hatları (2.002 adet): `[lvIndex, uzunluk_m, kodluKoordinat]` |
| `sa` | `array[]` | Sulama alanı sınırı (1 poligon, kodlu koordinat). Bilgi amaçlı çizilir; sulama durumu parselden gelir. |
| `kr` | `array[]` | Kırsal yerleşim alanı poligonları (49 adet, kodlu koordinat). |

### Parsel satırı `p[i]`
```
[durum, ilce, mahIndex, adaParsel, alan_m2, kodluKoordinat, kimlik]
 0      1     2         3          4        5               6
```
| Alan | Değerler |
|---|---|
| `durum` | `0` sulama dışı · `1` sulanan (seçili) · `2` sulama alanı içinde ama kırsal yerleşimde kaldığı için hariç |
| `ilce` | `0` KANDIRA · `1` İZMİT (`ILCE` dizisi) |
| `adaParsel` | `"108/35"` biçiminde etiket; DGN'de bulunamadıysa boş |
| `alan_m2` | Yuvarlanmış parsel alanı |
| `kimlik` | `K` + KANDIRA.DGN eleman id'si ya da `I` + İzmit kadastro DGN eleman id'si. **Kayıtlar bu kimlikle eşleşir; değişirse eski kayıtlar parsele bağlanamaz.** |

Mevcut dağılım: 32.059 dışı · 6.795 sulanan · 1.596 kırsalda hariç.

### Kodlu koordinat
WGS84 boylam/enlem × 10⁷, tamsayı, **farklar** halinde: `[x0, y0, dx1, dy1, dx2, dy2, …]`. Çözme (`index.html` → `dec`):
```js
function dec(a){const o=[];let x=0,y=0;for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];o.push([y/1e7,x/1e7])}return o}
```
Kaynak koordinatlar ITRF96 / TM30 (EPSG:5254); dönüşüm `pyproj` ile yapılır. Poligonlar 0,4 m, hatlar 0,3 m toleransla sadeleştirilmiştir; son nokta tekrarlanmaz.

## 2. Firestore koleksiyonları

| Belge | Alanlar | Kim okur / yazar |
|---|---|---|
| `ayar/kurulum` | `admin` (uid), `t` | Herkes okur; yalnız ilk kurulumda bir kez oluşturulur |
| `users/{uid}` | `kullanici`, `ad`, `rol` (`admin`/`duzenleyici`/`izleyici`), `aktif` (bool), `t` | Yönetici hepsini; kullanıcı kendini okur. Yönetici günceller (kendisi hariç). Silme kapalı. |
| `veri/meta` | `n` (parça sayısı), `boyut`, `t` | Etkin kullanıcı okur, yönetici yazar |
| `veri/p{k}` | `s` (data.json metninin ≤900.000 karakterlik parçası) | aynı |
| `kayit/meta` | `P` = JSON string: `[[w, y, m, n, c, del], ...]` ekin parametreleri (net su mm, ref verim kg/da, süre ay, ad, renk, silindi 0/1) | Etkin kullanıcı okur; admin/düzenleyici yazar |
| `kayit/meta2` | `E` = JSON string: `[[hn, pr, hm, fy], ...]`, `P` ile aynı sırada: varsayılan hasat sayısı, çok yıllık 0/1, çok yıllıkta hasat ayı (1–12), ilk hasat dikimden kaç yıl sonra. `meta` ile aynı batch'te yazılır. Ayrı belgede tutulur; yoksa ekin adına göre varsayılan kullanılır (`EXT0`). | aynı |
| `kayit/s{k}` (k = 0..31) | `m` = JSON string `{kimlik: {h, x}}`, `t`, `u` (son yazan uid) | aynı |

### Kayıt girdisi `m[kimlik]`
```json
{ "h": [[ekinIndex, "2026-04", "2026-08", 85, 60], ...] | null,
  "x": true | false | null }
```
- `h`: ekim geçmişi. `ekinIndex` → `kayit/meta.P` dizisindeki sıra (silinen ekinler de yerini korur).
  Alanlar: ekin, ekim ayı, hasat ayı, verim %, alan payı %. Alan payı (5. alan) parselin yüzde kaçına o ekinin ekildiğidir; aynı dönemde tarlanın bir kısmında bir ekin, kalanında başka ekin olabilir. 5. alanı olmayan eski kayıtlar %100 sayılır (taşıma gerekmez).
  İsteğe bağlı 6. ve 7. alanlar:
  - 6. alan, hasat sayısı (yoksa 1): aynı ekimin kaç kez hasat edildiği. Hasatlar ekim ile son hasat arasına eşit aralıkla yayılır; 3. alan **son** hasat ayıdır.
  - 7. alan, dikim (yoksa tek yıllık ekim): `1` çok yıllık dikim, `2` dikim ayında zaten verimde. Dikimde 2. alan dikim ayı, 3. alan söküm ayıdır (`"9999-12"` = hâlâ dikili), 6. alan yılda kaç hasat olduğudur. Hasatlar saklanmaz; `harv()` ekin ayarından (`hm`, `fy`) her yıl için üretir.
  - Örnek: `[11, "2022-11", "9999-12", 100, 100, 1, 1]` → Kasım 2022'de dikilmiş fındık; hasat 2026'dan itibaren her yıl Ağustos.
  - Referans verim bir hasat içindir (üretim hasat sayısıyla çarpılır). Su ihtiyacı sezon/yıl toplamıdır, hasatlara bölünür.
- `x`: sulama durumunun `data.json` varsayılanından farkı (`true` = sulamaya eklendi, `false` = çıkarıldı). Varsayılana dönünce girdi silinir.
- Parça: `shOf(kimlik) = (Σ h*31 + charCode) >>> 0 % 32`.

Yazma her zaman `runTransaction` ile parçayı okuyup birleştirerek yapılır; iki kullanıcı aynı anda farklı parsellerde çalışırsa birbirini ezmez.

## 3. Dışa aktarma çıktıları
- **CSV (parsel):** `ilce, mahalle, ada_parsel, parsel_alan_m2, ekin, ekim_ay_yil, hasat_ay_yil, alan_payi_yuzde, ekili_alan_donum, verim_yuzde, net_su_mm, su_m3, ref_verim_kg_da, uretim_kg, kayit_turu, hasat_sayisi` (dikim satırlarında `su_m3` ve `uretim_kg` bir yıllık değerdir)
- **CSV (dönem raporu):** `donem_baslangic, donem_bitis, ekin, donemde_ekili_donum, hasat_kaydi, hasat_alani_donum, ort_verim_yuzde, net_su_mm, su_m3, ref_verim_kg_da, uretim_ton`
- **DXF:** TM30 koordinatlarında; her ekin ayrı katman, `PARSEL_NO` ve `EKIN_ADI` yazı katmanları.
- **KML:** WGS84, ekin başına klasör.
