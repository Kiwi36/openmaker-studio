# Passthrough Studio V6.0 - fully reversible lobe registration; screw-invariant clearance.
# All modes use exact clipping of independently closed, triangulated solids.
# The cavity is a screw-invariant, sampled offset along the actual 3D surface normal.
# Classic uses a radial raycast envelope, Petal reconstructs each half-lobe
# in Cartesian coordinates to retain its rounded head and narrow stem.
# The Classic V4 branch retains all V4 parameters and math unchanged.
# Petal mode uses a 0.015 mm sampling allowance and cavity-only entry relief.
# V5.1 guardrails: automatic limits for complexity, screw slope and shell profile.
# V5.2: native Geometry Nodes design menu. V5.3 expands it to 26 designs plus Custom.
# Original six recipes remain unchanged; twenty additional independent recipes.
# The menu overrides design inputs only; fit and preview controls remain editable.
# Custom restores the untouched manual slider values without altering saved settings.
# Modifier values are the requested values; actual geometry and assembled preview
# use the guarded values. True Clearance is never changed automatically.
# V5.4: Bidirectional Mode uses a genuinely reflection-symmetric, L-fold
# periodic helical cross-section: each of the L entry registrations works
# from either end, including when the core is flipped.
# Complex/extreme settings still require a mesh, slicer, and physical fit check.
# V6.0 adds exterior-only mesh textures and part materials.
# Install as a Blender add-on. Adds a NEW object with its own modifier;
# preserves the existing generator and only hides it in the current viewport.
# Numeric dimensions correspond to millimetres when exporting STL with Scene Unit off.
import bpy
import math
from collections import defaultdict

ANGULAR = 72             # subdivisions per shell lobe
HALF_SEG = 60            # subdivisions per monotonic section
CORE_SIDE_SEG = 300
SEAM_EPS = 0.00012       # millimetres; only joins numerical seam duplicates
MID_MIN_WALL = 1.0       # margin above sampled minimum cavity radius at waist
MAX_BLANK_VERTS = 200000  # approximate per closed source mesh, including extension rings
SHALLOW_BUDGET_REDUCTION = 120000  # extra relief for many shallow lobes / near-coincident cuts
MAX_SCREW_SLOPE = 4.0     # peak-radius tangential / axial travel ratio
MAX_TURN_STEP = 1.8       # maximum degrees per ring under the complexity budget
MIN_SHELL_FRACTION = .70  # keep material at least this far through nominal height (target)

SPECS = [
    ('Height','NodeSocketFloat',50.0,10.0,150.0),
    ('Lobes','NodeSocketInt',4,2,10),
    ('Lobe Depth','NodeSocketFloat',4.0,.5,6.0),
    ('Mean Radius','NodeSocketFloat',8.0,8.0,30.0),
    ('True Clearance','NodeSocketFloat',.45,.12,1.2),
    ('Bottom Wall Thickness','NodeSocketFloat',3.2,1.8,10.0),
    ('Twist','NodeSocketFloat',90.0,-360.0,360.0),
    ('Tip Radius','NodeSocketFloat',6.0,1.0,40.0),
    ('Middle Radius','NodeSocketFloat',10.825,1.0,45.0),
    ('Smooth Profile','NodeSocketBool',False,None,None),
    ('Waist Position','NodeSocketFloat',50.0,15.0,85.0),
    ('Profile Curvature','NodeSocketFloat',1.0,.6,2.4),
    ('Lobe Shape','NodeSocketInt',0,0,1),
    ('Petal Stem Width','NodeSocketFloat',.45,0.,1.),
    ('Petal Head Width','NodeSocketFloat',.5,0.,1.),
    ('Lobe Sharpness','NodeSocketFloat',1.0,.65,2.5),
    ('Lobe Asymmetry','NodeSocketFloat',0.0,-1.0,1.0),
    ('Bidirectional Mode','NodeSocketBool',True,None,None),
    ('Entry Chamfer','NodeSocketFloat',.20,0.,.8),
]
POLYGON = [
    ('Outer Sides','NodeSocketInt',0,0,16),
    ('Aspect Ratio','NodeSocketFloat',1.0,.6,1.8),
    ('Corner Roundness','NodeSocketFloat',.18,0.0,1.0),
    ('Outer Rotation','NodeSocketFloat',0.0,-180.0,180.0),
    ('Outer Twist','NodeSocketFloat',0.0,-180.0,180.0),
]
# The surface changes only the exterior envelope, before clipping. It never
# enlarges a part or modifies the helical fitting law.
SURFACE_STYLES = ('Smooth', 'Helical ribs', 'Flow waves', 'Fluted facets',
                  'Diamond weave', 'Scale grooves', 'Hammered')
SURFACE = [
    ('Surface Style','NodeSocketInt',0,0,len(SURFACE_STYLES)-1),
    ('Surface Depth','NodeSocketFloat',.45,0.,1.0),
    ('Surface Repeats','NodeSocketInt',24,8,40),
    ('Surface Rows','NodeSocketInt',16,4,36),
    ('Surface Twist','NodeSocketFloat',0.,-180.,180.),
    ('Texture Shell','NodeSocketBool',True,None,None),
    ('Texture Core','NodeSocketBool',True,None,None),
]
PREVIEW = [
    ('Assembled Preview','NodeSocketBool',False,None,None),
    ('Assembly Position','NodeSocketFloat',0.0,-100.0,100.0),
    ('Flip Core Preview','NodeSocketBool',False,None,None),
    ('Print Spacing','NodeSocketFloat',5.0,1.0,30.0),
    ('Show Shell','NodeSocketBool',True,None,None),
    ('Show Core','NodeSocketBool',True,None,None),
    ('Clean Numerical Seams','NodeSocketBool',False,None,None),
]
# Fit, clearance, direction and preview controls stay live in every preset.
# All shape fields, including those omitted by a recipe, use a stable value.
DESIGN_KEYS = tuple(k for k,_,_,_,_ in SPECS+POLYGON
                    if k not in ('True Clearance','Entry Chamfer','Bidirectional Mode'))
