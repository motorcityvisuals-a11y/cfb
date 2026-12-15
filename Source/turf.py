"""Field-wide synthetic turf finish for Michigan Stadium. Coordinates are in metres."""
import bpy

def turf_group():
    tree=bpy.data.node_groups.new('FieldTurf  /  rubber infill and slit film','ShaderNodeTree')
    sock=tree.interface.new_socket
    sock(name='Dye',in_out='INPUT',socket_type='NodeSocketColor')
    sock(name='Surface',in_out='OUTPUT',socket_type='NodeSocketColor')
    sock(name='Height',in_out='OUTPUT',socket_type='NodeSocketFloat')
    sock(name='Roughness',in_out='OUTPUT',socket_type='NodeSocketFloat')
    sock(name='Relief',in_out='OUTPUT',socket_type='NodeSocketFloat')
    L=tree.links.new
    def n(kind,x,y,label):
        a=tree.nodes.new(kind)
        a.location=(x,y)
        a.label=label
        return a
    def feed(dst,src):
        if hasattr(src,'node'): L(src,dst)
        else: dst.default_value=src
    def fn(op,a,b,x,y,title):
        q=n('ShaderNodeMath',x,y,title)
        q.operation=op
        feed(q.inputs[0],a)
        feed(q.inputs[1],b)
        return q.outputs[0]
    def ramp(a,x,y,lo,hi,a1,b1,title):
        q=n('ShaderNodeMapRange',x,y,title)
        q.interpolation_type='SMOOTHERSTEP'
        L(a,q.inputs[0])
        for i,v in enumerate((lo,hi,a1,b1)): q.inputs[i+1].default_value=v
        return q.outputs[0]
    def mix(mode,fac,a,b,x,y,title):
        q=n('ShaderNodeMixRGB',x,y,title)
        q.blend_type=mode
        for i,v in enumerate((fac,a,b)):feed(q.inputs[i],v)
        return q.outputs[0]
    def noise(xyz,scale,detail,x,y,title):
        q=n('ShaderNodeTexNoise',x,y,title)
        L(xyz,q.inputs['Vector'])
        q.inputs['Scale'].default_value=scale
        q.inputs['Detail'].default_value=detail
        q.inputs['Roughness'].default_value=.61
        return q.outputs[0]
    def vec(a,m,x,y,title):
        q=n('ShaderNodeVectorMath',x,y,title)
        q.operation='MULTIPLY'
        L(a,q.inputs[0])
        q.inputs[1].default_value=m
        return q.outputs[0]
    src=n('NodeGroupInput',-730,1130,'Paint and yarn color')
    out=n('NodeGroupOutput',1500,350,'Infill finish')
    xyz=n('ShaderNodeNewGeometry',-1900,510,'Metric coordinates').outputs['Position']
    dist=n('ShaderNodeCameraData',-1660,-920,'Filter fine detail at a distance').outputs['View Distance']
    micro=ramp(dist,-1030,-1010,1.4,12.,1.,0.,'Resolve individual pellets')
    fiberweight=ramp(dist,-790,-1070,2.,22.,1.,.03,'Resolve filament edges')
    # A slight irregularity across fibre rows, also visible from the stands.
    track=vec(xyz,(.23,2.9,1),-1630,1140,'Brushed cross-field')
    streak=noise(track,2.1,4.,-1410,1080,'Fiber rows and wear')
    variation=ramp(streak,-1110,1120,.19,.81,.81,1.12,'Pile contrast')
    body=mix('MULTIPLY',1,src.outputs[0],variation,-480,1130,'Fiber direction')
    # Two differently combed layers of thin extruded tape.
    yarn=vec(xyz,(1.,.212,1.),-1610,645,'First direction')
    fine=noise(yarn,505,1.7,-1370,690,'Tufted yarn')
    q=n('ShaderNodeVectorRotate',-1610,326,'Bent pile')
    q.rotation_type='Z_AXIS'
    q.inputs['Angle'].default_value=.913
    L(xyz,q.inputs['Vector'])
    yarn2=vec(q.outputs[0],(.22,1.,1.),-1390,285,'Crossed tips')
    fine2=noise(yarn2,684,1.3,-1140,423,'Individual blades')
    f=fn('MAXIMUM',fine,fine2,-877,650,'Top of pile')
    factor=ramp(f,-620,693,.37,.74,.44,1.65,'Blade sheen')
    field=mix('MULTIPLY',fiberweight,body,factor,36,970,'Dye variation')
    # Distinct grains. F1 is measured in cell units, including a random per-cell radius.
    seeds=n('ShaderNodeTexVoronoi',-1610,-121,'Irregular 1–3 mm granules')
    seeds.voronoi_dimensions='2D'
    seeds.feature='F1'
    L(xyz,seeds.inputs['Vector'])
    seeds.inputs['Scale'].default_value=152.
    sep=n('ShaderNodeSeparateColor',-1350,-176,'Per-grain size and tone')
    L(seeds.outputs['Color'],sep.inputs[0])
    size=ramp(sep.outputs[0],-1110,-246,0,1,.088,.245,'Crumb radius')
    delta=fn('DIVIDE',seeds.outputs['Distance'],size,-856,-92,'Relative distance')
    dome=ramp(delta,-626,0,.08,1.1,1.,0.,'Round crumb profile')
    shape=ramp(delta,-605,-360,.64,1.07,1.,0.,'Ragged edge')
    cover=ramp(f,-583,318,.59,.734,1.,.02,'Partially covered by pile')
    exposed=fn('MULTIPLY',shape,cover,-288,-231,'Infill between fibers')
    amount=fn('MULTIPLY',exposed,micro,2,-315,'Subpixel attenuation')
    tone=ramp(sep.outputs[1],-828,-645,0.,1.,.32,1.55,'Carbon and slate')
    rubber=mix('MULTIPLY',1.,(.021,.024,.028,1.),tone,204,335,'Recycled black rubber')
    surface=mix('MIX',amount,field,rubber,822,906,'Grass and infill')
    L(surface,out.inputs[0])
    profile=fn('MULTIPLY',f,.59,82,85,'Blade height')
    grain=fn('MULTIPLY',dome,amount,274,-80,'Raised infill')
    height=fn('ADD',profile,grain,569,39,'Pile plus granules')
    L(height,out.inputs[1])
    shine=fn('MULTIPLY',amount,.235,643,-294,'Rubber highlights')
    L(fn('SUBTRACT',.795,shine,903,-350,'Surface roughness'),out.inputs[2])
    L(fn('MULTIPLY',fiberweight,.52,1188,-523,'Fine normal strength'),out.inputs[3])
    return tree

