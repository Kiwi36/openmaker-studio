// Copyright (C) 2026 KiwiLab.print (Kiwi36). SPDX-License-Identifier: GPL-3.0-only
// License: https://www.gnu.org/licenses/gpl-3.0.html — beta, no warranty to the extent permitted by law.
// PASSTHROUGH STUDIO — MakerWorld edition 2.5 EDITABLE PRESETS BETA
// Based on the V5.4 fitting engine with V6-inspired Colour & Surface Lab. All dimensions in millimetres.
// Standalone OpenSCAD, no includes or external assets.
// V2.5 (2026-12-26): all 24 named recipes and 11 custom bases are editable with the same relative controls.
// Neutral values keep previous geometry and defaults exactly. Hidden absolute variables preserve CLI compatibility.
// New custom shape selections replace the two-step Custom + Base Shape menu. Keep the original recipe with 100%/0/Keep design.
// Extra controls are bounded by the existing geometry guards. Altered combinations require their own fit tests.
// Local V2.5 verification: 203 CSG test cases passed (77 exact V2.4 comparisons), 4 edited Fast/Smooth STL layouts had two closed parts.
// Live MakerLab V2.5 UI and physical printing of edited combinations remain unverified.
// V2.4: Ribbon Cone tip radius increased from 1.5 to 7 mm to reduce fragile fins. Creator reports successful physical retest.
// V2.3 adds advisory checks only; geometry and recipe values are unchanged.
// V2.2 retains the V2.1 Petal fix; two named presets removed from the menu.
// V2.1 candidate: corrected radian-to-degree conversion of Petal angular warp.
// Restores the original Blender V6 Petal profile; other beta limitations remain.
// Preview a named Petal preset (e.g. Petal Tower). Check mesh and physical fit before printing.
// Print layout by default. Choose Classic or Petal with Lobe Profile.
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
// Pick any starting design, then edit it directly! 100% and 0 keep the exact original recipe.
Design_Preset = "Petal Bloom"; // [Ribbon Cone,Petal Bloom,Flower Hourglass,Rectangular Spiral,Triangle Twist,Red Vortex,Cypress Cone,Mini Pyramid,Petal Tower,Lotus Cone,Octagon Spool,Double Helix,Pocket Twister,Dodecagon Column,Off-Center Hourglass,Petal Scepter,Pentagon Pearl,Round Barrel,Petal Crown,Needle Spiral,Trilobe Petal,Starburst,Oval Ribbon,Reverse Flare,Custom Cylinder,Custom Cone,Custom Barrel,Custom Hourglass,Custom Triangle,Custom Square,Custom Hexagon,Custom Octagon,Custom Oval,Custom Twisted Prism,Custom Freeform]
// Percentage of original height; actual height stays within 10-150 mm. 100 keeps the original.
Height_Scale = 100; // [20:1:300]
// Scale width and the nominal core, shell and envelope radii together. Clearance stays in millimetres.
Width_Scale = 100; // [50:1:200]
// Add or remove lobes (limited to 2-10).
Extra_Lobes = 0; // [-8:1:8]
// Add degrees to original twist; the mesh and slope guards may limit extreme requests.
Extra_Twist = 0; // [-360:5:360]
// Change the requested bottom wall thickness in mm; not a minimum wall everywhere.
Extra_Wall_Thickness = 0; // [-1:0.1:4]
// Change the core lobe depth in mm.
Extra_Lobe_Depth = 0; // [-3:0.1:3]
// Widen or narrow the upper end in mm. Wider ends generally reduce fragile fins.
Extra_Tip_Radius = 0; // [-10:0.5:15]
// Widen or narrow the middle in mm.
Extra_Waist_Radius = 0; // [-10:0.5:15]

/* [Shape details] */
// Adjust core mean radius in millimetres, in addition to Width Scale.
Extra_Core_Radius = 0; // [-10:0.5:22]
// Keep the original lobe type or switch all lobes to Classic or Petal.
Lobe_Profile = "Keep design"; // [Keep design,Classic,Petal]
// Classic lobes only: adjust the sharpness of the lobe contour.
Extra_Lobe_Sharpness = 0; // [-1:0.05:1.5]
// Petal lobes only: adjust the narrow stem width.
Extra_Petal_Stem = 0; // [-1:0.05:1]
// Petal lobes only: adjust the broad head width.
Extra_Petal_Head = 0; // [-1:0.05:1]
// Move the waist up or down by percentage points (limited to 15-85%).
Waist_Shift = 0; // [-50:1:50]
// Adjust the profile curvature. Positive values change the curvature, not the height.
Extra_Curvature = 0; // [-1.4:0.05:1.8]
// Keep the design profile, or force smooth or linear-sided interpolation.
Envelope_Profile = "Keep design"; // [Keep design,Smooth,Linear]
// Choose a different exterior polygon without changing the core recipe.
Exterior_Outline = "Keep design"; // [Keep design,Round,Triangle,Square,Pentagon,Hexagon,Heptagon,Octagon,Nonagon,Decagon,Hendecagon,Dodecagon,13 sides,14 sides,15 sides,16 sides]
// Non-round exterior only: stretch the selected outline by this percentage.
Aspect_Scale = 100; // [60:1:180]
// Non-round exterior only: change the rounding of the corners.
Extra_Corner_Roundness = 0; // [-1:0.05:1]
// Non-round exterior only: rotate its starting orientation in degrees.
Extra_Outer_Rotation = 0; // [-180:5:180]
// Non-round exterior only: twist the exterior independently in degrees.
Extra_Outer_Twist = 0; // [-180:5:180]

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
// Custom only: choose a starting silhouette. Freeform uses your absolute manual exterior parameters.
Base_Shape = "Cylinder"; // [Cylinder,Cone,Barrel,Hourglass,Triangle,Square,Hexagon,Octagon,Oval,Twisted Prism,Freeform]