DESIGN_DEFAULTS = {k:v for k,_,v,_,_ in SPECS+POLYGON if k in DESIGN_KEYS}
PRESET_RECIPES = [
    ('Ribbon Cone', {
        'Height':75., 'Bottom Wall Thickness':2.2, 'Tip Radius':7.0,
        'Middle Radius':8.575, 'Waist Position':50., 'Profile Curvature':1.,
        'Smooth Profile':False, 'Outer Sides':0, 'Aspect Ratio':1.,
        'Corner Roundness':0., 'Lobes':4, 'Lobe Depth':5.,
        'Mean Radius':8., 'Twist':210., 'Lobe Sharpness':1.1}),
    ('Petal Bloom', {
        'Height':55., 'Bottom Wall Thickness':2.8, 'Tip Radius':17.25,
        'Middle Radius':17.25, 'Waist Position':50., 'Profile Curvature':1.,
        'Smooth Profile':False, 'Outer Sides':0, 'Aspect Ratio':1.,
        'Lobes':6, 'Lobe Depth':6., 'Mean Radius':8., 'Twist':150.,
        'Lobe Shape':1, 'Petal Stem Width':.45, 'Petal Head Width':.50}),
    ('Flower Hourglass', {
        'Height':45., 'Bottom Wall Thickness':2.5, 'Tip Radius':18.45,
        'Middle Radius':8.4, 'Waist Position':50., 'Profile Curvature':1.4,
        'Smooth Profile':True, 'Outer Sides':0, 'Aspect Ratio':1.,
        'Lobes':8, 'Lobe Depth':5.5, 'Mean Radius':10.,
        'Twist':100., 'Lobe Sharpness':1.5}),
    ('Rectangular Spiral', {
        'Height':60., 'Bottom Wall Thickness':1.8, 'Tip Radius':16.8,
        'Middle Radius':11.5, 'Waist Position':50., 'Profile Curvature':1.6,
        'Smooth Profile':True, 'Outer Sides':4, 'Aspect Ratio':1.15,
        'Corner Roundness':.12, 'Lobes':6, 'Lobe Depth':5.5,
        'Mean Radius':10., 'Twist':150., 'Lobe Sharpness':1.2}),
    ('Triangle Twist', {
        'Height':55., 'Bottom Wall Thickness':2.2, 'Tip Radius':12.,
        'Middle Radius':11., 'Waist Position':58., 'Profile Curvature':1.2,
        'Smooth Profile':True, 'Outer Sides':3, 'Aspect Ratio':1.,
        'Corner Roundness':.28, 'Outer Rotation':15., 'Outer Twist':80.,
        'Lobes':3, 'Lobe Depth':4.5, 'Mean Radius':9.,
        'Twist':-145., 'Lobe Sharpness':1.25}),
    ('Red Vortex', {
        'Height':65., 'Bottom Wall Thickness':2.7, 'Tip Radius':18.15,
        'Middle Radius':12.5, 'Waist Position':50., 'Profile Curvature':1.2,
        'Smooth Profile':True, 'Outer Sides':0, 'Aspect Ratio':1.,
        'Lobes':3, 'Lobe Depth':5., 'Mean Radius':10., 'Twist':220.,
        'Lobe Sharpness':.8}),
    ('Cypress Cone', {'Height': 90.0,
      'Bottom Wall Thickness': 2.2,
      'Tip Radius': 1.5,
      'Middle Radius': 8.825,
      'Waist Position': 50.0,
      'Profile Curvature': 1.0,
      'Smooth Profile': False,
      'Outer Sides': 0,
      'Lobes': 7,
      'Lobe Depth': 4.5,
      'Mean Radius': 9.0,
      'Twist': 270.0,
      'Lobe Sharpness': 1.35}),
    ('Mini Pyramid', {'Height': 35.0,
      'Bottom Wall Thickness': 2.4,
      'Tip Radius': 1.6,
      'Middle Radius': 9.975,
      'Waist Position': 50.0,
      'Profile Curvature': 1.0,
      'Smooth Profile': False,
      'Outer Sides': 4,
      'Aspect Ratio': 1.0,
      'Corner Roundness': 0.04,
      'Lobes': 4,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': 120.0,
      'Lobe Sharpness': 1.25}),
    ('Petal Tower', {'Height': 78.0,
      'Bottom Wall Thickness': 3.0,
      'Tip Radius': 19.45,
      'Middle Radius': 14.4,
      'Waist Position': 50.0,
      'Profile Curvature': 1.25,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 5,
      'Lobe Depth': 6.0,
      'Mean Radius': 10.0,
      'Twist': 200.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.35,
      'Petal Head Width': 0.8}),
    ('Lotus Cone', {'Height': 62.0,
      'Bottom Wall Thickness': 2.7,
      'Tip Radius': 1.5,
      'Middle Radius': 9.325,
      'Waist Position': 50.0,
      'Profile Curvature': 1.0,
      'Smooth Profile': False,
      'Outer Sides': 0,
      'Lobes': 6,
      'Lobe Depth': 6.0,
      'Mean Radius': 8.0,
      'Twist': -220.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.5,
      'Petal Head Width': 0.7}),
    ('Counter Twist Hex', {'Height': 64.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 18.25,
      'Middle Radius': 14.2,
      'Waist Position': 50.0,
      'Profile Curvature': 1.2,
      'Smooth Profile': True,
      'Outer Sides': 6,
      'Corner Roundness': 0.08,
      'Outer Twist': -95.0,
      'Lobes': 6,
      'Lobe Depth': 5.0,
      'Mean Radius': 10.0,
      'Twist': 160.0,
      'Lobe Sharpness': 1.2}),
    ('Octagon Spool', {'Height': 44.0,
      'Bottom Wall Thickness': 3.2,
      'Tip Radius': 19.65,
      'Middle Radius': 9.2,
      'Waist Position': 50.0,
      'Profile Curvature': 1.8,
      'Smooth Profile': True,
      'Outer Sides': 8,
      'Corner Roundness': 0.06,
      'Lobes': 8,
      'Lobe Depth': 6.0,
      'Mean Radius': 10.0,
      'Twist': 115.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.58,
      'Petal Head Width': 0.55}),
    ('Double Helix', {'Height': 65.0,
      'Bottom Wall Thickness': 2.7,
      'Tip Radius': 18.65,
      'Middle Radius': 11.8,
      'Waist Position': 50.0,
      'Profile Curvature': 1.3,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 2,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': 300.0,
      'Lobe Sharpness': 0.75}),
    ('Pocket Twister', {'Height': 28.0,
      'Bottom Wall Thickness': 2.2,
      'Tip Radius': 14.15,
      'Middle Radius': 10.9,
      'Waist Position': 50.0,
      'Profile Curvature': 1.1,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 4,
      'Lobe Depth': 3.5,
      'Mean Radius': 8.0,
      'Twist': 85.0,
      'Lobe Sharpness': 0.9}),
    ('Dodecagon Column', {'Height': 74.0,
      'Bottom Wall Thickness': 3.0,
      'Tip Radius': 19.95,
      'Middle Radius': 15.5,
      'Waist Position': 50.0,
      'Profile Curvature': 1.1,
      'Smooth Profile': True,
      'Outer Sides': 12,
      'Corner Roundness': 0.05,
      'Outer Twist': 35.0,
      'Lobes': 5,
      'Lobe Depth': 4.5,
      'Mean Radius': 12.0,
      'Twist': -110.0,
      'Lobe Sharpness': 1.35}),
    ('Off-Center Hourglass', {'Height': 66.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 18.75,
      'Middle Radius': 8.5,
      'Waist Position': 27.0,
      'Profile Curvature': 2.0,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 5,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': -150.0,
      'Lobe Sharpness': 1.3}),
    ('Petal Scepter', {'Height': 72.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 22.0,
      'Middle Radius': 8.4,
      'Waist Position': 30.0,
      'Profile Curvature': 1.55,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 4,
      'Lobe Depth': 6.0,
      'Mean Radius': 8.0,
      'Twist': 100.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.3,
      'Petal Head Width': 0.8}),
    ('Pentagon Pearl', {'Height': 50.0,
      'Bottom Wall Thickness': 2.7,
      'Tip Radius': 13.9,
      'Middle Radius': 19.5,
      'Waist Position': 55.0,
      'Profile Curvature': 0.9,
      'Smooth Profile': True,
      'Outer Sides': 5,
      'Aspect Ratio': 1.3,
      'Corner Roundness': 0.65,
      'Outer Twist': 35.0,
      'Lobes': 5,
      'Lobe Depth': 4.5,
      'Mean Radius': 9.0,
      'Twist': 100.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.65,
      'Petal Head Width': 0.85}),
    ('Round Barrel', {'Height': 57.0,
      'Bottom Wall Thickness': 2.5,
      'Tip Radius': 15.6,
      'Middle Radius': 23.3,
      'Waist Position': 48.0,
      'Profile Curvature': 1.0,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 5,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': 145.0,
      'Lobe Sharpness': 1.05}),
    ('Petal Crown', {'Height': 38.0,
      'Bottom Wall Thickness': 2.7,
      'Tip Radius': 18.65,
      'Middle Radius': 12.5,
      'Waist Position': 50.0,
      'Profile Curvature': 1.45,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 10,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': 70.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.72,
      'Petal Head Width': 0.55}),
    ('Needle Spiral', {'Height': 95.0,
      'Bottom Wall Thickness': 2.5,
      'Tip Radius': 1.0,
      'Middle Radius': 8.975,
      'Waist Position': 50.0,
      'Profile Curvature': 1.0,
      'Smooth Profile': False,
      'Outer Sides': 0,
      'Lobes': 3,
      'Lobe Depth': 5.5,
      'Mean Radius': 8.5,
      'Twist': -320.0,
      'Lobe Sharpness': 1.12}),
    ('Diamond Twist', {'Height': 58.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 15.6,
      'Middle Radius': 10.8,
      'Waist Position': 60.0,
      'Profile Curvature': 1.35,
      'Smooth Profile': True,
      'Outer Sides': 4,
      'Aspect Ratio': 0.8,
      'Corner Roundness': 0.18,
      'Outer Rotation': 45.0,
      'Outer Twist': 130.0,
      'Lobes': 4,
      'Lobe Depth': 5.0,
      'Mean Radius': 10.0,
      'Twist': -170.0,
      'Lobe Sharpness': 1.45,
      'Lobe Asymmetry': 0.0}),
    ('Trilobe Petal', {'Height': 52.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 16.8,
      'Middle Radius': 12.2,
      'Waist Position': 50.0,
      'Profile Curvature': 1.1,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 3,
      'Lobe Depth': 5.5,
      'Mean Radius': 8.5,
      'Twist': -120.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.75,
      'Petal Head Width': 0.85}),
    ('Starburst', {'Height': 58.0,
      'Bottom Wall Thickness': 3.2,
      'Tip Radius': 21.15,
      'Middle Radius': 14.5,
      'Waist Position': 50.0,
      'Profile Curvature': 1.35,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 10,
      'Lobe Depth': 5.5,
      'Mean Radius': 12.0,
      'Twist': 200.0,
      'Lobe Sharpness': 2.2}),
    ('Oval Ribbon', {'Height': 66.0,
      'Bottom Wall Thickness': 2.8,
      'Tip Radius': 18.75,
      'Middle Radius': 10.5,
      'Waist Position': 60.0,
      'Profile Curvature': 1.45,
      'Smooth Profile': True,
      'Outer Sides': 4,
      'Aspect Ratio': 1.65,
      'Corner Roundness': 0.85,
      'Outer Twist': -45.0,
      'Lobes': 4,
      'Lobe Depth': 5.5,
      'Mean Radius': 10.0,
      'Twist': 180.0,
      'Lobe Shape': 1,
      'Petal Stem Width': 0.48,
      'Petal Head Width': 0.65}),
    ('Reverse Flare', {'Height': 55.0,
      'Bottom Wall Thickness': 2.4,
      'Tip Radius': 25.0,
      'Middle Radius': 12.5,
      'Waist Position': 24.0,
      'Profile Curvature': 1.5,
      'Smooth Profile': True,
      'Outer Sides': 0,
      'Lobes': 7,
      'Lobe Depth': 5.0,
      'Mean Radius': 10.0,
      'Twist': -100.0,
      'Lobe Sharpness': 1.2}),]
# Retired designs are never added to new menus. Keep recipes only to allow
# existing embedded V6.0 node groups to copy a retired design into Custom.
RETIRED_PRESETS = frozenset(('Diamond Twist', 'Counter Twist Hex'))
LEGACY_PRESET_VALUES = {name:{**DESIGN_DEFAULTS,**values}
                        for name,values in PRESET_RECIPES if name in RETIRED_PRESETS}
PRESET_RECIPES = [(name, values) for name,values in PRESET_RECIPES if name not in RETIRED_PRESETS]
PRESET_NAMES = ('Custom',) + tuple(name for name,_ in PRESET_RECIPES)
PRESET_VALUES = {name:{**DESIGN_DEFAULTS,**values}
                 for name,values in PRESET_RECIPES}
ALL_PRESET_VALUES = {**PRESET_VALUES, **LEGACY_PRESET_VALUES}

