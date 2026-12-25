import assert from 'node:assert/strict';
import fs from 'node:fs';
import {generateModel,DEFAULTS} from './dist/engine.js';
import {presets} from './dist/presets.js';
import {inspectDesign,testMotion,MOTION_POSITIONS} from './dist/validation.js';
const ordinary={...DEFAULTS,surface:'Smooth',quality:'Fast'};
for(const preset of Object.keys(presets)){
 const settings={...ordinary,preset};
 const m=await generateModel(settings),r=inspectDesign(m,settings);
 assert.notEqual(r.level,'error',preset);
 console.log('PRESET',preset,r.level,r.messages.map(m=>m.code).join(','));
 if(['Petal Tower','Ribbon Cone','Octagon Spool','Double Helix'].includes(preset)){
  const motion=await testMotion(m);
  assert.equal(motion.samples,MOTION_POSITIONS.length*2);
  console.log('MOTION',preset,motion.collisions,motion.maxVolume);
 }
 if(preset==='Petal Tower'){
  // Negative controls: use actual solid geometry, not a mock collision API.
  const positive=await testMotion({...m,shell:m.core},{positions:[0]});
  assert(positive.collisions>=1 && positive.maxVolume>1);
  assert.equal(inspectDesign({...m,shell:{...m.shell,components:2}},settings).level,'error');
  const lowSettings={...settings,clearance:.12},low=await generateModel(lowSettings);
  assert(inspectDesign(low,lowSettings).messages.some(x=>x.code==='clearance'));
  console.log('NEGATIVE CONTROLS passed');
 }
}
const cases=JSON.parse(fs.readFileSync(new URL('./tests/printability-regression.json',import.meta.url)));
let detected=0;
for(const c of cases){
 try{
 const m=await generateModel(c.settings),r=inspectDesign(m,c.settings);
 if(r.level==='error'){detected++;console.log('CUSTOM',c.label,'ERROR',r.messages.map(x=>x.code).join(','));continue}
 const motion=await testMotion(m);
 if(c.expectCollision)assert(motion.collisions>0,'Expected collision not detected');
 if(motion.collisions)detected++;
 console.log('CUSTOM',c.label,r.level,motion.collisions,motion.maxVolume);
 }catch(e){if(c.expectCollision)throw e;detected++;console.log('CUSTOM',c.label,'engine rejected',e.message)}
}
console.log('CUSTOM detected',detected,'/',cases.length);
console.log('PASS: 24 preview checks, real intersection control, low clearance and disconnected component controls.');
const app=fs.readFileSync(new URL('./dist/app.js',import.meta.url),'utf8');
const gate=app.slice(app.indexOf('function safeBlocked()'),app.indexOf('function updateExport()'));
const check=new Function('$','inspection','motionResult','motionWorker','settings',gate+'; return Boolean(safeBlocked());');
const run=(safe,level,preset,result=null,worker=null)=>check(()=>({checked:safe}),{level},result,worker,{preset});
assert.equal(run(true,'error','Ribbon Cone'),true);
assert.equal(run(true,'pass','Custom'),true);
assert.equal(run(true,'pass','Ribbon Cone'),false);
assert.equal(run(true,'warning','Custom',{collisions:0}),false);
assert.equal(run(true,'pass','Custom',{collisions:1}),true);
assert.equal(run(false,'error','Custom',{collisions:1}),false);
assert.equal(run(true,'pass','Ribbon Cone',null,{}),true);
console.log('PASS Safe export gate.');
