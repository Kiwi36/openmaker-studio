// Validation is deliberately independent of modelling and never alters an STL.
import {init,geometryValues} from './engine.js?v=0.1.5';
export const MOTION_POSITIONS = [-.9,-.75,-.5,-.25,0,.25,.5,.75,.9];
export const COLLISION_MM3 = .02;
export function inspectDesign(model,settings){
 const messages=[], add=(level,code,message)=>messages.push({level,code,message});
 const m=model.meta,g=geometryValues(settings);
 for(const [key,label] of [['shell','Shell'],['core','Core']]){
  const p=model[key];
  if(!p||!Number.isFinite(p.volume)||p.volume<=0||p.indices.length===0)
   add('error',key+'-invalid',label+' has no valid solid volume.');
  else if(p.components!==1) add('error',key+'-components',label+' contains '+p.components+' disconnected solids; revise the envelope, lobes or relief.');
 }
 if(m.clearance<.45-1e-8) add('warning','clearance','Clearance is below the 0.45 mm starting value. Print a fit sample; printer and filament tolerances vary.');
 if(Math.abs(m.twist-m.requestedTwist)>.01) add('warning','twist','Requested twist is limited to '+m.twist.toFixed(1)+'° by the geometry guard. Increase height, reduce twist or change mesh quality.');
 if(g.nsides&&Math.abs(g.OT-g.outerReq)>.01) add('warning','outer-twist','Outer twist is limited to '+g.OT.toFixed(1)+'° by the geometry guard.');
 if(m.textureLimited) add('warning','texture','Relief sampling is limited. Reduce repeats or rows, or use a finer mesh.');
 if(settings.surface!=='Smooth'&&settings.surfaceDepth>0&&settings.textureShell&&g.wall<=2.2&&settings.surfaceDepth>=.6) add('warning','wall','Deep relief with a thin requested bottom wall. Reduce relief depth or increase wall; actual local thickness is not certified.');
 // Fin fragility screening: area of each connected horizontal material
 // section, 1 mm and 3 mm below the ACTUAL top of the shell. Not wall thickness.
 const nearEnd=m.upperShell?.samples?.find(x=>x.offset===1);
 if(nearEnd&&nearEnd.components>0&&nearEnd.minArea<1)
  add('warning','fragile-tip','Very small upper shell section ('+nearEnd.minArea.toFixed(2)+' mm², 1 mm below its top). Increase tip radius or use a less tapered profile; thin fins may break.');
 // These are estimates based on the exported mesh extents, not nozzle or printer calibration.
 const bounds={};
 for(const key of ['shell','core']){
  const p=model[key]?.positions;if(!p?.length)continue;
  const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
  for(let i=0;i<p.length;i++){const j=i%3;min[j]=Math.min(min[j],p[i]);max[j]=Math.max(max[j],p[i]);}
  bounds[key]={min,max};
 }
 if(bounds.shell&&bounds.core){
  const a=bounds.shell,b=bounds.core;
  const size=[Math.max(a.max[0],b.max[0]+m.spacing)-Math.min(a.min[0],b.min[0]+m.spacing),Math.max(a.max[1],b.max[1])-Math.min(a.min[1],b.min[1]),Math.max(a.max[2],b.max[2])-Math.min(a.min[2],b.min[2])];
  if(size.some(n=>n>180))add('warning','layout','Combined print layout exceeds 180 mm along an axis. Check build volume or export the pieces separately.');
 }
 return {level:messages.some(x=>x.level==='error')?'error':messages.some(x=>x.level==='warning')?'warning':'pass',messages};
}
function fromPart(api,p){
 const mesh=new api.Mesh({numProp:3,vertProperties:p.positions,triVerts:p.indices});
 const solid=new api.Manifold(mesh);
 if(solid.status()!=='NoError'||solid.isEmpty()){solid.delete();throw new Error('Could not reconstruct a closed solid for collision analysis.')}
 return solid;
}
// Test the same rotation and translation used by the assembly preview. The
// geometry is rotationally periodic by lobe index before exterior clipping;
// all tested registration offsets are explicit rather than assumed equivalent.
export async function testMotion(model,opts={}){
 const positions=opts.positions||MOTION_POSITIONS,registration=opts.registration??0;
 const api=await init(),heap=[],track=x=>(heap.push(x),x);
 const samples=[], H=model.meta.height, T=model.meta.twist, L=model.meta.lobes;
 try{
  const shell=track(fromPart(api,model.shell)),core=track(fromPart(api,model.core));
  for(const flip of [false,true]){
   let source=core;
   if(flip){const turned=track(core.rotate([180,0,0]));source=track(turned.translate([0,0,H]));}
   for(const pos of positions){
    let rotated,moved,overlap;
    try{
     rotated=source.rotate([0,0,T*pos+360*registration/L]);moved=rotated.translate([0,0,H*pos]);overlap=shell.intersect(moved);
     const status=overlap.status();if(status!=='NoError')throw new Error('Intersection analysis failed: '+status);
     const volume=overlap.isEmpty()?0:Math.max(0,overlap.volume());
     if(!Number.isFinite(volume))throw new Error('Invalid intersection volume.');
     samples.push({position:pos,flip,volume});
     opts.onProgress?.(samples.length,positions.length*2);
    }finally{overlap?.delete();moved?.delete();rotated?.delete();}
   }
  }
  const maxVolume=Math.max(0,...samples.map(s=>s.volume)),worst=samples.reduce((a,b)=>a.volume>=b.volume?a:b,samples[0]);
  return {samples:samples.length,registration,maxVolume,worst,collisions:samples.filter(s=>s.volume>COLLISION_MM3).length,threshold:COLLISION_MM3};
 }finally{for(const solid of heap.reverse())solid.delete();}
}
