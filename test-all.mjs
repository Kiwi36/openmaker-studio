import {generateModel,DEFAULTS} from './dist/engine.js';
import {presets} from './dist/presets.js';
let bad=0;for(const preset of Object.keys(presets)){try{const m=await generateModel({...DEFAULTS,preset,quality:'Fast',surface:'Smooth'});console.log(preset,m.shell.components,m.core.components,m.shell.indices.length/3,m.core.indices.length/3);if(m.shell.components!==1||m.core.components!==1)bad++}catch(e){bad++;console.log('FAIL',preset,e.message)}}console.log('Total questionable',bad)
