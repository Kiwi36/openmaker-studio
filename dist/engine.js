import Module from './vendor/manifold.js';
import {presets, normalizeRetiredPreset} from './presets.js?v=0.1.5';
export const DEFAULTS={preset:'Ribbon Cone',base:'Cylinder',height:50,lobes:4,depth:4,mean:8,twist:90,lobeShape:'Classic',sharp:1,stem:.45,head:.5,wall:3.2,tip:6,middle:10.825,waist:50,curve:1,smooth:false,sides:0,aspect:1,rounding:.18,outerRotation:0,outerTwist:0,tipScale:1,middleScale:1,clearance:.45,chamfer:.2,continuous:false,quality:'Balanced',surface:'Helical Ribs',surfaceDepth:.45,repeats:18,rows:10,extraTwist:0,textureShell:true,textureCore:true,spacing:5};
const rad=Math.PI/180, cos=x=>Math.cos(x*rad),sin=x=>Math.sin(x*rad),tan=x=>Math.tan(x*rad),atan=x=>Math.atan(x)/rad,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,rot=(p,a)=>[p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a)],cross=(a,b)=>a[0]*b[1]-a[1]*b[0],norm=p=>Math.hypot(...p),wave=a=>(1+cos(a))/2;
let engine;
export async function init(){if(!engine){engine=await Module();engine.setup()}return engine}
export function geometryValues(s){
 s=normalizeRetiredPreset(s);
 const p=s.preset==='Custom'?[s.height,s.lobes,s.depth,s.mean,s.wall,s.twist,s.tip,s.middle,s.smooth,s.waist,s.curve,s.lobeShape==='Petal'?1:0,s.stem,s.head,s.sharp,s.sides,s.aspect,s.rounding,s.outerRotation,s.outerTwist]:(presets[s.preset]||presets['Ribbon Cone']);
 const H=clamp(p[0],10,150),L=Math.round(clamp(p[1],2,10)),A=clamp(p[2],.5,6),M=clamp(p[3],8,30),wall=clamp(p[4],1.8,10),gap=clamp(s.clearance,.12,1.2),chamfer=clamp(s.chamfer,0,.8),petal=p[11]===1,stem=clamp(p[12],0,1),head=clamp(p[13],0,1),sharp=clamp(p[14],.65,2.5);
 const base=s.preset==='Custom'?s.base:'Freeform',rb0=M+A+gap+wall;
 const bt=base==='Cone'?Math.max(M-A+gap+1.2,rb0*.5):rb0,bm=base==='Cone'?(rb0+bt)/2:base==='Barrel'?rb0*1.22:base==='Hourglass'?Math.max(M+gap+1.3,rb0*.77):rb0;
 const rtReq=base==='Freeform'?clamp(p[6],1,40):clamp(bt*s.tipScale,1,40),rmReq=base==='Freeform'?clamp(p[7],1,45):clamp(bm*s.middleScale,1,45);
 const smooth=base==='Freeform'?p[8]:p[8]||base==='Barrel'||base==='Hourglass',w=clamp(p[9],15,85)/100,curv=clamp(p[10]*(base==='Hourglass'?1.15:1),.6,2.4);
 const nsides=base==='Freeform'?Math.round(clamp(p[15],0,16)):base==='Triangle'?3:['Square','Oval','Twisted Prism'].includes(base)?4:base==='Hexagon'?6:base==='Octagon'?8:0,S=Math.max(3,nsides),asp=clamp(p[16]*(base==='Oval'?1.4:1),.6,1.8);
 const rounding=base==='Freeform'?clamp(p[17],0,1):clamp(p[17]-.18+(base==='Triangle'?.24:base==='Oval'?1:base==='Twisted Prism'?.20:.15),0,1),outerRot=clamp(p[18],-180,180),outerReq=clamp(p[19]+(base==='Twisted Prism'?90:0),-180,180);
 const ultra=s.quality==='Ultra',fine=s.quality==='Fine',fast=s.quality==='Fast',per=ultra?72:fine?48:fast?24:32,N=L*per,No=nsides>0?S*(ultra?32:fine?16:fast?8:12):Math.max(ultra?192:fine?120:fast?64:80,L*(ultra?24:fast?6:8));
 const budget=ultra?160000:fine?36000:fast?11000:20000,cap=Math.max(24,Math.min(ultra?320:fine?160:fast?75:110,Math.floor(budget/Math.max(N,No))-5)),step=ultra?1:fine?1.8:fast?4:2.5;
 const balN=L*32,balNo=nsides>0?S*12:Math.max(80,L*8),balCap=Math.max(24,Math.min(110,Math.floor(20000/Math.max(balN,balNo))-5)),turnLimit=ultra?Math.min(step*cap,2.5*balCap):step*cap;
 const lim=Math.min(360,4*H/(M+A)/rad,turnLimit),T=clamp(p[5],-lim,lim),outerBound=Math.max(rb0,rtReq,rmReq)*Math.max(asp,1/asp)*(rounding+(1-rounding)/cos(180/S)),outerLim=Math.min(180,4*H/outerBound/rad,turnLimit),OT=nsides===0?0:clamp(outerReq,-outerLim,outerLim);
 const Z=Math.max(24,Math.min(cap,Math.max(Math.ceil(H/(ultra?.4:fine?.8:fast?1.8:1.2)),Math.ceil(Math.max(Math.abs(T),Math.abs(OT))/step)))),k=T*rad/H,beta=180/L;
 const fitSteps=ultra?Math.max(24,Math.min(balCap,Math.max(Math.ceil(H/1.2),Math.ceil(Math.max(Math.abs(T),Math.abs(OT))/2.5)))):Z,fitPer=ultra?32:per,margin=(petal?.055:.035)+(M+A)*(1-cos(Math.abs(T)/fitSteps/2))*2+2*A*Math.pow(Math.PI/fitPer,2),dist=gap+margin;
 return {p,H,L,A,M,wall,gap,chamfer,petal,stem,head,sharp,base,rb0,rtReq,rmReq,smooth,w,curv,nsides,S,asp,rounding,outerRot,outerReq,ultra,fine,fast,per,N,No,Z,k,beta,margin,dist,T,OT};
}
export async function generateModel(s){
 const api=await init(),g=geometryValues(s),{H,L,A,M,wall,gap,chamfer,petal,stem,head,sharp,rb0,rtReq,rmReq,smooth,w,curv,nsides,S,asp,rounding,outerRot,ultra,fine,fast,per,N,No,Z,k,beta,margin,dist,T,OT}=g;
 const samples=ultra?(petal?256:192):(petal?128:96);
 // Petal angular warp is in radians; section angles are in degrees.
 function section(t){const ph=L*t,c=cos(ph),sn=sin(ph),u=clamp((1+c)/2,0,1),str=clamp(4*A/M,0,1),hh=(1.4+1.6*head)*str,nn=(2.4-.65*stem)*str,q=hh*u**5-nn*(1-u),du=5*hh*u**4+nn;return petal?[M-A+2*A*u,-A*L*sn,t+sn*q/(L*rad),1+c*q-.5*sn*sn*du]:[M-A+2*A*u**sharp,-A*L*sharp*sn*Math.max(u,1e-8)**(sharp-1),t,1]}
 function offsetPoint(t,d){const [r,dr,ang,dp]=section(t),nr=r*dp,nt=-dr,nz=k*r*dr,sc=d/Math.hypot(nr,nt,nz);return rot([r+sc*nr,sc*nt],ang-k*sc*nz/rad)}
 function segments(d){const q=Array.from({length:2*samples+1},(_,i)=>offsetPoint(beta*(i-samples)/samples,d));const seg=[];for(let s=-1;s<=1;s++)for(let i=0;i<q.length-1;i++)seg.push([rot(q[i],s*2*beta),rot(q[i+1],s*2*beta)]);return seg}
 function radiusAt(es,t,fallback){const u=[cos(t),sin(t)];let best=-1;for(const [a,b] of es){const v=[b[0]-a[0],b[1]-a[1]],den=cross(u,v);if(Math.abs(den)<=1e-10)continue;const r=cross(a,v)/den,f=cross(a,u)/den;if(r>=0&&f>=-1e-8&&f<=1+1e-8)best=Math.max(r,best)}return best<0?fallback:best}
 function half(d){const es=(!petal&&d===0)?[]:segments(d);if(!petal)return Array.from({length:per/2+1},(_,j)=>{const t=beta*j/(per/2),r=d===0?section(t)[0]:radiusAt(es,t,M+A+d);return [r*cos(t),r*sin(t)]});
 const rseam=radiusAt(es,beta,M-A+d),x0=Math.max(0,rseam*cos(beta)),y0=rseam*sin(beta),xmax=M+A+d;return Array.from({length:per/2+1},(_,j)=>{const t=j/(per/2),x=lerp(x0,xmax,(1+cos(180*t))/2);if(j===0)return[x,0];if(j===per/2)return[x,y0];let y=0;for(const[a,b] of es){const dx=b[0]-a[0],f=Math.abs(dx)>1e-10?(x-a[0])/dx:-1,h=f>=-1e-8&&f<=1+1e-8?lerp(a[1],b[1],clamp(f,0,1)):-1;if(h<=(L===2?M+A+d+3:x*tan(beta)+.001))y=Math.max(y,h)}return[x,y]})}
 function tile(v){const r=[];for(let s=0;s<L;s++)for(let j=-per/2;j<per/2;j++){let q=v[Math.abs(j)];r.push(rot([q[0],j<0?-q[1]:q[1]],s*2*beta))}return r}
 const core2=tile(half(0)),cut2=tile(half(dist)),lip2=chamfer>0?tile(half(dist+chamfer)):cut2,minCav=Math.min(...cut2.map(norm)),maxCav=Math.max(...lip2.map(norm));
 function ease(t,lower=false){const x=clamp(t,0,1),v=lower?1-x:x,e=smooth?(1-cos(180*v))/2:v,r=e**curv;return lower?1-r:r}
 const guardPeak=r=>Math.abs(r-(M+A+dist))<.035?M+A+dist+.045:r,rmPre=Math.max(rmReq,minCav+1),need=rmPre+(minCav+.20-rmPre)/Math.max(ease((.70-w)/(1-w)),.000001);
 const rb=s.continuous?Math.max(rb0,maxCav+1.2):Math.max(rb0,M+A+dist+chamfer+1.2),rm=s.continuous?Math.max(rmPre,maxCav+1.2):guardPeak(rmPre),rt=s.continuous?Math.max(rtReq,maxCav+1.2):guardPeak(Math.max(rtReq,need));
 const envelope=t=>rb+(rm-rb)*ease(t/w,true)+(rt-rm)*ease((t-w)/(1-w));
 function polyFactor(theta){if(!nsides)return 1;const b=180/S,a=Math.abs(theta-Math.round(theta/(2*b))*2*b),center=(1-rounding)/cos(b),threshold=atan((1-rounding)*tan(b)),dd=b-a,perp=center*sin(dd);return a<Math.min(threshold,b)?1/cos(a):center*cos(dd)+Math.sqrt(Math.max(0,rounding*rounding-perp*perp))}
 const tex=s.surface!=='Smooth'&&s.surfaceDepth>0&&(s.textureCore||s.textureShell),reps=Math.round(clamp(s.repeats,6,32)),rows=Math.round(clamp(s.rows,4,24)),extra=clamp(s.extraTwist,-180,180),on=part=>tex&&(part==='shell'?s.textureShell:s.textureCore);
 function pattern(a,t){const u=reps*(a+(nsides===0?0:outerRot+OT*(t-.5))-(T+extra)*(t-.5)),v=360*rows*t;switch(s.surface){case 'Helical Ribs':return wave(u)**2;case 'Flow Waves':return wave(u+.8/rad*sin(v))**2;case 'Fluted Facets':return Math.abs(2*(u/360-Math.floor(u/360))-1);case 'Diamond Weave':return Math.max(wave(u+v),wave(u-v))**4;case 'Scale Grooves':return wave(v+1.25/rad*cos(u))**4;case 'Hammered':return clamp(.5+.18*sin(u+2*sin(v))+.17*cos(v+1.5*sin(u))+.15*cos(2*u-v),0,1);default:return 0}}
 function outer2(t,part,n){const e=envelope(t);return Array.from({length:n},(_,i)=>{const a=i*360/n,r0=e*polyFactor(a),marginWall=s.continuous?Math.max(0,r0-maxCav-.8):Math.max(0,r0-minCav-.6),nom=Math.min(clamp(s.surfaceDepth,0,1),.12*r0,.25*wall),dep=(part==='shell'?Math.min(nom,marginWall):nom)*clamp(Math.min(t,1-t)*H/2,0,1),r=r0-(on(part)?dep*pattern(a,t):0),q=nsides===0?[r*cos(a),r*sin(a)]:[r*cos(a)*Math.max(1,asp),r*sin(a)*Math.max(1,1/asp)];return rot(q,nsides===0?0:outerRot+OT*(t-.5))})}
 const angleCap=ultra?384:fine?240:fast?112:168,axialCap=ultra?320:fine?160:fast?75:112,texNoReq=Math.max(No,Math.min(angleCap,reps*(['Diamond Weave','Scale Grooves'].includes(s.surface)?8:6))),texNo=nsides>0?Math.ceil(texNoReq/S)*S:texNoReq,cycles=Math.abs(T+extra-(nsides===0?0:OT))*reps/360+(['Helical Ribs','Fluted Facets'].includes(s.surface)?0:rows),texZ=Math.max(Z,Math.min(axialCap,Math.ceil(cycles*6),Math.max(Z,Math.floor((ultra?160000:fine?40000:fast?12000:24000)/texNo)-1)));
 const zs=Array.from({length:Z+1},(_,i)=>H*i/Z),iz=chamfer>0?[0,chamfer,...zs.filter(z=>z>chamfer+1e-7&&z<H-chamfer-1e-7),H-chamfer,H]:zs,cz=[-.05,...iz,H+.05],relief=z=>chamfer>0?clamp(chamfer-Math.min(z,H-z),0,chamfer):0;
 const coreRing=z=>core2.map(q=>{const r=petal?0:relief(z),f=Math.max(.1,norm(q)-r)/norm(q);return rot([q[0]*f,q[1]*f],T*(z/H-.5))});
 const cutRing=z=>{const t=chamfer>0?relief(z)/chamfer:0;return cut2.map((q,i)=>rot([lerp(q[0],lip2[i][0],t),lerp(q[1],lip2[i][1],t)],T*(z/H-.5)))};
 function loft(rings,zs){const n=rings[0].length,R=rings.length,positions=new Float32Array(R*n*3),indices=[];let ix=0;for(let j=0;j<R;j++)for(const q of rings[j]){positions[ix++]=q[0];positions[ix++]=q[1];positions[ix++]=zs[j]}for(let j=0;j<R-1;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n,c=(j+1)*n+i,d=(j+1)*n+(i+1)%n;indices.push(a,b,d,a,d,c)}
 const capBottom=api.triangulate([rings[0]]),capTop=api.triangulate([rings[R-1]]);
 for(const tri of capBottom)indices.push(tri[2],tri[1],tri[0]);for(const tri of capTop)indices.push(...tri.map(i=>i+(R-1)*n));
 return new api.Manifold(new api.Mesh({numProp:3,vertProperties:positions,triVerts:new Uint32Array(indices)}))}
 function outer(part,ext=0){const n=on(part)?texNo:No,z=on(part)?texZ:Z,zs=Array.from({length:z+1},(_,i)=>H*i/z);if(ext){zs.unshift(-ext);zs.push(H+ext)}return loft(zs.map(z=>outer2(clamp(z/H,0,1),part,n)),zs)}
 const heap=[];const track=m=>(heap.push(m),m);try{
 const outerShell=track(outer('shell')),cut=track(loft(cz.map(cutRing),cz)),shell=track(outerShell.subtract(cut)),blank=track(loft(iz.map(coreRing),iz));let core=blank;if(Math.min(rb,rm,rt)-(on('core')?clamp(s.surfaceDepth,0,1):0)<=M+A+.04){const env=track(outer('core',.05));core=track(env.intersect(blank))}
 function read(m,label){if(m.status()!=='NoError'||m.isEmpty())throw new Error(label+' mesh could not be generated: '+m.status());const mesh=m.getMesh(),pos=new Float32Array(mesh.numVert*3);for(let i=0;i<mesh.numVert;i++)for(let j=0;j<3;j++)pos[i*3+j]=mesh.vertProperties[i*mesh.numProp+j];const pieces=m.decompose();let components=pieces.length;for(const part of pieces)part.delete();return{positions:pos,indices:new Uint32Array(mesh.triVerts),volume:m.volume(),components,surfaceRuns:new Uint32Array(mesh.runIndex||[]),surfaceIDs:new Uint32Array(mesh.runOriginalID||[])}}
 const parts={shell:read(shell,'Shell'),core:read(core,'Core')};
 let upperShell=null;
 try{
  const {min,max}=shell.boundingBox(),samples=[];
  for(const offset of [1,3]){
   if(max[2]-min[2]<=offset+.01)continue;
   const section=shell.slice(max[2]-offset);let pieces=[];
   try{pieces=section.decompose();samples.push({offset,components:pieces.length,minArea:pieces.length?Math.min(...pieces.map(p=>p.area())):0})}
   finally{for(const piece of pieces)piece.delete();section.delete()}
  }
  upperShell={z:max[2],samples};
 }catch(_err){/* Do not change or block the exported mesh if this advisory cannot be computed. */}
 const printDx=Math.max(rb,rm,rt)*(nsides===0?1:Math.max(asp,1/asp)*(rounding+(1-rounding)/cos(180/S)))+M+A+clamp(s.spacing,1,30);
 return {...parts,meta:{height:H,lobes:L,twist:T,requestedTwist:g.p[5],clearance:gap,margin,spacing:printDx,outerTwist:OT,quality:s.quality,upperShell,textureLimited:tex&&(texNo<reps*6||texZ<cycles*6)}}}
 finally{for(const m of heap.reverse())m.delete()}
}
