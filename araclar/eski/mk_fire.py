import os, re, json, shutil
SRC = '/home/claude/harita/index.html'
OUT = '/home/claude/sulama-web'
VERI = '/home/claude/sulama-veri'
s = open(SRC).read()

def rep(a, b, cnt=1):
    global s
    assert a in s, ('YOK', a[:90])
    s = s.replace(a, b, cnt)

# ---------- hibrit altlık ----------
rep("const R=L.canvas({padding:.3,tolerance:3});", """const R=L.canvas({padding:.3,tolerance:3});
const ESRI='https://server.arcgisonline.com/ArcGIS/rest/services/';
const hibrit=L.layerGroup([L.tileLayer(ESRI+'World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19,attribution:'Uydu: Esri, Maxar, Earthstar Geographics'}),L.tileLayer(ESRI+'Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19}),L.tileLayer(ESRI+'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19})]).addTo(map);
L.control.layers({'Hibrit (uydu + yol/yer adları)':hibrit,'Altlıksız':L.layerGroup()},null,{position:'topleft'}).addTo(map);""")
rep("attributionControl:false", "attributionControl:true")
rep("<title>Sulama Ekim Geçmişi</title>", "<title>Sulama Ekim Geçmişi</title>\n<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect width='16' height='16' rx='3' fill='%231d5e2a'/%3E%3Cpath d='M3 11c3-1 4-5 10-6-2 5-5 7-10 6z' fill='%23b9e3a8'/%3E%3C/svg%3E\">")
rep("Altlık harita yoktur.", "Altlık: Esri World Imagery + yol/yer adı katmanları (hibrit).")

# ---------- firebase scriptleri ----------
rep('<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>',
    '''<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-app-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-auth-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore-compat.js"></script>
<script src="firebase-config.js"></script>''')

