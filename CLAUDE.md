# Sulama Ekim Geçmişi — Claude Code proje notu

Bu dosya Claude Code'un her oturumda okuduğu proje bağlamıdır. Değişiklik yaptıkça güncel tut.

## Proje ne yapıyor
Kocaeli İSU — Kandıra/İzmit sulama alanı (MSUYU sulama hatları çevresi) için parsel bazında **ekim geçmişi takip haritası**.
- Harita üzerinde kadastro parselleri; sulama alanı = **seçili (sulanan) parseller**. Parsel sulamaya eklenip çıkarılabilir.
- Her parsel için ekim geçmişi: ekin, ekim ay/yıl, hasat ay/yıl, verim %, alan payı %. Bir parselde birden çok kayıt tutulur; aynı dönemde tarlanın bölümlerine farklı ekinler (pay %) girilebilir. Alanlar dönüm (da) cinsinden gösterilir.
- Çoklu hasat: aynı ekim x kez hasat edilebilir. Çok yıllık bitkiler (fındık, ceviz…) dikim tarihiyle bir kez girilir, her yıl otomatik hasat sayılır.
- Haritada sorgu: ekine göre, ekili olmayan, hasat edilen vb. parselleri açık bırakır; sonuç çoklu seçime aktarılabilir.
- Dönem seçimi (ay / 3 aylık çeyrek / yıl / özel aralık), döneme göre renklendirme, dönemler arası gezinme ve oynatma.
- Dönem raporu: ekin bazında ekili alan, hasat, ortalama verim, su ihtiyacı (net su mm → m³), üretim (ton); mahalle × ekin tablosu.
- Ayar penceresi: ekin listesi eklenir/silinir; her ekin için renk, net su ihtiyacı (mm), referans verim (kg/da), süre (ay).
- Dışa aktarma: CSV, Excel (SheetJS), DXF (ITRF96 / TM30, EPSG:5254), KML.
- Kullanıcı girişi (Firebase Auth). Roller: `admin` (Yönetici), `duzenleyici` (Düzenleyici), `izleyici` (İzleyici, salt okunur).

**Kullanıcı:** Ahmet Yunus UZUNER, Harita Mühendisi — İSU Genel Müdürlüğü, Etüt ve Plan Proje Dairesi Başkanlığı, Etüd ve Planlama Şube Müdürlüğü. Arayüz ve bütün metinler **Türkçe**.

## Yayın ve altyapı
- Canlı adres: https://yunusuzuner.github.io/sulama-ekim/ (GitHub Pages, `main` dalı, kök klasör).
- Depo: https://github.com/yunusuzuner/sulama-ekim (herkese açık; yalnız kod bulunur).
- Firebase projesi: `sulamatakip` (Spark/ücretsiz plan). Authentication: Email/Password. Firestore: `europe-west3`.
- `firebase-config.js` içindeki web yapılandırması gizli değildir; erişimi `firestore.rules` ve giriş korur.
- Derleme adımı yok: düz HTML + CDN kütüphaneleri. Leaflet 1.9.4, Firebase compat SDK 10.12.2, SheetJS 0.18.5 (Excel dışa aktarmada gerektiğinde yüklenir).

## Dosyalar
| Yol | İçerik |
|---|---|
| `index.html` | Uygulamanın tamamı (CSS + HTML + tek `<script>`). ~64 KB, satırlar yoğun yazılmış. |
| `firebase-config.js` | `window.FIREBASE_CONFIG` |
| `firestore.rules` | Güvenlik kuralları; Firebase konsolunda Rules sekmesine yapıştırılarak yayınlanır. Depoda tutulması yayınlandığı anlamına gelmez. |
| `README.md` | Kurulum (Firebase + GitHub Pages + ilk kurulum) |
| `docs/VERI_FORMATI.md` | `data.json` ve Firestore koleksiyon şeması. Veriye dokunmadan önce oku. |
| `araclar/` | Parsel verisini (data.json) DGN dökümlerinden üreten Python betikleri (başvuru amaçlı; bkz. `araclar/README.md`) |
| `veri/data.json` | **Git dışı.** Parsel + hat verisi (~6,9 MB). Yerel test ve Firestore'a yükleme için. |
| `yerel/SULAMA_EKIM_PLANI_HIBRIT.html` | **Git dışı.** Firebase'siz, veri gömülü, localStorage ile çalışan eski tek dosya sürüm. Başvuru amaçlı. |

