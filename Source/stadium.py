"""Michigan Stadium, Ann Arbor. Run this file from Blender's Python console or with -P.
A new scene is built. The existing scene and all its contents are retained.
Coordinates in metres. East is X, north is Y. Z=0 at the field.
"""
import bpy, math, random, os
from math import sqrt, pi, cos, sin, atan2, radians
from mathutils import Vector, Matrix
from pathlib import Path
ROOT = Path(__file__).resolve().parent
scene = bpy.data.scenes.new('Michigan Stadium  •  Ann Arbor')
if bpy.context.window:
    bpy.context.window.scene = scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
scene['Site'] = '1201 S Main Street, Ann Arbor, Michigan'
scene['Orientation'] = 'X east · Y north · Z above field in metres'
scene['Model'] = 'Interpretive architectural study from public photographs and U-M design drawings. Dimensions beyond the field are approximate.'
collections, materials, fonts, letters = {}, {}, {}, []

def coll(name):
    if not isinstance(name,str): return name
    if name not in collections:
        c=bpy.data.collections.new(name)
        scene.collection.children.link(c)
        collections[name]=c
    return collections[name]

def linear(h):
    if type(h)!=str: return tuple(h[:3])+(1.0,)
    h=h.strip('#')
    def f(c):
        x=int(c,16)/255
        return x/12.92 if x<=0.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(h[i:i+2]) for i in [0,2,4])+(1.,)

def mat(name,hexcolor,metallic=0,roughness=0.5,emission=0):
    if name in materials: return materials[name]
    m=bpy.data.materials.new(name)
    materials[name]=m
    color=linear(hexcolor)
    m.diffuse_color=color
    m.metallic=metallic
    m.roughness=roughness
    if not m.use_nodes: m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',color),('Metallic',metallic),('Roughness',roughness)]:
        n.inputs[k].default_value=v
    if emission:
        n.inputs['Emission Color'].default_value=color
        n.inputs['Emission Strength'].default_value=emission
    return m