def requested_preset_values(values,name):
    """Pure Python diagnostic/helper for the future add-on."""
    p=dict(values)
    if name!='Custom':
        p.update(PRESET_VALUES[name])
    return p

def design_controls(f,raw):
    """Use one native menu to select an index, then resolve each design socket.
    No callbacks, drivers, handlers, or edits to the modifier's manual values."""
    switch=f.make('GeometryNodeMenuSwitch','Design Preset — Custom or one of 24 designs')
    switch.data_type='INT'
    switch.enum_items.clear()
    for name in PRESET_NAMES:
        switch.enum_items.new(name)
    for i,name in enumerate(PRESET_NAMES):
        switch.inputs[name].default_value=i
    f.put(switch,'Menu',raw['Design Preset'])
    # Link the menu before assigning the interface default (enum propagates).
    interface=next(s for s in f.g.interface.items_tree if s.item_type=='SOCKET'
                   and s.in_out=='INPUT' and s.name=='Design Preset')
    interface.default_value='Custom'
    fields={k:raw[k] for k,_,_,_,_ in SPECS+POLYGON+PREVIEW+SURFACE}
    types={'NodeSocketFloat':'FLOAT','NodeSocketInt':'INT','NodeSocketBool':'BOOLEAN'}
    for key,kind,_,_,_ in SPECS+POLYGON:
        if key not in DESIGN_KEYS:
            continue
        node=f.make('GeometryNodeIndexSwitch','Preset · '+key,(switch.outputs[0],raw[key]))
        node.data_type=types[kind]
        while len(node.index_switch_items)<len(PRESET_NAMES):
            node.index_switch_items.new()
        f.put(node,'Index',switch.outputs[0])
        f.put(node,'0',raw[key])
        for i,name in enumerate(PRESET_NAMES[1:],1):
            f.put(node,str(i),PRESET_VALUES[name][key])
        fields[key]=node.outputs[0]
    return fields

def embedded_preset_values(mod, name):
    """Read the recipe from the actual Geometry Nodes group, not the current release.
    This keeps older embedded Ribbon Cone designs unchanged when copied to Custom.
    """
    if name not in ALL_PRESET_VALUES:
        raise ValueError('Choose a named design preset.')
    group=mod.node_group
    selector=next(n for n in group.nodes if n.bl_idname=='GeometryNodeMenuSwitch'
                  and n.inputs.get('Custom') is not None and n.inputs.get(name) is not None)
    index=int(selector.inputs[name].default_value)
    by_label={n.label:n for n in group.nodes if n.bl_idname=='GeometryNodeIndexSwitch'}
    values={}
    for key in ALL_PRESET_VALUES[name]:
        if 'Preset · '+key not in by_label:
            raise ValueError('Embedded recipe field unavailable: '+key)
        values[key]=by_label['Preset · '+key].inputs[str(index)].default_value
    return values

def copy_preset_to_custom(obj,name):
    """Optional programmatic helper: copy a recipe into real modifier sliders.
    Intended for the future add-on; not registered as a UI operator."""
    if name not in ALL_PRESET_VALUES:
        raise ValueError('Choose a named design preset.')
    mod=next((m for m in obj.modifiers if m.type=='NODES' and m.node_group
              and any(s.item_type=='SOCKET' and s.in_out=='INPUT'
                      and s.name=='Design Preset' for s in m.node_group.interface.items_tree)),None)
    if mod is None:
        raise ValueError('Select a Passthrough Studio V5.3 object.')
    group=mod.node_group
    sockets={s.name:s.identifier for s in group.interface.items_tree
             if s.item_type=='SOCKET' and s.in_out=='INPUT'}
    selector=next(n for n in group.nodes if n.bl_idname=='GeometryNodeMenuSwitch'
                  and n.inputs.get('Custom') is not None)
    for key,value in embedded_preset_values(mod,name).items():
        mod[sockets[key]]=value
    # Blender stores menu item identifiers as integers on the modifier.
    mod[sockets['Design Preset']]=int(selector.inputs['Custom'].identifier.split('_')[-1])
    obj.update_tag()

DISTANCES = {'Height','Lobe Depth','Mean Radius','True Clearance','Entry Chamfer','Bottom Wall Thickness','Tip Radius','Middle Radius','Print Spacing','Surface Depth'}
DESCRIPTIONS = {
    'Surface Style':'0 Smooth, 1 Helical ribs, 2 Flow waves, 3 Fluted facets, 4 Diamond weave, 5 Scale grooves, 6 Hammered',
    'Surface Depth':'Requested maximum inward groove depth in mm. Conservative local depth cap and end fade apply.',
    'Surface Repeats':'Pattern repeats around the circumference. Higher values produce narrower details.',
    'Surface Rows':'Pattern repeats along the height (waves, weave, scales, hammered).',
    'Surface Twist':'Additional pattern twist in degrees, relative to the screw helix.',
    'Texture Shell':'Carve the pattern on the exterior envelope of the shell only when enabled.',
    'Texture Core':'Carve the pattern on the exterior envelope of the core only when enabled.',
    'Outer Sides': '0 = circular mode; 3 = triangle; 4 = square; up to 16. Values 1 and 2 are treated as 3.',
    'Aspect Ratio': 'X/Y stretch for the polygon before rotation. 1 = regular; >1 wider along X; <1 wider along Y. For 4 sides this creates a rectangle.',
    'Corner Roundness': '0 = sharp corners; 1 = fully rounded circle/ellipse. Radius is relative to the inradius.',
    'Outer Rotation': 'External polygon orientation in degrees, independent of the helical core.',
    'Outer Twist': 'Requested outer polygon twist. Limited by height and outer envelope size. Does not change the screw motion.',

    'Middle Radius': 'Requested waist radius. V5.1 automatically raises it above the sampled minimum cavity radius + 1 mm to avoid broken or vanishing shell sections.',
    'Waist Position': 'Waist height in percent: 15 = near base, 50 = middle, 85 = near tip.',
    'Profile Curvature': '1 = original profile; above 1 = more pronounced waist; below 1 = fuller body.',
    'Lobe Shape': '0 = Classic V4 (sinusoidal); 1 = Petal (rounded bulb with a narrow stem).',
    'Petal Stem Width': 'Petal mode only: 0 = thinner stem, 1 = thicker stem. The shape stays symmetric. The warp is softened for shallow lobes relative to mean radius.',
    'Petal Head Width': 'Petal mode only: 0 = smaller head, 1 = wider head.',
    'Lobe Sharpness': 'Classic only: 1 = sinusoidal; above 1 = narrower tips; below 1 = wider tips.',
    'Assembly Position': 'Axial travel in percent of height, with synchronized screw rotation. Active only in Assembled Preview.',
    'Assembled Preview': 'Turn ON to inspect and animate assembly. Turn OFF before STL export.',
    'True Clearance': 'Target normal distance in 3D; sampling allowance 0.008 mm Classic / 0.015 mm Petal. Concave valleys and openings may have more space.',
    'Entry Chamfer': 'Classic: radial relief at the core and cavity lips. Petal: cavity lead-in only; core stays unrelieved to preserve thin stems.',
    'Bidirectional Mode': 'ON: fully symmetric lobes for end-for-end reversal and every lobe-aligned entry. OFF: allow directional asymmetry (reversed fit not guaranteed).',
    'Flip Core Preview': 'Turn active only in Assembled Preview to inspect the core turned upside down. No effect on print export.',
    'Lobe Asymmetry': 'Classic only, active when Bidirectional Mode is OFF. When ON, every lobe is symmetric, so any lobe-aligned registration works in either orientation. Petals remain symmetric.',
    'Tip Radius': 'Requested upper radius; V5.1 raises it only if the upper taper would leave no shell near 70% of the height. Pointed fins are still possible.',
    'Twist': 'Requested total degrees. V5.1 limits effective twist by height, peak radius and mesh budget. Preview uses the effective value.',
    'Height': 'Total height in mm. V5.1 adapts mesh density and permissible twist to the height.',
    'Lobes': 'Number of lobes. V5.1 budgets axial mesh rings according to lobe count and shape.',
    'Print Spacing': 'Minimum separation along X between the bounding envelopes in print layout.',
    'Show Shell': 'Display or export the shell. Disable to export only the core.',
    'Show Core': 'Display or export the core. Disable to export only the shell.',
    'Clean Numerical Seams': 'Optional, OFF by default. Merge coincident numerical seam vertices within 0.000012 mm on each clipped part separately, before preview/print spacing. Check very thin features and slicer fit again after enabling.',
}


def segment_cap_values(p):
    # The cutter is the densest helical blank in Classic mode.
    lobes=int(p['Lobes'])
    helix=(120 if int(p['Lobe Shape']) else 96)*lobes
    sides=int(p['Outer Sides'])
    outer=32*max(3,sides) if sides else max(240,48*lobes)
    ratio=p['Lobe Depth']/p['Mean Radius']
    shallow=max(0.,min(1.,(.15-ratio)/.10))
    many=max(0.,min(1.,(lobes-6)/4))
    budget=MAX_BLANK_VERTS-SHALLOW_BUDGET_REDUCTION*shallow*many
    return min(420,max(16,math.floor(budget/max(helix,outer))-5))