## Mimari (index.html)
- **Harita:** Leaflet, `L.canvas` renderer (40 bin poligon için). Altlık: ESRI World Imagery + etiket katmanları (ücretsiz hibrit). OpenStreetMap katmanı kullanıcı isteğiyle kaldırıldı (yüklenmiyordu).
- **Veri:** Açılışta `veri/meta` okunur, `veri/p0..p{n-1}` parçaları (her biri ≤900 KB string) birleştirilip `JSON.parse` edilir → `D`.
- **Durum:**
  - `H[i] = [[ekinIndex, 'YYYY-MM' ekim, 'YYYY-MM' hasat, verim%, pay%, hasatSayısı, dikim], ...]` → parsel i'nin ekim geçmişi. `pay%` (alan payı) isteğe bağlı; yoksa 100 (`PAY(r)`). Raporlarda alan = parsel alanı × pay/100. `hasatSayısı` yoksa 1 (`HN(r)`); `dikim` 1/2 ise çok yıllık kayıt (`PER(r)`), bitişi `OPEN`='9999-12' ise hâlâ dikili. Dönem hasatları `harv(r,pa,pb)` ile hesaplanır.
  - `X[i] = true|false` → parselin sulama durumunun veri dosyasındaki varsayılandan (`p[i][0]===1`) farkı.
  - `CROPS = [{n ad, c renk, w net su mm, y ref verim kg/da, m süre ay, del silindi, hn hasat sayısı, pr çok yıllık, hm hasat ayı, fy ilk hasat yılı}]` → ekin listesi. Silinen ekin kayıtlar bozulmasın diye `del` ile işaretlenir, dizi indeksleri korunur.
- **Senkron:** Kayıtlar `kayit/s0..s31` (32 parça). Parça seçimi: parsel kimliğinin (`p[i][6]`, ör. `K1299`) hash'i (`shOf`). Her değişiklik 1,2 s gecikmeyle (`save` → `push`) **transaction** ile parçaya birleştirilir; `kayit/meta.P` ekin parametreleri, `kayit/meta2.E` çoklu hasat/çok yıllık ayarlarıdır (eski sürüm sayfalar `meta`'yı ezebildiği için ayrı). `onSnapshot` ile başka kullanıcının değişikliği canlı gelir.
- **Geri alma:** `hist` (son 50 adım).
- **Kullanıcılar:** Kullanıcı adı → `kullaniciadi@sulama.local` e-postası. Yönetici yeni kullanıcıyı ikincil bir Firebase app örneğiyle oluşturur (kendi oturumu düşmesin diye). İlk kurulum `ayar/kurulum` belgesi yoksa yapılır.

## Kullanıcının verdiği kararlar (bozma)
1. Parseller **bölünmez**: bir parsel sulama alanıyla ≥%50 örtüşüyorsa bütünüyle sulanan sayılır.
2. **Kırsal yerleşim alanları** sulamadan çıkarıldı (`p[i][0]===2`).
3. Sulama alanı = seçili parseller; ayrı bir "sulama alanı poligonu" çizilmez, parsel ekle/çıkar ile yönetilir.
4. Alan taramaları şeffaf; şeffaflık kaydırıcısı var.
5. Ekim kaydı ay/yıl hassasiyetinde (gün yok).
6. İlk kullanıcı `admin`. Yönetici yeni kullanıcı tanımlar, rol verir, pasif yapar.
7. Referans verim (kg/da) **bir hasat** içindir; su ihtiyacı sezon/yıl toplamıdır. Çok yıllıkta verimsiz ilk yıllar ekin ayarından gelir (su sayılır, üretim sayılmaz). Eski çok yıllık kayıtlar kendiliğinden çevrilmez.
8. Sulama alanının kuzey ucunun ötesi Sakarya ilinde; o bölgenin kadastrosu yok (eksik değil, kapsam dışı).

