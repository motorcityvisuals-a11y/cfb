"""Upgrade an open Michigan Stadium model in new, independent lighting scenes.
Run once with Blender 5.3 in Object mode. The original camera tour stays intact.
"""
import bpy, math
from mathutils import Vector
from pathlib import Path
from math import pi, radians, sin, cos, copysign, ceil
ROOT=Path(__file__).resolve().parent
for component in ['turf','infill','wind']:
    f=ROOT/(component+'.py')
    exec(compile(f.read_text(),str(f),'exec'),globals())

# East, north and up point toward the light. Match the photographed side of the
# shadow and approximate solar angles for the three Ann Arbor dates.
DATES=(
    ('12:00 PM', 'Ohio State  /  25 November 2023',(.091,-.887,.453),5.24,(1,.920,.792),.57),
    ('3:30 PM', 'Oregon  /  2 November 2024',(-.524,-.736,.428),5.68,(1,.779,.542),.44),
    ('7:30 PM', 'Michigan State  /  29 October 2022',None,0,None,1.0)
)
def group(sc,title):
    c=bpy.data.collections.new(title)
    sc.collection.children.link(c)
    return c

def sky(sc,i):
    w=bpy.data.worlds.new(DATES[i][0]+'  •  sky')
    sc.world=w
    w.use_nodes=True
    nt=w.node_tree
    N=nt.nodes
    L=nt.links.new
    def new(kind,x,y,note):
        q=N.new('ShaderNode'+kind)
        q.location=(x,y)
        q.label=note
        return q
    bg=N.get('Background')
    bg.location=(1060,110)
    N.get('World Output').location=(1290,110)
    ray=new('TexCoord',-1270,260,'World ray')
    co=new('VectorMath',-1010,280,'Up')
    co.operation='SCALE'
    co.inputs['Scale'].default_value=-1.
    L(ray.outputs['Normal'],co.inputs[0])
    sep=new('SeparateXYZ',-758,282,'Elevation')
    L(co.outputs[0],sep.inputs[0])
    cr=new('ValToRGB',-454,377,'Horizon to zenith')
    L(sep.outputs[2],cr.inputs[0])
    colors=(
        [(0,(1.34,1.61,1.91)),(.09,(.56,.963,1.66)),(.44,(.239,.58,1.21)),(1,(.093,.222,.58))],
        [(0,(1.94,1.65,1.36)),(.095,(.91,1.22,1.88)),(.37,(.33,.714,1.48)),(1,(.138,.336,.86))],
        [(0,(.017,.041,.111)),(.071,(.006,.018,.061)),(.215,(.002,.006,.023)),(.55,(.001,.002,.009)),(1,(.0007,.001,.006))]
    )[i]
    elems=cr.color_ramp.elements
    for j,(height,rgb) in enumerate(colors):
        el=elems[0] if j==0 else elems[1] if j==len(colors)-1 else None
        if j==len(colors)-1: el=elems[-1]
        if el is None: el=elems.new(height)
        el.position=height
        el.color=(*rgb,1)
    cr.color_ramp.interpolation='EASE'
    # Layer high, wispy clouds behind the roofline.
    stretch=new('VectorMath',-706,-171,'High clouds')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(2.2,3.8,14.6)
    L(co.outputs[0],stretch.inputs[0])
    noise=new('TexNoise',-418,-128,'Cloud structure')
    noise.inputs['Detail'].default_value=6.8
    noise.inputs['Scale'].default_value=2.34
    noise.inputs['Roughness'].default_value=.65
    noise.inputs['Distortion'].default_value=.38
    L(stretch.outputs[0],noise.inputs['Vector'])
    clouds=new('MapRange',-121,-175,'Cloud density')
    L(noise.outputs['Fac'],clouds.inputs[0])
    clouds.interpolation_type='SMOOTHERSTEP'
    for k,value in enumerate((.484,.794,0.,(.46,.65,.17)[i]),1):clouds.inputs[k].default_value=value
    base=new('MixRGB',221,174,'Autumn sky')
    base.blend_type='MIX' if i<2 else 'MULTIPLY'
    L(clouds.outputs[0],base.inputs[0])
    L(cr.outputs[0],base.inputs[1])
    base.inputs[2].default_value=((2.1,2.24,2.45,1),(2.51,2.32,2.23,1),(.37,.39,.41,1))[i]
    bg.inputs[1].default_value=DATES[i][5]
    if i==2:
        twilight=new('VectorMath',21,-503,'Last light in the west')
        twilight.operation='DOT_PRODUCT'
        twilight.inputs[1].default_value=(-.944,-.328,-.034)
        L(co.outputs[0],twilight.inputs[0])
        zone=new('MapRange',294,-420,'Dusk')
        zone.inputs[1].default_value=.81
        zone.inputs[2].default_value=1.
        L(twilight.outputs['Value'],zone.inputs[0])
        mask=new('Math',522,-227,'Directed dusk')
        mask.operation='MULTIPLY'
        L(zone.outputs[0],mask.inputs[0])
        L(cr.outputs[0],mask.inputs[1])
        mix=new('MixRGB',816,157,'Blue hour')
        mix.blend_type='ADD'
        L(mask.outputs[0],mix.inputs[0])
        L(base.outputs[0],mix.inputs[1])
        mix.inputs[2].default_value=(3.3,1.03,.3,1.)
        L(mix.outputs[0],bg.inputs[0])
    else:L(base.outputs[0],bg.inputs[0])
    return tuple(v*DATES[i][5] for v in colors[0][1])