// Legacy absolute helix values (CLI compatibility).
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

// Legacy absolute envelope values (CLI compatibility).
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
// Named recipes or direct custom bases. Legacy Design_Preset="Custom" still uses Base_Shape.
custom_bases=["Cylinder","Cone","Barrel","Hourglass","Triangle","Square","Hexagon","Octagon","Oval","Twisted Prism","Freeform"];
custom_ix=[for(i=[0:len(custom_bases)-1]) if(Design_Preset==str("Custom ",custom_bases[i])) i][0];
is_custom=Design_Preset=="Custom" || !is_undef(custom_ix);
ix=find_recipe(Design_Preset);
p0=is_custom?manual_values:assert(!is_undef(ix),"Unknown design preset") recipe_values[ix];
base=Design_Preset=="Custom"?Base_Shape:!is_undef(custom_ix)?custom_bases[custom_ix]:"Freeform";
// Explicit neutral operations preserve the exact previous geometry. Legacy absolute controls are hidden.
hs=clamp(Height_Scale,20,300)/100;
ws=clamp(Width_Scale,50,200)/100;
p=[p0[0]*hs,p0[1]+Extra_Lobes,p0[2]*ws+Extra_Lobe_Depth,p0[3]*ws+Extra_Core_Radius,
   p0[4]*ws+Extra_Wall_Thickness,p0[5]+Extra_Twist,
   p0[6]*ws+Extra_Tip_Radius,p0[7]*ws+Extra_Waist_Radius,p0[8],p0[9]+Waist_Shift,p0[10]+Extra_Curvature,
   Lobe_Profile=="Keep design"?p0[11]:Lobe_Profile=="Petal"?1:0,
   p0[12]+Extra_Petal_Stem,p0[13]+Extra_Petal_Head,p0[14]+Extra_Lobe_Sharpness,p0[15],
   p0[16],p0[17],p0[18]+Extra_Outer_Rotation,p0[19]+Extra_Outer_Twist];
