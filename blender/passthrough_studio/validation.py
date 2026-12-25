"""Non-destructive printability checks. No change to geometry or preset data."""
import bmesh

def parameter_warnings(values, effective, surface):
    warnings=[]
    if values.get('True Clearance',.45)<.45-1e-6:
        warnings.append('Clearance below 0.45 mm: test fit.')
    if abs(values.get('Twist',0)-effective.get('Twist',0))>.01:
        warnings.append('Twist limited by geometry guard.')
    if values.get('Outer Sides',0)>0 and abs(values.get('Outer Twist',0)-effective.get('Outer Twist',0))>.01:
        warnings.append('Outer twist limited by geometry guard.')
    if surface.get('Surface Style',0)!=0 and surface.get('Texture Shell',False) and surface.get('Surface Depth',0)>=.6 and values.get('Bottom Wall Thickness',3.2)<=2.2:
        warnings.append('Thin requested wall + deep relief.')
    if values.get('Tip Radius',99)<values.get('Mean Radius',8)-values.get('Lobe Depth',4)+values.get('True Clearance',.45)+1.5:
        warnings.append('Strong upper taper: check thin tips.')
    if not values.get('Bidirectional Mode',True):
        warnings.append('Directional mode: reverse fit unverified.')
    return warnings

def mesh_check(mesh):
    """Count edge defects and connected components of the current evaluated mesh."""
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()
        seen=set();components=0
        for vert in bm.verts:
            if vert.index in seen:continue
            components+=1;todo=[vert];seen.add(vert.index)
            while todo:
                for edge in todo.pop().link_edges:
                    for nxt in edge.verts:
                        if nxt.index not in seen:
                            seen.add(nxt.index);todo.append(nxt)
        return dict(vertices=len(bm.verts),faces=len(bm.faces),components=components,
                    nonmanifold=sum(not edge.is_manifold for edge in bm.edges))
    finally:bm.free()