def lum(c,name,typ,position,target,watts,color,size=1.,angle=40,blend=.67):
    d=bpy.data.lights.new(name,typ)
    d.energy=watts
    d.color=color
    if typ=='SUN':
        d.angle=radians(size)
    if typ=='AREA':
        d.shape='DISK'
        d.size=size
        d.spread=radians(angle)
    if typ in ('POINT','SPOT'):
        d.shadow_soft_size=size
        if typ=='SPOT':
            d.spot_size=radians(angle)
            d.spot_blend=blend
    ob=bpy.data.objects.new(name,d)
    c.objects.link(ob)
    ob.location=position
    if target is not None:ob.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler()
    return ob

def install_lights(sc,i):
    c=group(sc,'Kickoff  |  '+DATES[i][0])
    t,ref,direction,watts,col,pwr=DATES[i]
    if direction:
        lum(c,'Sun  /  '+ref,'SUN',Vector(direction)*223.,(0,0,0),watts,col,1.08 if i==0 else 1.52)
    if i==0:return
    # Four banks along the curved club roofs. Aim individual pools from opposite
    # sides, with more output on the playing surface than on the upper rows.
    scale=.028 if i==1 else .149
    for sx in (-1,1):
        for sy in (-1,1):
            for j in range(6):
                station=22.+11.25*j
                a=max(0.,station-45.)/80.
                reach=69.4 if sx<0 else 71.68
                loc=(sx*(19+reach*cos(a)),sy*(station if station<=45 else 45+reach*sin(a)),42.92)
                lightcolor=(.858,.937,1.) if j%2 else (1.,.955,.879)
                lum(c,'Field LED  /  '+('East' if sx>0 else 'West')+'   %02d'%(1+j+(6 if sy==1 else 0)),
                    'AREA',loc,(sx*4,sy*(5.55+j*9.23),0),scale*(8000 if j<4 else 6150),lightcolor,4.7,44)
            if i==2:
                for j in range(3):
                    lum(c,'Bleacher wash','AREA',(sx*(88-2*j),sy*(24+j*24),43.32),
                        (-sx*(66-18*j),sy*(15+37*j),12.),3300,(.8,.87,1),9,59)
    if i!=2:return
    lum(c,'Twilight  /  cool roof light','SUN',(-110,-50,250),(0,0,0),.108,(.41,.56,1.),8.)
    # Blue board spill, arcade lamps, concourse lighting and suite balconies.
    for s in (-1,1):
        ob=lum(c,'End zone  /  video spill','AREA',(0,s*119.7,34.4),(0,s*89,11),3560,(.067,.198,1),48,104)
        ob.data.shape='RECTANGLE'
        ob.data.size_y=14.
        for j in (-1,1):
            lum(c,'Corner aisle light','AREA',(j*47,s*106,30),(j*45,s*90,14),590,(.72,.824,1.),12,112)
        for j in range(-6,7):
            y=9.144*j
            lum(c,'Arcade  /  interior','POINT',(s*109.94,y,21.6),None,172,(1.,.48,.173),.59)
            lum(c,'Entrance  /  sconce','POINT',(s*113.7,y+3.39,20.93),None,55,(1.,.55,.23),.32)
        for j in (-82,-62,-42,-20,0,20,42,62,82):
            a=max(abs(j)-45,0.)/80.
            x=s*(19+70*cos(a))
            y=j if not a else copysign(45+70*sin(a),j)
            lum(c,'Club  /  loge','POINT',(x,y,29.37),None,107,(1.,.8,.51),1.27)
        for x in (-90,-69,-42,0,42,69,90):
            lum(c,'Plaza  /  spill','POINT',(x,s*(132 if abs(x)<78 else 115),22.2),None,115,(1.,.673,.322),1.4)

