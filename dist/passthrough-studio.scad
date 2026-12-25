// Copyright (C) 2026 KiwiLab.print (Kiwi36). SPDX-License-Identifier: GPL-3.0-only
// License: https://www.gnu.org/licenses/gpl-3.0.html — beta, no warranty to the extent permitted by law.
// PASSTHROUGH STUDIO — MakerWorld edition 2.4 REINFORCED RIBBON CONE BETA
// Based on the V5.4 fitting engine with V6-inspired Colour & Surface Lab. All dimensions in millimetres.
// Standalone OpenSCAD, no includes or external assets.
// V2.4: Ribbon Cone tip radius increased from 1.5 to 7 mm to reduce fragile fins. Physical retest required.
// V2.3 adds advisory checks only; geometry and recipe values are unchanged.
// V2.2 retains the V2.1 Petal fix; two named presets removed from the menu.
// V2.1 candidate: corrected radian-to-degree conversion of Petal angular warp.
// Restores the original Blender V6 Petal profile; other beta limitations remain.
// Preview a named Petal preset (e.g. Petal Tower). Check mesh and physical fit before printing.
// Print layout by default. Choose Classic or Petal in Custom.
// This web edition always uses reversible, mirror-symmetric lobes.
// Colour controls influence preview only. Export Shell only and Core only separately for AMS.
// The new exterior grooves are experimental: inspect thin walls and physical fit.
// Use Fast or Balanced while editing; Fine/Ultra may be slow on MakerLab.
// Local validation: OpenSCAD 2021.01, all seven surfaces evaluated (CSG).
// Smooth and zero-depth matched the original Ribbon Cone CSG solids exactly.
// Historical v2.0 Fast STL renders (Ribbon Cone/Helical Ribs and Petal Bloom/Diamond Weave,
// shell only textured) produced two closed components each with no unmatched
// mesh edges or zero-area triangles detected. MakerLab live UI, physical fit,
// all presets and high/extreme parameter combinations are not yet certified.
// V2.1: Petal Tower, Fast / Smooth / Print, CGAL render: two closed components;
// no unmatched edges or degenerate triangles detected. Remaining Custom Petal
// fit failures and some detached shell fragments are known beta limitations.

/* [Design] */
// 24 complete designs or Custom. Presets override the Custom shape controls below; Fit and Output remain editable.
Design_Preset = "Petal Bloom"; // [Custom,Ribbon Cone,Petal Bloom,Flower Hourglass,Rectangular Spiral,Triangle Twist,Red Vortex,Cypress Cone,Mini Pyramid,Petal Tower,Lotus Cone,Octagon Spool,Double Helix,Pocket Twister,Dodecagon Column,Off-Center Hourglass,Petal Scepter,Pentagon Pearl,Round Barrel,Petal Crown,Needle Spiral,Trilobe Petal,Starburst,Oval Ribbon,Reverse Flare]
// Custom only: choose a starting silhouette. Freeform uses your absolute manual exterior parameters.
Base_Shape = "Cylinder"; // [Cylinder,Cone,Barrel,Hourglass,Triangle,Square,Hexagon,Octagon,Oval,Twisted Prism,Freeform]

/* [Custom - Helix] */
// Used only with Design Preset = Custom.
Height = 50; // [10:1:150]
Lobes = 4; // [2:1:10]
Lobe_Depth = 4; // [0.5:0.1:6]
Mean_Radius = 8; // [8:0.1:30]
Twist = 90; // [-360:1:360]
Lobe_Shape = "Classic"; // [Classic,Petal]
Lobe_Sharpness = 1; // [0.65:0.05:2.5]
Petal_Stem_Width = 0.45; // [0:0.05:1]
Petal_Head_Width = 0.5; // [0:0.05:1]

/* [Custom - Envelope] */
// Thickness at the bottom, before clipping. Not a minimum wall everywhere.
Bottom_Wall_Thickness = 3.2; // [1.8:0.1:10]
// Freeform only: radius at top.
Tip_Radius = 6; // [1:0.1:40]
// Freeform only: radius at waist.
Middle_Radius = 10.825; // [1:0.1:45]
Waist_Position = 50; // [15:1:85]
// For Hourglass, multiplies the base curvature; otherwise absolute.
Profile_Curvature = 1; // [0.6:0.05:2.4]
// Barrel and Hourglass are naturally smooth; enables smooth profile for other forms.
Smooth_Profile = false;
// Freeform only. 0 makes a circle; 1-2 also use 3 sides.
Outer_Sides = 0; // [0:1:16]
// Relative stretch for Base Shape; absolute in Freeform.
Aspect_Ratio = 1; // [0.6:0.05:1.8]
// For a starting polygon, 0.18 preserves its recipe, other values adjust it. Absolute in Freeform.
Corner_Roundness = 0.18; // [0:0.01:1]
Outer_Rotation = 0; // [-180:1:180]
// For Twisted Prism adds to its 90-degree starting twist. Absolute for other shapes.
Outer_Twist = 0; // [-180:1:180]
// Base Shape other than Freeform: multiply the starting tip and waist radii; 1 preserves the recipe.
Base_Tip_Scale = 1; // [0.5:0.05:1.5]
Base_Middle_Scale = 1; // [0.5:0.05:1.5]

