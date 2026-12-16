# Sulama Ekim Geçmişi — GitHub Pages + Firebase

Bu klasörü GitHub'a koyarak sayfayı GitHub Pages'te yayınlayabilirsiniz. Kullanıcılar, ekim kayıtları ve parsel verisi Firebase'de tutulur.

**Parsel verisi (data.json) bu klasörde değildir ve GitHub'a konmamalıdır.** Kadastro verisi herkese açık bir depoda durmasın diye veritabanına yüklenir ve yalnız giriş yapmış, etkin kullanıcılar okuyabilir. Dosya `C:\ma\sulama-veri\data.json` konumundadır.

## 1. Firebase projesi (bir kez)
1. https://console.firebase.google.com adresinde yeni bir proje oluşturun (ücretsiz Spark planı yeterli).
2. **Authentication → Sign-in method** bölümünde **Email/Password** yöntemini açın.
3. **Firestore Database → Create database** ile veritabanını oluşturun. Konum olarak `europe-west3` (Frankfurt) uygun; production mode seçin.
4. **Firestore → Rules** sekmesine bu klasördeki `firestore.rules` dosyasının içeriğini yapıştırıp **Publish** deyin.
5. **Proje ayarları → Genel → Uygulamalarınız → Web uygulaması ekle (</>)** ile bir web uygulaması ekleyin. Size verilen `firebaseConfig` değerlerini `firebase-config.js` dosyasına yazın.
6. **Authentication → Settings → Authorized domains** listesine `KULLANICIADINIZ.github.io` adresini ekleyin.

## 2. GitHub Pages
1. GitHub'da yeni bir depo açın (örneğin `sulama-ekim`). Ücretsiz hesapta Pages için deponun herkese açık olması gerekir. Depoda yalnız kod bulunduğu için bu bir sorun değildir.
2. Bu klasördeki dosyaları depoya yükleyin: `index.html`, `firebase-config.js`, `.nojekyll`. `README.md` ve `firestore.rules` isteğe bağlıdır.
3. **Settings → Pages → Source: Deploy from a branch → main / (root)** seçeneğini kaydedin.
4. Birkaç dakika sonra sayfa `https://KULLANICIADINIZ.github.io/sulama-ekim/` adresinde yayında olur.

## 3. İlk kurulum
1. Sayfayı ilk açtığınızda "İlk kurulum" ekranı gelir. Kullanıcı adı `admin` olarak dolu gelir; şifreyi kendiniz girersiniz.
2. Giriş yaptıktan sonra **Yönetim → Parsel verisi** bölümünden `C:\ma\sulama-veri\data.json` dosyasını seçip **Yükle** deyin, ardından sayfayı yenileyin.
3. Yine **Yönetim** penceresinden yeni kullanıcı ekleyebilirsiniz. Yetkiler:
   - **Yönetici:** her şey ve kullanıcı yönetimi.
   - **Düzenleyici:** kayıt girer.
   - **İzleyici:** salt okunur.
4. Bir kullanıcıyı engellemek için **Pasif yap** düğmesini kullanın. Silmek isterseniz bunu Firebase konsolundan yapmanız gerekir.

## Notlar
- Kullanıcı adları Firebase'de `kullaniciadi@sulama.local` biçiminde e-posta olarak tutulur; bu adreslere e-posta gönderilmez.
- Bir kullanıcının şifresini yönetici değiştiremez, kullanıcı kendisi değiştirir ("Şifre" düğmesi). Unutulan şifre Firebase konsolundan sıfırlanır, ya da hesap pasif yapılıp yeni hesap açılır.
- Ücretsiz plan sınırları günde 50.000 okuma ve 20.000 yazmadır. Sayfa her açılışta yaklaşık 45 okuma yapar; bu kullanım için fazlasıyla yeterlidir.
- Kayıtlar 32 parçada tutulur. Aynı anda çalışan iki kullanıcının değişiklikleri birbirini ezmez, çünkü her kayıt işlemle (transaction) birleştirilir. Başkasının değişikliği sayfaya canlı yansır.