def night_glow(sc):
    tree=bpy.data.node_groups.new('Night game  /  lens bloom','CompositorNodeTree')
    sc.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=tree.nodes.new('CompositorNodeRLayers')
    rl.scene=sc
    rl.location=(-400,70)
    glow=tree.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Quality'].default_value='High'
    glow.location=(-70,70)
    for key,value in [('Threshold',2.55),('Size',.57),('Strength',.49),('Smoothness',.36)]:
        inp=glow.inputs.get(key)
        if inp:inp.default_value=value
    result=tree.nodes.new('NodeGroupOutput')
    result.location=(268,70)
    tree.links.new(rl.outputs['Image'],glow.inputs['Image'])
    tree.links.new(glow.outputs['Image'],result.inputs[0])
    sc.render.use_compositing=True


def set_clock(ob,i):
    # Each bar is an individual box. Use the scoreboard's existing lit and dark slots.
    if not i:return
    ob.data=ob.data.copy()
    m=ob.data
    sign=1 if ob.name.startswith('North') else -1
    slots={a.name:n for n,a in enumerate(m.materials)}
    on=slots['Boards | Auxiliary clock digits']
    off=slots['Boards | Inactive display']
    display=' 3:30' if i==1 else ' 7:30'
    cx=-(179+152)*.3048/4+.125
    clock=[p for p in m.polygons if p.material_index in (on,off)]
    for q in range(0,len(clock),6):
        faces=clock[q:q+6]
        center=sum((p.center for p in faces),Vector((0,0,0)))/6
        x=sign*center.x
        if x>0:continue
        j=round((x-cx)/.65+2)
        if j==2:continue
        dx=x-(cx+(j-2)*.65)
        dz=center.z-(27.10+1.055)
        segment=('a' if dz>.22 else 'd' if dz<-.22 else 'g') if abs(dx)<.14 else (('b' if dz>0 else 'c') if dx>0 else ('f' if dz>0 else 'e'))
        for p in faces:p.material_index=on if segment in {' ':'','3':'abcdg','7':'abc','0':'abcdef'}[display[j]] else off
    m.update()

def finish_mat(source,i,horizon):
    k=source.name
    if k=='Display | Pale slate':
        m=source.copy()
        m.name=DATES[i][0]+'  |  horizon'
        nd=m.node_tree.nodes
        nd.get('Emission').inputs[0].default_value=(*horizon,1.)
        # Only fade in the direction of the horizon, leaving the aerial matte even.
        ln=m.node_tree.links.new
        separate=nd.new('ShaderNodeSeparateXYZ')
        separate.location=(-900,825)
        ln(nd.get('Geometry').outputs['Incoming'],separate.inputs[0])
        fall=nd.new('ShaderNodeMapRange')
        fall.location=(-622,830)
        ln(separate.outputs[2],fall.inputs[0])
        fall.inputs[1].default_value=.017
        fall.inputs[2].default_value=.185
        fall.inputs[3].default_value=1.
        fall.inputs[4].default_value=0.
        mul=nd.new('ShaderNodeMath')
        mul.operation='MULTIPLY'
        mul.location=(-261,817)
        mix=nd.get('Mix Shader')
        ln(mix.inputs[0].links[0].from_socket,mul.inputs[0])
        ln(fall.outputs[0],mul.inputs[1])
        ln(mul.outputs[0],mix.inputs[0])
        if i==2:
            m.diffuse_color=(.009,.025,.054,1)
            nd.get('Principled BSDF').inputs[0].default_value=(.26,.42,.75,1)
        return m
    settings={
       'Club | LED lenses':((.895,.945,1.),(1.15,14,254)[i]),
       'Boards | Auxiliary clock digits':((.97,.99,1),2.3),
       'Club | Bronze lanterns':((1,.56,.18),6.),
       'Landscape | Opal glass':((1,.715,.373),5.2),
       'Boards | Work light glass':((1,.935,.859),7.5),
       'Boards | Maize signage':((1,.63,.003),.76)
    }
    if k.startswith('Glass | Lodge'):
        idx=int(k[-1])-1
        settings[k]=((1.,.735,.416) if idx%3 else (.69,.833,1.),(.046,.23,.12,.42,.024,.67)[idx])
    if k=='Glass | Reflection':settings[k]=((1.,.906,.703),1.17)
    if k.startswith('Boards | LED'):
        settings[k]=(tuple(source.diffuse_color[:3]),1.51 if 'block M' in k else 2.8)
    if k not in settings or (i!=2 and k!='Club | LED lenses'):return source
    m=source.copy()
    m.name=DATES[i][0]+'  |  '+k
    rgb,power=settings[k]
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(*rgb,1.)
    bs.inputs['Emission Strength'].default_value=power
    if i==2:
        m.diffuse_color=tuple(min(1.,v*power+.025) for v in rgb)+(1.,)
    return m