/* [Fit] */
// Target normal gap in mm, not diameter difference. Additional web discretization margin is included. Calibrate for your printer.
True_Clearance = 0.45; // [0.12:0.01:1.2]
Entry_Chamfer = 0.20; // [0:0.05:0.8]
// Recommended for extreme Custom shapes: keeps a continuous outer shell instead of decorative openings.
Continuous_Shell = false;

/* [Surface Lab] */
// Printable 3D recessed geometry, not shader texture. Smooth restores the original envelope.
Surface = "Smooth"; // [Smooth,Helical Ribs,Flow Waves,Fluted Facets,Diamond Weave,Scale Grooves,Hammered]
// Requested radial groove depth in mm. Locally limited to protect thin areas and faded at both ends.
Surface_Depth = 0.45; // [0:0.05:1]
// Repeats around the surface. Increase Quality for fine details.
Surface_Repeats = 18; // [6:1:32]
// Rows along the height, for waves, diamond, scales and hammered surfaces.
Surface_Rows = 10; // [4:1:24]
// Pattern follows the screw twist plus this extra rotation.
Surface_Extra_Twist = 0; // [-180:5:180]
// Apply the texture to the shell exterior.
Texture_Shell = true;
// Apply to visible portions of the core clipped by the exterior envelope. Internal fitting faces stay unchanged.
Texture_Core = true;

/* [Colour Lab] */
// Choose an original two-colour preview palette or Custom for independent colours.
Colour_Palette = "Tideline"; // [Tideline,Lilac Mist,Citrus Pop,Moss Stone,Ember,Polar,Rosewood,Mono,Custom]
// Custom palette only. Select the colour for the outer shell.
Shell_Colour = "Deep Teal"; // [White,Black,Graphite,Slate,Deep Teal,Ocean,Ice Blue,Forest,Mint,Clay,Peach,Gold,Coral,Rose,Lilac,Plum,Custom Hex]
// Custom palette only. Select the colour for the sliding core.
Core_Colour = "Peach"; // [White,Black,Graphite,Slate,Deep Teal,Ocean,Ice Blue,Forest,Mint,Clay,Peach,Gold,Coral,Rose,Lilac,Plum,Custom Hex]
// Advanced: when Shell Colour = Custom Hex, use a six-digit RGB hex value (with #).
Shell_Custom_Hex = "#16475F";
// Advanced: when Core Colour = Custom Hex, use a six-digit RGB hex value (with #).
Core_Custom_Hex = "#F4BD75";

/* [Output] */
// Choose Print for both parts side by side or a single part at origin. Assembled is inspection only (do not print it).
Output = "Print"; // [Print,Shell only,Core only,Assembled]
Print_Spacing = 5; // [1:1:30]
Assembly_Position = 0; // [-100:1:100]
Flip_Core = false;
// Entry registration for Assembled preview. Wraps around lobe count.
Entry_Registration = 0; // [0:1:9]
// Fast is quicker, Balanced is standard, Fine increases resolution. Ultra uses denser mesh while preserving Balanced twist and fit allowance.
Quality = "Balanced"; // [Fast,Balanced,Fine,Ultra]