_CAPS=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
class Batch:
    def __init__(self,collection):
        self.c=coll(collection)
        self.clear()
    def clear(self):
        self.v,self.f,self.ids,self.lookup=[],[],[],{}
        self.smooth=[]
    def face(self,pts,material):
        pts=list(pts)
        k=len(self.v)
        self.v.extend(pts)
        self.f.append(tuple(range(k,k+len(pts))))
        self.ids.append(self.lookup.setdefault(material,len(self.lookup)))
    def shell(self,vs,fs,material):
        k=len(self.v)
        self.v.extend(vs)
        self.f.extend(tuple(i+k for i in f) for f in fs)
        self.ids.extend([self.lookup.setdefault(material,len(self.lookup))]*len(fs))
    def box(self,center,size,material,angle=0):
        x,y,z=center
        a,b,h=(d*.5 for d in size)
        co,si=cos(angle),sin(angle)
        xy=[(x+u*co-v*si,y+u*si+v*co) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))]
        self.shell([(u,v,w) for w in (z-h,z+h) for u,v in xy],_CAPS,material)
    def rod(self,p1,p2,radius,material,sides=8):
        a,b=Vector(p1),Vector(p2)
        ax=b-a
        if ax.length < 1e-6: return
        ax.normalize()
        u=ax.orthogonal().normalized()*radius
        v=ax.cross(u)
        ring=[cos(i*2*pi/sides)*u+sin(i*2*pi/sides)*v for i in range(sides)]
        fs=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        self.smooth.extend(range(len(self.f),len(self.f)+sides))
        fs.extend([tuple(reversed(range(sides))),tuple(range(sides,2*sides))])
        self.shell([tuple(p+d) for p in (a,b) for d in ring],fs,material)
    def sphere(self,center,radius,material):
        x,y,z=center
        rx,ry,rz=(radius,)*3 if isinstance(radius,(float,int)) else radius
        vs=[(x+rx*math.cos(t)*cos(i*pi/4),y+ry*math.cos(t)*sin(i*pi/4),z+rz*sin(t)) for t in (-pi/3,-pi/6,0,pi/6,pi/3) for i in range(8)]+[(x,y,z-rz),(x,y,z+rz)]
        fs=[(i,i//8*8+(i+1)%8,i//8*8+(i+1)%8+8,i+8) for i in range(32)]
        fs+=[(40,(i+1)%8,i) for i in range(8)]+[(41,i+32,(i+1)%8+32) for i in range(8)]
        self.smooth.extend(range(len(self.f),len(self.f)+len(fs)))
        self.shell(vs,fs,material)
    def finish(self,name):
        if not self.f: return None
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in self.lookup: me.materials.append(m)
        if len(self.lookup)>1: me.polygons.foreach_set('material_index',self.ids)
        if self.smooth:
            flags=bytearray(len(self.f))
            for i in self.smooth: flags[i]=1
            me.polygons.foreach_set('use_smooth',flags)
        me.update()
        ob=bpy.data.objects.new(name,me)
        self.c.objects.link(ob)
        self.clear()
        return ob

# The university mark has a 1.40625 width-to-height ratio.
outline=[(0,0),(16,0),(16,7),(12,7),(12,20),(22.5,7.6),(33,20),(33,7),(29,7),(29,0),(45,0),(45,7),(41,7),(41,25),(45,25),(45,32),(32.4,32),(22.5,20.4),(12.6,32),(0,32),(0,25),(4,25),(4,7),(0,7)]
def block_m(b,center,width,right,up,material):
    C,R,U=Vector(center),Vector(right),Vector(up)
    b.face([tuple(C+((x-22.5)*R+(y-16)*U)*(width/45)) for x,y in outline],material)

def label(collection_name,name,text,center,width,height,right,up,material,font='Arial Black.ttf',depth=0.006):
    cd=bpy.data.curves.new(name,type='FONT')
    cd.body=text
    cd.align_x='CENTER'
    cd.align_y='CENTER'
    cd.resolution_u=5
    cd.extrude=depth*.5
    if font not in fonts:
        path=Path('/System/Library/Fonts/Supplemental')/font
        if path.exists(): fonts[font]=bpy.data.fonts.load(str(path),check_existing=True)
    if font in fonts: cd.font=fonts[font]
    cd.materials.append(material)
    ob=bpy.data.objects.new(name,cd)
    coll(collection_name).objects.link(ob)
    R,U=Vector(right).normalized(),Vector(up).normalized()
    ob.matrix_world=Matrix((R,U,R.cross(U))).transposed().to_4x4()
    ob.location=center
    letters.append((ob,width,height,R,U))
    return ob

def fit_text():
    bpy.context.view_layer.update()
    for ob,w,h,r,u in letters:
        bbox=[Vector(v) for v in ob.bound_box]
        low,high=bbox[0],bbox[6]
        sx=w/max(.0001,high.x-low.x)
        sy=h/max(.0001,high.y-low.y)
        ob.scale=(sx,sy,1)
        ob.location-=r*(high.x+low.x)*.5*sx+u*(high.y+low.y)*.5*sy
    for font in fonts.values():
        if not font.packed_file: font.pack()
    bpy.context.view_layer.update()

def run_module(name):
    source=ROOT/(name+'.py')
    exec(compile(source.read_text(),str(source),'exec'),globals())
    globals()['build_'+name]()
    print('Built',name,len(scene.objects),flush=True)

for module in globals().get('parts',['field','bowl','pavilions','boards','site','finishes','lighting']):
    run_module(module)
fit_text()
if scene.camera and bpy.context.window:
    for ar in bpy.context.window.screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active
            sp.overlay.show_overlays=False
            sp.clip_start=.55
            sp.clip_end=4000
            sp.shading.type='SOLID'
            sp.shading.light='STUDIO'
            sp.shading.color_type='MATERIAL'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='WORLD'
            sp.shading.curvature_ridge_factor=1
            sp.shading.curvature_valley_factor=1
            sp.region_3d.view_distance=310
            sp.region_3d.view_location=(0,0,12)
            sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=32
            sp.shading.studio_light='paint.sl'
            sp.shading.show_object_outline=False
            sp.shading.cavity_valley_factor=.65
            sp.shading.cavity_ridge_factor=.35
bpy.context.view_layer.update()
stats={'objects':len(scene.objects),'faces':sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),'materials':len(materials)}
print(stats,flush=True)
