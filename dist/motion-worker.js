import {testMotion} from './validation.js?v=0.1.5';
self.onmessage=async e=>{
 const {id,model,registration}=e.data;
 try{
  const result=await testMotion(model,{registration,onProgress:(done,total)=>self.postMessage({id,done,total})});
  self.postMessage({id,result});
 }catch(err){self.postMessage({id,error:err?.message||String(err)});}
};
