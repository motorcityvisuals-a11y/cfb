"""Four curved banks of sports lighting for the Big House. Blender 5.3.
Rows are models of the photographed roof fixtures. Grouped area sources serve
as computational stand-ins for the overlapping photometric distributions.
"""
import bpy
from math import pi, sin, cos, radians
from mathutils import Vector

QUADRANTS = ('NE','NW','SW','SE')
BPM = 148.
# Each cue is one of white broadcast, deep blue, maize or dim blue.
# The show moves clockwise in some passages, then locks to an all-bowl hit.
def cues(zone):
    cues={1:(1.,0.,0.)}
    def cue(beat,mode,level=1.,sweep=0,fade=4):
        f=241+round(60*24*beat/BPM+sweep)
        if f>961:return
        last=cues[max(cues)]
        if f-fade>max(cues):cues[f-fade]=last
        cues[f]=tuple(level if i==mode else 0. for i in range(3))
    cue(0,1,.85,zone*2,14)
    for b in range(4,72,4):
        if b<16:
            mode=2 if b==8 else 1
            cue(b,mode,1.,zone*3)
            cue(b+2,1,.69,zone*3,7)
        elif b<32:
            mode=1+int((b//4+zone)%2)
            cue(b,mode,1.,zone*3)
            cue(b+2,mode,.53,zone*3,10)
        elif b<44:
            cue(b,1 if b!=36 else 2,1.)
            cue(b+2,1,.74,fade=8)
        elif b<64:
            cue(b,2 if b in (44,52,60) else 1,1.,(3-zone)*2)
            cue(b+2,1,.65,(3-zone)*2,6)
        else:
            cue(b,2 if b==64 else 1,1.)
            cue(b+2,1,.82,fade=6)
    cue(72,0,1.,fade=11)
    return cues

def wire(dest,prop,idx,owner,bank,expression):
    f=dest.driver_add(prop,idx) if idx>=0 else dest.driver_add(prop)
    d=f.driver
    d.type='SCRIPTED'
    for var,key in (('W','White'),('B','Blue'),('M','Maize'),('p','Lighting preset'),('g','Intensity')):
        if var not in expression:continue
        v=d.variables.new()
        v.name=var
        v.type='SINGLE_PROP'
        v.targets[0].id=owner if var in ('p','g') else bank
        v.targets[0].data_path='["'+key+'"]'
    d.expression=expression
    return d

def three(a,b,c):
    return f'(({a}*W+{b}*B+{c}*M) if p==0 else {a} if p==1 else {b} if p==2 else {c} if p==3 else 0)'
def rgb(data,key,ctrl,bank,values):
    for j,(a,b,c) in enumerate(zip(*values)):
        wire(data,key,j,ctrl,bank,three(a,b,c))

def desk(col):
    panel=bpy.data.objects.new('GAME DAY  |  Lighting control',None)
    col.objects.link(panel)
    panel.empty_display_size=.03
    panel.location=(0,0,-4)
    panel['Lighting preset']=0
    panel.id_properties_ui('Lighting preset').update(min=0,max=4,default=0,description='0  Timed light show    1  Game white    2  Blue    3  Maize    4  Blackout')
    panel['Intensity']=1.
    panel.id_properties_ui('Intensity').update(min=0.,max=3.,default=1.,description='Brightness of the four LED banks')
    ctrls=[]
    for i,tag in enumerate(QUADRANTS):
        ob=bpy.data.objects.new('Lighting cues  /  '+tag,None)
        col.objects.link(ob)
        ob.parent=panel
        ob.empty_display_size=.01
        for f,weights in sorted(cues(i).items()):
            for n,w in zip(['White','Blue','Maize'],weights):
                ob[n]=w
                ob.keyframe_insert(data_path='["'+n+'"]',frame=f,group='Light show')
        for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        ctrls.append(ob)
    return panel,ctrls

class Frame:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.m=[]
    def box(self,o,x,y,z,m):
        n=len(self.v)
        for dz in (-z,z):
            self.v.extend([o-x-y+dz,o+x-y+dz,o+x+y+dz,o-x+y+dz])
        for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.f.append(tuple(n+j for j in face))
            self.m.append(m)
    def beam(self,p,q,r,m=0):
        v=(q-p)/2
        x=v.orthogonal().normalized()*r
        self.box((p+q)/2,x,v.cross(x).normalized()*r,v,m)
    def obj(self,col,title,mats):
        mesh=bpy.data.meshes.new(title)
        mesh.from_pydata(self.v,[],self.f)
        for mat in mats:mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.m)
        mesh.update()
        ob=bpy.data.objects.new(title,mesh)
        col.objects.link(ob)
        return ob

def roof(sx,sy,col):
    tip=92.1 if sx==1 else 89.65
    up=Vector((0,0,1))
    def point(x,s,h):
        if s<=45:return Vector((sx*(tip+x),sy*s,40.58+h))
        a=(s-45)/80
        return Vector((sx*(19+(tip+x-19)*cos(a)),sy*(45+(tip+x-19)*sin(a)),40.58+h))
    frame=Frame()
    for j in range(36):
        s=17.38+1.88*j
        for x,z,r,m in ((.11,2.02,.047,0),(.21,1.65,.038,0),(.45,.99,.033,1),(2.39,.08,.064,1),(1.98,.89,.026,0),(1.98,.50,.016,0)):
            frame.beam(point(x,s,z),point(x,s+1.88,z),r,m)
        frame.beam(point(.11,s,2.05),point(2.38,s,.05),.04)
        frame.beam(point(.11,s,2.05),point(.26,s,.05),.041)
        frame.beam(point(.11,s,2.05),point(.24,s+1.88,.05),.027,1)
        frame.beam(point(1.98,s,.07),point(1.98,s,.90),.023,0)
        frame.beam(point(.22,s,.05),point(2.62,s,.05),.065,1)
    for j in range(72):
        # Six fixtures per bay with separated banks, open sight gap at midfield.
        s=17.38+(j//6)*5.64+.695+(j%6)*.85
        yaw=(max(s-45,0)/80.)+(.04,.17,-.035,.11,-.055,.12)[j%6]
        pitch=radians((24,17,29,21,11,25)[j%6])
        x=Vector((sx*cos(yaw),sy*sin(yaw),0))
        y=up.cross(x)
        n=x*cos(pitch)+up*sin(pitch)
        z=n.cross(y)
        c=point(-.05,s,2.36+(.083 if j%3==1 else 0))
        def part(a,b,h,d,w,l,slot):
            frame.box(c+n*a+y*b+z*h,n*d*.5,y*w*.5,z*l*.5,slot)
        # Pivot, sealed cast housing, heat fins, visor and two multi-optic LED trays.
        frame.beam(point(.12,s,1.89),c+n*.17,.047,1)
        part(.108,0,0,.264,.623,.375,2)
        part(-.038,0,0,.043,.643,.389,0)
        part(-.064,0,0,.026,.624,.355,2)
        for k in range(-3,4):
            part(.271,.075*k,0,.083,.024,.305,1)
        for sign in (-1,1):
            part(.075,.325*sign,-.044,.18,.031,.35,0)
            part(-.159,.313*sign,.083,.185,.017,.184,1)
            part(-.087,.151*sign,0,.023,.282,.326,1)
            for a in (-1,1):
                for b in (-1,1):
                    part(-.105,.151*sign+a*.066,b*.075,.014,.12,.138,3)
        part(-.119,0,.203,.426,.688,.029,1)
        part(-.322,0,.191,.022,.683,.031,2)
    mats=[bpy.data.materials['Millwork | '+s] for s in ['Brushed alloy','Structure','Anodized frames','Brushed alloy']]
    obj=frame.obj(col,('N' if sy==1 else 'S')+('E' if sx==1 else 'W')+'  |  72 LED heads & service truss',mats)
    obj['Head count']=72
    return obj

def light_rig(scene,index,control,banks,rig):
    title=['Noon','Afternoon','Evening'][index]
    c=bpy.data.collections.new('14  Stadium lighting  |  '+title)
    scene.collection.children.link(c)
    for quadrant,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        tag=QUADRANTS[quadrant]
        bank=banks[quadrant]
        obj=rig[quadrant] if index==0 else rig[quadrant].copy()
        if index!=0:c.objects.link(obj)
        mat=bpy.data.materials.new('LED glass  /  '+title+'  /  '+tag)
        mat.diffuse_color=(.65,.77,.9,1)
        mat.cycles.emission_sampling='NONE'
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.45,.57,.66,1)
        bs.inputs['Roughness'].default_value=.27
        rgb(bs.inputs['Emission Color'],'default_value',control,bank,[(.805,.93,1.),(.003,.088,1.),(1.,.672,.007)])
        wire(bs.inputs['Emission Strength'],'default_value',-1,control,bank,'g*'+three([.21,2.,15.][index],27.,18.))
        obj.material_slots[3].link='OBJECT'
        obj.material_slots[3].material=mat
        def area(j,loc,target,size,angle,values,wash=False):
            name=('Bowl ' if wash else 'Field ')+tag+'  /  '+str(j+1).zfill(2)
            lamp=bpy.data.lights.new(name,'AREA')
            lamp.shape='DISK'
            lamp.size=size
            lamp.spread=radians(angle)
            light=bpy.data.objects.new(name,lamp)
            c.objects.link(light)
            light.location=loc
            light.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
            rgb(lamp,'color',control,bank,[(.872,.951,1.),(.00045,.039,1.),(1.,.686,.014)])
            wire(lamp,'energy',-1,control,bank,'g*'+three(*values))
        for j in range(6):
            station=22.+11.25*j
            a=max(0.,station-45.)/80.
            reach=69.4 if sx<0 else 71.68
            loc=(sx*(19+reach*cos(a)),sy*(station if station<=45 else 45+reach*sin(a)),42.92)
            area(j,loc,(sx*4,sy*(5.55+j*9.23),0),4.7,41,([0.,.027,.18][index]*(8000 if j<4 else 6150),1360.,750.))
        for j in range(4):
            area(j,(sx*(87-1.9*j),sy*(20+19*j),43.1),
                 (-sx*[74,65,43,8][j],sy*[12,51,84,104][j],17.),7,35,
                 ([0.,128.,3200.][index],46000.,5600.),True)
        # Re-illuminate each near sideline from the cross-bowl beam fans.
        for j,(x,y,tx,ty) in enumerate(((14,23,70,18),(13,49,65,61),(9,54,28,97))):
            area(j+4,(sx*x,sy*y,33.),(sx*tx,sy*ty,12.),14.,65.,
                 ([0.,0.,220.][index],9300.,980.),True)
    return c
