import assert from 'node:assert/strict';
import {generateModel,DEFAULTS} from './dist/engine.js';
import {createPreviewMesh} from './dist/shading.js';
import {presets} from './dist/presets.js';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
const baseArg=process.argv[2],baseline=baseArg?(await import(pathToFileURL(baseArg).href)).generateModel:null;
const bytes=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength);
function verify(part,draw){
 assert.equal(draw.indices.length,part.indices.length);assert.equal(draw.positions.length,draw.normals.length);
 for(let c=0;c<part.indices.length;c++){const a=part.indices[c]*3,b=draw.indices[c]*3;assert.equal(draw.positions[b],part.positions[a]);assert.equal(draw.positions[b+1],part.positions[a+1]);assert.equal(draw.positions[b+2],part.positions[a+2]);}
 for(let i=0;i<draw.normals.length;i+=3){let norm=Math.hypot(draw.normals[i],draw.normals[i+1],draw.normals[i+2]);assert.ok(Number.isFinite(norm)&&Math.abs(norm-1)<1e-5,'normal is not a finite unit vector');}
 // No render vertex may belong to more than one Boolean operand.
 const runs=part.surfaceRuns,ids=part.surfaceIDs,owner=new Map();
 let run=0;
 for(let c=0;c<draw.indices.length;c++){
  while(run+1<runs.length-1&&c>=runs[run+1])run++;
  const v=draw.indices[c],id=ids[run]??run;
  if(owner.has(v))assert.equal(owner.get(v),id,'Boolean smoothing boundary was crossed');else owner.set(v,id);
 }
}
function checkSynthetic(){
 // Face 0 and face 1 share an edge at 90° but use the same source ID.
 const cubeCorner={positions:Float32Array.from([0,0,0,1,0,0,0,1,0,0,0,1]),indices:Uint32Array.from([0,1,2,1,0,3]),surfaceRuns:Uint32Array.from([0,6]),surfaceIDs:Uint32Array.from([1])};
 const d=createPreviewMesh(cubeCorner);
 assert.notEqual(d.indices[0],d.indices[4]);
 assert.notEqual(d.indices[1],d.indices[3]);
 // Coplanar adjacent triangles on different Boolean sources still split.
 const coplanar={positions:Float32Array.from([0,0,0,1,0,0,0,1,0,1,1,0]),indices:Uint32Array.from([0,1,2,1,3,2]),surfaceRuns:Uint32Array.from([0,3,6]),surfaceIDs:Uint32Array.from([1,2])};
 const m=createPreviewMesh(coplanar);assert.notEqual(m.indices[1],m.indices[3]);assert.notEqual(m.indices[2],m.indices[5]);
 coplanar.surfaceRuns=Uint32Array.from([0,6]);coplanar.surfaceIDs=Uint32Array.from([1]);
 const smooth=createPreviewMesh(coplanar);assert.equal(smooth.indices[1],smooth.indices[3]);assert.equal(smooth.indices[2],smooth.indices[5]);
 console.log('Synthetic crease, seam, and smooth fan checks passed.');
}
checkSynthetic();
const cases=[];
for(const preset of Object.keys(presets))cases.push({...DEFAULTS,preset,quality:'Fast',surface:'Smooth'});
for(const quality of ['Fast','Balanced','Fine','Ultra'])for(const surface of ['Smooth','Helical Ribs','Flow Waves','Fluted Facets','Diamond Weave','Scale Grooves','Hammered'])if(quality!=='Fast'||surface!=='Smooth')cases.push({...DEFAULTS,preset:'Petal Tower',quality,surface});
for(const base of ['Triangle','Square','Twisted Prism','Freeform'])cases.push({...DEFAULTS,preset:'Custom',base,quality:'Balanced',surface:'Diamond Weave'});
let totalFaces=0,renderMS=0,maxMS=0,passed=0,changed=0;
for(const cfg of cases){
 const m=await generateModel(cfg);
 const old=baseline?await baseline(cfg):null;
 const t=performance.now();
 for(const key of ['shell','core']){
  const part=m[key],p0=Buffer.from(bytes(part.positions)),i0=Buffer.from(bytes(part.indices));
  const draw=createPreviewMesh(part);verify(part,draw);
  assert.ok(p0.equals(bytes(part.positions))&&i0.equals(bytes(part.indices)),'preview mutates part');
  if(old){assert.ok(bytes(old[key].positions).equals(bytes(part.positions))&&bytes(old[key].indices).equals(bytes(part.indices)),'manufacturing geometry changed');assert.equal(part.volume,old[key].volume);}
  totalFaces+=part.indices.length/3;
  changed+=draw.positions.length>part.positions.length?1:0;
 }
 const ms=performance.now()-t;renderMS+=ms;maxMS=Math.max(maxMS,ms);passed++;
 if(passed%10===0||passed===cases.length)console.log(passed+'/'+cases.length,'cases verified,','last',cfg.preset,cfg.quality,cfg.surface,'validation ms',ms.toFixed(1));
}
console.log(JSON.stringify({cases:passed,triangles:totalFaces,partPreviewsWithSplitVertices:changed,baselineChecked:!!baseline,averagePreviewAndValidationMs:renderMS/passed,maxPreviewAndValidationMs:maxMS}));