def add_camera(col,name,position,focus,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_end=2400
    data.clip_start=.035
    data.passepartout_alpha=.75
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    ob.location=position
    ob.rotation_euler=(Vector(focus)-Vector(position)).to_track_quat('-Z','Y').to_euler()
    return ob

def config(sc,idx):
    label,match,*_=DATES[idx]
    sc['Kickoff']=label+'  •  Ann Arbor'
    sc['Lighting reference']=match
    sc['Playback']='Press Space to play. Frames 1 to 240 loop at 24 fps.'
    sc.unit_settings.system='METRIC'
    sc.frame_start=1
    sc.frame_end=240
    sc.render.fps=24
    sc.render.fps_base=1
    sc.render.engine='CYCLES'
    sc.render.resolution_x=2400
    sc.render.resolution_y=1500
    sc.render.resolution_percentage=100
    sc.cycles.device='GPU'
    sc.cycles.samples=64 if idx<2 else 96
    sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=3
    sc.cycles.preview_samples=12
    sc.cycles.use_denoising=True
    sc.cycles.use_preview_denoising=True
    sc.cycles.adaptive_threshold=.015
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath='//Kickoff/'+('Noon','Afternoon','Evening')[idx]+'-'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=(.22,.21,.27)[idx]
    if idx==2:night_glow(sc)

def build_kickoffs(base,quick=False):
    assert not any(s.name.startswith('12:00 PM') for s in bpy.data.scenes),'Kickoff scenes already present'
    assert all(any(c.name.startswith(tag) for c in base.collection.children) for tag in ('01 ','08 ','10 '))
    scs=[bpy.data.scenes.new(t[0]+'  •  Michigan Stadium') for t in DATES]
    for i,sc in enumerate(scs):config(sc,i)
    shared=[]
    # Share edited objects only among the three kickoffs, retaining the old tour.
    noon=scs[0]
    for c in base.collection.children:
        if c.name[:2] not in ('01','08'):continue
        co=group(noon,('01  Field  |  turf and equipment' if c.name.startswith('01') else '08  Flags  |  continuous wind'))
        for o in c.objects:
            clone=o.copy()
            co.objects.link(clone)
        shared.append(co)
    count=install_turf(noon)
    assert count==7
    if not quick:
        animate_wind(noon)
        macro=install_infill(noon)
        shared.extend(macro.users_collection)
    cams=group(noon,'10  Views  |  stadium & details')
    shared.append(cams)
    for o in base.objects:
        if o.type=='CAMERA':cams.objects.link(o)
    windcam=add_camera(cams,'09   Wind  |  south rim',(-35.9,-129.4,37.13),(-32.93,-118.91,33.99),56.)
    windcam.data.dof.use_dof=True
    windcam.data.dof.focus_distance=11.33
    windcam.data.dof.aperture_fstop=1.5
    windcam.data.dof.aperture_blades=9
    for sc in scs[1:]:
        for c in shared:sc.collection.children.link(c)
    for i,sc in enumerate(scs):
        floorcolor=sky(sc,i)
        cache={}
        for c in base.collection.children:
            if c.name[:2] in ('01','08'):continue
            if c.name[:2] not in ('04','05','06','07','10'):
                sc.collection.children.link(c)
                continue
            output=group(sc,c.name[:2]+'  '+('Surround' if c.name.startswith('10') else c.name[4:])+'  /  '+DATES[i][0])
            for o in c.objects:
                if o.type in ('CAMERA','LIGHT'):continue
                changes={}
                for k,slot in enumerate(o.material_slots):
                    m=slot.material
                    if m is None:continue
                    if m not in cache: cache[m]=finish_mat(m,i,floorcolor)
                    if cache[m]!=m:changes[k]=cache[m]
                clock='auxiliary clocks' in o.name
                if changes or clock:
                    target=o.copy()
                    output.objects.link(target)
                    if clock:set_clock(target,i)
                    for k,m in changes.items():
                        target.material_slots[k].link='OBJECT'
                        target.material_slots[k].material=m
                else:output.objects.link(o)
        install_lights(sc,i)
        sc.camera=next(o for o in cams.objects if o.name.startswith('02 '))
        sc.frame_set(1)
    if bpy.context.window:
        bpy.context.window.scene=scs[0]
        for ar in bpy.context.window.screen.areas:
            if ar.type!='VIEW_3D':continue
            sp=ar.spaces.active
            sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=27.5
            sp.clip_start=.06
            sp.clip_end=4000
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.show_object_outline=False
            sp.shading.studio_light='paint.sl'
    bpy.context.view_layer.update()
    return scs

if __name__=='__main__':
    scenes=build_kickoffs(bpy.context.scene)
