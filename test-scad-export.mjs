import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {tmpdir} from 'node:os';
import {execFileSync} from 'node:child_process';
import {configureSCAD} from './dist/scad-export.js';
import {DEFAULTS} from './dist/engine.js';
import {presets,normalizeSavedPreset} from './dist/presets.js';

const scad=readFileSync(new URL('./dist/passthrough-studio.scad',import.meta.url),'utf8');
const colors={shell:'#BB7955',core:'#6040C0'};
const bases=['Cylinder','Cone','Barrel','Hourglass','Triangle','Square','Hexagon','Octagon','Oval','Twisted Prism','Freeform'];
const cases=[
 ...Object.keys(presets).map(preset=>({...DEFAULTS,preset,quality:'Fast',surface:'Smooth'})),
 ...bases.map(base=>({...DEFAULTS,preset:'Custom',base,height:67,lobes:5,depth:4.3,mean:10.1,twist:145,tip:11,middle:13,shape:'Petal',wall:2.8,aspect:1.2,rounding:.3,outerRotation:33,outerTwist:-18,lobeShape:'Petal',quality:'Fast',surface:'Smooth'})),
 normalizeSavedPreset({...DEFAULTS,preset:'Diamond Twist',quality:'Fast',surface:'Smooth'},1),
 normalizeSavedPreset({...DEFAULTS,preset:'Counter Twist Hex',quality:'Fast',surface:'Smooth'},1),
 normalizeSavedPreset({...DEFAULTS,preset:'Ribbon Cone',quality:'Fast',surface:'Smooth'},1),
 {...DEFAULTS,preset:'Petal Tower',surface:'Scale Grooves',surfaceDepth:.36,chamfer:.25,clearance:.55,quality:'Fast'}
];
const oldDir=process.argv[2]&&resolve(process.argv[2]);
const previous=oldDir&&readFileSync(join(oldDir,'dist/passthrough-studio.scad'),'utf8');
const oldApp=oldDir&&readFileSync(join(oldDir,'dist/app.js'),'utf8');
const mapping=oldApp&&Object.fromEntries([...oldApp.match(/^const SCAD_FIELDS=(.*?);$/m)[1].matchAll(/(\w+):'([^']+)'/g)].map(m=>[m[1],m[2]]));
const dir=mkdtempSync(join(tmpdir(),'om-scad-export-'));
try{
 for(let i=0;i<cases.length;i++){
  const settings=cases[i];
  const exported=configureSCAD(scad,settings,colors);
  const design=settings.preset==='Custom'?'Custom '+settings.base:settings.preset;
  assert(exported.includes('Design_Preset = '+JSON.stringify(design)+';'));
  for(const [key,value] of Object.entries({Height_Scale:100,Width_Scale:100,Extra_Lobes:0,Extra_Twist:0,Extra_Wall_Thickness:0,Extra_Lobe_Depth:0,Extra_Tip_Radius:0,Extra_Waist_Radius:0})){
    assert(new RegExp('^'+key+' = '+value+';', 'm').test(exported));
  }
  assert(exported.includes('Shell_Custom_Hex = "#BB7955";'));
  // With a v0.1.5 checkout, compare the actual generated CSG solids exactly.
  if(previous){
   const values=Object.fromEntries(Object.entries(mapping).map(([k,v])=>[v,settings[k]]));
   Object.assign(values,{Colour_Palette:'Custom',Shell_Colour:'Custom Hex',Core_Colour:'Custom Hex',Shell_Custom_Hex:colors.shell,Core_Custom_Hex:colors.core,Output:'Print'});
   let original=previous;
   for(const [k,v] of Object.entries(values))original=original.replace(new RegExp('^'+k+' = [^;]*;','m'),k+' = '+(typeof v==='string'?JSON.stringify(v):String(v))+';');
   const previousFile=join(dir,'before.scad'),newFile=join(dir,'after.scad'),oldCSG=join(dir,'before.csg'),newCSG=join(dir,'after.csg');
   writeFileSync(previousFile,original);writeFileSync(newFile,exported);
   for(const [src,out] of [[previousFile,oldCSG],[newFile,newCSG]]){
    execFileSync('openscad',['-o',out,src],{stdio:['ignore','ignore','pipe'],timeout:60000});
   }
   assert.deepEqual(readFileSync(oldCSG),readFileSync(newCSG),'Configured export geometry changed: '+design);
  }
  console.log('PASS',i+1,design);
 }
 assert.throws(()=>configureSCAD(scad,{...DEFAULTS,preset:'not a preset'},colors));
 assert.throws(()=>configureSCAD(scad.replace(/^Height = .*;.*$/m,''),DEFAULTS,colors));
 console.log('PASS',cases.length,'configured exports',previous?'with exact v2.4 CSG equivalence':'with validated parameter assignments');
}finally{rmSync(dir,{recursive:true,force:true})}