def effective_values(values):
    """Report simple effective controls for diagnostics; profile radii are
    additionally guarded by the actual sampled clearance contour in nodes."""
    p=dict(values)
    cap=segment_cap_values(p)
    peak=max(.1,p['Mean Radius']+p['Lobe Depth'])
    limit=min(360.,math.degrees(MAX_SCREW_SLOPE*p['Height']/peak),MAX_TURN_STEP*cap)
    p['Twist']=min(limit,max(-limit,p['Twist']))
    if p['Outer Sides']>0:
        sides=max(3,p['Outer Sides'])
        rb=p['Mean Radius']+p['Lobe Depth']+p['True Clearance']+p['Bottom Wall Thickness']
        r=max(rb,p['Middle Radius'],p['Tip Radius'])
        aspect=max(p['Aspect Ratio'],1/p['Aspect Ratio'])
        corner_factor=p['Corner Roundness']+(1-p['Corner Roundness'])/math.cos(math.pi/sides)
        bound=r*aspect*corner_factor
        limit=min(180.,math.degrees(MAX_SCREW_SLOPE*p['Height']/bound),MAX_TURN_STEP*cap)
        p['Outer Twist']=min(limit,max(-limit,p['Outer Twist']))
    else:
        p['Outer Twist']=0.
    return p

def segment_cap(f,p):
    m=f.op;L=p['Lobes']
    helix=m('MULTIPLY',f.choose(m('GREATER_THAN',p['Lobe Shape'],.5),120,96),L)
    sides=m('MAXIMUM',3,p['Outer Sides'])
    outer=f.choose(m('GREATER_THAN',p['Outer Sides'],0),m('MULTIPLY',32,sides),m('MAXIMUM',240,m('MULTIPLY',48,L)))
    ratio=m('DIVIDE',p['Lobe Depth'],p['Mean Radius'])
    shallow=f.clamp(m('DIVIDE',m('SUBTRACT',.15,ratio),.10),0,1)
    many=f.clamp(m('DIVIDE',m('SUBTRACT',L,6),4),0,1)
    adaptive=m('SUBTRACT',MAX_BLANK_VERTS,m('MULTIPLY',SHALLOW_BUDGET_REDUCTION,m('MULTIPLY',shallow,many)),'Extra budget guard for shallow crowded lobes')
    budget=m('SUBTRACT',m('FLOOR',m('DIVIDE',adaptive,m('MAXIMUM',helix,outer))),5,'Per-blank vertex budget')
    return f.clamp(budget,16,420)

def guarded_controls(f,raw):
    # This dict of socket fields is propagated to every operative subgroup
    # AND the synchronized preview; clamps do not mutate saved UI values.
    m=f.op;p={k:raw[k] for k,_,_,_,_ in SPECS+POLYGON+PREVIEW+SURFACE}
    cap=segment_cap(f,p)
    peak=m('MAXIMUM',.1,m('ADD',p['Mean Radius'],p['Lobe Depth']))
    slope=m('DEGREES',m('DIVIDE',m('MULTIPLY',MAX_SCREW_SLOPE,p['Height']),peak))
    lim=m('MINIMUM',360,m('MINIMUM',slope,m('MULTIPLY',MAX_TURN_STEP,cap)),'Safe effective screw twist')
    p['Twist']=f.clamp(p['Twist'],m('MULTIPLY',-1,lim),lim)
    sides=m('MAXIMUM',3,p['Outer Sides'])
    rb=m('ADD',m('ADD',peak,p['True Clearance']),p['Bottom Wall Thickness'])
    radius=m('MAXIMUM',rb,m('MAXIMUM',p['Middle Radius'],p['Tip Radius']))
    aspect=m('MAXIMUM',p['Aspect Ratio'],m('DIVIDE',1,p['Aspect Ratio']))
    beta=m('DIVIDE',math.pi,sides)
    corner=m('ADD',p['Corner Roundness'],m('DIVIDE',m('SUBTRACT',1,p['Corner Roundness']),m('COSINE',beta)))
    bound=m('MULTIPLY',m('MULTIPLY',radius,aspect),corner)
    outer_l=m('MINIMUM',180,m('MINIMUM',m('DEGREES',m('DIVIDE',m('MULTIPLY',MAX_SCREW_SLOPE,p['Height']),bound)),m('MULTIPLY',MAX_TURN_STEP,cap)))
    p['Outer Twist']=f.choose(m('GREATER_THAN',p['Outer Sides'],0),f.clamp(p['Outer Twist'],m('MULTIPLY',-1,outer_l),outer_l),0,'Safe effective outer twist')
    return p

