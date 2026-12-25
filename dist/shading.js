// Display-only, crease-aware vertex normals for the Manifold output.
// The printable mesh is never welded, simplified, moved, or re-triangulated.
// Each boolean operand, planar end cap, and >50° crease is a smoothing boundary.
export function createPreviewMesh(part, creaseDegrees=50){
  const p=part.positions,idx=part.indices,vertexCount=p.length/3,faceCount=idx.length/3;
  const normals=new Float32Array(idx.length),areas=new Float64Array(faceCount);
  const surface=new Uint32Array(faceCount),caps=new Uint8Array(faceCount);
  const runIndex=part.surfaceRuns||[],runIds=part.surfaceIDs||[];
  let minZ=Infinity,maxZ=-Infinity;
  for(let i=2;i<p.length;i+=3){minZ=Math.min(minZ,p[i]);maxZ=Math.max(maxZ,p[i])}
  const endTolerance=Math.max(1e-6,(maxZ-minZ)*1e-7);
  let run=0;
  for(let f=0;f<faceCount;f++){
    const c=f*3,a=idx[c]*3,b=idx[c+1]*3,d=idx[c+2]*3;
    while(run+1<runIndex.length-1 && c>=runIndex[run+1])run++;
    surface[f]=runIds[run]??run;
    if(Math.max(Math.abs(p[a+2]-minZ),Math.abs(p[b+2]-minZ),Math.abs(p[d+2]-minZ))<=endTolerance)caps[f]=1;
    else if(Math.max(Math.abs(p[a+2]-maxZ),Math.abs(p[b+2]-maxZ),Math.abs(p[d+2]-maxZ))<=endTolerance)caps[f]=2;
    const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2];
    const vx=p[d]-p[a],vy=p[d+1]-p[a+1],vz=p[d+2]-p[a+2];
    const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,area=Math.hypot(x,y,z);
    areas[f]=area;
    if(area>1e-20){normals[c]=x/area;normals[c+1]=y/area;normals[c+2]=z/area;}
    else normals[c+2]=1; // Existing degenerate triangles remain unchanged.
  }

  // Connected corner fans, not merely all faces sharing a vertex. This
  // avoids smoothing across an operand seam, a finite cap or a sharp crease.
  const parent=new Int32Array(idx.length),rank=new Uint8Array(idx.length);
  for(let c=0;c<idx.length;c++)parent[c]=c;
  function root(c){let r=c;while(parent[r]!==r)r=parent[r];while(parent[c]!==c){const next=parent[c];parent[c]=r;c=next;}return r;}
  function join(a,b){a=root(a);b=root(b);if(a===b)return;if(rank[a]<rank[b])[a,b]=[b,a];parent[b]=a;if(rank[a]===rank[b])rank[a]++;}
  const next=c=>c%3===2?c-2:c+1;
  const edges=new Map(),cosCrease=Math.cos(creaseDegrees*Math.PI/180);
  for(let c=0;c<idx.length;c++){
    const n=next(c),a=idx[c],b=idx[n];
    const key=Math.min(a,b)*vertexCount+Math.max(a,b);
    const other=edges.get(key);
    if(other===undefined){edges.set(key,c);continue;}
    edges.delete(key);
    const f=Math.floor(c/3),g=Math.floor(other/3),fc=f*3,gc=g*3;
    if(f===g||surface[f]!==surface[g]||caps[f]!==caps[g]||areas[f]<=1e-20||areas[g]<=1e-20)continue;
    const dot=normals[fc]*normals[gc]+normals[fc+1]*normals[gc+1]+normals[fc+2]*normals[gc+2];
    if(dot<cosCrease)continue;
    const m=next(other);
    if(a===idx[other]&&b===idx[m]){join(c,other);join(n,m);}
    else if(a===idx[m]&&b===idx[other]){join(c,m);join(n,other);}
  }

  // Remap only the display vertices. Each triangle retains all three exact
  // coordinates and the same winding/order as the manufacturing geometry.
  let count=0;const rootToVertex=new Int32Array(idx.length).fill(-1),renderIndices=new Uint32Array(idx.length);
  for(let c=0;c<idx.length;c++){const r=root(c);if(rootToVertex[r]<0)rootToVertex[r]=count++;renderIndices[c]=rootToVertex[r];}
  const renderPositions=new Float32Array(3*count),accum=new Float64Array(3*count),renderNormals=new Float32Array(3*count);
  // Angle-weighting resists the tiny, long triangles produced by Booleans.
  for(let c=0;c<idx.length;c++){
    const f=Math.floor(c/3),fc=3*f,nextC=next(c),prevC=next(nextC),a=3*idx[c],b=3*idx[nextC],d=3*idx[prevC],j=3*renderIndices[c];
    renderPositions[j]=p[a];renderPositions[j+1]=p[a+1];renderPositions[j+2]=p[a+2];
    const dot=(p[b]-p[a])*(p[d]-p[a])+(p[b+1]-p[a+1])*(p[d+1]-p[a+1])+(p[b+2]-p[a+2])*(p[d+2]-p[a+2]);
    const weight=areas[f]>1e-20?Math.atan2(areas[f],dot):0;
    accum[j]+=normals[fc]*weight;accum[j+1]+=normals[fc+1]*weight;accum[j+2]+=normals[fc+2]*weight;
    // Deterministic local backup for a pre-existing zero-area-only fan.
    renderNormals[j]=normals[fc];renderNormals[j+1]=normals[fc+1];renderNormals[j+2]=normals[fc+2];
  }
  for(let j=0;j<accum.length;j+=3){const d=Math.hypot(accum[j],accum[j+1],accum[j+2]);if(d>1e-20){renderNormals[j]=accum[j]/d;renderNormals[j+1]=accum[j+1]/d;renderNormals[j+2]=accum[j+2]/d;}}
  return {positions:renderPositions,indices:renderIndices,normals:renderNormals};
}
