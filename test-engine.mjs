import {generateModel,DEFAULTS} from './dist/engine.js';
for(const settings of [{...DEFAULTS,quality:'Fast'},{...DEFAULTS,preset:'Petal Bloom',surface:'Diamond Weave',textureCore:false,quality:'Fast'}]){
let t=Date.now();const model=await generateModel(settings);console.log(settings.preset,model.meta,model.shell.indices.length/3,model.core.indices.length/3,model.shell.volume,model.core.volume,model.shell.components,model.core.components,Date.now()-t)}
