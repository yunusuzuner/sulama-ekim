s=open('index.html').read()
s=s.replace("const R=L.canvas({padding:.3,tolerance:3});","""const R=L.canvas({padding:.3,tolerance:3});
const ESRI='https://server.arcgisonline.com/ArcGIS/rest/services/';
const uydu=L.tileLayer(ESRI+'World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19,attribution:'Uydu: Esri, Maxar, Earthstar Geographics'});
const yol=L.tileLayer(ESRI+'Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19});
const yer=L.tileLayer(ESRI+'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',{maxZoom:20,maxNativeZoom:19});
const hibrit=L.layerGroup([uydu,yol,yer]).addTo(map);
L.control.layers({'Hibrit (Esri uydu + yol/yer adları)':hibrit,'Altlıksız':L.layerGroup()},null,{position:'topleft'}).addTo(map);""")
s=s.replace("attributionControl:false","attributionControl:true")
d=open('data.json').read().replace('<','\\u003c')
s=s.replace("fetch('data.json').then(r=>r.json()).then(d=>{","Promise.resolve(JSON.parse(document.getElementById('veri').textContent)).then(d=>{")
s=s.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>','<script id="veri" type="application/json">'+d+'</script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>')
s=s.replace("if(!dl){$('sv').textContent='İndirme bu görünümde kullanılamıyor; \"CSV kopyala\"yı kullanın.';return}",
 "if(!dl){const u=URL.createObjectURL(new Blob([csv()],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='sulama_ekim_gecmisi.csv';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);return}")
s=s.replace("if(!dl){$('sv').textContent='İndirme bu görünümde kullanılamıyor; \"Dönem raporu kopyala\"yı kullanın.';return}try{await dl.save({filename:'donem_raporu_'+LAST.pa+'_'+LAST.pb+'.csv',data:repCsv()})}","const u=URL.createObjectURL(new Blob([repCsv()],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='donem_raporu_'+LAST.pa+'_'+LAST.pb+'.csv';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);return;try{}");s=s.replace("Altlık harita yoktur.","Altlık: Esri World Imagery + Esri yol/yer adı katmanları (hibrit); internet bağlantısı gerekir.")
s=s.replace("<title>Sulama Ekim Geçmişi</title>","<title>Sulama Ekim Geçmişi (hibrit altlık)</title>")
assert s.count('veri')>=2 and 'hibrit' in s
open('/mnt/user-data/outputs/SULAMA_EKIM_PLANI_HIBRIT.html','w').write(s)