# ---------- giriş ekranı, kullanıcı çubuğu, yönetim penceresi ----------
GIRIS = r'''<style>
#gate{position:fixed;inset:0;z-index:5000;background:var(--bg);display:grid;place-items:center;padding:16px}
#gate .box{width:min(400px,100%);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;display:grid;gap:10px}
#gate h1{font-size:26px}#gate input{width:100%}
#gate .err{color:#c0392b;font-size:14px;min-height:1.2em}
.ubar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:-4px 0 12px;font-size:14px}
.ubar b{font-weight:700}.ubar .sp{flex:1}
dialog.dlg{border:1px solid var(--line);border-radius:12px;padding:0;background:var(--bg);color:var(--ink);width:min(820px,96vw);max-height:88vh}
dialog.dlg::backdrop{background:#0008}
#tUsr td,#tUsr th{padding:5px 4px}#tUsr select{min-height:34px;padding:2px 6px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px}
.grid2 label{display:grid;gap:3px;font-size:13px;color:var(--mut)}
body.ro .edit{display:none!important}
</style>
<div id="gate">
 <form class="box" id="fLogin" autocomplete="on">
  <h1>Sulama ekim geçmişi</h1>
  <p class="note" id="gMsg" style="margin:0">Kullanıcı adı ve şifrenizle giriş yapın.</p>
  <label class="note" for="gU">Kullanıcı adı</label><input id="gU" autocomplete="username" required>
  <label class="note" for="gP">Şifre</label><input id="gP" type="password" autocomplete="current-password" required>
  <div id="gP2w" style="display:none"><label class="note" for="gP2">Şifre (tekrar)</label><input id="gP2" type="password" autocomplete="new-password"></div>
  <div class="err" id="gErr" role="alert"></div>
  <button type="submit" id="gBtn">Giriş</button>
 </form>
</div>
<dialog id="dAdm" class="dlg" aria-labelledby="dAdmH">
 <div class="dh"><h2 id="dAdmH">Yönetim</h2><button id="bAdmX" aria-label="Kapat">✕</button></div>
 <div class="db">
  <h3 style="margin:0 0 8px">Kullanıcılar</h3>
  <div style="overflow:auto"><table id="tUsr"></table></div>
  <h3 style="margin:16px 0 8px">Yeni kullanıcı</h3>
  <form id="fNew" class="grid2">
   <label>Kullanıcı adı<input id="nU" required pattern="[a-zA-Z0-9._-]{3,30}" title="3-30 karakter: harf, rakam, nokta, tire, alt çizgi"></label>
   <label>Ad soyad<input id="nAd"></label>
   <label>Şifre (en az 6 karakter)<input id="nP" type="password" minlength="6" required autocomplete="new-password"></label>
   <label>Yetki<select id="nR"><option value="duzenleyici">Düzenleyici</option><option value="izleyici">İzleyici (salt okunur)</option><option value="admin">Yönetici</option></select></label>
   <div style="align-self:end"><button type="submit">Kullanıcı ekle</button></div>
  </form>
  <p class="note" id="nMsg"></p>
  <h3 style="margin:16px 0 8px">Parsel verisi</h3>
  <p class="note" style="margin:0 0 6px">Parsel geometrisi (data.json) veritabanında tutulur, GitHub'a konmaz. Güncellemek için yeni data.json dosyasını seçin.</p>
  <div class="row"><input type="file" id="fData" accept=".json,application/json"><button id="bData">Yükle</button></div>
  <p class="note" id="dMsg"></p>
 </div>
</dialog>
<dialog id="dPw" class="dlg" aria-labelledby="dPwH" style="width:min(420px,96vw)">
 <div class="dh"><h2 id="dPwH">Şifre değiştir</h2><button id="bPwX" aria-label="Kapat">✕</button></div>
 <form class="db" id="fPw" style="display:grid;gap:8px">
  <label class="note" for="pO">Mevcut şifre</label><input id="pO" type="password" required autocomplete="current-password">
  <label class="note" for="pN">Yeni şifre (en az 6 karakter)</label><input id="pN" type="password" minlength="6" required autocomplete="new-password">
  <button type="submit">Değiştir</button><p class="note" id="pMsg"></p>
 </form>
</dialog>
'''
rep('<div class="app">', GIRIS + '<div class="app">')
rep('<h1>Sulama alanı ekim geçmişi</h1>',
    '<div class="ubar"><span>Kullanıcı: <b id="uAd">–</b> · <span id="uRol"></span></span><span class="sp"></span><button id="bAdm" style="display:none">Yönetim</button><button id="bPw">Şifre</button><button id="bOut2">Çıkış</button></div>\n  <h1>Sulama alanı ekim geçmişi</h1>')
# düzenleme bölümlerini işaretle
rep('<div class="sec"><h2>Ekin fırçası</h2>', '<div class="sec edit"><h2>Ekin fırçası</h2>')
rep('<div class="sec"><h2>Toplu kayıt</h2>', '<div class="sec edit"><h2>Toplu kayıt</h2>')
rep('<div class="row"><button id="bSet2">', '<div class="row edit"><button id="bSet2">')

# ---------- veri yükleme: giriş sonrası ----------
rep("fetch('data.json').then(r=>r.json()).then(d=>{", "function START(){veriYukle().then(d=>{")
rep("}).catch(e=>{console.error(e);$('load').textContent='Veri yüklenemedi: '+e.message});",
    "}).catch(e=>{console.error(e);$('load').textContent='Veri yüklenemedi: '+e.message+(ROL==='admin'?' — Yönetim penceresinden data.json yükleyin.':'')});}")
# claude.use bloğunu kaldır, firebase eşitlemeyi başlat
i0 = s.index(" if(window.claude&&claude.use){claude.use('downloads')")
i1 = s.index("}).catch(e=>{console.error(e);$('load').textContent='Veri yüklenemedi: '")
s = s[:i0] + " fireSync();\n" + s[i1:]

# ---------- kaydetme / eşitleme ----------
rep("""function save(){try{localStorage.setItem('sulama-gecmis-v4',JSON.stringify({H:toId(H),X:toId(X),P:PARAMS()}))}catch(e){}
 if(db&&!dirty){dirty=true;setTimeout(push,1500)}}""",
 """function save(){if(!dirty){dirty=true;$('sv').textContent='Kaydediliyor…';setTimeout(push,1200)}}""")
