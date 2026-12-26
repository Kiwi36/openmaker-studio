// Copyright (C) 2026 KiwiLab.print. SPDX-License-Identifier: GPL-3.0-only
// Configure the standalone v2.5 template without touching its neutral relative controls.
const SCAD_FIELDS={preset:'Design_Preset',base:'Base_Shape',height:'Height',lobes:'Lobes',depth:'Lobe_Depth',mean:'Mean_Radius',twist:'Twist',lobeShape:'Lobe_Shape',sharp:'Lobe_Sharpness',stem:'Petal_Stem_Width',head:'Petal_Head_Width',wall:'Bottom_Wall_Thickness',tip:'Tip_Radius',middle:'Middle_Radius',waist:'Waist_Position',curve:'Profile_Curvature',smooth:'Smooth_Profile',sides:'Outer_Sides',aspect:'Aspect_Ratio',rounding:'Corner_Roundness',outerRotation:'Outer_Rotation',outerTwist:'Outer_Twist',tipScale:'Base_Tip_Scale',middleScale:'Base_Middle_Scale',clearance:'True_Clearance',chamfer:'Entry_Chamfer',continuous:'Continuous_Shell',quality:'Quality',surface:'Surface',surfaceDepth:'Surface_Depth',repeats:'Surface_Repeats',rows:'Surface_Rows',extraTwist:'Surface_Extra_Twist',textureShell:'Texture_Shell',textureCore:'Texture_Core',spacing:'Print_Spacing'};
export function configureSCAD(template,settings,appearance){
  const values=Object.fromEntries(Object.entries(SCAD_FIELDS).map(([k,v])=>[v,settings[k]]));
  // The new menu lists direct Custom bases. Preserve the actual absolute
  // settings in hidden variables, so the first render matches the saved design.
  if(settings.preset==='Custom') values.Design_Preset='Custom '+settings.base;
  Object.assign(values,{Colour_Palette:'Custom',Shell_Colour:'Custom Hex',Core_Colour:'Custom Hex',Shell_Custom_Hex:appearance.shell,Core_Custom_Hex:appearance.core,Output:'Print'});
  const menu=template.match(/^Design_Preset\s*=.*?\/\/\s*\[([^\]]+)\]/m)?.[1]?.split(',');
  if(!menu?.includes(values.Design_Preset)) throw new Error('Unsupported SCAD starting design: '+values.Design_Preset);
  let result=template;
  for(const [k,v] of Object.entries(values)){
    if(v===undefined || v===null || (typeof v==='number'&&!Number.isFinite(v))) throw new Error('Invalid SCAD setting: '+k);
    const re=new RegExp('^'+k+' = [^;]*;','m');
    if(!re.test(result)) throw new Error('SCAD template parameter missing: '+k);
    result=result.replace(re,()=>k+' = '+(typeof v==='string'?JSON.stringify(v):String(v))+';');
  }
  return result;
}
