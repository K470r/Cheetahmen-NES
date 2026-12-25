// abre aplicar.html desde el disco y le da archivos buenos y malos: aplicar.html action52.nes esperada.nes
import {JSDOM} from 'jsdom';import fs from 'fs';import crypto from 'crypto';
const [,,pag,vol,esp]=process.argv;const V=fs.readFileSync(vol),E=fs.readFileSync(esp);const c=V.subarray(16);
const inv=Buffer.from(V);inv.fill(0,4,16);inv[4]=96;inv[5]=64;inv[6]=0x42;inv[7]=0xe0;const mal=Buffer.from(V);mal[500000]^=1;const largo=Buffer.concat([V,Buffer.alloc(16)]);
const casos={'cabecera NES 2.0':[V,1],'sin cabecera':[c,1],'otra cabecera':[inv,1],'un byte cambiado':[mal,0],'bytes de mas':[largo,0],'zip':[Buffer.concat([Buffer.from('PK\x03\x04'),Buffer.alloc(900)]),0],'el parche':[fs.readFileSync(new URL("../parche/Cheetahmen-NES.bps",import.meta.url)),0],'la ROM ya hecha':[E,0],'vacio':[Buffer.alloc(0),0]};
async function abre(antes){const d=await JSDOM.fromFile(pag,{runScripts:'dangerously',resources:undefined,pretendToBeVisual:true,beforeParse(w){w.URL.createObjectURL=b=>{w._blob=b;return 'blob:x';};w.URL.revokeObjectURL=()=>{w._blob=null;};for(const k of ['fetch','XMLHttpRequest','WebSocket'])w[k]=function(){throw Error('red usada');};antes&&antes(w);}});return d.window;}
async function da(w,buf,modo){const f=new w.File([new w.Uint8Array(buf)],'x.nes');w._blob=null;
 if(modo==='soltar'){const e=new w.Event('drop',{bubbles:true,cancelable:true});e.dataTransfer={files:[f]};w.document.getElementById('zona').dispatchEvent(e);if(!e.defaultPrevented)console.log('OJO: el navegador abriria el archivo');}
 else{const i=w.document.getElementById('archivo');Object.defineProperty(i,'files',{value:[f],configurable:true});Object.defineProperty(i,'value',{value:'',writable:true,configurable:true});i.dispatchEvent(new w.Event('change'));}
 const t0=Date.now();await new Promise(s=>{const k=setInterval(()=>{const q=w.document.getElementById('estado');if(q.className||Date.now()-t0>30000){clearInterval(k);s();}},20);});
 const q=w.document.getElementById('estado');let r=null;if(w._blob)r=Buffer.from(await new Promise(s=>{const l=new w.FileReader();l.onload=()=>s(l.result);l.readAsArrayBuffer(w._blob);}));
 return {txt:q.textContent,cls:q.className,ms:Date.now()-t0,r,oculto:w.document.getElementById('bajar').hidden};}
let ok=true;const w=await abre();console.log(w.location.href);
for(const m of ['soltar','elegir'])for(const [n,[b,bien]] of Object.entries(casos)){const x=await da(w,b,m);const igual=x.r&&x.r.equals(E);const pasa=bien?igual&&!x.oculto:!x.r&&x.oculto&&x.cls==='mal';ok&&=pasa;if(m==='soltar'||!pasa)console.log(pasa?'bien':'MAL',m,'|',n,'|',x.ms+' ms','|',igual?'identica a la esperada':x.txt.slice(0,110));}
// otros navegadores pueden dar tanh distinta en el ultimo digito
let r=7,mal2=0;for(let k=0;k<20;k++){const w2=await abre(w=>{const t=w.Math.tanh;w.Math.tanh=x=>{r=(r*1103515245+12345)&0x7fffffff;return t(x)*(1+((r>>8)%7-3)*2.2e-16);};});const x=await da(w2,V,'soltar');if(!(x.r&&x.r.equals(E)))mal2++;w2.close();}
console.log('con tanh alterada: fallos',mal2,'de 20');console.log(ok&&!mal2?'TODO BIEN':'HAY FALLOS');process.exit(0);
