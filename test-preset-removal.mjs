import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {presets,normalizeRetiredPreset,presetToCustom} from './dist/presets.js';
import {generateModel,geometryValues,DEFAULTS} from './dist/engine.js';
const retired=['Diamond Twist','Counter Twist Hex'];
assert.equal(Object.keys(presets).length,24);
const scad=readFileSync(new URL('./dist/passthrough-studio.scad',import.meta.url),'utf8');
const menu=scad.match(/^Design_Preset\s*=.*?\/\/\s*\[([^\]]+)\]/m)[1].split(',');
assert.deepEqual(menu,[...Object.keys(presets),...['Cylinder','Cone','Barrel','Hourglass','Triangle','Square','Hexagon','Octagon','Oval','Twisted Prism','Freeform'].map(x=>'Custom '+x)]);
for(const name of retired){assert(!Object.hasOwn(presets,name));assert(!menu.includes(name))}
const names=JSON.parse(scad.match(/^recipe_names\s*=\s*(\[.*\]);/m)[1]);
const values=JSON.parse(scad.match(/^recipe_values\s*=\s*(\[.*\]);/m)[1]);
assert.equal(names.length,values.length);
const prior=process.argv[2] ? await import(process.argv[2]+'/dist/engine.js') : undefined;
const priorRecipes=process.argv[2] ? (await import(process.argv[2]+'/dist/presets.js')).presets : undefined;
for(const name of Object.keys(presets)){
 assert.deepEqual(presets[name],values[names.indexOf(name)]);
 if(priorRecipes){const previous=[...priorRecipes[name]];if(name==='Ribbon Cone')previous[6]=7;assert.deepEqual(presets[name],previous);}
 const settings={...DEFAULTS,preset:name,quality:'Fast',surface:'Smooth'};
 const custom=presetToCustom(settings);
 assert.deepEqual(geometryValues(settings).H,geometryValues(custom).H);
 if(prior&&!(name==='Ribbon Cone'&&priorRecipes[name][6]!==presets[name][6])){
  const before=await prior.generateModel(settings),after=await generateModel(settings);
  for(const part of ['shell','core']){
   assert.deepEqual(after[part].positions,before[part].positions);
   assert.deepEqual(after[part].indices,before[part].indices);
   assert.equal(after[part].volume,before[part].volume);
  }
  console.log(name,'mesh unchanged',after.shell.components,after.core.components);
 }
}
for(const name of retired){
 const saved={...DEFAULTS,preset:name,quality:'Fast',surface:'Smooth',clearance:.65,spacing:9};
 const custom=normalizeRetiredPreset(saved);
 assert.equal(custom.preset,'Custom');assert.equal(custom.base,'Freeform');assert.equal(custom.clearance,.65);assert.equal(custom.spacing,9);
 assert.deepEqual(geometryValues(saved).H,geometryValues(custom).H);
 if(prior){
  const before=await prior.generateModel(saved),after=await generateModel(custom);
  for(const part of ['shell','core']){
   assert.deepEqual(after[part].positions,before[part].positions);
   assert.deepEqual(after[part].indices,before[part].indices);
   assert.equal(after[part].volume,before[part].volume);
  }
 }
 console.log(name,'legacy design recovered as Custom');
}
console.log('PASS: 24 presets and SCAD dropdown; 2 retired design migrations.');
