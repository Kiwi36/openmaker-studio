# OpenMaker Studio — Passthrough Web v0.1.6

A browser-local interactive workbench, based on the Passthrough Studio
MakerWorld 2.4 beta source. All geometry is computed in a worker by the
Manifold WebAssembly kernel; no account or external service is needed
for model generation. Three.js powers WebGL and a Canvas2D fallback works
when WebGL is unavailable. The UI and parametric port are original.

## Run locally
Serve the contents of dist with a local static HTTP server, e.g.
python -m http.server 8000 --directory dist
then open http://localhost:8000. Workers/modules/WASM need HTTP, not file://.
The shipped vendor assets allow offline local hosting without npm install.

## Export and validation
Binary STL outputs use millimetres, one or both parts at print spacing.
Configured SCAD export uses MakerWorld 2.5, with editable presets and direct Custom starting shapes. STL has no
colour/filament metadata. Designs are saved locally in the browser.
The Manifold engine checks closed solids, but cannot certify physical
fit, exact tolerance or minimum wall thickness across all settings.
Print test pieces and inspect slicer warnings. Beta, not a certified
manufacturing process. The software renderer gives an orthographic
approximation, using the exact same triangles as the exported mesh.

## v0.1.6 — editable SCAD presets
The web geometry, STL exporter, saved designs and Blender add-on are unchanged.
The standalone OpenSCAD / MakerWorld edition is now v2.5 beta: all 24 named
presets are editable using relative shape controls, and 11 direct Custom
starting shapes replace the previous two-step selector. Neutral controls
keep each existing design unchanged. Legacy absolute settings are hidden
and retained for configured exports and command-line compatibility.
Configured browser downloads now select the appropriate direct Custom
starting shape when necessary. The standalone generator is also available
from the web export panel. Local testing performed 203 CSG cases, including
77 byte-identical comparisons with the original v2.4 CSGs. Four edited STL
layouts rendered two closed components apiece without unmatched edges or
zero-area triangles. MakerLab v2.5 customizer generation was confirmed
working by the creator; altered combinations still require fit tests.
The creator reported a successful physical retest of the reinforced Ribbon Cone.
See openscad/VALIDATION_V2_5.txt for the tests and limitations.

## v0.1.5 — reinforced Ribbon Cone
Physical testing identified brittle upper ends of the default Ribbon Cone
shell. The requested upper radius is now 7.0 mm instead of 1.5 mm; all
other recipe values and all 23 other named presets are unchanged. The
matching core also changes and must be reprinted with the new shell.
The default Balanced/Helical Ribs model now has a shell top at 75 mm
(previously ~62.38 mm) with a minimum connected cross-section of about
5.40 mm² 1 mm below the top (previously ~0.020 mm²).
This describes section geometry, not minimum wall thickness or physical
strength. New default ribbed meshes are two closed solids with no
significant overlap in the 18-pose motion check at each quality.
All seven surfaces produce two closed parts in Balanced. The creator
reported a successful physical retest on 26 Dec 2026; this is not a
strength certificate or validation of all custom combinations.
Old browser-saved Ribbon Cone recipes open as Custom, preserving their
original geometry; new saves are marked with the recipe revision.
Printability Check now warns when an actual connected horizontal shell
section 1 mm below the top has area under 1 mm² (heuristic, not a strength
certificate). This can flag thin sculptural fins without rewriting them.
Run `node test-ribbon-cone.mjs [prior checkout]` for the targeted tests.

## v0.1.4 — Printability Check
Basic automatic checks on the actual exported solid volumes and number of
connected components; advisories for reduced requested clearance, limited
twist, relief resolution, thin requested walls and oversized print layout.
On demand, a separate cancellable worker tests actual mesh intersection
volumes at nine travel positions, in both core orientations (18 poses for
the selected registration). An overlap above 0.02 mm³ is flagged. This is
a numerical threshold, not a physical tolerance. The selected registration
is tested; changing geometry or registration invalidates the result.
Safe export defaults on: Custom STL requires a completed motion check;
detected disconnected meshes or sampled collisions block STL. Expert
mode overrides this by disabling Safe export. Configured SCAD remains
available for editing. No model geometry or preset values are changed.
Run `node test-validation.mjs` for the targeted regression.
This does not certify continuous travel, minimum wall thickness, support
requirements, material properties or physical print fit. SCAD has advisory
console warnings only. User-reported physical printing of all 24 named
presets on A1 mini and P1S at the 0.20 mm standard profile is separate from
the digital checks; custom settings require their own fit tests.