i0 = s.index("async function push(){dirty=false;")
i1 = s.index("function load(){D.p.forEach")
FIRE = r'''
const NSH=32,shOf=id=>{let h=0;for(const ch of String(id))h=(h*31+ch.charCodeAt(0))>>>0;return h%NSH};
let SYNC={},PSYNC='',ROL='',RO=true,FDB=null,FAUTH=null,UNSUB=null;
const ent=i=>{const h=H[i],x=(i in X)?X[i]:undefined;return (h||x!==undefined)?JSON.stringify({h:h||null,x:x===undefined?null:x}):''};
async function push(){dirty=false;if(RO||!FDB)return;
 const ch={};const seen=new Set(Object.keys(H).concat(Object.keys(X)).map(Number));
 Object.keys(SYNC).forEach(id=>{const i=IDX[id];if(i!=null)seen.add(i)});
 seen.forEach(i=>{const id=D.p[i][6],v=ent(i);if((SYNC[id]||'')!==v)(ch[shOf(id)]=ch[shOf(id)]||{})[id]=v});
 try{for(const k of Object.keys(ch)){const ref=FDB.collection('kayit').doc('s'+k);
   await FDB.runTransaction(async t=>{const d=await t.get(ref);const m=d.exists?JSON.parse(d.data().m||'{}'):{};
    Object.entries(ch[k]).forEach(([id,v])=>{if(v)m[id]=JSON.parse(v);else delete m[id]});
    t.set(ref,{m:JSON.stringify(m),t:firebase.firestore.FieldValue.serverTimestamp(),u:FAUTH.currentUser.uid})});
   Object.entries(ch[k]).forEach(([id,v])=>{if(v)SYNC[id]=v;else delete SYNC[id]})}
  const P=PARAMS();if(P!==PSYNC){await FDB.collection('kayit').doc('meta').set({P,t:firebase.firestore.FieldValue.serverTimestamp()});PSYNC=P}
  $('sv').textContent='Kaydedildi ('+new Date().toLocaleTimeString('tr-TR')+').'}
 catch(e){console.error(e);$('sv').textContent='Kaydedilemedi: '+e.message+' — bağlantıyı kontrol edin.'}}
function fireSync(){if(UNSUB)UNSUB();let first=true;
 UNSUB=FDB.collection('kayit').onSnapshot(q=>{if(q.metadata.hasPendingWrites||dirty)return;const ids=new Set();
  q.docChanges().forEach(c=>{const d=c.doc;if(d.id==='meta'){const P=d.data().P;if(P&&P!==PARAMS()){applyP(JSON.parse(P));PSYNC=P;cropBtns();pctTable()}else PSYNC=P||'';return}
   const k=+d.id.slice(1);Object.keys(SYNC).filter(id=>shOf(id)===k).forEach(id=>{const i=IDX[id];if(i!=null){delete H[i];delete X[i];ids.add(i)}delete SYNC[id]});
   if(c.type==='removed')return;const m=JSON.parse(d.data().m||'{}');
   Object.entries(m).forEach(([id,v])=>{const i=IDX[id];SYNC[id]=JSON.stringify(v);if(i==null)return;if(v.h)H[i]=v.h;else delete H[i];if(v.x!==null&&v.x!==undefined)X[i]=v.x;else delete X[i];ids.add(i)})});
  restyle([...ids]);summary();editor();$('sv').textContent=first?'Kayıtlar veritabanından yüklendi.':'Başka bir kullanıcının değişikliği alındı.';first=false},
  e=>{$('sv').textContent='Veritabanı dinlenemiyor: '+e.message})}
async function veriYukle(){$('load').textContent='Parsel verisi indiriliyor…';const m=await FDB.collection('veri').doc('meta').get();
 if(!m.exists)throw new Error('Parsel verisi veritabanında yok.');const n=m.data().n;let t='';
 for(let k=0;k<n;k++){$('load').textContent='Parsel verisi indiriliyor… '+(k+1)+'/'+n;const d=await FDB.collection('veri').doc('p'+k).get();if(!d.exists)throw new Error('Parsel verisi eksik (parça '+k+').');t+=d.data().s}
 return JSON.parse(t)}
'''
s = s[:i0] + FIRE + s[i1:]
rep("function load(){D.p.forEach((f,i)=>IDX[f[6]]=i);try{const s=JSON.parse(localStorage.getItem('sulama-gecmis-v4')||'null');if(s){H=fromId(s.H);X=fromId(s.X);applyP(JSON.parse(s.P||'[]'))}}catch(e){}",
    "function load(){D.p.forEach((f,i)=>IDX[f[6]]=i);")
