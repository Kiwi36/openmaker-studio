import assert from 'node:assert/strict';
import fs from 'node:fs';
import {generateModel,DEFAULTS} from './dist/engine.js';
import {presets,normalizeSavedPreset,RECIPE_REVISION} from './dist/presets.js';
import {inspectDesign,testMotion} from './dist/validation.js';
const oldDir=process.argv[2], oldEngine=oldDir?await import(oldDir+'/dist/engine.js'):null;
const s={...DEFAULTS};
assert.equal(presets['Ribbon Cone'][6],7);
const legacy=normalizeSavedPreset(s,undefined);
assert.equal(legacy.preset,'Custom');assert.equal(legacy.tip,1.5);
assert.equal(normalizeSavedPreset(s,RECIPE_REVISION).preset,'Ribbon Cone');
const old=await generateModel(legacy),now=await generateModel(s);
assert(inspectDesign(old,legacy).messages.some(x=>x.code==='fragile-tip'));
assert(!inspectDesign(now,s).messages.some(x=>x.code==='fragile-tip'));
const near=m=>m.meta.upperShell.samples.find(x=>x.offset===1).minArea;
assert(near(now)>4 && near(old)<.1);assert(Math.abs(now.meta.upperShell.z-75)<.01);
console.log('DEFAULT RETEST old top',old.meta.upperShell.z,'old near-tip area',near(old),'new top',now.meta.upperShell.z,'new near-tip area',near(now),'old/new shell volume',old.shell.volume,now.shell.volume);
if(oldEngine){
 const before=await oldEngine.generateModel(s);
 for(const key of ['shell','core']){
 assert.deepEqual(old[key].positions,before[key].positions);assert.deepEqual(old[key].indices,before[key].indices)
 }
 console.log('Legacy browser save maps to original Custom mesh');
}
for(const quality of ['Fast','Balanced','Fine','Ultra']){
 const settings={...s,quality};
 const m=await generateModel(settings);
 const r=inspectDesign(m,settings);
 assert.equal(m.shell.components,1);assert.equal(m.core.components,1);assert.notEqual(r.level,'error');assert(!r.messages.some(x=>x.code==='fragile-tip'));
 const motion=await testMotion(m);
 assert.equal(motion.collisions,0,JSON.stringify(motion));
 console.log('DEFAULT',quality,'tip area',near(m),'motion',motion.samples,motion.maxVolume,'volume',m.shell.volume);
}
for(const surface of ['Smooth','Flow Waves','Fluted Facets','Diamond Weave','Scale Grooves','Hammered']){
 const settings={...s,surface},m=await generateModel(settings);
 assert.equal(m.shell.components,1);assert.equal(m.core.components,1);assert(!inspectDesign(m,settings).messages.some(x=>x.code==='fragile-tip'));
 console.log('SURFACE',surface,'area',near(m),'closed components',m.shell.components,m.core.components);
}
if(oldEngine){
 for(const preset of Object.keys(presets).filter(n=>n!=='Ribbon Cone')){
  const settings={...s,preset,quality:'Fast',surface:'Smooth'},before=await oldEngine.generateModel(settings),after=await generateModel(settings);
  for(const key of ['shell','core']){assert.deepEqual(after[key].positions,before[key].positions);assert.deepEqual(after[key].indices,before[key].indices)}
  const w=inspectDesign(after,settings).messages.map(x=>x.code);console.log('UNCHANGED',preset,w.join(','));
 }
}
console.log('PASS Reinforced cone and unchanged other presets.');