## v0.1.3 — preset cleanup

24 selectable designs plus Custom. Diamond Twist and Counter Twist Hex were retired from the UI and SCAD customizer; saved browser designs using them open as Custom with the same geometry. Their old SCAD recipe values remain hidden for compatible command-line overrides. All remaining recipes and geometry algorithms are unchanged.

## v0.1.2 — crease-aware preview shading
The manufacturing geometry, SCAD and STL remain unchanged. The WebGL
preview computes angle-weighted normals in the background geometry worker.
It separates Boolean operands, end caps and creases over 50 degrees, then
duplicates vertices only in the display mesh to keep sharp rims sharp.
The original indexed triangles remain the sole source for the STL exporter.
The Canvas2D fallback continues its original flat-face software rendering.
Run `node test-shading.mjs` to check the display-mesh invariants and
`node test-worker-preview.mjs` to check the worker, Three.js attributes and
byte-identical STL serialization. The Dec 24 regression compared 57
configurations (4,942,854 triangles) to the v0.1.1 engine byte for byte.
On Petal Tower / Fine / Smooth, the median outer rim normal deviation
from the analytical exterior fell from 59.37° to 0.82° (95th percentile:
146.28° to 1.38°). The cloud browser used the software preview, so hardware
WebGL visual verification is still pending on the owner's device.

## v0.1.1 — Petal profile fix
The original Blender V6 Petal angular warp is expressed in radians. The
Web and SCAD ports use degrees: the missing conversion flattened the
bulb/stem profile. This version restores the warp in both engines.

A regression fixture of the actual Blender Petal Tower top contour is
included; run `node test-petal-profile.mjs` to compare all four resolutions.
The 24 Dec 2026 Petal-only suite exercised 445 configurations and 2,828
discrete movement poses: 445 generated, 433 met the strict structural
criteria, and two custom configurations still had volume overlaps beyond
0.001 mm³. Four of six previously discovered overlaps were eliminated.
The extra 16 Petal Tower quality/clearance cases all produced connected,
closed parts with no sampled overlaps (224 poses). A full Fast/Smooth
OpenSCAD Petal Tower print layout rendered as two closed components
without unmatched edges or zero-area triangles. The equivalent Web
volumes matched within 0.045 mm³ per part.

Remaining beta limitations: extreme custom Petal cases may collide;
some combinations generate detached shell fragments or degenerate
triangles. This update restores the shape, not the complete stability
release. Tests sample discrete poses, not continuous motion or physical
print tolerances. Inspect each model before printing.

## Source and licenses
The original software is licensed under GNU GPL version 3 (GPL-3.0-only).
Copyright (C) 2026 KiwiLab.print (Kiwi36). See LICENSE and NOTICE.md.
Third-party licenses and corresponding upstream source references are retained.
The beta software comes without warranty, to the extent permitted by law.

## Repository structure
- `dist/`: browser app, including its offline JavaScript/WASM dependencies.
- `blender/passthrough_studio/`: Blender add-on v6.0.3 beta source.
- `openscad/`: standalone MakerWorld OpenSCAD v2.5 beta source (v2.4 retained for history).
- `test-*.mjs` and `tests/`: digital regression scripts and fixtures.
- `wrangler.jsonc`: Cloudflare Workers Static Assets configuration.
- `DEPLOYMENT_IT.md`: private preparation and eventual deployment.
- `LICENSE` and `NOTICE.md`: GPL v3 and third-party notices.

The web source download bundled in dist contains the web edition's source,
rather than the separate Blender add-on. No server, API key, or external
geometry service is needed. The release remains beta. The project is publicly hosted at https://openmaker-studio.cesaratto-camilla.workers.dev/.