H=clamp(p[0],10,150); L=round(clamp(p[1],2,10)); A=clamp(p[2],.5,6); M=clamp(p[3],8,30);
wall=clamp(p[4],1.8,10); gap=clamp(True_Clearance,.12,1.2); chamfer=clamp(Entry_Chamfer,0,.8);
petal=p[11]==1; stem=clamp(p[12],0,1); head=clamp(p[13],0,1); sharp=clamp(p[14],.65,2.5);
rb0=M+A+gap+wall;
base_tip=base=="Cone"?max(M-A+gap+1.2,rb0*.50):rb0;
base_mid=base=="Cone"?(rb0+base_tip)/2:base=="Barrel"?rb0*1.22:base=="Hourglass"?max(M+gap+1.3,rb0*.77):rb0;
rt_req=base=="Freeform"?clamp(p[6],1,40):clamp(base_tip*Base_Tip_Scale+Extra_Tip_Radius,1,40);
rm_req=base=="Freeform"?clamp(p[7],1,45):clamp(base_mid*Base_Middle_Scale+Extra_Waist_Radius,1,45);
smooth=Envelope_Profile=="Keep design"?(base=="Freeform"?p[8]:p[8]||base=="Barrel"||base=="Hourglass"):Envelope_Profile=="Smooth";
w=clamp(p[9],15,85)/100;
curv=clamp(p[10]*(base=="Hourglass"?1.15:1),.6,2.4);
start_sides=base=="Freeform"?round(clamp(p[15],0,16)):base=="Triangle"?3:base=="Square"||base=="Oval"||base=="Twisted Prism"?4:base=="Hexagon"?6:base=="Octagon"?8:0;
outline_names=["Round","Triangle","Square","Pentagon","Hexagon","Heptagon","Octagon","Nonagon","Decagon","Hendecagon","Dodecagon","13 sides","14 sides","15 sides","16 sides"];
outline_values=[0,3,4,5,6,7,8,9,10,11,12,13,14,15,16];
outline_ix=[for(i=[0:len(outline_names)-1]) if(Exterior_Outline==outline_names[i]) i][0];
nsides=is_undef(outline_ix)?start_sides:outline_values[outline_ix];
S=max(3,nsides); asp=clamp(p[16]*(base=="Oval"?1.4:1)*(clamp(Aspect_Scale,60,180)/100),.6,1.8);
start_rounding=base=="Freeform"?clamp(p[17],0,1):clamp(p[17]-.18+(base=="Triangle"?.24:base=="Oval"?1:base=="Twisted Prism"?.20:.15),0,1);
rounding=clamp(start_rounding+Extra_Corner_Roundness,0,1);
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
echo(str("Passthrough Studio MW 2.5 EDITABLE PRESETS BETA; ",Design_Preset,"; H=",H,"; lobes=",L,"; effective twist=",T,"; outer twist=",OT,"; target gap=",gap,"; web margin=",margin,"; rings=",Z+1,"; print_dx=",print_dx));
echo(str("Surface Lab: ",Surface,"; shell=",Texture_Shell,"; core=",Texture_Core,"; shell envelope=",envelope_angles("shell")," x ",envelope_steps("shell")+1,"; core envelope=",envelope_angles("core")," x ",envelope_steps("core")+1));
if(abs(p[5]-T)>.001) echo("Requested twist limited for web mesh budget or screw slope.");
if(tex_active && (tex_no<tex_repeats*6 || tex_z<tex_cycles*6)) echo("Surface sampling limited by web mesh budget. Try fewer repeats/rows or a higher Quality.");
// Report limits and conditions without silently claiming the requested value was achieved.
echo(str("Effective shape: height=",H,"; core radius=",M,"; lobe depth=",A,"; requested bottom wall=",wall,"; tip radius=",rt,"; waist radius=",rm,"; outer sides=",nsides));
if(abs(p[0]-H)>.001 || abs(p[1]-L)>.001 || abs(p[2]-A)>.001 || abs(p[3]-M)>.001 || abs(p[4]-wall)>.001) echo("Some requested dimensions or lobe counts reached the existing geometry limits.");
if(rt>rt_req+.001 || rm>rm_req+.001) echo("Envelope radius increased by the existing cavity/taper guard.");
if((nsides==0 && (Aspect_Scale!=100 || Extra_Corner_Roundness!=0 || Extra_Outer_Rotation!=0 || Extra_Outer_Twist!=0))) echo("Choose a non-round Exterior Outline to use the polygon controls.");
if((petal && Extra_Lobe_Sharpness!=0)||(!petal && (Extra_Petal_Head!=0 || Extra_Petal_Stem!=0))) echo("Lobe detail control is inactive for the chosen lobe profile.");
// Advisory checks only. OpenSCAD/MakerLab cannot certify evaluated contact
// throughout the movement or physical fit; inspect STL and print a fit sample.
if(!Continuous_Shell && rt<min_cavity+1.5) echo("PRINTABILITY WARNING: Strong upper taper near the cavity radius may leave fragile fins. Consider increasing Extra_Tip_Radius.");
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


