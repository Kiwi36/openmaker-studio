import {generateModel} from './engine.js?v=0.1.5';
import {createPreviewMesh} from './shading.js?v=0.1.5';
self.onmessage=async e=>{
 const {id,settings,shadePreview}=e.data;
 try{
  const result=await generateModel(settings),transfers=[];
  for(const key of ['shell','core']){
   const part=result[key];
   transfers.push(part.positions.buffer,part.indices.buffer);
   if(shadePreview){
    part.preview=createPreviewMesh(part);
    transfers.push(part.preview.positions.buffer,part.preview.indices.buffer,part.preview.normals.buffer);
   }
   delete part.surfaceRuns;delete part.surfaceIDs;
  }
  self.postMessage({id,result},transfers);
 }catch(err){self.postMessage({id,error:err?.message||String(err)})}
};