# salt okunur koruması
rep("function setS(ids,v){", "function setS(ids,v){if(RO){$('sv').textContent='Salt okunur kullanıcısınız: düzenleme yetkiniz yok.';return}")
rep("function change(ids,fn){", "function change(ids,fn){if(RO){$('sv').textContent='Salt okunur kullanıcısınız: düzenleme yetkiniz yok.';return}")

# ---------- kimlik doğrulama ve yönetim ----------
AUTH = r'''
const DOM='@sulama.local',toMail=u=>u.trim().toLowerCase()+DOM;
const RN={admin:'Yönetici',duzenleyici:'Düzenleyici',izleyici:'İzleyici'};
let KURULU=true,STARTED=false,SETUP=false;
try{firebase.initializeApp(window.FIREBASE_CONFIG)}catch(e){$('gErr').textContent='firebase-config.js eksik ya da hatalı: '+e.message}
FAUTH=firebase.auth();FDB=firebase.firestore();
FDB.collection('ayar').doc('kurulum').get().then(d=>{KURULU=d.exists;if(!KURULU){$('gMsg').textContent='İlk kurulum: yönetici hesabını oluşturun. Kullanıcı adı ve şifreyi belirleyin.';$('gU').value='admin';$('gP2w').style.display='';$('gBtn').textContent='Yönetici hesabını oluştur';$('gP').autocomplete='new-password'}}).catch(()=>{});
$('fLogin').onsubmit=async e=>{e.preventDefault();$('gErr').textContent='';const u=$('gU').value.trim(),p=$('gP').value;
 if(!/^[a-zA-Z0-9._-]{3,30}$/.test(u)){$('gErr').textContent='Kullanıcı adı 3-30 karakter olmalı (harf, rakam, . _ -).';return}
 try{if(!KURULU){if(p.length<6){$('gErr').textContent='Şifre en az 6 karakter olmalı.';return}if(p!==$('gP2').value){$('gErr').textContent='Şifreler aynı değil.';return}
   SETUP=true;const c=await FAUTH.createUserWithEmailAndPassword(toMail(u),p);const b=FDB.batch();
   b.set(FDB.collection('ayar').doc('kurulum'),{admin:c.user.uid,t:firebase.firestore.FieldValue.serverTimestamp()});
   b.set(FDB.collection('users').doc(c.user.uid),{kullanici:u.toLowerCase(),ad:'Yönetici',rol:'admin',aktif:true,t:firebase.firestore.FieldValue.serverTimestamp()});
   await b.commit();KURULU=true;SETUP=false;onU(c.user)}
  else await FAUTH.signInWithEmailAndPassword(toMail(u),p)}

 catch(err){SETUP=false;$('gErr').textContent=({'auth/invalid-credential':'Kullanıcı adı ya da şifre hatalı.','auth/wrong-password':'Kullanıcı adı ya da şifre hatalı.','auth/user-not-found':'Kullanıcı adı ya da şifre hatalı.','auth/too-many-requests':'Çok fazla deneme; biraz sonra tekrar deneyin.','auth/email-already-in-use':'Bu kullanıcı adı zaten var.'})[err.code]||err.message}};
async function onU(u){if(SETUP)return;if(!u){document.getElementById('gate').style.display='grid';return}
 try{const d=await FDB.collection('users').doc(u.uid).get();if(!d.exists||!d.data().aktif){$('gErr').textContent='Hesabınız etkin değil. Yöneticiye başvurun.';await FAUTH.signOut();return}
  const v=d.data();ROL=v.rol;RO=ROL==='izleyici';document.body.classList.toggle('ro',RO);$('uAd').textContent=v.ad||v.kullanici;$('uRol').textContent=RN[ROL]||ROL;$('bAdm').style.display=ROL==='admin'?'':'none';
  document.getElementById('gate').style.display='none';if(!STARTED){STARTED=true;START()}}
 catch(e){$('gErr').textContent='Yetki okunamadı: '+e.message}}
FAUTH.onAuthStateChanged(onU);
$('bOut2').onclick=()=>FAUTH.signOut().then(()=>location.reload());
const dOpen=id=>{try{$(id).showModal()}catch(e){$(id).setAttribute('open','')}},dClose=id=>{try{$(id).close()}catch(e){$(id).removeAttribute('open')}};
$('bPw').onclick=()=>{$('pMsg').textContent='';dOpen('dPw')};$('bPwX').onclick=()=>dClose('dPw');
$('fPw').onsubmit=async e=>{e.preventDefault();try{const u=FAUTH.currentUser;await u.reauthenticateWithCredential(firebase.auth.EmailAuthProvider.credential(u.email,$('pO').value));await u.updatePassword($('pN').value);$('pMsg').textContent='Şifre değiştirildi.';$('fPw').reset()}catch(err){$('pMsg').textContent=err.code==='auth/invalid-credential'||err.code==='auth/wrong-password'?'Mevcut şifre hatalı.':err.message}};
async function usrTbl(){const q=await FDB.collection('users').get();const me=FAUTH.currentUser.uid;
 $('tUsr').innerHTML='<tr><th>Kullanıcı adı</th><th>Ad soyad</th><th>Yetki</th><th>Durum</th></tr>'+q.docs.map(d=>{const v=d.data(),self=d.id===me;
  return `<tr><td>${esc(v.kullanici)}</td><td>${esc(v.ad||'')}</td><td><select data-uid="${esc(d.id)}" data-f="rol" ${self?'disabled':''} aria-label="Yetki">${Object.entries(RN).map(([k,n])=>`<option value="${k}" ${v.rol===k?'selected':''}>${n}</option>`).join('')}</select></td><td><button data-uid="${esc(d.id)}" data-f="aktif" data-v="${v.aktif?0:1}" ${self?'disabled':''}>${v.aktif?'Etkin — pasif yap':'Pasif — etkinleştir'}</button></td></tr>`}).join('')}
$('bAdm').onclick=()=>{$('nMsg').textContent='';$('dMsg').textContent='';usrTbl();dOpen('dAdm')};$('bAdmX').onclick=()=>dClose('dAdm');
$('tUsr').addEventListener('change',async e=>{const t=e.target;if(t.dataset.f!=='rol')return;try{await FDB.collection('users').doc(t.dataset.uid).update({rol:t.value});$('nMsg').textContent='Yetki güncellendi.'}catch(err){$('nMsg').textContent=err.message}});
$('tUsr').addEventListener('click',async e=>{const t=e.target.closest('button[data-f=aktif]');if(!t)return;try{await FDB.collection('users').doc(t.dataset.uid).update({aktif:t.dataset.v==='1'});usrTbl()}catch(err){$('nMsg').textContent=err.message}});
$('fNew').onsubmit=async e=>{e.preventDefault();const u=$('nU').value.trim().toLowerCase();$('nMsg').textContent='Ekleniyor…';
 let app2=null;try{app2=firebase.initializeApp(window.FIREBASE_CONFIG,'ikincil'+Date.now());const c=await app2.auth().createUserWithEmailAndPassword(toMail(u),$('nP').value);
  await FDB.collection('users').doc(c.user.uid).set({kullanici:u,ad:$('nAd').value.trim(),rol:$('nR').value,aktif:true,t:firebase.firestore.FieldValue.serverTimestamp()});
  await app2.auth().signOut();$('nMsg').textContent='"'+u+'" eklendi. Şifresini kendisine iletin.';$('fNew').reset();usrTbl()}
 catch(err){$('nMsg').textContent=err.code==='auth/email-already-in-use'?'Bu kullanıcı adı zaten var.':err.code==='auth/weak-password'?'Şifre en az 6 karakter olmalı.':err.message}
 finally{if(app2)app2.delete().catch(()=>{})}};
$('bData').onclick=async()=>{const f=$('fData').files[0];if(!f){$('dMsg').textContent='Önce data.json dosyasını seçin.';return}
 try{const t=await f.text();JSON.parse(t);const CH=900000,n=Math.ceil(t.length/CH);
  for(let k=0;k<n;k++){$('dMsg').textContent='Yükleniyor '+(k+1)+'/'+n+'…';await FDB.collection('veri').doc('p'+k).set({s:t.slice(k*CH,(k+1)*CH)})}
  await FDB.collection('veri').doc('meta').set({n,boyut:t.length,t:firebase.firestore.FieldValue.serverTimestamp()});
  $('dMsg').textContent='Parsel verisi yüklendi ('+n+' parça). Sayfayı yenileyin.'}catch(err){$('dMsg').textContent='Yüklenemedi: '+err.message}};
'''
rep("$('tSum').addEventListener('change',", AUTH + "$('tSum').addEventListener('change',")
rep("$('bOut2')", "$('bOut2')")  # sanity
s = s.replace("Kayıtlar bu tarayıcıda saklanır.", "Kayıtlar veritabanında saklanır.")

