"""Original color palettes and per-part reusable Blender materials."""
import bpy

PALETTES = {
    'TIDELINE': ('Tideline', '#16475F', '#F4BD75'),
    'LILAC_MIST': ('Lilac Mist', '#7465A8', '#BEE2C9'),
    'CITRUS_POP': ('Citrus Pop', '#F4D344', '#8559C2'),
    'MOSS_STONE': ('Moss & Stone', '#4E6C58', '#DFD3BC'),
    'EMBER': ('Ember', '#302B39', '#E86A49'),
    'POLAR': ('Polar', '#EDF3FA', '#4B91C7'),
    'ROSEWOOD': ('Rosewood', '#842C52', '#ECC3AD'),
    'MONO': ('Mono', '#535862', '#E0E2E4'),
}
FINISHES = {'MATTE':(.76,0.), 'SATIN':(.38,.08), 'SILK':(.23,.32)}
KEYS = ('Shell Material','Core Material')

def linear(hexcolor):
    raw=hexcolor.lstrip('#')
    vals=[int(raw[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in vals)+(1.,)

def connect_drivers(mat):
    # Local properties drive the shader, keeping Solid, Material Preview and
    # renders synchronized without timers, global handlers or external code.
    mat.use_nodes=True
    shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if shader is None:
        raise RuntimeError('No Principled BSDF in generated material')
    def connect(sock, path, index=None):
        try:
            fc=sock.driver_add('default_value') if index is None else sock.driver_add('default_value',index)
            dr=fc.driver;dr.type='AVERAGE'
            v=dr.variables.new();v.name='finish';v.type='SINGLE_PROP'
            v.targets[0].id_type='MATERIAL';v.targets[0].id=mat;v.targets[0].data_path=path
        except (TypeError, RuntimeError, AttributeError):
            # Direct defaults keep the initial shader usable on older builds.
            if index is None: sock.default_value=getattr(mat,path)
            else: sock.default_value[index]=mat.diffuse_color[index]
    for i in range(4):connect(shader.inputs['Base Color'],f'diffuse_color[{i}]',i)
    connect(shader.inputs['Roughness'],'roughness')
    connect(shader.inputs['Metallic'],'metallic')

def make_material(label,hexcolor):
    mat=bpy.data.materials.new('PT • '+label)
    mat.diffuse_color=linear(hexcolor)
    mat.roughness,mat.metallic=FINISHES['SATIN']
    connect_drivers(mat)
    return mat

def make_pair():
    _,a,b=PALETTES['TIDELINE']
    return ((KEYS[0],make_material('Shell',a)),(KEYS[1],make_material('Core',b)))
