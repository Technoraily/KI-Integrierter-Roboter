// Rechnet die JPG der Bauanleitung Unterarm aus szenen.json/.bin (szenen.py). Braucht app/node_modules (three, playwright) und Chrome oder Edge.
//   node bilder.mjs <ordner mit szenen.*> <zielordner> [nur diese Bilder ...]
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module"; import { fileURLToPath } from "node:url";
const hier = path.dirname(fileURLToPath(import.meta.url)), app = path.resolve(hier, "../../../../app");
const { chromium } = createRequire(path.join(app, "package.json"))("playwright");
const [quelle, ziel, ...nur] = process.argv.slice(2);
const three = path.join(app, "node_modules/three");
const seite = `<!doctype html><body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from "three";
import { LineSegments2 } from "/three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "/three/examples/jsm/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "/three/examples/jsm/lines/LineMaterial.js";
import { mergeVertices } from "/three/examples/jsm/utils/BufferGeometryUtils.js";
const W=1600,H=1100, D=await (await fetch("/daten/szenen.json")).json(), B=await (await fetch("/daten/szenen.bin")).arrayBuffer();
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); R.setPixelRatio(1); R.setSize(W,H); R.outputColorSpace=T.SRGBColorSpace;
const F={weiss:[232,230,224],schwarz:[74,77,83],rot:[196,64,60],stahl:[172,178,186],motor:[52,53,58],riemen:[38,39,43]};
const GRAU={weiss:[176,179,185],schwarz:[158,161,168],rot:[168,171,177],stahl:[198,202,208],motor:[118,122,130],riemen:[52,54,60]};
const rgb=c=>new T.Color(c[0]/255,c[1]/255,c[2]/255).convertSRGBToLinear();
const geo={};
function g(n){ if(geo[n]) return geo[n]; const k=D.koerper[n], a=new Float32Array(B,k.ab,k.n), q=new T.BufferGeometry(); q.setAttribute("position",new T.BufferAttribute(a,3)); q.computeVertexNormals(); q.computeBoundingBox();
  const m=mergeVertices(new T.BufferGeometry().setAttribute("position",new T.BufferAttribute(a.map(x=>Math.round(x*200)/200),3)),1e-3);
  const e=new LineSegmentsGeometry().fromEdgesGeometry(new T.EdgesGeometry(m,24)); return geo[n]={q,e}; }
window.zeichne=(name)=>{
  const b=D.bilder[name], S=new T.Scene(); S.background=rgb([46,52,66]);
  const lm=new LineMaterial({color:rgb([14,16,20]),linewidth:1.5}); lm.resolution.set(W,H);
  const lg=new LineMaterial({color:rgb([14,16,20]),linewidth:1.1,transparent:true,opacity:.35,depthWrite:false}); lg.resolution.set(W,H);
  const all=new T.Box3(), wo={}, faden=[];
  const setz=(n,M,neu,ghost)=>{ const {q,e}=g(n), f=D.koerper[n].farbe;
    const c=neu?(f==="riemen"?[150,66,20]:[235,125,30]):(b.echt?F:GRAU)[f];
    const mat=new T.MeshStandardMaterial({color:rgb(c),roughness:.75,metalness:0,polygonOffset:true,polygonOffsetFactor:1.5,polygonOffsetUnits:1.5,side:T.DoubleSide,transparent:!!ghost,opacity:ghost?.22:1,depthWrite:!ghost});
    const m=new T.Mesh(q,mat); m.userData={name:n,neu}; const l=new LineSegments2(e,ghost?lg:lm); for(const o of [m,l]){o.matrixAutoUpdate=false;o.matrix.copy(M);if(ghost)o.renderOrder=5;S.add(o);}
    const bb=q.boundingBox.clone().applyMatrix4(M); all.union(bb); return bb.getCenter(new T.Vector3()); };
  for(const n of b.alt) wo[n]=setz(n,new T.Matrix4(),false,b.glas.includes(n));
  for(const [n,v] of b.neu){ const M=new T.Matrix4().makeTranslation(...v); wo[n]=setz(n,M,true,false); if(b.linien&&Math.hypot(...v)>6){ faden.push([wo[n],wo[n].clone().sub(new T.Vector3(...v))]); } }
  for(const [n,r,v,f,m] of b.kopien){ const M=new T.Matrix4().makeTranslation(m[0]+v[0],m[1]+v[1],m[2]+v[2]).multiply(new T.Matrix4().makeRotationAxis(new T.Vector3(r[0],r[1],r[2]).normalize(),r[3]*Math.PI/180)).multiply(new T.Matrix4().makeTranslation(-m[0],-m[1],-m[2]));
    const c=setz(n,M,f==="neu",f==="glas"); if(f==="neu"||!wo[n]) wo[n]=c; }
  const cam=new T.PerspectiveCamera(18,W/H,1,9000), mitte=all.getCenter(new T.Vector3()), dir=new T.Vector3(...b.blick).normalize(); cam.up.set(...b.oben);
  // Abstand so, dass alle Ecken der Koerper ins Bild passen
  const pkt=[]; S.traverse(o=>{ if(o.isMesh&&!o.isLineSegments2){ const x=o.geometry.boundingBox; for(let i=0;i<8;i++) pkt.push(new T.Vector3(i&1?x.max.x:x.min.x,i&2?x.max.y:x.min.y,i&4?x.max.z:x.min.z).applyMatrix4(o.matrix)); }});
  let ab=2500; for(let k=0;k<6;k++){ cam.position.copy(mitte).addScaledVector(dir,ab); cam.lookAt(mitte); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    let lo=[9,9],hi=[-9,-9]; for(const p of pkt){ const s=p.clone().project(cam); lo=[Math.min(lo[0],s.x),Math.min(lo[1],s.y)]; hi=[Math.max(hi[0],s.x),Math.max(hi[1],s.y)]; }
    const re=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,0), ob=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,1), hh=ab*Math.tan(Math.PI/20);
    mitte.addScaledVector(re,(lo[0]+hi[0])/2*hh*W/H).addScaledVector(ob,(lo[1]+hi[1])/2*hh); ab*=Math.max((hi[0]-lo[0])/2/.86,(hi[1]-lo[1])/2/.84); }
  cam.near=Math.max(1,ab-900); cam.far=ab+900; cam.updateProjectionMatrix(); cam.position.copy(mitte).addScaledVector(dir,ab); cam.lookAt(mitte); cam.updateMatrixWorld();
  S.add(new T.HemisphereLight(0xffffff,0x8088a0,1.5)); const re=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,0), ob=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,1);
  const s1=new T.DirectionalLight(0xffffff,1.9); s1.position.copy(dir).multiplyScalar(1.0).addScaledVector(ob,.9).addScaledVector(re,-.6); S.add(s1);
  const s2=new T.DirectionalLight(0xffffff,.5); s2.position.copy(dir).addScaledVector(re,1.2); S.add(s2);
  R.render(S,cam);
  const c=document.createElement("canvas"); c.width=W; c.height=H; const x=c.getContext("2d"); x.drawImage(R.domElement,0,0);
  const px=p=>{const s=p.clone().project(cam);return [(s.x+1)/2*W,(1-s.y)/2*H];};
  x.setLineDash([9,7]); x.lineWidth=2; x.strokeStyle="rgba(255,190,120,.9)"; for(const [a,e] of faden){ const p=px(a),q=px(e); x.beginPath(); x.moveTo(...p); x.lineTo(...q); x.stroke(); } x.setLineDash([]);
  // Nummernbild: welcher Koerper ist an welchem Bildpunkt sichtbar? (halbe Aufloesung)
  const w2=W/2,h2=H/2, rt=new T.WebGLRenderTarget(w2,h2), pix=new Uint8Array(w2*h2*4), alt=new Map(), nrn=[];
  S.background=new T.Color(0,0,0); S.traverse(o=>{ if(o.isLineSegments2) o.visible=false; else if(o.isMesh){ alt.set(o,o.material); if(o.renderOrder===5) o.visible=false; nrn.push(o); const k=nrn.length, m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{c:{value:new T.Vector3((k&255)/255,(k>>8)/255,1)}},vertexShader:"void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:"uniform vec3 c;void main(){gl_FragColor=vec4(c,1.);}"}); o.material=m; } });
  R.setRenderTarget(rt); R.render(S,cam); R.readRenderTargetPixels(rt,0,0,w2,h2,pix); R.setRenderTarget(null); rt.dispose();
  const id=(X,Y)=>{ X|=0; Y|=0; if(X<0||Y<0||X>=w2||Y>=h2) return 0; const i=((h2-1-Y)*w2+X)*4; return pix[i+2]?pix[i]+(pix[i+1]<<8):0; };
  const sicht=new Map(); for(let Y=0;Y<h2;Y+=2) for(let X=0;X<w2;X+=2){ const k=id(X,Y); if(k){ if(!sicht.has(k)) sicht.set(k,[]); sicht.get(k).push([X,Y]); } }
  const neuIds=new Set(); nrn.forEach((o,i)=>{ if(o.userData.neu) neuIds.add(i+1); });
  const fehlt=nrn.map((o,i)=>[o.userData,(sicht.get(i+1)??[]).length*4]).filter(([u,n])=>u.neu&&n<60).map(([u,n])=>u.name+":"+n);
  if(fehlt.length) console.log(name+" kaum sichtbar: "+fehlt.join(", "));
  const besetzt=[], anker={};
  for(const [nr,liste] of Object.entries(b.kugel)){ // Anker = sichtbarer Punkt nahe der Mitte der sichtbaren Flaeche, moeglichst im Innern
    let best=null; nrn.forEach((o,i)=>{ const q=sicht.get(i+1); if(liste.includes(o.userData.name)&&q&&(!best||q.length>best.q.length*1.15)) best={q,k:i+1}; });
    if(!best){ anker[nr]=px(wo[liste[0]]); console.log(name+": Nr "+nr+" verdeckt"); continue; }
    const mx=best.q.reduce((s,p)=>s+p[0],0)/best.q.length, my=best.q.reduce((s,p)=>s+p[1],0)/best.q.length; let w=1e9;
    for(const [X,Y] of best.q){ let innen=0; for(const [dx,dy] of [[5,0],[-5,0],[0,5],[0,-5]]) if(id(X+dx,Y+dy)===best.k) innen++; const d=Math.hypot(X-mx,Y-my)+(4-innen)*14; if(d<w){ w=d; anker[nr]=[X*2,Y*2]; } } }
  const setze=(nr,p)=>{ let best=null,wert=1e9; for(let l=64;l<=230;l+=22) for(let g=0;g<24;g++){ const w=g*Math.PI/12, z=[p[0]+l*Math.cos(w),p[1]+l*Math.sin(w)]; if(z[0]<36||z[1]<36||z[0]>W-36||z[1]>H-36) continue;
      let v=l*.5; for(const q of besetzt){ const d=Math.hypot(q[0]-z[0],q[1]-z[1]); if(d<64) v+=900; } for(const [n2,q] of Object.entries(anker)) if(n2!==nr&&Math.hypot(q[0]-z[0],q[1]-z[1])<44) v+=500;
      let voll=0,orange=0; for(let r=0;r<30;r+=7) for(let t=0;t<8;t++){ const k=id((z[0]+r*Math.cos(t*.785))/2,(z[1]+r*Math.sin(t*.785))/2); if(k) voll++; if(neuIds.has(k)) orange++; } v+=voll*2.2+orange*7; if(v<wert){wert=v;best=z;} } return best; };
  for(const [nr,p] of Object.entries(anker)){ const best=setze(nr,p); besetzt.push(best); x.strokeStyle="#1b1f29"; x.lineWidth=6; x.beginPath(); x.moveTo(...p); x.lineTo(...best); x.stroke(); x.strokeStyle="#fff"; x.lineWidth=2.8; x.beginPath(); x.moveTo(...p); x.lineTo(...best); x.stroke(); x.fillStyle="#fff"; x.strokeStyle="#1b1f29"; x.lineWidth=2; x.beginPath(); x.arc(...p,6,0,7); x.fill(); x.stroke();
    x.beginPath(); x.arc(...best,28,0,7); x.fill(); x.lineWidth=3; x.stroke(); x.fillStyle="#1b1f29"; x.font="700 34px Segoe UI, Arial"; x.textAlign="center"; x.textBaseline="middle"; x.fillText(nr,best[0],best[1]+2); }
  nrn.forEach(o=>{ o.material.dispose(); alt.get(o).dispose(); });
  // Leeren Rand links und rechts wegschneiden (auf dem Handy wird das Motiv so groesser), mindestens quadratisch
  let li=W,re2=0; for(const p of pkt){ const q=px(p); li=Math.min(li,q[0]); re2=Math.max(re2,q[0]); } for(const q of besetzt){ li=Math.min(li,q[0]-32); re2=Math.max(re2,q[0]+32); }
  const br=Math.round(Math.min(W,Math.max(H,re2-li+140))), x0=Math.round(Math.max(0,Math.min(W-br,(li+re2-br)/2))), d=document.createElement("canvas"); d.width=br; d.height=H; d.getContext("2d").drawImage(c,-x0,0);
  return d.toDataURL("image/jpeg",.86);
};
window.namen=Object.keys(D.bilder); window.fertig=true;
</script>`;
const typ = { ".js": "text/javascript", ".json": "application/json" };
let br; for (const channel of ["chrome", "msedge"]) { try { br = await chromium.launch({ channel, args: ["--ignore-gpu-blocklist", "--enable-gpu"] }); break; } catch (e) { console.log(channel, String(e).slice(0, 120)); } }
const p = await br.newPage();
p.on("console", m => console.log("Seite:", m.text())); p.on("pageerror", e => console.log("Fehler:", e.message));
await p.route("http://bild.local/**", r => { const u = new URL(r.request().url()).pathname; if (u === "/") return r.fulfill({ contentType: "text/html", body: seite });
  const f = u.startsWith("/three/") ? path.join(three, u.slice(7)) : path.join(quelle, path.basename(u)); return fs.existsSync(f) ? r.fulfill({ contentType: typ[path.extname(f)] ?? "application/octet-stream", body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: "" }); });
await p.goto("http://bild.local/"); await p.waitForFunction("window.fertig", null, { timeout: 60000 });
fs.mkdirSync(ziel, { recursive: true });
const t0 = Date.now(), namen = (await p.evaluate("namen")).filter(n => !nur.length || nur.some(x => n.startsWith(x)));
for (const n of namen) fs.writeFileSync(path.join(ziel, n + ".jpg"), Buffer.from((await p.evaluate(x => zeichne(x), n)).split(",")[1], "base64"));
console.log(namen.length, "Bilder in", ((Date.now() - t0) / 1000).toFixed(1), "s"); await br.close();
