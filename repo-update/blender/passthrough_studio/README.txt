PASSTHROUGH STUDIO 6.0.3 BETA
COLOR & SURFACE EDITION
==========================

A local Blender add-on. All controls are available without subscriptions.
Python source and original icons are included. No third-party Python
dependencies, internet calls, or paywalls. Copyright (C) 2026 KiwiLab.print
(Kiwi36). Original add-on and included original icons: GNU GPL version 3
(GPL-3.0-only). See LICENSE.txt and NOTICE.txt. Beta, without warranty to
the extent permitted by applicable law. This is a legacy installable add-on,
not yet approved by Blender Extensions.

INSTALL (Blender 4.3+; 5.2 API compatibility retained)
1. Disable/remove the older add-on in Edit > Preferences > Add-ons.
2. Open the menu at the top right of that window > Install from Disk.
3. Choose Passthrough_Studio_V6_0_3_Beta_Addon.zip (do not unzip it).
4. Enable Passthrough Studio.
5. In 3D View, choose View > Sidebar (N only in the default keymap).
   Select the Passthrough tab and click New Generator.
   The same creator is available via Add > Mesh > Passthrough Studio.
6. Existing V5.4 and V5.3.2 objects remain editable. Create a new V6
   object to access the new Surface and Colour fields. No old geometry
   is upgraded automatically.

DESIGN
24 selectable presets + Custom. Diamond Twist and Counter Twist Hex were
retired from new generators and the sidebar picker. Existing .blend files
retain their embedded node graphs and native menu; use Edit as Custom to
preserve a retired design as editable values. Other recipes are unchanged.
 Choose Edit as Custom to copy the selected
preset into editable controls. Base Shape sets only exterior starting
values. The original helix, reversible registration, clearance,
profile guards and preview behavior are retained. The native Modifier
Properties still expose all settings, including the new surface inputs.

SURFACE LAB
Click Smooth or choose one of six recessed geometric relief patterns:
Helical ribs, Flow waves, Fluted facets, Diamond weave, Scale grooves,
Hammered. The chips correspond to actual mesh generation, not shader
bumps. The patterns follow the existing helix automatically.
Depth (0–1 mm nominal) = requested maximum inward radial groove.
Repeats = number around circumference; Rows = number along height,
where the selected pattern uses rows. Extra Twist = additional rotation
relative to the screw helix. The Shell and Core toggles choose targets.
Some relief styles do not use Rows. Smooth or 0 depth preserves the
untextured envelope.
The shell and core envelopes are carved BEFORE the existing Boolean
operations. The helical core and clearance cutter themselves are not
changed. The groove depth is limited by radius, wall settings and shell
waist margin; the relief fades over 2 mm at both ends. Oval/polygon
stretch can change the real groove depth. This is conservative, not
a universal wall-thickness or physical clearance guarantee; check
small, thin or extreme models in a slicer. Start at 0.3–0.45 mm.

COLOUR LAB
8 original two-colour palettes, independent Shell/Core colour pickers,
Matte / Satin / Silk appearance controls and roughness. The creator
makes separate materials per new generator; duplicated objects might
share materials. Material Preview shows the shader finish. For Solid
view, use Show Colours in Solid View. The palette affects materials,
not actual filament or geometry. All parts stay distinct in the node
output. STL is colourless by design; assign AMS filaments in Bambu
Studio from individually exported Shell and Core STLs.

PREVIEW & PRINT
Enable Assembled Preview and move Assembly Position to test motion.
Check Flip Core Preview with Bidirectional Mode ON. Before export turn
Assembled Preview OFF. Use Show Shell / Show Core to export separately.
Save as .blend to retain the editable geometry node graph and materials.
Check wall thickness, mesh repair warnings and physical fit as usual.
Optional Clean Numerical Seams preserves existing V5.4 behavior.
Never assume arbitrary extreme manual combinations are printable.

ITALIANO
Installa lo ZIP senza estrarlo (Edit > Preferences > Add-ons > Install
from Disk). Apri View > Sidebar > Passthrough e premi New Generator.
In Design trovi i preset e i vecchi controlli. Fit & Clearance conserva
le regolazioni originali. Surface Lab aggiunge rilievi geometrici
incavati, selezionabili tramite pulsanti. Parti da 0,3-0,45 mm, controlla
la mesh nel slicer e prova la stampa: le superfici di accoppiamento
elicoidali non vengono modificate, ma i solchi possono assottigliare
pareti o punte. Colour Lab contiene otto palette, colori e finiture
indipendenti. La vista Solid mostra i colori; Material Preview mostra
anche la finitura. Lo STL non esporta i colori: esegui le due esportazioni
separate e assegna i filamenti usando Bambu Studio.
Prima di esportare, togli Assembled Preview.
Non eliminare la versione 5.4 né il tuo progetto .blend precedente.

PRINTABILITY CHECK (6.0.2)
Advisory parameter checks and an on-demand evaluated print mesh check
(open/non-manifold edges and connected components). Turn assembly off and
enable the parts you want to check. No geometry changes or automatic export
blocking in Blender. Does not verify collision-free motion or physical fit.

RIBBON CONE REINFORCEMENT (6.0.3)
New Ribbon Cone recipe: Tip Radius 7.0 mm instead of 1.5 mm. Other
recipe settings unchanged. Existing Blender node graphs are not
retroactively changed: create a new generator to use the stronger
recipe. Edit as Custom reads the actual embedded recipe. Physical
fit and strength still require a test print.