assert 'claude.use' not in s, 'claude.use kaldı'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
open(f'{OUT}/index.html', 'w').write(s)
open(f'{OUT}/.nojekyll', 'w').write('')
open(f'{OUT}/firebase-config.js', 'w').write('''// Firebase konsolu > Proje ayarları > Genel > Uygulamalarınız > Web uygulaması > SDK yapılandırması
// Buradaki değerler gizli değildir; erişimi Firestore kuralları ve kullanıcı girişi korur.
window.FIREBASE_CONFIG = {
  apiKey: "BURAYA",
  authDomain: "PROJE-ID.firebaseapp.com",
  projectId: "PROJE-ID",
  storageBucket: "PROJE-ID.appspot.com",
  messagingSenderId: "BURAYA",
  appId: "BURAYA"
};
''')
open(f'{OUT}/firestore.rules', 'w').write('''rules_version = '2';
service cloud.firestore {
  match /databases/{db}/documents {
    function girisli() { return request.auth != null; }
    function ben() { return get(/databases/$(db)/documents/users/$(request.auth.uid)).data; }
    function aktif() { return girisli() && exists(/databases/$(db)/documents/users/$(request.auth.uid)) && ben().aktif == true; }
    function yonetici() { return aktif() && ben().rol == 'admin'; }
    function yazabilir() { return aktif() && ben().rol in ['admin', 'duzenleyici']; }

    // İlk kurulum işareti: herkes okuyabilir (giriş ekranı kurulumu gösterip göstermeyeceğine bakar), yalnız bir kez oluşturulur.
    match /ayar/kurulum {
      allow read: if true;
      allow create: if girisli() && request.resource.data.admin == request.auth.uid;
      allow update, delete: if false;
    }
    match /users/{uid} {
      allow read: if yonetici() || (girisli() && request.auth.uid == uid);
      // Yönetici herkesi ekler; ilk kurulumda kişi kendini yönetici olarak, kurulum işaretiyle aynı anda ekler.
      allow create: if yonetici()
        || (girisli() && request.auth.uid == uid && request.resource.data.rol == 'admin'
            && !exists(/databases/$(db)/documents/ayar/kurulum)
            && getAfter(/databases/$(db)/documents/ayar/kurulum).data.admin == uid);
      allow update: if yonetici() && uid != request.auth.uid;
      allow delete: if false;
    }
    match /veri/{d} {
      allow read: if aktif();
      allow write: if yonetici();
    }
    match /kayit/{d} {
      allow read: if aktif();
      allow write: if yazabilir();
    }
  }
}
''')
shutil.rmtree(VERI, ignore_errors=True); os.makedirs(VERI)
shutil.copy('/home/claude/harita/data.json', f'{VERI}/data.json')
print('ok', len(s))