## Güvenlik kuralları (değiştirme)
- **Parsel/kadastro verisi herkese açık GitHub deposuna konmaz.** `veri/`, `yerel/` git dışıdır; veri yalnız Firestore'da, yalnız giriş yapmış etkin kullanıcılara açıktır.
- Kodda şifre, kullanıcı adı-şifre çifti veya sabit yönetici şifresi bulunmaz.
- Rol kontrolü istemcide değil, `firestore.rules` içinde yapılır; arayüzdeki `RO` bayrağı yalnız kolaylıktır. Yeni bir koleksiyon eklersen kuralını da yaz.

## Yerel geliştirme
```bash
cd sulama-ekim
python -m http.server 8000      # http://localhost:8000
```
- `localhost` Firebase Auth'ta varsayılan yetkili alan adıdır; yerelde gerçek `sulamatakip` veritabanına bağlanır. **Canlı veriyle çalıştığını unutma.** Deneme için ayrı bir Firebase projesi açıp `firebase-config.js`'i geçici değiştirmek ya da Firebase Emulator Suite kullanmak daha güvenli.
- Kurallar: `firebase deploy --only firestore:rules` (Firebase CLI kuruluysa) veya konsoldan yapıştır.
- Yayın: `main` dalına push → GitHub Pages birkaç dakikada günceller.

## Firestore kotaları (Spark)
Günde 50 bin okuma, 20 bin yazma, belge başına 1 MiB. Sayfa her açılışta ~45 okuma yapar (8 veri parçası + 33 kayıt belgesi + kullanıcı/kurulum). Kayıt parçalarından biri 1 MiB'e yaklaşırsa `NSH` artırılmalı ve **mevcut kayıtlar yeni parçalamaya taşınmalı** (aksi halde eski parçadaki kayıtlar görünmez olur).

## Bilinen eksikler / geliştirme fikirleri
- `index.html` tek dosya ve sıkıştırılmış tarzda; büyük değişiklikten önce modüllere ayırmak (ör. `js/harita.js`, `js/senkron.js`, `js/rapor.js`, `js/disa-aktar.js`) bakım kolaylığı sağlar. Derleyici eklemeden ES module olarak ayrılabilir.
- Kullanıcı silme arayüzde yok (pasif yapılır; silme Firebase konsolundan).
- Yönetici başka kullanıcının şifresini sıfırlayamaz (istemci SDK sınırı; Cloud Functions ücretli plan ister).
- Parsel verisi güncellemesi elle: `araclar/` ile yeni `data.json` üret → Yönetim → Parsel verisi → Yükle. Parsel kimlikleri (`K…`/`I…` + DGN eleman id) değişirse eski kayıtlar eşleşmez; kimlik eşleme betiği gerekir.
- Test yok. En azından tarih/dönem fonksiyonları (`per`, `addM`, `inPer`) ve rapor hesapları için küçük birim testleri eklenebilir.
- `.nojekyll` canlı depoda yok (yükleme sırasında gizli dosya sorunu yaşandı); düz HTML olduğu için şimdilik sorun değil.

## Çalışma kuralları
- Yanıtlar ve kod içi açıklamalar Türkçe; teknik terim gerekirse İngilizcesi parantez içinde.
- Bir dosyayı incelerken baştan sona oku, satır atlama.
- Firestore şemasını veya parça sayısını değiştiren her işte eski kayıtların taşınmasını planla ve kullanıcıya önce sor.