/*
                    GNU GENERAL PUBLIC LICENSE
                       Version 3, 29 June 2007

 Copyright (C) 2007 Free Software Foundation, Inc. <https://fsf.org/>
 Everyone is permitted to copy and distribute verbatim copies
 of this license document, but changing it is not allowed.

                            Preamble

  The GNU General Public License is a free, copyleft license for
software and other kinds of works.

  The licenses for most software and other practical works are designed
to take away your freedom to share and change the works.  By contrast,
the GNU General Public License is intended to guarantee your freedom to
share and change all versions of a program--to make sure it remains free
software for all its users.  We, the Free Software Foundation, use the
GNU General Public License for most of our software; it applies also to
any other work released this way by its authors.  You can apply it to
your programs, too.

  When we speak of free software, we are referring to freedom, not
price.  Our General Public Licenses are designed to make sure that you
have the freedom to distribute copies of free software (and charge for
them if you wish), that you receive source code or can get it if you
want it, that you can change the software or use pieces of it in new
free programs, and that you know you can do these things.

  To protect your rights, we need to prevent others from denying you
these rights or asking you to surrender the rights.  Therefore, you have
certain responsibilities if you distribute copies of the software, or if
you modify it: responsibilities to respect the freedom of others.

  For example, if you distribute copies of such a program, whether
gratis or for a fee, you must pass on to the recipients the same
freedoms that you received.  You must make sure that they, too, receive
or can get the source code.  And you must show them these terms so they
know their rights.

  Developers that use the GNU GPL protect your rights with two steps:
(1) assert copyright on the software, and (2) offer you this License
giving you legal permission to copy, distribute and/or modify it.

  For the developers' and authors' protection, the GPL clearly explains
that there is no warranty for this free software.  For both users' and
authors' sake, the GPL requires that modified versions be marked as
changed, so that their problems will not be attributed erroneously to
authors of previous versions.

  Some devices are designed to deny users access to install or run
modified versions of the software inside them, although the manufacturer
can do so.  This is fundamentally incompatible with the aim of
protecting users' freedom to change the software.  The systematic
pattern of such abuse occurs in the area of products for individuals to
use, which is precisely where it is most unacceptable.  Therefore, we
have designed this version of the GPL to prohibit the practice for those
products.  If such problems arise substantially in other domains, we
stand ready to extend this provision to those domains in future versions
of the GPL, as needed to protect the freedom of users.

  Finally, every program is threatened constantly by software patents.
States should not allow patents to restrict development and use of
software on general-purpose computers, but in those that do, we wish to
avoid the special danger that patents applied to a free program could
make it effectively proprietary.  To prevent this, the GPL assures that
patents cannot be used to render the program non-free.

  The precise terms and conditions for copying, distribution and
modification follow.

                       TERMS AND CONDITIONS

  0. Definitions.

  "This License" refers to version 3 of the GNU General Public License.

  "Copyright" also means copyright-like laws that apply to other kinds of
works, such as semiconductor masks.

  "The Program" refers to any copyrightable work licensed under this
License.  Each licensee is addressed as "you".  "Licensees" and
"recipients" may be individuals or organizations.

  To "modify" a work means to copy from or adapt all or part of the work
in a fashion requiring copyright permission, other than the making of an
exact copy.  The resulting work is called a "modified version" of the
earlier work or a work "based on" the earlier work.

  A "covered work" means either the unmodified Program or a work based
on the Program.

  To "propagate" a work means to do anything with it that, without
permission, would make you directly or secondarily liable for
infringement under applicable copyright law, except executing it on a
computer or modifying a private copy.  Propagation includes copying,
distribution (with or without modification), making available to the
public, and in some countries other activities as well.

  To "convey" a work means any kind of propagation that enables other
parties to make or receive copies.  Mere interaction with a user through
a computer network, with no transfer of a copy, is not conveying.

  An interactive user interface displays "Appropriate Legal Notices"
to the extent that it includes a convenient and prominently visible
feature that (1) displays an appropriate copyright notice, and (2)
tells the user that there is no warranty for the work (except to the
extent that warranties are provided), that licensees may convey the
work under this License, and how to view a copy of this License.  If
the interface presents a list of user commands or options, such as a
menu, a prominent item in the list meets this criterion.

  1. Source Code.

  The "source code" for a work means the preferred form of the work
for making modifications to it.  "Object code" means any non-source
form of a work.

  A "Standard Interface" means an interface that either is an official
standard defined by a recognized standards body, or, in the case of
interfaces specified for a particular programming language, one that
is widely used among developers working in that language.

  The "System Libraries" of an executable work include anything, other
than the work as a whole, that (a) is included in the normal form of
packaging a Major Component, but which is not part of that Major
Component, and (b) serves only to enable use of the work with that
Major Component, or to implement a Standard Interface for which an
implementation is available to the public in source code form.  A
"Major Component", in this context, means a major essential component
(kernel, window system, and so on) of the specific operating system
(if any) on which the executable work runs, or a compiler used to
produce the work, or an object code interpreter used to run it.

  The "Corresponding Source" for a work in object code form means all
the source code needed to generate, install, and (for an executable
work) run the object code and to modify the work, including scripts to
control those activities.  However, it does not include the work's
System Libraries, or general-purpose tools or generally available free
programs which are used unmodified in performing those activities but
which are not part of the work.  For example, Corresponding Source
includes interface definition files associated with source files for
the work, and the source code for shared libraries and dynamically
linked subprograms that the work is specifically designed to require,
such as by intimate data communication or control flow between those
subprograms and other parts of the work.

  The Corresponding Source need not include anything that users
can regenerate automatically from other parts of the Corresponding
Source.

  The Corresponding Source for a work in source code form is that
same work.

  2. Basic Permissions.

  All rights granted under this License are granted for the term of
copyright on the Program, and are irrevocable provided the stated
conditions are met.  This License explicitly affirms your unlimited
permission to run the unmodified Program.  The output from running a
covered work is covered by this License only if the output, given its
content, constitutes a covered work.  This License acknowledges your
rights of fair use or other equivalent, as provided by copyright law.

  You may make, run and propagate covered works that you do not
convey, without conditions so long as your license otherwise remains
in force.  You may convey covered works to others for the sole purpose
of having them make modifications exclusively for you, or provide you
with facilities for running those works, provided that you comply with
the terms of this License in conveying all material for which you do
not control copyright.  Those thus making or running the covered works
for you must do so exclusively on your behalf, under your direction
and control, on terms that prohibit them from making any copies of
your copyrighted material outside their relationship with you.

  Conveying under any other circumstances is permitted solely under
the conditions stated below.  Sublicensing is not allowed; section 10
makes it unnecessary.

  3. Protecting Users' Legal Rights From Anti-Circumvention Law.

  No covered work shall be deemed part of an effective technological
measure under any applicable law fulfilling obligations under article
11 of the WIPO copyright treaty adopted on 20 December 1996, or
similar laws prohibiting or restricting circumvention of such
measures.

  When you convey a covered work, you waive any legal power to forbid
circumvention of technological measures to the extent such circumvention
is effected by exercising rights under this License with respect to
the covered work, and you disclaim any intention to limit operation or
modification of the work as a means of enforcing, against the work's
users, your or third parties' legal rights to forbid circumvention of
technological measures.

  4. Conveying Verbatim Copies.

  You may convey verbatim copies of the Program's source code as you
receive it, in any medium, provided that you conspicuously and
appropriately publish on each copy an appropriate copyright notice;
keep intact all notices stating that this License and any
non-permissive terms added in accord with section 7 apply to the code;
keep intact all notices of the absence of any warranty; and give all
recipients a copy of this License along with the Program.

  You may charge any price or no price for each copy that you convey,
and you may offer support or warranty protection for a fee.

  5. Conveying Modified Source Versions.

  You may convey a work based on the Program, or the modifications to
produce it from the Program, in the form of source code under the
terms of section 4, provided that you also meet all of these conditions:

    a) The work must carry prominent notices stating that you modified
    it, and giving a relevant date.

    b) The work must carry prominent notices stating that it is
    released under this License and any conditions added under section
    7.  This requirement modifies the requirement in section 4 to
    "keep intact all notices".

    c) You must license the entire work, as a whole, under this
    License to anyone who comes into possession of a copy.  This
    License will therefore apply, along with any applicable section 7
    additional terms, to the whole of the work, and all its parts,
    regardless of how they are packaged.  This License gives no
    permission to license the work in any other way, but it does not
    invalidate such permission if you have separately received it.

    d) If the work has interactive user interfaces, each must display
    Appropriate Legal Notices; however, if the Program has interactive
    interfaces that do not display Appropriate Legal Notices, your
    work need not make them do so.

  A compilation of a covered work with other separate and independent
works, which are not by their nature extensions of the covered work,
and which are not combined with it such as to form a larger program,
in or on a volume of a storage or distribution medium, is called an
"aggregate" if the compilation and its resulting copyright are not
used to limit the access or legal rights of the compilation's users
beyond what the individual works permit.  Inclusion of a covered work
in an aggregate does not cause this License to apply to the other
parts of the aggregate.

  6. Conveying Non-Source Forms.

  You may convey a covered work in object code form under the terms
of sections 4 and 5, provided that you also convey the
machine-readable Corresponding Source under the terms of this License,
in one of these ways:

    a) Convey the object code in, or embodied in, a physical product
    (including a physical distribution medium), accompanied by the
    Corresponding Source fixed on a durable physical medium
    customarily used for software interchange.

    b) Convey the object code in, or embodied in, a physical product
    (including a physical distribution medium), accompanied by a
    written offer, valid for at least three years and valid for as
    long as you offer spare parts or customer support for that product
    model, to give anyone who possesses the object code either (1) a
    copy of the Corresponding Source for all the software in the
    product that is covered by this License, on a durable physical
    medium customarily used for software interchange, for a price no
    more than your reasonable cost of physically performing this
    conveying of source, or (2) access to copy the
    Corresponding Source from a network server at no charge.

    c) Convey individual copies of the object code with a copy of the
    written offer to provide the Corresponding Source.  This
    alternative is allowed only occasionally and noncommercially, and
    only if you received the object code with such an offer, in accord
    with subsection 6b.

    d) Convey the object code by offering access from a designated
    place (gratis or for a charge), and offer equivalent access to the
    Corresponding Source in the same way through the same place at no
    further charge.  You need not require recipients to copy the
    Corresponding Source along with the object code.  If the place to
    copy the object code is a network server, the Corresponding Source
    may be on a different server (operated by you or a third party)
    that supports equivalent copying facilities, provided you maintain
    clear directions next to the object code saying where to find the
    Corresponding Source.  Regardless of what server hosts the
    Corresponding Source, you remain obligated to ensure that it is
    available for as long as needed to satisfy these requirements.

    e) Convey the object code using peer-to-peer transmission, provided
    you inform other peers where the object code and Corresponding
    Source of the work are being offered to the general public at no
    charge under subsection 6d.

  A separable portion of the object code, whose source code is excluded
from the Corresponding Source as a System Library, need not be
included in conveying the object code work.

  A "User Product" is either (1) a "consumer product", which means any
tangible personal property which is normally used for personal, family,
or household purposes, or (2) anything designed or sold for incorporation
into a dwelling.  In determining whether a product is a consumer product,
doubtful cases shall be resolved in favor of coverage.  For a particular
product received by a particular user, "normally used" refers to a
typical or common use of that class of product, regardless of the status
of the particular user or of the way in which the particular user
actually uses, or expects or is expected to use, the product.  A product
is a consumer product regardless of whether the product has substantial
commercial, industrial or non-consumer uses, unless such uses represent
the only significant mode of use of the product.

  "Installation Information" for a User Product means any methods,
procedures, authorization keys, or other information required to install
and execute modified versions of a covered work in that User Product from
a modified version of its Corresponding Source.  The information must
suffice to ensure that the continued functioning of the modified object
code is in no case prevented or interfered with solely because
modification has been made.

  If you convey an object code work under this section in, or with, or
specifically for use in, a User Product, and the conveying occurs as
part of a transaction in which the right of possession and use of the
User Product is transferred to the recipient in perpetuity or for a
fixed term (regardless of how the transaction is characterized), the
Corresponding Source conveyed under this section must be accompanied
by the Installation Information.  But this requirement does not apply
if neither you nor any third party retains the ability to install
modified object code on the User Product (for example, the work has
been installed in ROM).

  The requirement to provide Installation Information does not include a
requirement to continue to provide support service, warranty, or updates
for a work that has been modified or installed by the recipient, or for
the User Product in which it has been modified or installed.  Access to a
network may be denied when the modification itself materially and
adversely affects the operation of the network or violates the rules and
protocols for communication across the network.

  Corresponding Source conveyed, and Installation Information provided,
in accord with this section must be in a format that is publicly
documented (and with an implementation available to the public in
source code form), and must require no special password or key for
unpacking, reading or copying.

  7. Additional Terms.

  "Additional permissions" are terms that supplement the terms of this
License by making exceptions from one or more of its conditions.
Additional permissions that are applicable to the entire Program shall
be treated as though they were included in this License, to the extent
that they are valid under applicable law.  If additional permissions
apply only to part of the Program, that part may be used separately
under those permissions, but the entire Program remains governed by
this License without regard to the additional permissions.

  When you convey a copy of a covered work, you may at your option
remove any additional permissions from that copy, or from any part of
it.  (Additional permissions may be written to require their own
removal in certain cases when you modify the work.)  You may place
additional permissions on material, added by you to a covered work,
for which you have or can give appropriate copyright permission.

  Notwithstanding any other provision of this License, for material you
add to a covered work, you may (if authorized by the copyright holders of
that material) supplement the terms of this License with terms:

    a) Disclaiming warranty or limiting liability differently from the
    terms of sections 15 and 16 of this License; or

    b) Requiring preservation of specified reasonable legal notices or
    author attributions in that material or in the Appropriate Legal
    Notices displayed by works containing it; or

    c) Prohibiting misrepresentation of the origin of that material, or
    requiring that modified versions of such material be marked in
    reasonable ways as different from the original version; or

    d) Limiting the use for publicity purposes of names of licensors or
    authors of the material; or

    e) Declining to grant rights under trademark law for use of some
    trade names, trademarks, or service marks; or

    f) Requiring indemnification of licensors and authors of that
    material by anyone who conveys the material (or modified versions of
    it) with contractual assumptions of liability to the recipient, for
    any liability that these contractual assumptions directly impose on
    those licensors and authors.

  All other non-permissive additional terms are considered "further
restrictions" within the meaning of section 10.  If the Program as you
received it, or any part of it, contains a notice stating that it is
governed by this License along with a term that is a further
restriction, you may remove that term.  If a license document contains
a further restriction but permits relicensing or conveying under this
License, you may add to a covered work material governed by the terms
of that license document, provided that the further restriction does
not survive such relicensing or conveying.

  If you add terms to a covered work in accord with this section, you
must place, in the relevant source files, a statement of the
additional terms that apply to those files, or a notice indicating
where to find the applicable terms.

  Additional terms, permissive or non-permissive, may be stated in the
form of a separately written license, or stated as exceptions;
the above requirements apply either way.

  8. Termination.

  You may not propagate or modify a covered work except as expressly
provided under this License.  Any attempt otherwise to propagate or
modify it is void, and will automatically terminate your rights under
this License (including any patent licenses granted under the third
paragraph of section 11).

  However, if you cease all violation of this License, then your
license from a particular copyright holder is reinstated (a)
provisionally, unless and until the copyright holder explicitly and
finally terminates your license, and (b) permanently, if the copyright
holder fails to notify you of the violation by some reasonable means
prior to 60 days after the cessation.

  Moreover, your license from a particular copyright holder is
reinstated permanently if the copyright holder notifies you of the
violation by some reasonable means, this is the first time you have
received notice of violation of this License (for any work) from that
copyright holder, and you cure the violation prior to 30 days after
your receipt of the notice.

  Termination of your rights under this section does not terminate the
licenses of parties who have received copies or rights from you under
this License.  If your rights have been terminated and not permanently
reinstated, you do not qualify to receive new licenses for the same
material under section 10.

  9. Acceptance Not Required for Having Copies.

  You are not required to accept this License in order to receive or
run a copy of the Program.  Ancillary propagation of a covered work
occurring solely as a consequence of using peer-to-peer transmission
to receive a copy likewise does not require acceptance.  However,
nothing other than this License grants you permission to propagate or
modify any covered work.  These actions infringe copyright if you do
not accept this License.  Therefore, by modifying or propagating a
covered work, you indicate your acceptance of this License to do so.

  10. Automatic Licensing of Downstream Recipients.

  Each time you convey a covered work, the recipient automatically
receives a license from the original licensors, to run, modify and
propagate that work, subject to this License.  You are not responsible
for enforcing compliance by third parties with this License.

  An "entity transaction" is a transaction transferring control of an
organization, or substantially all assets of one, or subdividing an
organization, or merging organizations.  If propagation of a covered
work results from an entity transaction, each party to that
transaction who receives a copy of the work also receives whatever
licenses to the work the party's predecessor in interest had or could
give under the previous paragraph, plus a right to possession of the
Corresponding Source of the work from the predecessor in interest, if
the predecessor has it or can get it with reasonable efforts.

  You may not impose any further restrictions on the exercise of the
rights granted or affirmed under this License.  For example, you may
not impose a license fee, royalty, or other charge for exercise of
rights granted under this License, and you may not initiate litigation
(including a cross-claim or counterclaim in a lawsuit) alleging that
any patent claim is infringed by making, using, selling, offering for
sale, or importing the Program or any portion of it.

  11. Patents.

  A "contributor" is a copyright holder who authorizes use under this
License of the Program or a work on which the Program is based.  The
work thus licensed is called the contributor's "contributor version".

  A contributor's "essential patent claims" are all patent claims
owned or controlled by the contributor, whether already acquired or
hereafter acquired, that would be infringed by some manner, permitted
by this License, of making, using, or selling its contributor version,
but do not include claims that would be infringed only as a
consequence of further modification of the contributor version.  For
purposes of this definition, "control" includes the right to grant
patent sublicenses in a manner consistent with the requirements of
this License.

  Each contributor grants you a non-exclusive, worldwide, royalty-free
patent license under the contributor's essential patent claims, to
make, use, sell, offer for sale, import and otherwise run, modify and
propagate the contents of its contributor version.

  In the following three paragraphs, a "patent license" is any express
agreement or commitment, however denominated, not to enforce a patent
(such as an express permission to practice a patent or covenant not to
sue for patent infringement).  To "grant" such a patent license to a
party means to make such an agreement or commitment not to enforce a
patent against the party.

  If you convey a covered work, knowingly relying on a patent license,
and the Corresponding Source of the work is not available for anyone
to copy, free of charge and under the terms of this License, through a
publicly available network server or other readily accessible means,
then you must either (1) cause the Corresponding Source to be so
available, or (2) arrange to deprive yourself of the benefit of the
patent license for this particular work, or (3) arrange, in a manner
consistent with the requirements of this License, to extend the patent
license to downstream recipients.  "Knowingly relying" means you have
actual knowledge that, but for the patent license, your conveying the
covered work in a country, or your recipient's use of the covered work
in a country, would infringe one or more identifiable patents in that
country that you have reason to believe are valid.

  If, pursuant to or in connection with a single transaction or
arrangement, you convey, or propagate by procuring conveyance of, a
covered work, and grant a patent license to some of the parties
receiving the covered work authorizing them to use, propagate, modify
or convey a specific copy of the covered work, then the patent license
you grant is automatically extended to all recipients of the covered
work and works based on it.

  A patent license is "discriminatory" if it does not include within
the scope of its coverage, prohibits the exercise of, or is
conditioned on the non-exercise of one or more of the rights that are
specifically granted under this License.  You may not convey a covered
work if you are a party to an arrangement with a third party that is
in the business of distributing software, under which you make payment
to the third party based on the extent of your activity of conveying
the work, and under which the third party grants, to any of the
parties who would receive the covered work from you, a discriminatory
patent license (a) in connection with copies of the covered work
conveyed by you (or copies made from those copies), or (b) primarily
for and in connection with specific products or compilations that
contain the covered work, unless you entered into that arrangement,
or that patent license was granted, prior to 28 March 2007.

  Nothing in this License shall be construed as excluding or limiting
any implied license or other defenses to infringement that may
otherwise be available to you under applicable patent law.

  12. No Surrender of Others' Freedom.

  If conditions are imposed on you (whether by court order, agreement or
otherwise) that contradict the conditions of this License, they do not
excuse you from the conditions of this License.  If you cannot convey a
covered work so as to satisfy simultaneously your obligations under this
License and any other pertinent obligations, then as a consequence you may
not convey it at all.  For example, if you agree to terms that obligate you
to collect a royalty for further conveying from those to whom you convey
the Program, the only way you could satisfy both those terms and this
License would be to refrain entirely from conveying the Program.

  13. Use with the GNU Affero General Public License.

  Notwithstanding any other provision of this License, you have
permission to link or combine any covered work with a work licensed
under version 3 of the GNU Affero General Public License into a single
combined work, and to convey the resulting work.  The terms of this
License will continue to apply to the part which is the covered work,
but the special requirements of the GNU Affero General Public License,
section 13, concerning interaction through a network will apply to the
combination as such.

  14. Revised Versions of this License.

  The Free Software Foundation may publish revised and/or new versions of
the GNU General Public License from time to time.  Such new versions will
be similar in spirit to the present version, but may differ in detail to
address new problems or concerns.

  Each version is given a distinguishing version number.  If the
Program specifies that a certain numbered version of the GNU General
Public License "or any later version" applies to it, you have the
option of following the terms and conditions either of that numbered
version or of any later version published by the Free Software
Foundation.  If the Program does not specify a version number of the
GNU General Public License, you may choose any version ever published
by the Free Software Foundation.

  If the Program specifies that a proxy can decide which future
versions of the GNU General Public License can be used, that proxy's
public statement of acceptance of a version permanently authorizes you
to choose that version for the Program.

  Later license versions may give you additional or different
permissions.  However, no additional obligations are imposed on any
author or copyright holder as a result of your choosing to follow a
later version.

  15. Disclaimer of Warranty.

  THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY
APPLICABLE LAW.  EXCEPT WHEN OTHERWISE STATED IN WRITING THE COPYRIGHT
HOLDERS AND/OR OTHER PARTIES PROVIDE THE PROGRAM "AS IS" WITHOUT WARRANTY
OF ANY KIND, EITHER EXPRESSED OR IMPLIED, INCLUDING, BUT NOT LIMITED TO,
THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
PURPOSE.  THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM
IS WITH YOU.  SHOULD THE PROGRAM PROVE DEFECTIVE, YOU ASSUME THE COST OF
ALL NECESSARY SERVICING, REPAIR OR CORRECTION.

  16. Limitation of Liability.

  IN NO EVENT UNLESS REQUIRED BY APPLICABLE LAW OR AGREED TO IN WRITING
WILL ANY COPYRIGHT HOLDER, OR ANY OTHER PARTY WHO MODIFIES AND/OR CONVEYS
THE PROGRAM AS PERMITTED ABOVE, BE LIABLE TO YOU FOR DAMAGES, INCLUDING ANY
GENERAL, SPECIAL, INCIDENTAL OR CONSEQUENTIAL DAMAGES ARISING OUT OF THE
USE OR INABILITY TO USE THE PROGRAM (INCLUDING BUT NOT LIMITED TO LOSS OF
DATA OR DATA BEING RENDERED INACCURATE OR LOSSES SUSTAINED BY YOU OR THIRD
PARTIES OR A FAILURE OF THE PROGRAM TO OPERATE WITH ANY OTHER PROGRAMS),
EVEN IF SUCH HOLDER OR OTHER PARTY HAS BEEN ADVISED OF THE POSSIBILITY OF
SUCH DAMAGES.

  17. Interpretation of Sections 15 and 16.

  If the disclaimer of warranty and limitation of liability provided
above cannot be given local legal effect according to their terms,
reviewing courts shall apply local law that most closely approximates
an absolute waiver of all civil liability in connection with the
Program, unless a warranty or assumption of liability accompanies a
copy of the Program in return for a fee.

                     END OF TERMS AND CONDITIONS

            How to Apply These Terms to Your New Programs

  If you develop a new program, and you want it to be of the greatest
possible use to the public, the best way to achieve this is to make it
free software which everyone can redistribute and change under these terms.

  To do so, attach the following notices to the program.  It is safest
to attach them to the start of each source file to most effectively
state the exclusion of warranty; and each file should have at least
the "copyright" line and a pointer to where the full notice is found.

    <one line to give the program's name and a brief idea of what it does.>
    Copyright (C) <year>  <name of author>

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.

Also add information on how to contact you by electronic and paper mail.

  If the program does terminal interaction, make it output a short
notice like this when it starts in an interactive mode:

    <program>  Copyright (C) <year>  <name of author>
    This program comes with ABSOLUTELY NO WARRANTY; for details type `show w'.
    This is free software, and you are welcome to redistribute it
    under certain conditions; type `show c' for details.

The hypothetical commands `show w' and `show c' should show the appropriate
parts of the General Public License.  Of course, your program's commands
might be different; for a GUI interface, you would use an "about box".

  You should also get your employer (if you work as a programmer) or school,
if any, to sign a "copyright disclaimer" for the program, if necessary.
For more information on this, and how to apply and follow the GNU GPL, see
<https://www.gnu.org/licenses/>.

  The GNU General Public License does not permit incorporating your program
into proprietary programs.  If your program is a subroutine library, you
may consider it more useful to permit linking proprietary applications with
the library.  If this is what you want to do, use the GNU Lesser General
Public License instead of this License.  But first, please read
<https://www.gnu.org/licenses/why-not-lgpl.html>.

*/