def new_group(name,preview=False):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.use_fake_user=True
    g.interface.new_socket(name='Mesh',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add_socket(spec,panel=None):
        key,kind,val,mn,mx=spec
        kwargs={'name':key,'in_out':'INPUT','socket_type':kind}
        if panel is not None:kwargs['parent']=panel
        s=g.interface.new_socket(**kwargs)
        if kind!='NodeSocketBool':
            s.min_value=mn;s.max_value=mx
            if key in DISTANCES:s.subtype='DISTANCE'
        s.default_value=val
        if key in DESCRIPTIONS:s.description=DESCRIPTIONS[key]
    if preview:
        panel=g.interface.new_panel(name='Presets',default_closed=False)
        menu=g.interface.new_socket(name='Design Preset',in_out='INPUT',
                                    socket_type='NodeSocketMenu',parent=panel)
        menu.description=('Custom: your saved manual shape controls. Named recipes use fixed design '
                          'values while selected; fit, bidirectional and preview settings remain live.')
        spec_by_name={spec[0]:spec for spec in SPECS+POLYGON+PREVIEW+SURFACE}
        sections=[
            ('Outer Profile',['Height','Bottom Wall Thickness','Tip Radius','Middle Radius','Waist Position','Profile Curvature','Smooth Profile']),
            ('Polygon Shape',['Outer Sides','Aspect Ratio','Corner Roundness','Outer Rotation','Outer Twist']),
            ('Helical Shape',['Lobes','Lobe Depth','Mean Radius','Twist','Lobe Shape','Petal Stem Width','Petal Head Width','Lobe Sharpness','Lobe Asymmetry','Bidirectional Mode']),
            ('Fit & Clearance',['True Clearance','Entry Chamfer']),
            ('Surface Lab',[spec[0] for spec in SURFACE]),
            ('Preview & Export',['Assembled Preview','Assembly Position','Flip Core Preview','Print Spacing','Show Shell','Show Core','Clean Numerical Seams']),
        ]
        for title,keys in sections:
            panel=g.interface.new_panel(name=title,default_closed=False)
            for key in keys:add_socket(spec_by_name[key],panel)
        colours=g.interface.new_panel(name='Finish & Colour',default_closed=False)
        for key in ('Shell Material','Core Material'):
            socket=g.interface.new_socket(name=key,in_out='INPUT',socket_type='NodeSocketMaterial',parent=colours)
            socket.description='Material applied to the entire independent part.'
    else:
        for spec in SPECS+POLYGON+SURFACE:add_socket(spec)
    return g


class Graph:
    def __init__(self,g):
        self.g=g;self.ns=g.nodes;self.ls=g.links;self.levels={};self.counts=defaultdict(int)
    def make(self,kind,label='',deps=()):
        n=self.ns.new(kind);n.label=label
        level=max((self.levels.get(d.node.name,0)+1 for d in deps if hasattr(d,'node')),default=0)
        self.levels[n.name]=level;n.location=(level*210,-self.counts[level]*230);self.counts[level]+=1;n.width=180
        return n
    def put(self,n,key,v):
        if isinstance(v,(int,float,bool,tuple,list)):n.inputs[key].default_value=v
        else:self.ls.new(v,n.inputs[key])
    def op(self,operation,a,b=None,label=''):
        n=self.make('ShaderNodeMath',label,(a,b));n.operation=operation;self.put(n,0,a)
        if b is not None:self.put(n,1,b)
        return n.outputs[0]
    def clamp(self,a,lo,hi):return self.op('MAXIMUM',lo,self.op('MINIMUM',hi,a))
    def choose(self,f,yes,no,label=''):
        return self.op('ADD',self.op('MULTIPLY',f,yes),self.op('MULTIPLY',self.op('SUBTRACT',1,f),no),label)
    def xyz(self,x=0,y=0,z=0,label=''):
        n=self.make('ShaderNodeCombineXYZ',label,(x,y,z));self.put(n,'X',x);self.put(n,'Y',y);self.put(n,'Z',z);return n.outputs[0]
    def instance_group(self,group,p,label):
        n=self.make('GeometryNodeGroup',label,tuple(p));n.node_tree=group;n.width=250
        for s in n.inputs:
            src=p.get(s.name)
            if src is not None:self.ls.new(src,s)
        return n


def sampled_cavity_minimum(f,p):
    # Sample the SAME normal-offset cavity boundary used by the cutter at z=0.
    # This catches offset inflation at concave valleys, which can be much
    # greater than the nominal radial min (especially deep petals + high gap).
    m=f.op
    circ=f.make('GeometryNodeMeshCircle','Sample effective cavity waist');circ.fill_type='NONE'
    f.put(circ,'Vertices',m('MULTIPLY',192,p['Lobes']));f.put(circ,'Radius',1)
    theta,_=polar_position(f)
    classic=radial_offset(f,p,theta)
    px,py=petal_profile(f,p,theta,m('ADD',p['True Clearance'],.015))
    petal=m('SQRT',m('ADD',m('MULTIPLY',px,px),m('MULTIPLY',py,py)))
    n=f.make('GeometryNodeSwitch','Select sampled cavity branch');n.input_type='FLOAT'
    f.put(n,'Switch',m('GREATER_THAN',p['Lobe Shape'],.5));f.put(n,'False',classic);f.put(n,'True',petal)
    stats=f.make('GeometryNodeAttributeStatistic','Minimum radius of actual cavity')
    stats.data_type='FLOAT';stats.domain='POINT'
    f.put(stats,'Geometry',circ.outputs['Mesh']);f.put(stats,'Attribute',n.outputs[0])
    return stats.outputs['Min']

def profile_parameters(f,p):
    m=f.op
    mean_c=m('ADD',p['Mean Radius'],p['True Clearance'],'Mean cavity radius')
    rmin=m('SUBTRACT',mean_c,p['Lobe Depth'],'Nominal min cavity radius')
    rmax=m('ADD',mean_c,p['Lobe Depth'],'Nominal max cavity radius')
    rb=m('ADD',rmax,p['Bottom Wall Thickness'],'Bottom envelope radius')
    sampled=sampled_cavity_minimum(f,p)
    true_min=m('MAXIMUM',rmin,sampled,'Sampled cavity minimum')
    rm=m('MAXIMUM',p['Middle Radius'],m('ADD',true_min,MID_MIN_WALL),'Guarded waist radius')
    # Preserve the cone shape when possible, but don't let a shallow taper
    # erase most of the shell. At t=.70, solve R(t) >= actual cavity min+.2.
    # When the waist itself is above .70, the lower portion already meets it.
    w=waist(f,p)
    frac=profile_curve(f,m('DIVIDE',m('SUBTRACT',MIN_SHELL_FRACTION,w),m('SUBTRACT',1,w)),p)
    need=m('ADD',rm,m('DIVIDE',m('SUBTRACT',m('ADD',true_min,.20),rm),m('MAXIMUM',frac,.000001)))
    rt=m('MAXIMUM',p['Tip Radius'],need,'Guarded tip radius')
    actual_peak=m('ADD',rmax,f.choose(m('GREATER_THAN',p['Lobe Shape'],.5),.015,.008))
    def avoid_pinch(r):
        near=m('LESS_THAN',m('ABSOLUTE',m('SUBTRACT',r,actual_peak)),.03)
        return f.choose(near,m('ADD',actual_peak,.04),r)
    return mean_c,true_min,rmax,rb,avoid_pinch(rm),avoid_pinch(rt)


def profile_curve(f,x,p,lower=False):
    # For both halves, power shapes the radius measured from the waist.
    # This preserves smooth joins when Smooth Profile is enabled.
    m=f.op;x=f.clamp(x,0,1)
    if lower:x=m('SUBTRACT',1,x)
    eased=m('MULTIPLY',.5,m('SUBTRACT',1,m('COSINE',m('MULTIPLY',math.pi,x))))
    eased=f.choose(p['Smooth Profile'],eased,x)
    result=m('POWER',f.clamp(eased,0,1),p['Profile Curvature'])
    return m('SUBTRACT',1,result) if lower else result


def inverse_curve(f,y,p,lower=False):
    m=f.op;y=f.clamp(y,0,1)
    if lower:y=m('SUBTRACT',1,y)
    y=m('POWER',y,m('DIVIDE',1,p['Profile Curvature']))
    inv=m('DIVIDE',m('ARCCOSINE',f.clamp(m('SUBTRACT',1,m('MULTIPLY',2,y)),-1,1)),math.pi)
    x=f.choose(p['Smooth Profile'],inv,y,'Exact profile crossing')
    return m('SUBTRACT',1,x) if lower else x


def waist(f,p):
    return f.clamp(f.op('DIVIDE',p['Waist Position'],100),.15,.85)


def rad_envelope(f,t,rb,rm,rt,p):
    m=f.op;w=waist(f,p)
    left=profile_curve(f,m('DIVIDE',t,w),p,True)
    right=profile_curve(f,m('DIVIDE',m('SUBTRACT',t,w),m('SUBTRACT',1,w)),p)
    return m('ADD',m('ADD',rb,m('MULTIPLY',m('SUBTRACT',rm,rb),left)),m('MULTIPLY',m('SUBTRACT',rt,rm),right),'Outer radius at z')


def crossing(f,a,b,r,p,lower=False):
    m=f.op
    return inverse_curve(f,m('DIVIDE',m('SUBTRACT',r,a),m('SUBTRACT',b,a)),p,lower)


def polygon_segments(f,p):
    m=f.op
    motion=m('MAXIMUM',m('ABSOLUTE',p['Twist']),m('ABSOLUTE',p['Outer Twist']))
    desired=m('MAXIMUM',240,m('MAXIMUM',m('CEIL',m('MULTIPLY',1.1,motion)),m('CEIL',m('DIVIDE',p['Height'],.22))))
    return m('MINIMUM',desired,segment_cap(f,p),'Adaptive mesh density cap')


def closed_cylinder(f,p,vertices,extend,label):
    m=f.op; H=p['Height']; seg=polygon_segments(f,p)
    cyl=f.make('GeometryNodeMeshCylinder',label);cyl.fill_type='NGON'
    f.put(cyl,'Vertices',vertices)
    f.put(cyl,'Side Segments',m('ADD',seg,4) if extend else seg)
    f.put(cyl,'Fill Segments',1);f.put(cyl,'Radius',1)
    f.put(cyl,'Depth',m('MULTIPLY',H,m('ADD',1,m('DIVIDE',4,seg))) if extend else H)
    return cyl.outputs['Mesh']


def triangulate(f,geom,label):
    n=f.make('GeometryNodeTriangulate',label,(geom,))
    # Blender 4.x exposed this setting as an RNA property. Blender 5.2
    # exposes the same choice through a menu input socket instead.
    # Preserve the fixed diagonal on every operand for consistent clipping.
    quad_socket=n.inputs.get('Quad Method')
    if quad_socket is not None:
        # Menu enum identifiers in Blender 5.2 can use the display label.
        try:
            quad_socket.default_value='Fixed'
        except (TypeError, ValueError):
            quad_socket.default_value='FIXED'
    elif hasattr(n,'quad_method'):
        n.quad_method='FIXED'
    else:
        raise RuntimeError('Triangulate: neither Quad Method socket nor quad_method property exists in this Blender build.')
    f.put(n,'Mesh',geom);return n.outputs[0]


def set_coords(f,mesh,xyz,label):
    n=f.make('GeometryNodeSetPosition',label,(mesh,xyz))
    f.put(n,'Geometry',mesh);f.put(n,'Position',xyz);return n.outputs[0]


def polar_position(f):
    m=f.op
    pos=f.make('GeometryNodeInputPosition').outputs[0]
    sep=f.make('ShaderNodeSeparateXYZ',deps=(pos,));f.put(sep,0,pos)
    x,y,z=sep.outputs['X'],sep.outputs['Y'],sep.outputs['Z']
    return m('ARCTAN2',y,x,'Reference azimuth'),z


def carved_envelope_radius(f,p,theta,z,radius,poly,t,true_min):
    # Work in the final world azimuth (incl. polygon twist), then follow the
    # helical screw rotation in object coordinates. All patterns are periodic.
    m=f.op
    H=p['Height']
    envelope_angle=m('MULTIPLY',poly,m('RADIANS',m('ADD',p['Outer Rotation'],m('MULTIPLY',p['Outer Twist'],m('SUBTRACT',t,.5)))))
    angle=m('SUBTRACT',m('ADD',theta,envelope_angle),
            m('MULTIPLY',m('RADIANS',m('ADD',p['Twist'],p['Surface Twist'])),m('SUBTRACT',t,.5)))
    u=m('MULTIPLY',angle,p['Surface Repeats'])
    v=m('MULTIPLY',m('MULTIPLY',t,2*math.pi),p['Surface Rows'])
    def wave(a):
        return m('MULTIPLY',.5,m('ADD',1,m('COSINE',a)))
    rib=m('POWER',wave(u),2)
    waves=m('POWER',wave(m('ADD',u,m('MULTIPLY',.8,m('SINE',v)))),2)
    facets=m('ABSOLUTE',m('SUBTRACT',m('MULTIPLY',2,m('FRACT',m('DIVIDE',u,2*math.pi))),1))
    diamond=m('POWER',m('MAXIMUM',wave(m('ADD',u,v)),wave(m('SUBTRACT',u,v))),4)
    scales=m('POWER',wave(m('ADD',v,m('MULTIPLY',1.25,m('COSINE',u)))),4)
    # Continuous periodic surface: noise sampled in rolled cylindrical space.
    coord=f.xyz(m('MULTIPLY',m('COSINE',angle),m('DIVIDE',p['Surface Repeats'],6.28)),
                m('MULTIPLY',m('SINE',angle),m('DIVIDE',p['Surface Repeats'],6.28)),
                m('MULTIPLY',t,p['Surface Rows']))
    noise=f.make('ShaderNodeTexNoise','Hammered relief',(coord,));noise.noise_dimensions='3D'
    f.put(noise,'Vector',coord);f.put(noise,'Scale',1.0);f.put(noise,'Detail',1.5)
    switch=f.make('GeometryNodeIndexSwitch','Surface relief pattern')
    switch.data_type='FLOAT'
    for _ in range(len(SURFACE_STYLES)-len(switch.index_switch_items)):switch.index_switch_items.new()
    f.put(switch,'Index',p['Surface Style'])
    for i,pattern in enumerate((0.,rib,waves,facets,diamond,scales,noise.outputs['Fac'])):
        f.put(switch,str(i),pattern)
    fade=f.clamp(m('DIVIDE',m('SUBTRACT',m('MULTIPLY',.5,H),m('ABSOLUTE',z)),2.),0.,1.)
    depth=m('MINIMUM',p['Surface Depth'],m('MINIMUM',m('MULTIPLY',.12,radius),
                    m('MULTIPLY',.25,p['Bottom Wall Thickness'])))
    # Shell: keep at least part of the guarded waist margin where possible.
    # Core: no such restriction; it is independently switched at master.
    shell_margin=m('MAXIMUM',0.,m('SUBTRACT',m('SUBTRACT',radius,true_min),.6))
    depth=f.choose(p['Texture Shell'],m('MINIMUM',depth,shell_margin),depth)
    cut=m('MULTIPLY',m('MULTIPLY',depth,fade),switch.outputs[0])
    return m('SUBTRACT',radius,cut,'Exterior-only recessed surface')


def polygon_body_group(extend=False):
    g=new_group('V6.0 — Outer Envelope'+(' Extended' if extend else ''));f=Graph(g);m=f.op;p=f.make('NodeGroupInput','Polygon parameters').outputs
    H=p['Height']; _,true_min,_,rb,rm,rt=profile_parameters(f,p)
    sides=m('MAXIMUM',p['Outer Sides'],3);poly=m('GREATER_THAN',p['Outer Sides'],0)
    # Every sharp corner is sampled at a vertex when the polygon is unrounded.
    vertices=f.choose(poly,m('MULTIPLY',32,sides),m('MAXIMUM',240,m('MULTIPLY',48,p['Lobes'])))
    mesh=closed_cylinder(f,p,vertices,extend,'Closed envelope blank')
    theta,z=polar_position(f);t=m('ADD',m('DIVIDE',z,H),.5)
    E=rad_envelope(f,t,rb,rm,rt,p)
    beta=m('DIVIDE',math.pi,sides);period=m('MULTIPLY',2,beta)
    sector=m('DIVIDE',theta,period)
    alpha=m('ABSOLUTE',m('SUBTRACT',theta,m('MULTIPLY',m('ROUND',sector),period)),label='Angle from nearest face normal')
    alpha=f.clamp(alpha,0,beta)
    rounding=p['Corner Roundness']
    # Exact circular fillet: offset a smaller regular polygon by a disk.
    # E stays the apothem (radius to face), regardless of corner rounding.
    center=m('DIVIDE',m('SUBTRACT',1,rounding),m('COSINE',beta))
    threshold=m('ARCTAN2',m('MULTIPLY',m('SUBTRACT',1,rounding),m('TANGENT',beta)),1)
    diff=m('SUBTRACT',beta,alpha)
    perp=m('MULTIPLY',center,m('SINE',diff))
    disc=m('MAXIMUM',0,m('SUBTRACT',m('MULTIPLY',rounding,rounding),m('MULTIPLY',perp,perp)))
    arc=m('ADD',m('MULTIPLY',center,m('COSINE',diff)),m('SQRT',disc))
    flat=m('DIVIDE',1,m('COSINE',alpha))
    ratio=f.choose(m('GREATER_THAN',alpha,threshold),arc,flat,'Rounded polygon radial ratio')
    radius=m('MULTIPLY',E,f.choose(poly,ratio,1))
    radius=carved_envelope_radius(f,p,theta,z,radius,poly,t,true_min)
    # Stretch without reducing the guaranteed minimum inradius.
    aspect=f.choose(poly,p['Aspect Ratio'],1)
    sx=m('MAXIMUM',1,aspect);sy=m('MAXIMUM',1,m('DIVIDE',1,aspect))
    x=m('MULTIPLY',sx,m('MULTIPLY',m('COSINE',theta),radius))
    y=m('MULTIPLY',sy,m('MULTIPLY',m('SINE',theta),radius))
    # Rotate about its own axis AFTER stretching; twist is independent of core.
    angle=m('MULTIPLY',poly,m('RADIANS',m('ADD',p['Outer Rotation'],m('MULTIPLY',p['Outer Twist'],m('SUBTRACT',t,.5)))))
    cc=m('COSINE',angle);ss=m('SINE',angle)
    xyz=f.xyz(m('SUBTRACT',m('MULTIPLY',x,cc),m('MULTIPLY',y,ss)),m('ADD',m('MULTIPLY',x,ss),m('MULTIPLY',y,cc)),z)
    geom=triangulate(f,set_coords(f,mesh,xyz,'Polygon envelope coordinates'),'Triangulated closed envelope')
    out=f.make('NodeGroupOutput',deps=(geom,));f.put(out,'Mesh',geom);return g


def section(f,p,theta):
    # Analytic parametric profile and its derivatives with respect to the
    # reference azimuth. Same math drives both core and cutter.
    m=f.op;L=p['Lobes'];A=p['Lobe Depth'];sharp=p['Lobe Sharpness']
    phi0=m('MULTIPLY',L,theta);co=m('COSINE',phi0);si=m('SINE',phi0)
    u=f.clamp(m('MULTIPLY',.5,m('ADD',1,co)),0,1)
    r=m('ADD',m('SUBTRACT',p['Mean Radius'],A),m('MULTIPLY',m('MULTIPLY',2,A),m('POWER',u,sharp)))
    dr=m('MULTIPLY',m('MULTIPLY',m('MULTIPLY',-1,A),L),m('MULTIPLY',sharp,m('MULTIPLY',si,m('POWER',m('MAXIMUM',u,1e-8),m('SUBTRACT',sharp,1)))))
    # Full rotational AND mirror symmetry is needed for all entry
    # registrations (not just one alternating pair). In V5.3.1 Diamond Twist
    # alternated mirrored skew on adjacent lobes: only every second lobe
    # registration matched. Keep the saved requested asymmetry, but use it
    # only in explicitly directional mode. Core and offset normal share
    # this same law. Petal geometry already has both symmetries.
    a=m('MULTIPLY',m('MULTIPLY',.7,p['Lobe Asymmetry']),
        m('SUBTRACT',1,p['Bidirectional Mode']))
    warp=m('MULTIPLY',a,m('ADD',1,co))
    dphi=m('SUBTRACT',1,m('MULTIPLY',a,si))
    angle=m('ADD',theta,m('DIVIDE',warp,L))
    return r,dr,angle,dphi


def normal_offset_ribbon(f,p):
    # Exact differential normal of P(theta,z) = Rz(k*z) * P0(theta).
    # At z=0, in its radial/tangential basis, P_theta x P_z is
    # (r*phi', -r', k*r*r'). Offset each sample along that 3D normal,
    # then undo the offset's axial screw rotation to recover its section.
    # A thin open ribbon is ONLY a raycast target, never a Boolean operand.
    # Outermost radial hits discard folded loops at concave valleys.
    m=f.op;L=p['Lobes']
    cyl=f.make('GeometryNodeMeshCylinder','Dense normal-offset section');cyl.fill_type='NONE'
    f.put(cyl,'Vertices',m('MULTIPLY',192,L));f.put(cyl,'Side Segments',1);f.put(cyl,'Radius',1);f.put(cyl,'Depth',2)
    theta,z=polar_position(f);r,dr,angle,dphi=section(f,p,theta)
    k=m('DIVIDE',m('RADIANS',p['Twist']),p['Height'])
    nr=m('MULTIPLY',r,dphi);nt=m('MULTIPLY',-1,dr);nz=m('MULTIPLY',k,m('MULTIPLY',r,dr))
    nlen=m('SQRT',m('ADD',m('ADD',m('MULTIPLY',nr,nr),m('MULTIPLY',nt,nt)),m('MULTIPLY',nz,nz)))
    dist=m('ADD',p['True Clearance'],.008,'Mesh discretization allowance')
    scale=m('DIVIDE',dist,nlen)
    qr=m('ADD',r,m('MULTIPLY',scale,nr));qt=m('MULTIPLY',scale,nt)
    ang=m('SUBTRACT',angle,m('MULTIPLY',k,m('MULTIPLY',scale,nz)))
    co=m('COSINE',ang);si=m('SINE',ang)
    xyz=f.xyz(m('SUBTRACT',m('MULTIPLY',qr,co),m('MULTIPLY',qt,si)),m('ADD',m('MULTIPLY',qr,si),m('MULTIPLY',qt,co)),z)
    return set_coords(f,cyl.outputs['Mesh'],xyz,'Normal offset, back to reference plane')


def radial_offset(f,p,theta):
    m=f.op
    ribbon=normal_offset_ribbon(f,p)
    far=m('ADD',m('ADD',p['Mean Radius'],p['Lobe Depth']),m('ADD',p['True Clearance'],3))
    co=m('COSINE',theta);si=m('SINE',theta)
    start=f.xyz(m('MULTIPLY',far,co),m('MULTIPLY',far,si),0)
    direction=f.xyz(m('MULTIPLY',-1,co),m('MULTIPLY',-1,si),0)
    ray=f.make('GeometryNodeRaycast','Outermost offset boundary',(ribbon,start,direction));ray.data_type='FLOAT'
    f.put(ray,'Target Geometry',ribbon);f.put(ray,'Source Position',start);f.put(ray,'Ray Direction',direction);f.put(ray,'Ray Length',m('MULTIPLY',2,far))
    hit_radius=m('SUBTRACT',far,ray.outputs['Hit Distance'])
    fallback=m('ADD',m('ADD',p['Mean Radius'],p['Lobe Depth']),m('ADD',p['True Clearance'],.008))
    return f.choose(ray.outputs['Is Hit'],hit_radius,fallback,'Closed offset cutter radius')


def end_relief(f,p,z):
    m=f.op
    distance=m('SUBTRACT',m('MULTIPLY',.5,p['Height']),m('ABSOLUTE',z))
    return f.clamp(m('SUBTRACT',p['Entry Chamfer'],distance),0,p['Entry Chamfer'])


def classic_helix_group(cutter=False):
    g=new_group('V6.0 — Normal Clearance Cutter' if cutter else 'V6.0 — Helical Core Blank');f=Graph(g);m=f.op;p=f.make('NodeGroupInput','Helical parameters').outputs
    H=p['Height'];L=p['Lobes']
    mesh=closed_cylinder(f,p,m('MULTIPLY',96 if cutter else 72,L),cutter,'Closed helix blank')
    theta,z=polar_position(f);relief=end_relief(f,p,z)
    k=m('DIVIDE',m('RADIANS',p['Twist']),H)
    if cutter:
        rad=m('ADD',radial_offset(f,p,theta),relief,'Open up cavity at entry')
        angle=theta
    else:
        rad,_,angle,_=section(f,p,theta)
        rad=m('MAXIMUM',.1,m('SUBTRACT',rad,relief),'Narrow core entry lip')
    angle=m('ADD',angle,m('MULTIPLY',k,z))
    xyz=f.xyz(m('MULTIPLY',m('COSINE',angle),rad),m('MULTIPLY',m('SINE',angle),rad),z)
    geom=triangulate(f,set_coords(f,mesh,xyz,'Screw-invariant helical coordinates'),'Triangulated closed helix')
    out=f.make('NodeGroupOutput',deps=(geom,));f.put(out,'Mesh',geom);return g


def petal_section(f,p,theta):
    # The radial function is deliberately independent of Classic Sharpness.
    # An angular warp with negative derivative at the shoulder creates
    # a real bulb/stem undercut without changing the screw law.
    m=f.op;L=p['Lobes'];A=p['Lobe Depth']
    phi=m('MULTIPLY',L,theta);co=m('COSINE',phi);si=m('SINE',phi)
    u=f.clamp(m('MULTIPLY',.5,m('ADD',1,co)),0,1)
    r=m('ADD',m('SUBTRACT',p['Mean Radius'],A),m('MULTIPLY',m('MULTIPLY',2,A),u))
    dr=m('MULTIPLY',m('MULTIPLY',-1,m('MULTIPLY',A,L)),si)
    h=m('ADD',1.4,m('MULTIPLY',1.6,p['Petal Head Width']))
    n=m('SUBTRACT',2.4,m('MULTIPLY',.65,p['Petal Stem Width']))
    # With many shallow lobes relative to the radius, reduce the warp.
    # Helps avoid too-small curvature radii and overcrowding.
    strength=f.clamp(m('DIVIDE',m('MULTIPLY',4,A),p['Mean Radius']),0,1)
    h=m('MULTIPLY',h,strength);n=m('MULTIPLY',n,strength)
    q=m('SUBTRACT',m('MULTIPLY',h,m('POWER',u,5)),m('MULTIPLY',n,m('SUBTRACT',1,u)))
    angle=m('ADD',theta,m('DIVIDE',m('MULTIPLY',si,q),L))
    du=m('ADD',m('MULTIPLY',m('MULTIPLY',5,h),m('POWER',u,4)),n)
    dphi=m('SUBTRACT',m('ADD',1,m('MULTIPLY',co,q)),m('MULTIPLY',m('MULTIPLY',.5,m('MULTIPLY',si,si)),du))
    return r,dr,angle,dphi

def petal_ribbon(f,p,dist):
    # Analytic normal offset of the infinite screw surface, mapped back to z=0.
    m=f.op;L=p['Lobes']
    cyl=f.make('GeometryNodeMeshCylinder','Dense petal normal ribbon');cyl.fill_type='NONE'
    f.put(cyl,'Vertices',m('MULTIPLY',256,L));f.put(cyl,'Side Segments',1);f.put(cyl,'Radius',1);f.put(cyl,'Depth',2)
    theta,z=polar_position(f);r,dr,angle,dphi=petal_section(f,p,theta)
    k=m('DIVIDE',m('RADIANS',p['Twist']),p['Height'])
    nr=m('MULTIPLY',r,dphi);nt=m('MULTIPLY',-1,dr);nz=m('MULTIPLY',k,m('MULTIPLY',r,dr))
    nlen=m('SQRT',m('ADD',m('ADD',m('MULTIPLY',nr,nr),m('MULTIPLY',nt,nt)),m('MULTIPLY',nz,nz)))
    scale=m('DIVIDE',dist,nlen)
    qr=m('ADD',r,m('MULTIPLY',scale,nr));qt=m('MULTIPLY',scale,nt)
    ang=m('SUBTRACT',angle,m('MULTIPLY',k,m('MULTIPLY',scale,nz)))
    co=m('COSINE',ang);si=m('SINE',ang)
    xyz=f.xyz(m('SUBTRACT',m('MULTIPLY',qr,co),m('MULTIPLY',qt,si)),m('ADD',m('MULTIPLY',qr,si),m('MULTIPLY',qt,co)),z)
    return set_coords(f,cyl.outputs['Mesh'],xyz,'Petal ribbon in reference plane')

def petal_profile(f,p,theta,dist):
    # Reconstruct each half petal as an x-monotone boundary in local
    # Cartesian coordinates. This retains a wider head above a narrow stem.
    # Outermost hits remove folded loops of the offset at concave shoulders.
    m=f.op;L=p['Lobes']
    beta=m('DIVIDE',math.pi,L);period=m('MULTIPLY',2,beta)
    sector=m('ROUND',m('DIVIDE',theta,period))
    center=m('MULTIPLY',sector,period)
    theta_local=m('SUBTRACT',theta,center)
    abs_loc=f.clamp(m('DIVIDE',m('ABSOLUTE',theta_local),beta),0,1)
    side=m('SIGN',theta_local)
    ribbon=petal_ribbon(f,p,dist)
    xmax=m('ADD',m('ADD',p['Mean Radius'],p['Lobe Depth']),dist)
    far=m('ADD',xmax,3)
    # The seam on the angular bisector is shared exactly between adjacent petals.
    bis=m('ADD',center,m('MULTIPLY',side,beta))
    cb=m('COSINE',bis);sb=m('SINE',bis)
    start=f.xyz(m('MULTIPLY',far,cb),m('MULTIPLY',far,sb),0)
    direction=f.xyz(m('MULTIPLY',-1,cb),m('MULTIPLY',-1,sb),0)
    ray=f.make('GeometryNodeRaycast','Petal valley outer hit',(ribbon,start,direction));ray.data_type='FLOAT'
    f.put(ray,'Target Geometry',ribbon);f.put(ray,'Source Position',start);f.put(ray,'Ray Direction',direction);f.put(ray,'Ray Length',m('MULTIPLY',2,far))
    r_seam=f.choose(ray.outputs['Is Hit'],m('SUBTRACT',far,ray.outputs['Hit Distance']),m('ADD',m('SUBTRACT',p['Mean Radius'],p['Lobe Depth']),dist))
    x0=m('MULTIPLY',r_seam,m('MAXIMUM',0,m('COSINE',beta)))
    y0=m('MULTIPLY',r_seam,m('SINE',beta))
    # Cosine spacing concentrates vertices at rounded tip and central valley.
    t=m('MULTIPLY',.5,m('ADD',1,m('COSINE',m('MULTIPLY',math.pi,abs_loc))))
    x=m('ADD',x0,m('MULTIPLY',m('SUBTRACT',xmax,x0),t))
    cc=m('COSINE',center);ss=m('SINE',center)
    # Cast toward the petal axis from the wedge boundary (or far for 2 petals).
    cosb=m('MAXIMUM',.000001,m('COSINE',beta));tanb=m('DIVIDE',m('SINE',beta),cosb)
    ystart=m('MINIMUM',far,m('ADD',m('MULTIPLY',x,tanb),.0005))
    ystart=f.choose(m('LESS_THAN',L,2.5),far,ystart)
    sy=m('MULTIPLY',side,ystart)
    start=f.xyz(m('SUBTRACT',m('MULTIPLY',cc,x),m('MULTIPLY',ss,sy)),m('ADD',m('MULTIPLY',ss,x),m('MULTIPLY',cc,sy)),0)
    direction=f.xyz(m('MULTIPLY',ss,side),m('MULTIPLY',m('MULTIPLY',-1,cc),side),0)
    cast=f.make('GeometryNodeRaycast','Retain the head and stem envelope',(ribbon,start,direction));cast.data_type='FLOAT'
    f.put(cast,'Target Geometry',ribbon);f.put(cast,'Source Position',start);f.put(cast,'Ray Direction',direction);f.put(cast,'Ray Length',m('ADD',ystart,.005))
    yy=f.choose(cast.outputs['Is Hit'],m('MAXIMUM',0,m('SUBTRACT',ystart,cast.outputs['Hit Distance'])),0)
    # Exact coordinates at the shared sector seam and axis; these are
    # important because raycast at a tangent can otherwise miss numerically.
    at_seam=m('GREATER_THAN',abs_loc,.999999)
    at_tip=m('LESS_THAN',abs_loc,.000001)
    yy=f.choose(at_tip,0,f.choose(at_seam,y0,yy))
    yy=m('MULTIPLY',yy,side)
    return m('SUBTRACT',m('MULTIPLY',cc,x),m('MULTIPLY',ss,yy)),m('ADD',m('MULTIPLY',ss,x),m('MULTIPLY',cc,yy))

def petal_helix_group(cutter=False):
    g=new_group('V6.0 — Petal Clearance Cutter' if cutter else 'V6.0 — Petal Core Blank');f=Graph(g);m=f.op;p=f.make('NodeGroupInput','Petal parameters').outputs
    H=p['Height'];L=p['Lobes']
    mesh=closed_cylinder(f,p,m('MULTIPLY',120,L),cutter,'Closed petal helix')
    theta,z=polar_position(f)
    if cutter:
        dist=m('ADD',p['True Clearance'],.015,'Petal sampling allowance')
        x,y=petal_profile(f,p,theta,dist)
        xe,ye=petal_profile(f,p,theta,m('ADD',dist,p['Entry Chamfer']))
        # Flare only the cavity lip. Do not erode the narrow petal stems.
        blend=f.clamp(m('DIVIDE',end_relief(f,p,z),m('MAXIMUM',p['Entry Chamfer'],.000001)),0,1)
        x=m('ADD',x,m('MULTIPLY',blend,m('SUBTRACT',xe,x)))
        y=m('ADD',y,m('MULTIPLY',blend,m('SUBTRACT',ye,y)))
    else:
        x,y=petal_profile(f,p,theta,0.)
    # Same screw law and orientation as the Classic V4 branch.
    angle=m('MULTIPLY',m('DIVIDE',m('RADIANS',p['Twist']),H),z)
    co=m('COSINE',angle);si=m('SINE',angle)
    xyz=f.xyz(m('SUBTRACT',m('MULTIPLY',co,x),m('MULTIPLY',si,y)),m('ADD',m('MULTIPLY',si,x),m('MULTIPLY',co,y)),z)
    geom=triangulate(f,set_coords(f,mesh,xyz,'Screw-invariant petal coordinates'),'Triangulated closed petal helix')
    out=f.make('NodeGroupOutput',deps=(geom,));f.put(out,'Mesh',geom);return g

def polygon_helix_group(cutter=False):
    classic=classic_helix_group(cutter);petal=petal_helix_group(cutter)
    g=new_group('V6.0 — Lobe Shape Cutter' if cutter else 'V6.0 — Lobe Shape Core');f=Graph(g);p=f.make('NodeGroupInput','Lobe shape controls').outputs
    a=f.instance_group(classic,p,'Classic V4 profile').outputs['Mesh']
    b=f.instance_group(petal,p,'Rounded petal profile').outputs['Mesh']
    n=f.make('GeometryNodeSwitch','Choose lobe geometry',(a,b));n.input_type='GEOMETRY'
    f.put(n,'Switch',f.op('GREATER_THAN',p['Lobe Shape'],.5));f.put(n,'False',a);f.put(n,'True',b)
    out=f.make('NodeGroupOutput',deps=(n.outputs[0],));f.put(out,'Mesh',n.outputs[0]);return g


def largest_component(f,geom):
    # Keep one physically connected piece. Tiny disconnected slivers can be
    # created by extreme combinations of taper, angle and polygon corners.
    m=f.op
    island=f.make('GeometryNodeInputMeshIsland','Connected islands')
    accum=f.make('GeometryNodeAccumulateField','Vertex count per island',(island.outputs['Island Index'],))
    accum.data_type='INT';accum.domain='POINT'
    f.put(accum,'Value',1);f.put(accum,'Group ID',island.outputs['Island Index'])
    count=accum.outputs['Total']
    stats=f.make('GeometryNodeAttributeStatistic','Largest island',(geom,count));stats.data_type='FLOAT';stats.domain='POINT'
    f.put(stats,'Geometry',geom);f.put(stats,'Attribute',count)
    smaller=m('LESS_THAN',count,stats.outputs['Max'])
    delete=f.make('GeometryNodeDeleteGeometry','Remove disconnected slivers',(geom,smaller));delete.domain='POINT'
    f.put(delete,'Geometry',geom);f.put(delete,'Selection',smaller)
    return delete.outputs[0]


def polygon_part_group(outer,helix,part):
    g=new_group('V6.0 — '+part);f=Graph(g);p=f.make('NodeGroupInput','Shared parameters').outputs
    a=f.instance_group(outer,p,'Closed envelope').outputs['Mesh']
    b=f.instance_group(helix,p,'Closed helix').outputs['Mesh']
    n=f.make('GeometryNodeMeshBoolean','Exact solid clipping',(a,b));n.operation='DIFFERENCE' if part=='Shell' else 'INTERSECT';n.solver='EXACT'
    if part=='Shell':
        f.put(n,'Mesh 1',a);f.put(n,'Mesh 2',b)
    else:
        f.ls.new(a,n.inputs['Mesh']);f.ls.new(b,n.inputs['Mesh'])
    geom=largest_component(f,n.outputs['Mesh'])
    out=f.make('NodeGroupOutput',deps=(geom,));f.put(out,'Mesh',geom);return g

def master_group(poly_core,poly_shell):
    g=new_group('Passthrough Studio V6.0',preview=True);f=Graph(g);m=f.op;raw=f.make('NodeGroupInput','Requested controls').outputs
    p=guarded_controls(f,design_controls(f,raw))
    core_p=dict(p);shell_p=dict(p)
    core_p['Surface Depth']=m('MULTIPLY',p['Surface Depth'],p['Texture Core'])
    shell_p['Surface Depth']=m('MULTIPLY',p['Surface Depth'],p['Texture Shell'])
    core_p['Texture Shell']=m('MULTIPLY',p['Texture Shell'],0.)
    ps=f.instance_group(poly_shell,shell_p,'Normal-fit shell')
    pc=f.instance_group(poly_core,core_p,'Normal-fit clipped core')
    core_geom=pc.outputs['Mesh'];shell_geom=ps.outputs['Mesh']
    # Optional post-clipping numerical cleanup. Never merge across pieces.
    # This is deliberately OFF by default: every existing recipe and the
    # standard mesh fit tests use exactly the original V5.3.2 result.
    def clean_seams(mesh,label):
        merge=f.make('GeometryNodeMergeByDistance','Numerical seams — '+label,(mesh,))
        f.put(merge,'Geometry',mesh)
        f.put(merge,'Distance',SEAM_EPS*.1)
        n=f.make('GeometryNodeSwitch','Optional seam cleanup — '+label,(mesh,merge.outputs['Geometry']))
        n.input_type='GEOMETRY'
        f.put(n,'Switch',p['Clean Numerical Seams'])
        f.put(n,'False',mesh);f.put(n,'True',merge.outputs['Geometry'])
        return n.outputs[0]
    core_geom=clean_seams(core_geom,'Core')
    shell_geom=clean_seams(shell_geom,'Shell')
    def colour(geom,key):
        n=f.make('GeometryNodeSetMaterial',key,(geom,))
        f.put(n,'Geometry',geom);f.put(n,'Material',raw[key]);return n.outputs[0]
    core_geom=colour(core_geom,'Core Material')
    shell_geom=colour(shell_geom,'Shell Material')
    # Use actual bounding boxes, not an oversized estimate: the two parts
    # are separated by exactly Print Spacing along X in print mode.
    def bound_x(geom,which,label):
        bb=f.make('GeometryNodeBoundBox',label,(geom,));f.put(bb,'Geometry',geom)
        sep=f.make('ShaderNodeSeparateXYZ',deps=(bb.outputs[which],));f.put(sep,0,bb.outputs[which])
        return sep.outputs['X']
    shell_max=bound_x(shell_geom,'Max','Shell bounds')
    core_min=bound_x(core_geom,'Min','Core bounds')
    dist=m('ADD',m('SUBTRACT',shell_max,core_min),p['Print Spacing'],'Exact print spacing')
    preview=p['Assembled Preview']
    dx=m('MULTIPLY',dist,m('SUBTRACT',1,preview),'Print layout / assembled preview')
    travel=m('MULTIPLY',preview,m('DIVIDE',p['Assembly Position'],100),'Screw travel factor')
    dz=m('MULTIPLY',p['Height'],travel,'Axial displacement')
    turn=m('MULTIPLY',m('RADIANS',p['Twist']),travel,'Synchronized rotation')
    xform=f.make('GeometryNodeTransform','Animate / position core',(core_geom,dx,dz,turn))
    f.put(xform,'Geometry',core_geom);f.put(xform,'Translation',f.xyz(x=dx,z=dz))
    flip=m('MULTIPLY',math.pi,m('MULTIPLY',preview,p['Flip Core Preview']))
    f.put(xform,'Rotation',f.xyz(x=flip,z=turn))
    def shown(geom,flag,label):
        n=f.make('GeometryNodeSwitch',label,(geom,flag));n.input_type='GEOMETRY'
        f.put(n,'Switch',flag);f.put(n,'True',geom);return n.outputs[0]
    c=shown(xform.outputs[0],p['Show Core'],'Show core')
    sh=shown(shell_geom,p['Show Shell'],'Show shell')
    join=f.make('GeometryNodeJoinGeometry','Two components',(c,sh));f.ls.new(c,join.inputs['Geometry']);f.ls.new(sh,join.inputs['Geometry'])
    out=f.make('NodeGroupOutput','Printable geometry',(join.outputs[0],));f.put(out,'Mesh',join.outputs[0]);return g


def install():
    original=bpy.context.view_layer.objects.active
    body=polygon_body_group();body_ext=polygon_body_group(True)
    blank=polygon_helix_group();cutter=polygon_helix_group(True)
    poly_shell=polygon_part_group(body,cutter,'Shell')
    poly_core=polygon_part_group(body_ext,blank,'Core')
    master=master_group(poly_core,poly_shell)
    mesh=bpy.data.meshes.new('Passthrough Studio V6.0 Base');mesh.from_pydata([(0,0,0)],[],[]);mesh.update()
    obj=bpy.data.objects.new('Passthrough Studio V6.0',mesh);bpy.context.collection.objects.link(obj)
    mod=obj.modifiers.new('Passthrough Studio V6.0','NODES');mod.node_group=master
    # Colours are independent material sockets, not geometry-driving values.
    from . import finishes, compat
    sockets={item.name:item.identifier for item in master.interface.items_tree
             if item.item_type=='SOCKET' and item.in_out=='INPUT'}
    for key,mat in finishes.make_pair():
        compat.set_input_value(mod,sockets[key],mat)
    if original and 'passthrough' in original.name.lower():original.hide_set(True)
    for ob in bpy.context.selected_objects:ob.select_set(False)
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    print('Passthrough Studio V6.0 added as a new independent object. Edit controls in Modifier Properties. Turn OFF Assembled Preview before exporting.')
    return obj,poly_core,poly_shell,master

if __name__=='__main__':install()
