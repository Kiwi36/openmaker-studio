"""Installable Blender add-on interface for Passthrough Studio V6.0.3."""
bl_info = {
    "name": "Passthrough Studio",
    "author": "Passthrough Studio",
    "version": (6, 0, 3),
    "blender": (4, 3, 0),
    "location": "View3D > Sidebar (N) > Passthrough | Modifier Properties | Add > Mesh",
    "description": "Create parametric, two-piece helical passthrough designs for 3D printing",
    "category": "Add Mesh",
}

import bpy
from bpy.props import EnumProperty, IntProperty
from . import generator, compat, base_shapes, finishes, validation
import bpy.utils.previews
from pathlib import Path
_palette_icons = None

def active_generator(context):
    """Find a V5.3-compatible modifier on the active object, even after rename."""
    obj = context.active_object
    if obj is None or obj.type != 'MESH':
        return None, None, {}
    for mod in obj.modifiers:
        if mod.type != 'NODES' or not mod.node_group:
            continue
        sockets = {item.name: item.identifier for item in mod.node_group.interface.items_tree
                   if item.item_type == 'SOCKET' and item.in_out == 'INPUT'}
        if not {'Design Preset','True Clearance','Assembled Preview','Lobe Shape'} <= sockets.keys():
            continue
        selector = next((node for node in mod.node_group.nodes
                         if node.bl_idname == 'GeometryNodeMenuSwitch'
                         and all(node.inputs.get(name) is not None
                                 for name in generator.PRESET_NAMES)), None)
        if selector:
            return obj, mod, sockets
    return None, None, {}

def preset_ids(mod):
    selector = next(node for node in mod.node_group.nodes
                    if node.bl_idname == 'GeometryNodeMenuSwitch'
                    and all(node.inputs.get(name) is not None for name in generator.PRESET_NAMES))
    return {name: int(selector.inputs[name].identifier.split('_')[-1])
            for name in (*generator.PRESET_NAMES, *sorted(generator.RETIRED_PRESETS))
            if selector.inputs.get(name) is not None}

def current_preset(mod, sockets):
    try:
        return compat.read_menu(mod, sockets['Design Preset'], preset_ids(mod))
    except (AttributeError, TypeError, ValueError, RuntimeError):
        # Keep the panel usable even if an input is temporarily unavailable.
        return None

def redraw(context):
    for win in context.window_manager.windows:
        if win.screen:
            for area in win.screen.areas:
                if area.type in {'VIEW_3D','PROPERTIES'}:
                    area.tag_redraw()