def install_turf(scene):
    group=turf_group()
    updated={}
    for ob in scene.objects:
        if ob.type!='MESH':continue
        for slot in ob.material_slots:
            orig=slot.material
            if not orig or not orig.name.startswith('Turf •'): continue
            if orig not in updated:
                m=orig.copy()
                m.name='Infill | '+orig.name.split(' • ')[1]
                nt=m.node_tree
                bs=nt.nodes.get('Principled BSDF')
                col=bs.inputs['Base Color']
                dye=col.links[0].from_socket
                old=bs.inputs['Normal'].links[0].from_socket
                grain=nt.nodes.new('ShaderNodeGroup')
                grain.node_tree=group
                grain.location=(393,427)
                grain.width=222
                nt.links.new(dye,grain.inputs['Dye'])
                nt.links.new(grain.outputs['Surface'],col)
                nt.links.new(grain.outputs['Roughness'],bs.inputs['Roughness'])
                bs.inputs['Specular IOR Level'].default_value=.27
                bs.inputs['Sheen Weight'].default_value=.085
                bump=nt.nodes.new('ShaderNodeBump')
                bump.label='Turf relief • 1.4 mm'
                bump.location=(696,133)
                bump.inputs['Distance'].default_value=.0014
                nt.links.new(grain.outputs['Height'],bump.inputs['Height'])
                nt.links.new(grain.outputs['Relief'],bump.inputs['Strength'])
                nt.links.new(old,bump.inputs['Normal'])
                nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
                bs.location=(991,576)
                nt.nodes.get('Material Output').location=(1340,500)
                updated[orig]=m
            slot.link='OBJECT'
            slot.material=updated[orig]
    return len(updated)