/* [Hidden] */
// Retired recipes remain hidden only for backward-compatible command-line overrides.
recipe_names = ["Ribbon Cone", "Petal Bloom", "Flower Hourglass", "Rectangular Spiral", "Triangle Twist", "Red Vortex", "Cypress Cone", "Mini Pyramid", "Petal Tower", "Lotus Cone", "Counter Twist Hex", "Octagon Spool", "Double Helix", "Pocket Twister", "Dodecagon Column", "Off-Center Hourglass", "Petal Scepter", "Pentagon Pearl", "Round Barrel", "Petal Crown", "Needle Spiral", "Diamond Twist", "Trilobe Petal", "Starburst", "Oval Ribbon", "Reverse Flare"];
recipe_values = [[75.0, 4, 5.0, 8.0, 2.2, 210.0, 7.0, 8.575, false, 50.0, 1.0, 0, 0.45, 0.5, 1.1, 0, 1.0, 0.0, 0.0, 0.0], [55.0, 6, 6.0, 8.0, 2.8, 150.0, 17.25, 17.25, false, 50.0, 1.0, 1, 0.45, 0.5, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [45.0, 8, 5.5, 10.0, 2.5, 100.0, 18.45, 8.4, true, 50.0, 1.4, 0, 0.45, 0.5, 1.5, 0, 1.0, 0.18, 0.0, 0.0], [60.0, 6, 5.5, 10.0, 1.8, 150.0, 16.8, 11.5, true, 50.0, 1.6, 0, 0.45, 0.5, 1.2, 4, 1.15, 0.12, 0.0, 0.0], [55.0, 3, 4.5, 9.0, 2.2, -145.0, 12.0, 11.0, true, 58.0, 1.2, 0, 0.45, 0.5, 1.25, 3, 1.0, 0.28, 15.0, 80.0], [65.0, 3, 5.0, 10.0, 2.7, 220.0, 18.15, 12.5, true, 50.0, 1.2, 0, 0.45, 0.5, 0.8, 0, 1.0, 0.18, 0.0, 0.0], [90.0, 7, 4.5, 9.0, 2.2, 270.0, 1.5, 8.825, false, 50.0, 1.0, 0, 0.45, 0.5, 1.35, 0, 1.0, 0.18, 0.0, 0.0], [35.0, 4, 5.5, 10.0, 2.4, 120.0, 1.6, 9.975, false, 50.0, 1.0, 0, 0.45, 0.5, 1.25, 4, 1.0, 0.04, 0.0, 0.0], [78.0, 5, 6.0, 10.0, 3.0, 200.0, 19.45, 14.4, true, 50.0, 1.25, 1, 0.35, 0.8, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [62.0, 6, 6.0, 8.0, 2.7, -220.0, 1.5, 9.325, false, 50.0, 1.0, 1, 0.5, 0.7, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [64.0, 6, 5.0, 10.0, 2.8, 160.0, 18.25, 14.2, true, 50.0, 1.2, 0, 0.45, 0.5, 1.2, 6, 1.0, 0.08, 0.0, -95.0], [44.0, 8, 6.0, 10.0, 3.2, 115.0, 19.65, 9.2, true, 50.0, 1.8, 1, 0.58, 0.55, 1.0, 8, 1.0, 0.06, 0.0, 0.0], [65.0, 2, 5.5, 10.0, 2.7, 300.0, 18.65, 11.8, true, 50.0, 1.3, 0, 0.45, 0.5, 0.75, 0, 1.0, 0.18, 0.0, 0.0], [28.0, 4, 3.5, 8.0, 2.2, 85.0, 14.15, 10.9, true, 50.0, 1.1, 0, 0.45, 0.5, 0.9, 0, 1.0, 0.18, 0.0, 0.0], [74.0, 5, 4.5, 12.0, 3.0, -110.0, 19.95, 15.5, true, 50.0, 1.1, 0, 0.45, 0.5, 1.35, 12, 1.0, 0.05, 0.0, 35.0], [66.0, 5, 5.5, 10.0, 2.8, -150.0, 18.75, 8.5, true, 27.0, 2.0, 0, 0.45, 0.5, 1.3, 0, 1.0, 0.18, 0.0, 0.0], [72.0, 4, 6.0, 8.0, 2.8, 100.0, 22.0, 8.4, true, 30.0, 1.55, 1, 0.3, 0.8, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [50.0, 5, 4.5, 9.0, 2.7, 100.0, 13.9, 19.5, true, 55.0, 0.9, 1, 0.65, 0.85, 1.0, 5, 1.3, 0.65, 0.0, 35.0], [57.0, 5, 5.5, 10.0, 2.5, 145.0, 15.6, 23.3, true, 48.0, 1.0, 0, 0.45, 0.5, 1.05, 0, 1.0, 0.18, 0.0, 0.0], [38.0, 10, 5.5, 10.0, 2.7, 70.0, 18.65, 12.5, true, 50.0, 1.45, 1, 0.72, 0.55, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [95.0, 3, 5.5, 8.5, 2.5, -320.0, 1.0, 8.975, false, 50.0, 1.0, 0, 0.45, 0.5, 1.12, 0, 1.0, 0.18, 0.0, 0.0], [58.0, 4, 5.0, 10.0, 2.8, -170.0, 15.6, 10.8, true, 60.0, 1.35, 0, 0.45, 0.5, 1.45, 4, 0.8, 0.18, 45.0, 130.0], [52.0, 3, 5.5, 8.5, 2.8, -120.0, 16.8, 12.2, true, 50.0, 1.1, 1, 0.75, 0.85, 1.0, 0, 1.0, 0.18, 0.0, 0.0], [58.0, 10, 5.5, 12.0, 3.2, 200.0, 21.15, 14.5, true, 50.0, 1.35, 0, 0.45, 0.5, 2.2, 0, 1.0, 0.18, 0.0, 0.0], [66.0, 4, 5.5, 10.0, 2.8, 180.0, 18.75, 10.5, true, 60.0, 1.45, 1, 0.48, 0.65, 1.0, 4, 1.65, 0.85, 0.0, -45.0], [55.0, 7, 5.0, 10.0, 2.4, -100.0, 25.0, 12.5, true, 24.0, 1.5, 0, 0.45, 0.5, 1.2, 0, 1.0, 0.18, 0.0, 0.0]];
manual_values = [Height, Lobes, Lobe_Depth, Mean_Radius, Bottom_Wall_Thickness, Twist, Tip_Radius, Middle_Radius, Smooth_Profile, Waist_Position, Profile_Curvature, Lobe_Shape == "Petal" ? 1 : 0, Petal_Stem_Width, Petal_Head_Width, Lobe_Sharpness, Outer_Sides, Aspect_Ratio, Corner_Roundness, Outer_Rotation, Outer_Twist];
// recipe order: Height, Lobes, Lobe Depth, Mean Radius, Bottom Wall Thickness, Twist, Tip Radius, Middle Radius, Smooth Profile, Waist Position, Profile Curvature, Lobe Shape, Petal Stem Width, Petal Head Width, Lobe Sharpness, Outer Sides, Aspect Ratio, Corner Roundness, Outer Rotation, Outer Twist
// Engine implementation ------------------------------------------------------
function clamp(x,a,b)=min(b,max(a,x));
function rot(p,a)=[p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a)];
function cross2(a,b)=a[0]*b[1]-a[1]*b[0];
function norm2(p)=sqrt(p[0]*p[0]+p[1]*p[1]);
function lerp(a,b,t)=a+(b-a)*t;
function modn(a,n)=((a%n)+n)%n;
function find_recipe(name)=[for(i=[0:len(recipe_names)-1]) if(recipe_names[i]==name) i][0];
ix=find_recipe(Design_Preset);
p=Design_Preset=="Custom"?manual_values:assert(!is_undef(ix),"Unknown design preset") recipe_values[ix];
H=clamp(p[0],10,150); L=round(clamp(p[1],2,10)); A=clamp(p[2],.5,6); M=clamp(p[3],8,30);
wall=clamp(p[4],1.8,10); gap=clamp(True_Clearance,.12,1.2); chamfer=clamp(Entry_Chamfer,0,.8);
petal=p[11]==1; stem=clamp(p[12],0,1); head=clamp(p[13],0,1); sharp=clamp(p[14],.65,2.5);
base=Design_Preset=="Custom"?Base_Shape:"Freeform";
rb0=M+A+gap+wall;
base_tip=base=="Cone"?max(M-A+gap+1.2,rb0*.50):rb0;
base_mid=base=="Cone"?(rb0+base_tip)/2:base=="Barrel"?rb0*1.22:base=="Hourglass"?max(M+gap+1.3,rb0*.77):rb0;
rt_req=base=="Freeform"?clamp(p[6],1,40):clamp(base_tip*Base_Tip_Scale,1,40);
rm_req=base=="Freeform"?clamp(p[7],1,45):clamp(base_mid*Base_Middle_Scale,1,45);
smooth=base=="Freeform"?p[8]:p[8]||base=="Barrel"||base=="Hourglass";
w=clamp(p[9],15,85)/100;
curv=clamp(p[10]*(base=="Hourglass"?1.15:1),.6,2.4);
nsides=base=="Freeform"?round(clamp(p[15],0,16)):base=="Triangle"?3:base=="Square"||base=="Oval"||base=="Twisted Prism"?4:base=="Hexagon"?6:base=="Octagon"?8:0;
S=max(3,nsides); asp=clamp(p[16]*(base=="Oval"?1.4:1),.6,1.8);
rounding=base=="Freeform"?clamp(p[17],0,1):clamp(p[17]-.18+(base=="Triangle"?.24:base=="Oval"?1:base=="Twisted Prism"?.20:.15),0,1);
outer_rot=clamp(p[18],-180,180);
outer_req=clamp(p[19]+(base=="Twisted Prism"?90:0),-180,180);
ultra=Quality=="Ultra"; fine=Quality=="Fine"; fast=Quality=="Fast";
// Web-specific complexity cap. Rotational guard shares the V5.4 slope law.
// Angular and axial step limits are tighter than a naive coarse linear extrude.
per=ultra?72:fine?48:fast?24:32;
N=L*per; No=nsides>0?S*(ultra?32:fine?16:fast?8:12):max(ultra?192:fine?120:fast?64:80,L*(ultra?24:fast?6:8));
mesh_budget=ultra?160000:fine?36000:fast?11000:20000;
cap=max(24,min(ultra?320:fine?160:fast?75:110,floor(mesh_budget/max(N,No))-5));
turn_step=ultra?1.0:fine?1.8:fast?4:2.5;
// Ultra is a surface refinement, not a new design. Preserve the Balanced twist guard.
balanced_N=L*32; balanced_No=nsides>0?S*12:max(80,L*8);
balanced_cap=max(24,min(110,floor(20000/max(balanced_N,balanced_No))-5));
turn_limit=ultra?min(turn_step*cap,2.5*balanced_cap):turn_step*cap;
lim=min(360,4*H/(M+A)*180/PI,turn_limit);
T=clamp(p[5],-lim,lim);
outer_bound=max(rb0,rt_req,rm_req)*max(asp,1/asp)*(rounding+(1-rounding)/cos(180/S));
outer_lim=min(180,4*H/outer_bound*180/PI,turn_limit);
OT=nsides==0?0:clamp(outer_req,-outer_lim,outer_lim);
Z=max(24,min(cap,max(ceil(H/(ultra?.4:fine?.8:fast?1.8:1.2)),ceil(max(abs(T),abs(OT))/turn_step))));
k=T*PI/(180*H); beta=180/L;
// Lower mesh budget than Blender: explicit extra allowance on top of the requested gap.
// It compensates sampled profile and axial chord error; effective fit still needs printing.
// Retain the Balanced numerical allowance when changing only to Ultra.
// This limits unintended fit changes when an existing design is refined.
fit_steps=ultra?max(24,min(balanced_cap,max(ceil(H/1.2),ceil(max(abs(T),abs(OT))/2.5)))):Z;
fit_per=ultra?32:per;
margin=(petal?.055:.035)+(M+A)*(1-cos(abs(T)/fit_steps/2))*2+2*A*pow(PI/fit_per,2);
dist=gap+margin;
// t is in degrees; s*q/L is an angle in radians. Convert to degrees.
function section(t)=let(phi=L*t, c=cos(phi),s=sin(phi),u=clamp((1+c)/2,0,1),
    str=clamp(4*A/M,0,1), hh=(1.4+1.6*head)*str, nn=(2.4-.65*stem)*str,
    q=hh*pow(u,5)-nn*(1-u), du=5*hh*pow(u,4)+nn)
    petal?[M-A+2*A*u,-A*L*s,t+s*q/L*180/PI,1+c*q-.5*s*s*du]
    :[M-A+2*A*pow(u,sharp),-A*L*sharp*s*pow(max(u,1e-8),sharp-1),t,1];
function offset_point(t,d)=let(v=section(t),r=v[0],dr=v[1],ang=v[2],dp=v[3],
    nr=r*dp,nt=-dr,nz=k*r*dr,sc=d/sqrt(nr*nr+nt*nt+nz*nz))
    rot([r+sc*nr,sc*nt],ang-k*sc*nz*180/PI);
// Reconstruct through-line normal offsets from the sampled raw curve.
// Sample just the reference sector and its neighbours, then tile the result exactly.
samples=ultra?(petal?256:192):(petal?128:96);
function raw_sector(d)=[for(j=[-samples:samples]) offset_point(beta*j/samples,d)];
// Discrete segment list (avoid spurious lines between unrelated sector endpoints).
function segs(d)=let(q=raw_sector(d)) [for(s=[-1:1],i=[0:len(q)-2]) [rot(q[i],s*2*beta),rot(q[i+1],s*2*beta)]];
function ray_hit(e,u)=let(a=e[0],v=e[1]-a,den=cross2(u,v),r=abs(den)>1e-10?cross2(a,v)/den:-1,f=abs(den)>1e-10?cross2(a,u)/den:-1)
    (r>=0&&f>=-1e-8&&f<=1+1e-8)?r:-1;
function radius_at(es,t,fallback)=let(u=[cos(t),sin(t)], r=max([for(e=es) ray_hit(e,u)])) r<0?fallback:r;
function y_hit(e,x)=let(a=e[0],b=e[1],dx=b[0]-a[0],f=abs(dx)>1e-10?(x-a[0])/dx:-1)
    f>=-1e-8&&f<=1+1e-8?lerp(a[1],b[1],clamp(f,0,1)):-1;
// Petal profile is x-monotone inside each half-sector, preserving bulb and narrow stem.
function petal_half(d)=let(es=segs(d),rseam=radius_at(es,beta,M-A+d), x0=max(0,rseam*cos(beta)),y0=rseam*sin(beta), xmax=M+A+d)
    [for(j=[0:per/2]) let(t=j/(per/2),x=lerp(x0,xmax,(1+cos(180*t))/2),y=j==0?0:j==per/2?y0:max(0,max([for(e=es) let(h=y_hit(e,x)) if(h<= (L==2?M+A+d+3:x*tan(beta)+.001)) h]))) [x,y]];
function classic_half(d)=let(es=d==0?[]:segs(d)) [for(j=[0:per/2]) let(t=beta*j/(per/2),r=d==0?section(t)[0]:radius_at(es,t,M+A+d)) [r*cos(t),r*sin(t)]];
function half(d)=petal?petal_half(d):classic_half(d);
function tile(v)=[for(s=[0:L-1],j=[-per/2:per/2-1]) let(q=v[abs(j)]) rot([q[0], j<0?-q[1]:q[1]],s*2*beta)];
core2=tile(half(0)); cut2=tile(half(dist)); lip2=chamfer>0?tile(half(dist+chamfer)):cut2;
min_cavity=min([for(q=cut2) norm2(q)]);
max_cavity=max([for(q=lip2) norm2(q)]);
// The requested taper is retained when possible, but the valley and lower shell are protected.
function ease(t,lower=false)=let(x=clamp(t,0,1),v=lower?1-x:x,e=smooth?(1-cos(180*v))/2:v,r=pow(e,curv)) lower?1-r:r;
function guard_peak(r)=abs(r-(M+A+dist))<.035?M+A+dist+.045:r;
rm_pre=max(rm_req,min_cavity+1);
needed_tip=rm_pre+(min_cavity+.20-rm_pre)/max(ease((.70-w)/(1-w)),.000001);
rb=Continuous_Shell?max(rb0,max_cavity+1.2):max(rb0,M+A+dist+chamfer+1.2);
rm=Continuous_Shell?max(rm_pre,max_cavity+1.2):guard_peak(rm_pre);
rt=Continuous_Shell?max(rt_req,max_cavity+1.2):guard_peak(max(rt_req,needed_tip));
function envelope(t)=rb+(rm-rb)*ease(t/w,true)+(rt-rm)*ease((t-w)/(1-w));
function poly_factor(theta)=nsides==0?1:let(b=180/S, a=abs(theta-round(theta/(2*b))*2*b),center=(1-rounding)/cos(b),threshold=atan((1-rounding)*tan(b)),dd=b-a,perp=center*sin(dd)) a<min(threshold,b)?1/cos(a):center*cos(dd)+sqrt(max(0,rounding*rounding-perp*perp));
// Surface Lab: negative relief in a closed exterior envelope BEFORE Boolean clipping.
// The helix and normal-offset cutter are unchanged, including their sampling law.
// Separate envelope sampling improves relief without changing the existing fit mesh.
tex_active=Surface!="Smooth" && Surface_Depth>0 && (Texture_Core || Texture_Shell);
tex_repeats=round(clamp(Surface_Repeats,6,32));
tex_rows=round(clamp(Surface_Rows,4,24));
tex_extra=clamp(Surface_Extra_Twist,-180,180);
function texture_on(part)=tex_active && (part=="shell"?Texture_Shell:Texture_Core);
function pattern_wave(a)=(1+cos(a))/2;
function pattern_angular(a,t)=tex_repeats*(a+(nsides==0?0:outer_rot+OT*(t-.5))-(T+tex_extra)*(t-.5));
function pattern_v(t)=360*tex_rows*t;
// Continuous periodic quasi-noise from deterministic harmonics; no random seams.
function hammered(u,v)=clamp(.5+.18*sin(u+2*sin(v))+.17*cos(v+1.5*sin(u))+.15*cos(2*u-v),0,1);
function surface_pattern(a,t)=let(u=pattern_angular(a,t),v=pattern_v(t))
    Surface=="Helical Ribs"?pow(pattern_wave(u),2):
    Surface=="Flow Waves"?pow(pattern_wave(u+.8*180/PI*sin(v)),2):
    Surface=="Fluted Facets"?abs(2*(u/360-floor(u/360))-1):
    Surface=="Diamond Weave"?pow(max(pattern_wave(u+v),pattern_wave(u-v)),4):
    Surface=="Scale Grooves"?pow(pattern_wave(v+1.25*180/PI*cos(u)),4):
    Surface=="Hammered"?hammered(u,v):0;
function groove_depth(r,t,part)=let(fade=clamp(min(t,1-t)*H/2,0,1),
    nominal=min(clamp(Surface_Depth,0,1),.12*r,.25*wall),
    margin=Continuous_Shell?max(0,r-max_cavity-.8):max(0,r-min_cavity-.6),
    safe=part=="shell"?min(nominal,margin):nominal)
    texture_on(part)?safe*fade:0;
function outer2(t,part,n)=let(e=envelope(t)) [for(i=[0:n-1])
    let(a=i*360/n,r0=e*poly_factor(a),
        r=r0-(texture_on(part)?groove_depth(r0,t,part)*surface_pattern(a,t):0),
        q=nsides==0?[r*cos(a),r*sin(a)]:[r*cos(a)*max(1,asp),r*sin(a)*max(1,1/asp)])
    rot(q,nsides==0?0:outer_rot+OT*(t-.5))];
// Limit additional envelope sampling in the web edition. Sampling is a multiple of polygon sides.
tex_angle_cap=ultra?384:fine?240:fast?112:168;
tex_axial_cap=ultra?320:fine?160:fast?75:112;
tex_no_req=max(No,min(tex_angle_cap,tex_repeats*(Surface=="Diamond Weave"||Surface=="Scale Grooves"?8:6)));
tex_no=nsides>0?ceil(tex_no_req/S)*S:tex_no_req;
tex_cycles=abs(T+tex_extra-(nsides==0?0:OT))*tex_repeats/360+(Surface=="Helical Ribs"||Surface=="Fluted Facets"?0:tex_rows);
tex_z=max(Z,min(tex_axial_cap,ceil(tex_cycles*6),max(Z,floor((ultra?160000:fine?40000:fast?12000:24000)/tex_no)-1)));
function envelope_steps(part)=texture_on(part)?tex_z:Z;
function envelope_angles(part)=texture_on(part)?tex_no:No;

function relief(z)=chamfer>0?clamp(chamfer-min(z,H-z),0,chamfer):0;
function core_ring(z)=let(r=petal?0:relief(z)) [for(q=core2) rot(q*(max(.1,norm2(q)-r)/norm2(q)),T*(z/H-.5))];
function cut_ring(z)=let(t=chamfer>0?relief(z)/chamfer:0) [for(i=[0:N-1]) rot(lerp(cut2[i],lip2[i],t),T*(z/H-.5))];
// Left-hand OpenSCAD face order; every quad triangulated explicitly.
function loft_faces(n,r) = concat([[for(i=[0:n-1]) i]],[[for(i=[n-1:-1:0]) (r-1)*n+i]], [for(j=[0:r-2],i=[0:n-1]) each [[j*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n],[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n]]]);
module loft(rings,zs){
    n=len(rings[0]); r=len(zs);
    polyhedron(points=[for(j=[0:r-1],q=rings[j]) [q[0],q[1],zs[j]]],faces=loft_faces(n,r),convexity=12);
}
zs=[for(i=[0:Z]) H*i/Z];
// Keep the full geometric entry relief, including when Z is coarser than chamfer.
function inner_zs()=chamfer>0?concat([0,chamfer],[for(z=zs) if(z>chamfer+1e-7&&z<H-chamfer-1e-7) z],[H-chamfer,H]):zs;
iz=inner_zs(); cz=concat([-.05],iz,[H+.05]);
module outer(ext=0,part="shell"){
    // The clipping envelope is extended beyond the core caps to avoid coplanar faces.
    steps=envelope_steps(part); n=envelope_angles(part);
    zs2=concat(ext>0?[-ext]:[],[for(j=[0:steps]) H*j/steps],ext>0?[H+ext]:[]);
    loft([for(z=zs2) outer2(clamp(z/H,0,1),part,n)],zs2);
}
module core_blank(){loft([for(z=iz) core_ring(z)],iz);}
module cutter(){loft([for(z=cz) cut_ring(z)],cz);}
module shell(){difference(){outer();cutter();}}
module core(){
    // A recessed envelope can reach the core even when the smooth one did not.
    if(min(rb,rm,rt)-(texture_on("core")?clamp(Surface_Depth,0,1):0) > M+A+.04) core_blank();
    else intersection(){outer(.05,"core");core_blank();}
}
// Conservative independent print bounds; no overlap between loose parts.
print_dx=max(rb,rm,rt)*(nsides==0?1:max(asp,1/asp)*(rounding+(1-rounding)/cos(180/S)))+M+A+clamp(Print_Spacing,1,30);
output_pos=clamp(Assembly_Position,-100,100)/100;
// Colour Lab: original palette colours in sRGB. Preview only; STL is colourless.
palette_names=["Tideline","Lilac Mist","Citrus Pop","Moss Stone","Ember","Polar","Rosewood","Mono"];
palette_hex=[["#16475F","#F4BD75"],["#7465A8","#BEE2C9"],["#F4D344","#8559C2"],["#4E6C58","#DFD3BC"],["#302B39","#E86A49"],["#EDF3FA","#4B91C7"],["#842C52","#ECC3AD"],["#535862","#E0E2E4"]];
colour_names=["White","Black","Graphite","Slate","Deep Teal","Ocean","Ice Blue","Forest","Mint","Clay","Peach","Gold","Coral","Rose","Lilac","Plum"];
colour_hex=["#F5F5F2","#17191E","#373D48","#748493","#16475F","#2D83BA","#A9D6EC","#4E6C58","#BEE2C9","#AA583D","#F4BD75","#F4D344","#E86A49","#D67B9F","#7465A8","#842C52"];
function lookup_name(names,name)=[for(i=[0:len(names)-1]) if(names[i]==name) i][0];
function digit(c)=let(letters="0123456789ABCDEFabcdef", idx=[for(i=[0:len(letters)-1]) if(letters[i]==c) i][0])
    is_undef(idx)?-1:idx>15?idx-6:idx;
function hex_ok(s)=is_string(s)?len(s)==7 && s[0]=="#" && min([for(i=[1:6]) digit(s[i])])>=0:false;
function hex_rgb(s,fallback)=let(h=hex_ok(s)?s:fallback) [for(i=[1,3,5]) (16*digit(h[i])+digit(h[i+1]))/255];
function chosen_hex(name,custom,fallback)=name=="Custom Hex"?custom:let(i=lookup_name(colour_names,name)) is_undef(i)?fallback:colour_hex[i];
pi=lookup_name(palette_names,Colour_Palette);
shell_hex=Colour_Palette=="Custom"?chosen_hex(Shell_Colour,Shell_Custom_Hex,"#16475F"):is_undef(pi)?"#16475F":palette_hex[pi][0];
core_hex=Colour_Palette=="Custom"?chosen_hex(Core_Colour,Core_Custom_Hex,"#F4BD75"):is_undef(pi)?"#F4BD75":palette_hex[pi][1];
shell_colour=hex_rgb(shell_hex,"#16475F"); core_colour=hex_rgb(core_hex,"#F4BD75");
echo(str("Passthrough Studio MW 2.4 REINFORCED RIBBON CONE BETA; ",Design_Preset,"; H=",H,"; lobes=",L,"; effective twist=",T,"; outer twist=",OT,"; target gap=",gap,"; web margin=",margin,"; rings=",Z+1,"; print_dx=",print_dx));
echo(str("Surface Lab: ",Surface,"; shell=",Texture_Shell,"; core=",Texture_Core,"; shell envelope=",envelope_angles("shell")," x ",envelope_steps("shell")+1,"; core envelope=",envelope_angles("core")," x ",envelope_steps("core")+1));
if(abs(p[5]-T)>.001) echo("Requested twist limited for web mesh budget or screw slope.");
if(tex_active && (tex_no<tex_repeats*6 || tex_z<tex_cycles*6)) echo("Surface sampling limited by web mesh budget. Try fewer repeats/rows or a higher Quality.");
// Advisory checks only. OpenSCAD/MakerLab cannot certify evaluated contact
// throughout the movement or physical fit; inspect STL and print a fit sample.
if(!Continuous_Shell && rt<min_cavity+1.5) echo("PRINTABILITY WARNING: Strong upper taper near the cavity radius may leave fragile fins. Consider increasing Tip_Radius.");
if(gap<.45) echo("PRINTABILITY WARNING: Clearance below the 0.45 mm starting value. Test fit with your printer and filament.");
if(nsides>0 && abs(OT-outer_req)>.01) echo("PRINTABILITY WARNING: Outer twist limited by the geometry guard.");
if(Surface!="Smooth" && Texture_Shell && Surface_Depth>=.6 && wall<=2.2) echo("PRINTABILITY WARNING: Deep relief and thin requested bottom wall. Review local shell thickness.");
if(Output=="Assembled") echo("PRINTABILITY WARNING: Assembled layout is for inspection only. Export Print or individual parts.");
echo("PRINTABILITY: Parameter warnings are not a mesh or motion test. Inspect the exported parts in a slicer.");
if(Colour_Palette=="Custom" && (!hex_ok(shell_hex)||!hex_ok(core_hex))) echo("Invalid custom hex colour. Using default for the affected part.");
if(Output=="Assembled"){
    color(shell_colour) shell();
    color(core_colour) translate([0,0,H/2+output_pos*H]) rotate([0,0,T*output_pos+360*modn(Entry_Registration,L)/L]) rotate([Flip_Core?180:0,0,0]) translate([0,0,-H/2]) core();
}else if(Output=="Shell only") color(shell_colour) shell();
else if(Output=="Core only") color(core_colour) core();
else {color(shell_colour) shell(); color(core_colour) translate([print_dx,0,0]) core();}
