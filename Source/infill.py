"""Midfield inlay detail at 1:1 scale, including exposed ribbon yarn and rubber crumb."""

def install_infill(scene):
    """Return the new close camera. All points are in metres relative to the west serif."""
    import bpy
    from mathutils import Vector
    from math import sin, cos, pi, sqrt
    import random

    rng = random.Random(19501007)
    uniform = rng.uniform
    tau = 2*pi
    origin = Vector((-4.4935, 3.620, .0091))
    group = bpy.data.collections.new('Field detail  |  polymer yarn & infill')
    scene.collection.children.link(group)
    # Stand at the outer edge of the lower serif of the midfield mark.
    # Its 0.167 m blue outline spans x=-4.577 through x=-4.410.
    fx,fy=.438,.89897
    camdata = bpy.data.cameras.new('Infill  |  32 mm close focus')
    cam = bpy.data.objects.new('08   Turf  |  infill detail', camdata)
    group.objects.link(cam)
    focus = origin + Vector((0,0,.006))
    cam.location = focus + Vector((-fx*.167,-fy*.167,.242))
    cam.rotation_euler = (focus-cam.location).to_track_quat('-Z','Y').to_euler()
    camdata.lens = 32
    camdata.clip_start=.001
    camdata.clip_end=800
    camdata.passepartout_alpha=.84
    camdata.dof.use_dof = True
    camdata.dof.focus_distance = (focus-cam.location).length
    camdata.dof.aperture_fstop=8.5
    camdata.dof.aperture_blades=9
    camdata.dof.aperture_rotation=.21
    camdata.display_size = .034
    # Evaluate this dense local detail only when the active camera is nearby.
    lod = bpy.data.node_groups.new('Midfield  |  near camera detail', 'GeometryNodeTree')
    lod.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    lod.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n=lod.nodes.new(kind)
        n.location=(x,y)
        return n
    inp=node('NodeGroupInput',-105,-135)
    out=node('NodeGroupOutput',400,110)
    which=node('GeometryNodeInputActiveCamera',-916,180)
    info=node('GeometryNodeObjectInfo',-715,180)
    info.transform_space='RELATIVE'
    dist=node('ShaderNodeVectorMath',-469,180)
    dist.operation='LENGTH'
    cmp=node('ShaderNodeMath',-235,180)
    cmp.operation='LESS_THAN'
    cmp.inputs[1].default_value=1.0
    mux=node('GeometryNodeSwitch',135,110)
    mux.input_type='GEOMETRY'
    link=lod.links.new
    link(which.outputs[0],info.inputs['Object'])
    link(info.outputs['Location'],dist.inputs[0])
    link(dist.outputs['Value'],cmp.inputs[0])
    link(cmp.outputs[0],mux.inputs['Switch'])
    link(inp.outputs[0],mux.inputs['True'])
    link(mux.outputs[0],out.inputs[0])

    mats=[]
    def swatch(tag,h,rough,coat=0):
        m=bpy.data.materials.new('Infill  /  '+tag)
        if not m.use_nodes: m.use_nodes=True
        rgb=tuple(((int(h[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4))+(1.,)
        m.diffuse_color=rgb
        m.roughness=rough
        sh=m.node_tree.nodes.get('Principled BSDF')
        sh.inputs['Base Color'].default_value=rgb
        sh.inputs['Roughness'].default_value=rough
        sh.inputs['Coat Weight'].default_value=coat
        sh.inputs['Coat Roughness'].default_value=.26
        if coat:
            sh.inputs['Sheen Weight'].default_value=.09
            sh.inputs['Subsurface Weight'].default_value=.0
        mats.append(m)
        return len(mats)-1
    palette = [('Rye',('22502A','2A7637','39883A','519F43','67A34A')),
               ('Blue',('071B38','092855','0D3661','143665','163E68')),
               ('Maize',('C18C0D','EBAD06','F7C315','FFCF13','FFE13A'))]
    yarn=[[swatch(n+' '+str(i),h,.405,.17) for i,h in enumerate(cs)] for n,cs in palette]
    crumbs=[swatch('Crumb '+str(i),h,.72) for i,h in
            enumerate(('16181B','1F2124','282829','303237','363836','3F3D3B','4C4E4E','796E5F'))]
    bed=[swatch('Base '+str(i),h,.96) for i,h in enumerate(('18281C','0B1421','5F4913'))]
    V,F,ID=[],[],[]
    def mesh(name,smooth=False):
        data=bpy.data.meshes.new(name)
        data.from_pydata(V,[],F)
        for m in mats: data.materials.append(m)
        data.polygons.foreach_set('material_index',ID)
        if smooth:
            data.polygons.foreach_set('use_smooth',bytearray([1])*len(F))
        data.update()
        ob=bpy.data.objects.new(name,data)
        ob.location=origin
        group.objects.link(ob)
        ob.modifiers.new('Camera within one metre','NODES').node_group=lod
        V.clear()
        F.clear()
        ID.clear()
        return ob
    for i,(l,r) in enumerate(((-.37,-.0835),(-.0835,.0835),(.0835,.37))):
        k=len(V)
        V.extend([(l,-.35,0),(r,-.35,0),(r,.38,0),(l,.38,0)])
        F.append((k,k+1,k+2,k+3))
        ID.append(bed[i])
    mesh('Backing  /  tuft rows')

    # U and V are aligned with the close lens so that density is conserved
    # across the viewing cone, including the out-of-focus background.
    def plane(u,v): return (fy*u+fx*v,-fx*u+fy*v)
    def envelope(v): return .193+.375*v
    def bulk(x,y): return .00036*sin(215*x+1.27)*cos(131*y)+.00045*sin(90*y-27*x)
    # Uneven extruded grains, partially buried below one another.
    def grain(x,y,z,raised=0):
        r=uniform(.00066,.00163) if not raised else uniform(.00095,.00187)
        height=r*uniform(.61,1.13)
        aspect=uniform(.59,1)
        c,s=cos(a:=rng.random()*tau),sin(a)
        col=crumbs[rng.choices(range(8),weights=(9,15,24,27,19,11,5,1))[0]]
        first=len(V)
        sides=6
        cap=uniform(.53,.91)
        ax,ay=uniform(-.39,.39),uniform(-.39,.39)
        for layer in (0,1):
            for n in range(sides):
                ang=(n+uniform(-.17,.17))*tau/sides
                size=uniform(.83,1.17)*r*(cap if layer else 1)
                dx,dy=size*cos(ang),size*aspect*sin(ang)
                level=z+height*(1 if layer else -1)+ax*dx+ay*dy
                V.append((x+dx*c-dy*s,y+dx*s+dy*c,level))
        for n in range(sides):
            p,q=first+n,first+(n+1)%sides
            F.append((p,q,q+sides,p+sides))
        F.extend((tuple(range(first+sides-1,first-1,-1)),tuple(range(first+sides,first+2*sides))))
        ID.extend([col]*(sides+2))
    for j in range(16400):
        v=uniform(-.166,.236)
        u=uniform(-.281,.281)
        if abs(u)>envelope(v): continue
        x,y=plane(u,v)
        z=bulk(x,y)+uniform(-.00012,.00143)
        grain(x,y,z)
    pellet_count=len(F)//8
    mesh('Rubber  /  {:,} individual infill grains'.format(pellet_count))
    # Filaments curl from scattered tuft roots. Each is a twisted, signed
    # ribbon with a flat clipped end. Shorter, combed fibres separate the rows.
    blade_count=0
    trapped=[]
    for i in range(-60,61):
        for j in range(-61,62):
            x=.0058*i+uniform(-.00135,.00135)
            y=.00565*j+uniform(-.00165,.00165)
            u,v=fy*x-fx*y,fx*x+fy*y
            if not -.166<v<.236 or abs(u)>envelope(v): continue
            z=bulk(x,y)
            family=0 if x<-.0835 else 2 if x>.0835 else 1
            drift=.5+.4*sin(27*x+19*y)+.31*cos(43*x-21*y)+rng.random()*.56
            pattern=1+.13*sin(150*x)*cos(83*y)+.1*sin(28*x+124*y)
            for k in range(rng.randint(5,8)):
                first=len(V)
                blade_count+=1
                root=uniform(0,tau)
                px=x+.00145*cos(root)
                py=y+.00145*sin(root)
                bend=drift+uniform(-2.56,2.56) if rng.random()<.66 else root
                dx,dy=cos(bend),sin(bend)
                width=uniform(.00046,.00091)
                length=uniform(.0067,.0157)*pattern
                angle=uniform(.15,1.64)
                if rng.random()<.115:
                    angle=uniform(1.66,2.32)
                    length*=.81
                radius=length/angle
                lean=uniform(-.0012,.0012)
                twist=uniform(-1.7,1.7)
                init=uniform(-.6,.6)
                tip=uniform(.59,1)
                col=rng.choice(yarn[family][1:])
                for n in range(5):
                    t=n*.25
                    theta=t*angle
                    offset=radius*(1-cos(theta))
                    h=radius*sin(theta)+z-.00012
                    qx=px+dx*offset-dy*t*lean
                    qy=py+dy*offset+dx*t*lean
                    w=width*(1-t**3*(1-tip))
                    a=init+t*twist
                    wx=w*(-dy*cos(a)+dx*sin(a)*cos(theta))
                    wy=w*( dx*cos(a)+dy*sin(a)*cos(theta))
                    wz=-w*sin(a)*sin(theta)
                    if n==3 and theta>.62 and rng.random()<.105:
                        trapped.append((qx,qy,h+.00034))
                    V.append((qx-wx,qy-wy,h-wz))
                    V.append((qx+wx,qy+wy,h+wz))
                    if n:
                        p=first+2*n
                        F.append((p-2,p-1,p+1,p))
                        ID.append(col if n>1 else yarn[family][0])
    mesh('Polyethylene  /  {:,} bent filaments'.format(blade_count),True)
    # A few granules remain caught higher up, pressed into the swept tufts.
    for x,y,z in trapped:
        grain(x,y,z,raised=1)
    mesh('Rubber  /  {:,} grains caught in the pile'.format(len(trapped)))
    cam['Description']='Close focus • west edge of the midfield M, navy binding and rye'
    return cam
