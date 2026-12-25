PASSTHROUGH STUDIO 5.4 — Blender add-on
=====================================
This is a local/legacy Blender add-on ZIP, not a Blender Extensions
Platform submission. No external Python dependencies.

NEW: BASE SHAPE (Custom only)
----------------------------
Use the Base Shape dropdown in View > Sidebar > Passthrough or in the
Modifier Properties panel named "Passthrough Studio — Base Shape".
Choose Cylinder, Cone, Barrel, Hourglass, Triangle, Square, Hexagon,
Octagon, Oval, Twisted Prism or Freeform (keep current).

Choosing a base is a one-time, undoable edit to the current Custom
exterior controls. It is not a permanent shape override, so all of the
standard sliders remain fully editable. It does not change the preset
menu, height, bottom wall thickness, any helical shape setting, direction
mode, true clearance, entry chamfer, preview or export settings.

The default exterior is sized using the existing Mean Radius + Lobe
Depth + True Clearance + Bottom Wall Thickness. The existing 40 mm
Tip Radius / 45 mm Middle Radius limits are retained. The dropdown
reports a warning when a radius must be capped; at such limits a nominal
straight prism can taper. Outer Twist and helical Twist are independent
and remain subject to the original adaptive complexity and slope limits.

The existing 26 named recipes are unchanged. Choose Custom (or Copy to
Custom from a named preset) before using Base Shape. Freeform does not
reset the sliders; it preserves the current manual design.

BIDIRECTIONAL FIT
-----------------
The V5.3.2 geometry correction is retained. All 26 named recipes use
symmetric lobes. In Custom, keep Bidirectional Mode ON: this uses mirror
symmetry AND full L-fold rotational symmetry in the Classic branch;
Petal is already symmetric. Bidirectional Mode OFF allows custom Classic
skew; flipped fit may then be directional. Align the lobes and rotate
while sliding along the helical thread. Not every arbitrary angle fits.

5.3.1 Blender 5.2 typed modifier-input compatibility is retained.

INSTALL
1. Disable/remove the previous add-on in Edit > Preferences > Add-ons.
2. From the upper-right menu choose Install from Disk, then select this ZIP.
3. Enable Passthrough Studio if it is not already enabled. Save Preferences
   if Blender is not configured to save them automatically.
4. In the 3D Viewport, open View > Sidebar (N in the default keymap)
   and select the Passthrough tab.

V5.3.2 generators already embedded in .blend files are compatible with
the new Base Shape action; the exact same corrected geometry is used.
Older embedded V5.3/V5.3.1 nodes are not upgraded automatically.
Create a new V5.4 generator and reapply the previous design if needed.
Old objects are preserved. For clarity, create a new generator first.

USE AND EXPORT
- Choose Preset selects a design or Custom.
- Copy to Custom copies the recipe into editable manual values.
- Open Parameters brings up the Modifier Properties (wrench icon).
- Inspect Assembled Preview with Assembly Position -100 to +100.
  Toggle Flip Core Preview to check the reversed core orientation.
- Before STL export, turn Assembled Preview OFF and export each part
  separately using Show Shell and Show Core.
- Optional Clean Numerical Seams (Preview & Export) is OFF by default.
  It merges near-coincident seam vertices within 0.000012 mm on each
  part separately, before preview/print spacing. Enable if the slicer
  flags tiny/degenerate triangles; recheck thin fins, clearance and fit.
  This is not a general repair or manifold guarantee.
- Save the .blend file. The Geometry Nodes data lives in the project.
  The add-on is needed for the Base Shape action, not the evaluated
  geometry after those values have been written.
- Complex or extreme manually edited combinations always need a mesh,
  slicer and physical fit check. No clearance is auto-increased.

IT
Installa lo ZIP senza estrarlo da Edit > Preferences > Add-ons >
Install from Disk. Apri View > Sidebar > Passthrough, scegli Custom,
poi Base Shape. Il menu e disponibile anche nella scheda Modifiers
(chiave inglese) nel pannello Passthrough Studio — Base Shape.
Dopo la scelta, gli slider rimangono modificabili; non vengono cambiati
elica interna, altezza, parete di base, clearance, direzione o anteprima.
I 26 preset rimangono invariati. Per una .blend creata con V5.3.2 puoi
usare il menu sul generatore esistente; per versioni precedenti creane
uno nuovo. Lascia Bidirectional Mode attivo per l'inserimento reversibile.
Per esportare, disattiva Assembled Preview. Se lo slicer segnala triangoli
microscopici, puoi provare Clean Numerical Seams (opzionale, OFF di default).