class PASSTHROUGH_OT_create(bpy.types.Operator):
    bl_idname = 'mesh.passthrough_studio_create'
    bl_label = 'Create Passthrough Generator'
    bl_description = 'Add a new independent V6.0 generator with Geometry Nodes; preserve existing objects'
    bl_options = {'REGISTER','UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and context.collection is not None

    def execute(self, context):
        try:
            obj, *_ = generator.install()
            obj.update_tag()
            if context.area and context.area.type == 'VIEW_3D':
                shading=context.area.spaces.active.shading
                if shading.type == 'SOLID':shading.color_type='MATERIAL'
            self.report({'INFO'}, 'Generator created. Edit it in the Passthrough sidebar or Modifiers.')
            redraw(context)
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'}, f'Creation failed: {exc}')
            return {'CANCELLED'}

PRESET_ITEMS = tuple((name, name, 'Use saved manual values' if name == 'Custom'
                      else 'Apply this design while keeping fit and preview settings editable')
                     for name in generator.PRESET_NAMES)

class PASSTHROUGH_OT_select_preset(bpy.types.Operator):
    bl_idname = 'object.passthrough_studio_select_preset'
    bl_label = 'Choose Design Preset'
    bl_description = 'Choose a design without overwriting your manual settings'
    bl_options = {'REGISTER','UNDO'}
    bl_property = 'preset'
    preset: EnumProperty(name='Design Preset', items=PRESET_ITEMS, default='Custom')

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and active_generator(context)[1] is not None

    def invoke(self, context, event):
        context.window_manager.invoke_search_popup(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        obj, mod, sockets = active_generator(context)
        if mod is None:
            self.report({'ERROR'}, 'Select a Passthrough Studio V6.0 generator.')
            return {'CANCELLED'}
        try:
            compat.set_menu(mod, sockets['Design Preset'], self.preset, preset_ids(mod))
            obj.update_tag()
            redraw(context)
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'}, f'Preset selection failed: {exc}')
            return {'CANCELLED'}

class PASSTHROUGH_OT_make_custom(bpy.types.Operator):
    bl_idname = 'object.passthrough_studio_make_custom'
    bl_label = 'Copy Preset to Custom'
    bl_description = 'Copy the current named recipe into the manual design sliders, replacing their previous values; keep clearance and preview settings'
    bl_options = {'REGISTER','UNDO'}

    @classmethod
    def poll(cls, context):
        if context.mode != 'OBJECT':
            return False
        _, mod, sockets = active_generator(context)
        return mod is not None and current_preset(mod, sockets) in generator.ALL_PRESET_VALUES

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        obj, mod, sockets = active_generator(context)
        if mod is None:
            return {'CANCELLED'}
        name = current_preset(mod, sockets)
        if name not in generator.ALL_PRESET_VALUES:
            self.report({'WARNING'}, 'Choose a named preset first.')
            return {'CANCELLED'}
        try:
            compat.copy_design(mod, sockets, generator.embedded_preset_values(mod,name), preset_ids(mod))
            obj.update_tag()
            redraw(context)
            self.report({'INFO'}, f'{name} copied to Custom; design sliders are now editable.')
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}

def supported_base_generator(mod, sockets):
    # 5.3.2 already has the corrected geometry. Older embedded node groups
    # may still contain the original asymmetric Diamond Twist law.
    return (mod is not None
            and mod.node_group.name.startswith(('Passthrough Studio V6.0', 'Passthrough Studio V5.4', 'Passthrough Studio V5.3.2'))
            and set(base_shapes.EXTERIOR_KEYS + base_shapes.SCALE_KEYS) <= sockets.keys())

class PASSTHROUGH_OT_apply_base_shape(bpy.types.Operator):
    bl_idname = 'object.passthrough_studio_apply_base_shape'
    bl_label = 'Base Shape'
    bl_description = ('Apply an editable exterior starting shape to Custom. '
                      'Replaces exterior controls only; keeps height, bottom wall, helix, fit and preview controls')
    bl_options = {'REGISTER', 'UNDO'}
    bl_property = 'shape'
    shape: EnumProperty(name='Base Shape', items=base_shapes.BASE_SHAPES, default='FREEFORM')

    @classmethod
    def poll(cls, context):
        if context.mode != 'OBJECT':
            return False
        _, mod, sockets = active_generator(context)
        return supported_base_generator(mod, sockets) and current_preset(mod, sockets) == 'Custom'

    def execute(self, context):
        obj, mod, sockets = active_generator(context)
        if not supported_base_generator(mod, sockets) or current_preset(mod, sockets) != 'Custom':
            self.report({'WARNING'}, 'Choose Custom on a V5.3.2 or V6.0 generator.')
            return {'CANCELLED'}
        try:
            if self.shape == 'FREEFORM':
                self.report({'INFO'}, 'Freeform: all manual settings preserved.')
                return {'FINISHED'}
            # A starting template is a constant-value operation. Do not
            # replace an attribute-driven custom design or read an attribute
            # fallback as if it were the real radius.
            for key in base_shapes.SCALE_KEYS + base_shapes.EXTERIOR_KEYS:
                ident = sockets[key]
                rna = compat.rna_input(mod, ident)
                driven = (getattr(rna, 'type', None) in ('ATTRIBUTE', 'FALLBACK')
                          if rna is not None else bool(mod.get(ident + '_use_attribute', False)))
                if driven:
                    self.report({'WARNING'}, f'{key} is attribute-driven. Switch to a value before Base Shape.')
                    return {'CANCELLED'}
            values = {key: compat.input_value(mod, sockets[key]) for key in base_shapes.SCALE_KEYS}
            recipe, notes = base_shapes.starting_values(self.shape, values)
            if not recipe:
                self.report({'INFO'}, 'Freeform: all manual settings preserved.')
                return {'FINISHED'}
            # Existing graph clamps requested twist by slope / complexity. The
            # starter must not silently change the helix, clearance or height.
            # Report any effective limit instead, before editing the exterior.
            requested = {key: compat.input_value(mod, sockets[key], default)
                         for key, _, default, _, _ in generator.SPECS + generator.POLYGON}
            requested.update(recipe)
            effective = generator.effective_values(requested)
            for key in ('Twist', 'Outer Twist'):
                if abs(requested[key] - effective[key]) > .1:
                    notes.append(f'{key}: {requested[key]:.1f}° requested, '
                                 f'{effective[key]:.1f}° effective (existing guard)')
            if (not requested['Bidirectional Mode'] and requested['Lobe Shape'] == 0
                    and abs(requested['Lobe Asymmetry']) > 1e-6):
                notes.append('Directional asymmetry: flipped fit is not guaranteed')
            # Validate the entire target before touching any property. In 5.2
            # access the same typed RNA inputs as the existing preset tool.
            old = {key: compat.input_value(mod, sockets[key]) for key in recipe}
            changed = []
            try:
                for key, value in recipe.items():
                    changed.append(key)
                    compat.set_input_value(mod, sockets[key], value)
            except Exception:
                for key in reversed(changed):
                    compat.set_input_value(mod, sockets[key], old[key])
                raise
            obj.update_tag()
            redraw(context)
            name = base_shapes.BASE_NAMES[self.shape]
            if notes:
                self.report({'WARNING'}, name + ' applied. ' + '; '.join(notes))
            else:
                self.report({'INFO'}, name + ' applied; exterior sliders remain editable.')
            return {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'}, 'Base shape failed: ' + str(exc))
            return {'CANCELLED'}

def draw_base_shape(layout, context, mod, sockets):
    if current_preset(mod, sockets) != 'Custom':
        return
    if not supported_base_generator(mod, sockets):
        layout.label(text='Create a new generator for Base Shape.', icon='INFO')
        return
    layout.operator_menu_enum(PASSTHROUGH_OT_apply_base_shape.bl_idname, 'shape',
                              text='Base Shape', icon='MESH_CUBE')
    layout.label(text='Applies exterior starting values only.')

class PASSTHROUGH_PT_base_shape(bpy.types.Panel):
    bl_label = 'Passthrough Studio — Base Shape'
    bl_idname = 'PASSTHROUGH_PT_base_shape'
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = 'modifier'
    bl_order = 0

    @classmethod
    def poll(cls, context):
        _, mod, sockets = active_generator(context)
        return mod is not None and current_preset(mod, sockets) == 'Custom'

    def draw(self, context):
        _, mod, sockets = active_generator(context)
        draw_base_shape(self.layout, context, mod, sockets)

class PASSTHROUGH_OT_open_parameters(bpy.types.Operator):
    bl_idname = 'object.passthrough_studio_open_parameters'
    bl_label = 'Open Parameters'
    bl_description = 'Open the Modifier Properties editor to access all native Geometry Nodes controls'
    @classmethod
    def poll(cls, context):
        return active_generator(context)[1] is not None

    def execute(self, context):
        for area in context.screen.areas if context.screen else ():
            if area.type == 'PROPERTIES':
                area.spaces.active.context = 'MODIFIER'
                area.tag_redraw()
                return {'FINISHED'}
        self.report({'INFO'}, 'Open a Properties editor, then select the Modifier tab (wrench).')
        return {'FINISHED'}

def has_surface(sockets):
    return {'Surface Style','Surface Depth','Core Material','Shell Material'} <= sockets.keys()

def draw_input(layout,mod,sockets,key,label=None,slider=False):
    if key not in sockets:return
    ident=sockets[key]
    try:
        prop=compat.rna_input(mod,ident)
        if prop is not None and hasattr(prop,'value'):
            layout.prop(prop,'value',text=label or key,slider=slider)
        else:
            layout.prop(mod,'["'+ident+'"]',text=label or key,slider=slider)
    except (AttributeError,TypeError,RuntimeError,ValueError):
        layout.label(text=key+' — see Modifiers',icon='INFO')

class PASSTHROUGH_OT_surface(bpy.types.Operator):
    bl_idname='object.passthrough_studio_surface'
    bl_label='Surface Pattern'
    bl_options={'REGISTER','UNDO'}
    style: IntProperty(min=0,max=len(generator.SURFACE_STYLES)-1)
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and has_surface(active_generator(context)[2])
    def execute(self,context):
        obj,mod,sockets=active_generator(context)
        compat.set_input_value(mod,sockets['Surface Style'],self.style)
        obj.update_tag();redraw(context)
        return {'FINISHED'}

class PASSTHROUGH_OT_palette(bpy.types.Operator):
    bl_idname='object.passthrough_studio_palette'
    bl_label='Apply Colour Palette'
    bl_options={'REGISTER','UNDO'}
    palette: EnumProperty(items=[(key,val[0],val[0]) for key,val in finishes.PALETTES.items()])
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and has_surface(active_generator(context)[2])
    def execute(self,context):
        obj,mod,sockets=active_generator(context)
        _,a,b=finishes.PALETTES[self.palette]
        for key,hexcolor in zip(finishes.KEYS,(a,b)):
            mat=compat.input_value(mod,sockets[key])
            if mat is None or not mat.name.startswith('PT • '):
                mat=finishes.make_material(key,hexcolor)
                compat.set_input_value(mod,sockets[key],mat)
            else:
                mat.diffuse_color=finishes.linear(hexcolor)
                mat.update_tag()
        obj.update_tag();redraw(context)
        return {'FINISHED'}

class PASSTHROUGH_OT_finish(bpy.types.Operator):
    bl_idname='object.passthrough_studio_finish'
    bl_label='Material Finish'
    bl_options={'REGISTER','UNDO'}
    part: EnumProperty(items=[('Shell Material','Shell',''),('Core Material','Core','')])
    finish: EnumProperty(items=[(key,key.title(),'') for key in finishes.FINISHES])
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and has_surface(active_generator(context)[2])
    def execute(self,context):
        obj,mod,sockets=active_generator(context)
        mat=compat.input_value(mod,sockets[self.part])
        if mat is not None:
            mat.roughness,mat.metallic=finishes.FINISHES[self.finish]
            mat.update_tag();obj.update_tag();redraw(context)
        return {'FINISHED'}

class PASSTHROUGH_OT_show_colours(bpy.types.Operator):
    bl_idname='view3d.passthrough_studio_colours'
    bl_label='Show Colours in Solid View'
    bl_description='Set Solid viewport lighting to use the part material colours'
    @classmethod
    def poll(cls,context):return context.area is not None and context.area.type=='VIEW_3D'
    def execute(self,context):
        shading=context.area.spaces.active.shading
        shading.type='SOLID';shading.color_type='MATERIAL'
        return {'FINISHED'}

class PASSTHROUGH_PT_studio(bpy.types.Panel):
    bl_label='PASSTHROUGH / STUDIO 6'
    bl_idname='PASSTHROUGH_PT_studio'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Passthrough'

    def draw(self, context):
        layout=self.layout
        row=layout.row();row.scale_y=1.35
        row.operator(PASSTHROUGH_OT_create.bl_idname,text='New Generator',icon='ADD')
        obj,mod,sockets=active_generator(context)
        if mod is None:
            layout.label(text='Select or create a generator.')
            return
        if not has_surface(sockets):
            layout.label(text='Legacy generator: create V6 for Surface Lab.',icon='INFO')
        layout.operator(PASSTHROUGH_OT_open_parameters.bl_idname,text='Native Parameters',icon='MODIFIER')

class StudioSection:
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Passthrough'
    bl_parent_id='PASSTHROUGH_PT_studio'
    @classmethod
    def poll(cls,context):return active_generator(context)[1] is not None

class PASSTHROUGH_PT_design(StudioSection,bpy.types.Panel):
    bl_label='Design'
    bl_order=1
    bl_options={'DEFAULT_CLOSED'}
    def draw(self,context):
        layout=self.layout
        obj,mod,sockets=active_generator(context)
        name=current_preset(mod,sockets)
        layout.operator(PASSTHROUGH_OT_select_preset.bl_idname,text=('Retired design' if name in generator.RETIRED_PRESETS else (name or 'Choose Preset')),icon='PRESET')
        row=layout.row();row.enabled=name in generator.ALL_PRESET_VALUES
        row.operator(PASSTHROUGH_OT_make_custom.bl_idname,text='Edit as Custom',icon='DUPLICATE')
        if name=='Custom':draw_base_shape(layout,context,mod,sockets)
        col=layout.column(align=True);col.enabled=name=='Custom'
        for key in ('Height','Tip Radius','Middle Radius','Waist Position','Profile Curvature','Smooth Profile','Bottom Wall Thickness','Outer Sides','Aspect Ratio','Corner Roundness','Outer Rotation','Outer Twist'):
            draw_input(col,mod,sockets,key)
        col.separator()
        for key in ('Lobes','Lobe Depth','Mean Radius','Twist','Lobe Shape','Petal Stem Width','Petal Head Width','Lobe Sharpness','Lobe Asymmetry'):
            draw_input(col,mod,sockets,key)

class PASSTHROUGH_PT_fit(StudioSection,bpy.types.Panel):
    bl_label='Fit & Clearance'
    bl_order=2
    bl_options={'DEFAULT_CLOSED'}
    def draw(self,context):
        _,mod,sockets=active_generator(context)
        for key in ('True Clearance','Entry Chamfer','Bidirectional Mode','Clean Numerical Seams'):
            draw_input(self.layout,mod,sockets,key)

class PASSTHROUGH_PT_surface(StudioSection,bpy.types.Panel):
    bl_label='Surface Lab'
    bl_order=3
    @classmethod
    def poll(cls,context):return has_surface(active_generator(context)[2])
    def draw(self,context):
        _,mod,sockets=active_generator(context);layout=self.layout
        style=int(compat.input_value(mod,sockets['Surface Style'],0))
        grid=layout.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
        for i,name in enumerate(generator.SURFACE_STYLES):
            icon=_palette_icons.get('surface_'+str(i)) if _palette_icons is not None else None
            op=grid.operator(PASSTHROUGH_OT_surface.bl_idname,text=name,depress=i==style,icon_value=icon.icon_id if icon else 0)
            op.style=i
        col=layout.column(align=True);col.enabled=style!=0
        for key,label in (('Surface Depth','Depth'),('Surface Repeats','Repeats'),('Surface Rows','Rows'),('Surface Twist','Extra Twist')):
            draw_input(col,mod,sockets,key,label,slider=True)
        row=col.row(align=True)
        draw_input(row,mod,sockets,'Texture Shell','Shell')
        draw_input(row,mod,sockets,'Texture Core','Core')
        layout.label(text='Recessed relief • test fit before printing.',icon='INFO')

class PASSTHROUGH_PT_colours(StudioSection,bpy.types.Panel):
    bl_label='Colour Lab'
    bl_order=4
    @classmethod
    def poll(cls,context):return has_surface(active_generator(context)[2])
    def draw(self,context):
        _,mod,sockets=active_generator(context);layout=self.layout
        grid=layout.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
        grid.scale_y=1.25
        for key,value in finishes.PALETTES.items():
            icon=_palette_icons.get(key) if _palette_icons is not None else None
            op=grid.operator(PASSTHROUGH_OT_palette.bl_idname,text=value[0],
                             icon_value=icon.icon_id if icon else 0)
            op.palette=key
        for key,label in zip(finishes.KEYS,('Shell','Core')):
            box=layout.box();box.label(text=label,icon='MATERIAL')
            mat=compat.input_value(mod,sockets[key])
            if mat:
                box.prop(mat,'diffuse_color',text='Colour')
                row=box.row(align=True)
                for finish in finishes.FINISHES:
                    rough,metal=finishes.FINISHES[finish]
                    op=row.operator(PASSTHROUGH_OT_finish.bl_idname,text=finish.title(),
                                   depress=abs(mat.roughness-rough)<.01 and abs(mat.metallic-metal)<.01)
                    op.finish=finish;op.part=key
                box.prop(mat,'roughness',text='Roughness',slider=True)
            else:box.label(text='Apply a palette to create a material.')
        layout.operator(PASSTHROUGH_OT_show_colours.bl_idname,icon='SHADING_SOLID')

def current_print_warnings(mod,sockets):
    values={key:compat.input_value(mod,sockets[key],default)
            for key,_,default,_,_ in generator.SPECS+generator.POLYGON
            if key in sockets}
    name=current_preset(mod,sockets)
    if name in generator.ALL_PRESET_VALUES:
        values.update(generator.embedded_preset_values(mod,name))
    surface={key:compat.input_value(mod,sockets[key],default)
             for key,_,default,_,_ in generator.SURFACE if key in sockets}
    return validation.parameter_warnings(values,generator.effective_values(values),surface)

class PASSTHROUGH_OT_check_mesh(bpy.types.Operator):
    bl_idname='object.passthrough_studio_check_mesh'
    bl_label='Check Evaluated Print Mesh'
    bl_description='Check closed edges and connected components without changing the model; not a motion or physical fit test'
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and active_generator(context)[1] is not None
    def execute(self,context):
        obj,mod,sockets=active_generator(context)
        if compat.input_value(mod,sockets['Assembled Preview'],False):
            self.report({'WARNING'},'Switch to Print layout before checking.')
            return {'CANCELLED'}
        expected=sum(bool(compat.input_value(mod,sockets[key],True)) for key in ('Show Shell','Show Core'))
        if not expected:
            self.report({'WARNING'},'Enable at least one print component.')
            return {'CANCELLED'}
        ev=obj.evaluated_get(context.evaluated_depsgraph_get())
        mesh=ev.to_mesh()
        try:
            result=validation.mesh_check(mesh)
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        finally:ev.to_mesh_clear()
        if result['faces']==0 or result['components']!=expected or result['nonmanifold']:
            self.report({'WARNING'},f"Review mesh: {result['components']}/{expected} components; {result['nonmanifold']} non-manifold edges. Inspect slicer.")
        else:
            self.report({'INFO'},f"{expected} closed mesh component(s); motion and physical fit not checked.")
        return {'FINISHED'}

class PASSTHROUGH_PT_validation(StudioSection,bpy.types.Panel):
    bl_label='Printability Check'
    bl_order=6
    def draw(self,context):
        _,mod,sockets=active_generator(context);layout=self.layout
        try:
            warnings=current_print_warnings(mod,sockets)
        except (KeyError,AttributeError,TypeError,ValueError,RuntimeError):
            warnings=['Parameter check unavailable for this legacy graph.']
        if warnings:
            for warning in warnings:layout.label(text=warning,icon='ERROR')
        else:layout.label(text='Basic parameter checks clear.',icon='CHECKMARK')
        layout.operator(PASSTHROUGH_OT_check_mesh.bl_idname,icon='VIEWZOOM')
        layout.label(text='Not a physical fit or motion test.',icon='INFO')

class PASSTHROUGH_PT_preview(StudioSection,bpy.types.Panel):
    bl_label='Preview & Print'
    bl_order=5
    def draw(self,context):
        _,mod,sockets=active_generator(context);layout=self.layout
        for key in ('Assembled Preview','Assembly Position','Flip Core Preview','Show Shell','Show Core','Print Spacing'):
            draw_input(layout,mod,sockets,key,slider=key=='Assembly Position')
        if compat.input_value(mod,sockets['Assembled Preview'],False):
            layout.label(text='Turn assembly off for STL export.',icon='ERROR')
        else:layout.label(text='Print layout • STL exports geometry only.',icon='INFO')

def add_menu(self, context):
    self.layout.operator(PASSTHROUGH_OT_create.bl_idname, text='Passthrough Studio', icon='MESH_CUBE')

CLASSES = (PASSTHROUGH_OT_create, PASSTHROUGH_OT_select_preset,
           PASSTHROUGH_OT_make_custom, PASSTHROUGH_OT_apply_base_shape,
           PASSTHROUGH_OT_open_parameters, PASSTHROUGH_OT_surface, PASSTHROUGH_OT_palette,
           PASSTHROUGH_OT_finish, PASSTHROUGH_OT_show_colours, PASSTHROUGH_OT_check_mesh, PASSTHROUGH_PT_studio,
           PASSTHROUGH_PT_design,PASSTHROUGH_PT_fit,PASSTHROUGH_PT_surface,
           PASSTHROUGH_PT_colours,PASSTHROUGH_PT_preview,PASSTHROUGH_PT_validation,PASSTHROUGH_PT_base_shape)

def register():
    global _palette_icons
    _palette_icons=bpy.utils.previews.new()
    for key in finishes.PALETTES:
        path=Path(__file__).parent/'palettes'/(key+'.png')
        if path.exists():_palette_icons.load(key,str(path),'IMAGE')
    for i in range(len(generator.SURFACE_STYLES)):
        path=Path(__file__).parent/'surfaces'/(str(i)+'.png')
        if path.exists():_palette_icons.load('surface_'+str(i),str(path),'IMAGE')
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.VIEW3D_MT_mesh_add.append(add_menu)

def unregister():
    global _palette_icons
    if _palette_icons is not None:
        bpy.utils.previews.remove(_palette_icons);_palette_icons=None
    bpy.types.VIEW3D_MT_mesh_add.remove(add_menu)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
