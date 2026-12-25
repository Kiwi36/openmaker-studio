import sys,time,math,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
import passthrough_studio as pt
pt.register()
assert bpy.ops.mesh.passthrough_studio_create()=={'FINISHED'}
obj=bpy.context.object;mod=obj.modifiers[0];s={x.name:x.identifier for x in mod.node_group.interface.items_tree if x.item_type=='SOCKET' and x.in_out=='INPUT'}
def setval(key,val):pt.compat.set_input_value(mod,s[key],val)
def readval(key):return pt.compat.input_value(mod,s[key])
setval('Assembled Preview',True)
setval('Assembly Position',0.)
def validate(label,style,do_fit=True):
 start=time.monotonic();setval('Surface Style',style);obj.update_tag();bpy.context.view_layer.update()
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
 bm=bmesh.new();bm.from_mesh(mesh)
 bad=sum(not edge.is_manifold for edge in bm.edges)
 vol=bm.calc_volume(signed=True);bm.free()
 polys=collections.defaultdict(list)
 for p in mesh.polygons:
    mat=mesh.materials[p.material_index]
    polys['core' if mat and 'Core' in mat.name else 'shell' if mat and 'Shell' in mat.name else 'unknown'].append(tuple(p.vertices))
 pos=[v.co.copy() for v in mesh.vertices]
 # Use independent part coordinates, both at assembled position 0.
 collisions=[]
 if do_fit and 'core' in polys and 'shell' in polys:
    hs=BVHTree.FromPolygons(pos,polys['shell'],all_triangles=False)
    req={key:readval(key) for key,*_ in pt.generator.SPECS+pt.generator.POLYGON}
    effective=pt.generator.effective_values(req)
    for flip in (False,True):
        for factor in (-.6,0.,.6):
            rot=Matrix.Rotation(math.radians(effective['Twist'])*factor,4,'Z') @ Matrix.Rotation(math.pi if flip else 0.,4,'X')
            trans=Vector((0,0,req['Height']*factor))
            corepos=[rot@v+trans for v in pos]
            hc=BVHTree.FromPolygons(corepos,polys['core'],all_triangles=False)
            collisions.append(len(hs.overlap(hc)))
 print(label,'style',style,'verts',len(pos),'faces',len(mesh.polygons),'bad edges',bad,'volume',round(vol,2),'material faces',{k:len(v) for k,v in polys.items()},'overlap',collisions,'seconds',round(time.monotonic()-start,1),flush=True)
 ev.to_mesh_clear()
 return bad,collisions,vol
for style in range(7):
 validate(pt.generator.SURFACE_STYLES[style],style,do_fit=style in (0,1,4,5))
# Test part-specific depth switches + preset + base selection.
setval('Texture Core',False);validate('Ribbed shell only',1,False)
setval('Texture Core',True);setval('Texture Shell',False);validate('Ribbed core only',1,False)
setval('Texture Shell',True)
assert bpy.ops.object.passthrough_studio_select_preset(preset='Ribbon Cone')=={'FINISHED'}
assert bpy.ops.object.passthrough_studio_make_custom()=={'FINISHED'}
assert bpy.ops.object.passthrough_studio_apply_base_shape(shape='CYLINDER')=={'FINISHED'}
assert bpy.ops.object.passthrough_studio_palette(palette='LILAC_MIST')=={'FINISHED'}
assert bpy.ops.object.passthrough_studio_finish(part='Shell Material',finish='SILK')=={'FINISHED'}
for key in pt.finishes.KEYS:
 mat=readval(key)
 print('MATERIAL',key,list(mat.diffuse_color),mat.roughness,mat.metallic,'drivers',len(mat.node_tree.animation_data.drivers),flush=True)
pt.unregister()
print('TEST FINISHED',flush=True)
