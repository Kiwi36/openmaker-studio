import fs from 'node:fs';
import {generateModel,DEFAULTS} from './dist/engine.js';
import assert from 'node:assert/strict';
const reference=JSON.parse(fs.readFileSync(new URL('./tests/petal-tower-blender-top.json',import.meta.url))).cap;
function topEdges({positions:p,indices:f},H){
  const edges=new Map();
  for(let i=0;i<f.length;i+=3){let a=f[i],b=f[i+1],c=f[i+2];if([a,b,c].some(j=>Math.abs(p[j*3+2]-H)>1e-4))continue;
    for(let [x,y] of [[a,b],[b,c],[c,a]]){let k=[Math.min(x,y),Math.max(x,y)].join(',');edges.set(k,(edges.get(k)||0)+1)}}
  return [...edges].filter(([k,n])=>n===1).map(([k])=>k.split(',').map(Number).map(j=>[p[3*j],p[3*j+1]]));
}
function distanceSq(p,a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy;
 const t=l?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l)):0;
 return (p[0]-a[0]-t*dx)**2+(p[1]-a[1]-t*dy)**2;
}
function directed(A,B){
 let max=0;
 for(const [a,b] of A){const n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.05));for(let i=0;i<=n;i++){const t=i/n,p=[a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])];let lo=Infinity;for(const [c,d] of B)lo=Math.min(lo,distanceSq(p,c,d));max=Math.max(max,lo)}}
 return Math.sqrt(max);
}
for(const [quality,limit] of Object.entries({Fast:.25,Balanced:.18,Fine:.10,Ultra:.055})){
 const m=await generateModel({...DEFAULTS,preset:'Petal Tower',quality,surface:'Smooth'});
 const contour=topEdges(m.core,m.meta.height);
 const deviation=Math.max(directed(reference,contour),directed(contour,reference));
 console.log(quality,'max sampled contour deviation (mm)',deviation.toFixed(5),'limit',limit,'components',m.shell.components,m.core.components);
 assert.ok(contour.length>0&&deviation<limit,'Petal Tower contour regression');
 assert.equal(m.shell.components,1);assert.equal(m.core.components,1);
}
