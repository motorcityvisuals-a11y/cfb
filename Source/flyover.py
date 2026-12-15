"""Stadium flyover. Original unarmed military display aircraft in ceremonial livery.
The animated collection is shared by all three times of day. Distances in metres.
"""
def install_flyover(scene):
    import bpy
    from math import pi, cos, sin, atan
    from mathutils import Vector

    col=bpy.data.collections.new('13  Flyover  |  ceremonial flight')
    scene.collection.children.link(col)
    def obj(name,data=None):
        instance=bpy.data.objects.new(name,data)
        col.objects.link(instance)
        return instance
    def mat(tag,hexcode,metal=.31,rough=.35,light=.056):
        m=bpy.data.materials.new('Air team  /  '+tag)
        rgb=tuple(((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
        m.diffuse_color=rgb
        if not m.use_nodes:m.use_nodes=True
        f=m.node_tree.nodes.get('Principled BSDF')
        for k,val in [('Base Color',rgb),('Metallic',metal),('Roughness',rough),
                      ('Emission Color',rgb),('Emission Strength',light)]:
            f.inputs[k].default_value=val
        return m
    navy=mat('Midnight lacquer','102D5B',.23,.21,.11)
    trim=mat('Yellow enamel','FFBC00',.18,.28,.12)
    milk=mat('Porcelain white','E8EDF1',.2,.31,.064)
    grey=mat('Dove grey','93A2AD',.41,.39,.04)
    graphite=mat('Airframe seams','243647',.56,.38,.01)
    jet=mat('Deep shadow','07132B',.21,.42,.008)
    steel=mat('Titanium','8295A4',.8,.29,.01)
    rim=mat('Chrome','DFE9F6',.76,.18,.01)
    blue=mat('Canopy','11283C',.63,.105,.022)
    glint=mat('Sky reflection','486B8B',.69,.13,.042)
    red=mat('Roundel bar','CD3037',.21,.26,.055)
    nav_red=mat('Port lamp','FD2808',.1,.2,24)
    nav_green=mat('Starboard lamp','00FD8C',.1,.2,26)
    nav_white=mat('Tail beacon','E9F4FF',.1,.2,42)
    tungsten=mat('Aft glint','FF7B13',.34,.29,.35)
    class Maker:
        def __init__(self):
            self.v=[];self.f=[];self.m=[];self.s=[];self.map={}
        def pts(self,xyz):
            a=len(self.v)
            self.v.extend(xyz)
            return list(range(a,len(self.v)))
        def poly(self,ids,m,smooth=False,reverse=False):
            self.f.append(ids[::-1] if reverse else ids)
            self.m.append(self.map.setdefault(m,len(self.map)))
            self.s.append(smooth)
        def face(self,xyz,m,reverse=False):self.poly(self.pts(xyz),m,False,reverse)
        def emit(self,n):
            mesh=bpy.data.meshes.new(n)
            mesh.from_pydata(self.v,[],self.f)
            for m in self.map:mesh.materials.append(m)
            mesh.polygons.foreach_set('material_index',self.m)
            mesh.polygons.foreach_set('use_smooth',self.s)
            mesh.update()
            return obj(n,mesh)
    def linear(rows,u):
        for a,b in zip(rows,rows[1:]):
            if u<=b[0]:
                t=(u-a[0])/(b[0]-a[0])
                return [v+t*(w-v) for v,w in zip(a[1:],b[1:])]
        return rows[-1][1:]
    def bird(number):
        b=Maker()
        def lamp(x,y,z,h,w,d,m):
            rings=[]
            for i in range(1,6):
                t=pi*(i/6-.5)
                rr=b.pts((x+h*cos(t)*cos(a*pi/6),y+w*cos(t)*sin(a*pi/6),z+d*sin(t)) for a in range(12))
                if rings:
                    for j in range(12):
                        b.poly([rings[-1][j-1],rings[-1][j],rr[j],rr[j-1]],m,True)
                rings.append(rr)
            b.poly(rings[0][::-1],m)
            b.poly(rings[-1],m)
        def loft(rows,paint,count=32,ox=0):
            prev=None
            for idx,(y,rx,rz,mid) in enumerate(rows):
                curr=b.pts((ox+rx*sin(t*2*pi/count),y,mid+rz*cos(t*2*pi/count)) for t in range(count))
                if prev:
                    for j in range(count):
                        a=(j+.5)*2*pi/count
                        m=paint(idx-1,a) if callable(paint) else paint
                        k=(j+1)%count
                        b.poly([prev[j],prev[k],curr[k],curr[j]],m,True)
                else:
                    b.poly(curr,graphite,False,True)
                prev=curr
            b.poly(curr,paint(idx-1,0) if callable(paint) else paint)
        # Sculpted, tapered body with continuous pinstripes.
        rows=[(-6.67,.65,.57,-.12),(-6.42,.723,.64,-.084),(-6.19,.734,.661,-.075),
              (-6.15,.743,.667,-.07),(-5.62,.827,.72,-.048),(-4.11,.956,.786,-.03),
              (-2.95,1.094,.88,-.011),(-2.86,1.112,.895,-.01),(-.2,1.164,.935,-.017),
              (1.4,1.11,.92,-.003),(2.16,.95,.86,-.007),(3.58,.802,.765,-.035),
              (4.95,.74,.659,-.048),(5.14,.714,.64,-.061),(5.2,.703,.632,-.068),
              (5.33,.684,.61,-.069),(5.45,.652,.581,-.073),(6.26,.502,.454,-.098),
              (7.13,.32,.305,-.115),(7.8,.113,.117,-.127),(7.91,.027,.033,-.124)]
        def color(n,a):
            flank=min(a,2*pi-a)*24/pi
            if n==0:return steel
            if n==1:return graphite
            if n==2:return rim
            if n==13:return milk
            if n==14:return trim
            if n>14:return trim if n>=18 else navy
            if 7<flank<10:return trim
            if 10<=flank<11:return navy
            return milk if flank>10 else navy
        loft(rows,color,48)
        # Hot metal aft lip surrounds a recessed dark tail and warm concentric glint.
        for y,a,r,c in [(-6.74,.622,.54,graphite),(-6.763,.564,.489,steel),
                        (-6.777,.526,.455,jet),(-6.784,.318,.275,tungsten),
                        (-6.795,.289,.248,graphite)]:
            loft([(y,a,r,-.12),(y+.032,a+.008,r+.008,-.12)],c)
            b.face([(a*sin(k*pi/16),y-.002,-.12+r*cos(k*pi/16)) for k in range(32)],c,True)
        # Two-place smoked canopy, sloping nose, metallic rims.
        bowl=[(.06,.20,.125,.855),(.39,.468,.318,.856),(1.1,.605,.587,.818),
              (1.49,.627,.668,.811),(1.55,.626,.674,.81),
              (2.32,.64,.718,.795),(3.01,.615,.69,.763),(3.13,.608,.673,.76),
              (3.89,.548,.59,.728),(4.06,.516,.548,.716),(4.141,.497,.519,.705),
              (4.46,.413,.38,.677),(4.93,.135,.118,.605),(4.966,.046,.042,.608)]
        def glazing(n,a):
            if n in (0,12):return navy
            if n in (3,6,9):return graphite
            if cos(a)<-.19:return navy
            return glint if .42<cos(a)<.77 and sin(a)<0 else blue
        loft(bowl,glazing,32)
        for s in [-1,1]:
            # Fairings at the shoulders and a thin line along each sill.
            loft([(-4.53,.132,.163,-.15),(-2.6,.412,.45,-.109),(-.44,.489,.519,-.126),
                  (1.89,.46,.438,-.127),(2.21,.386,.363,-.126),(2.285,.341,.329,-.125),
                  (2.297,.315,.304,-.125)],lambda n,a:jet if n>4 else rim if n==4 else navy if cos(a)>.1 else milk,24,s*.985)
            for row,after in zip(bowl[1:],bowl[2:]):
                y,r,h,z=row
                y1,r1,h1,z1=after
                b.face([(s*(r+.012),y,z-.02),(s*(r1+.012),y1,z1-.02),
                        (s*(r1+.012),y1,z1+.028),(s*(r+.012),y,z+.028)],rim,s<0)
        # Swept compound wings and horizontal stabilizers. The artwork follows
        # the surface of each panel on the upper and lower face.
        wing=[(.43,3.08,-3.54,.024,.26),(1.23,2.55,-3.64,.04,.22),
              (1.61,1.79,-3.59,.095,.19),(1.76,1.612,-3.585,.105,.18),
              (1.81,1.55,-3.58,.107,.18),(3.2,.304,-3.65,.184,.15),
              (4.2,-.513,-3.723,.225,.112),(4.24,-.541,-3.724,.228,.11),
              (4.78,-.942,-3.77,.261,.097),(5.01,-1.132,-3.78,.29,.091),
              (5.12,-1.198,-3.796,.315,.089),(5.95,-1.818,-3.82,.387,.065),
              (6.31,-2.11,-3.82,.423,.053),(6.46,-2.25,-3.799,.462,.042),
              (6.51,-2.53,-3.701,.47,.016)]
        tail=[(.441,-4.02,-6.038,.008,.129),(1.307,-4.48,-6.47,.058,.083),
              (2.81,-5.462,-6.933,.118,.071),(3.307,-5.874,-7.038,.175,.041),
              (3.473,-5.993,-7.044,.223,.026)]
        def plane(section,st,up,rows,x,t,zoff=0):
            lead,trail,z,h=linear(rows,x)
            return (st*x,lead*t+trail*(1-t),z+up*(h*section(t)+zoff))
        def air(x):return .05+.95*(max(0,sin(pi*x))**.665)*(1.21-.42*x)
        pp=(0,.042,.063,.164,.181,.196,.244,.328,.466,.512,.656,.755,.845,.901,.938,.982,1.)
        def wingcolor(i,k,up,tailplane=False):
            if tailplane:
                if i==3:return trim
                if k>13:return trim
                if k==12:return milk
                if k==3:return graphite
                return navy if up==1 else milk
            if i>10:return trim
            if i==9:return milk
            if i==8:return navy
            if i==7:return trim
            if i in (3,6) or k in (3,):return graphite if up<0 else grey
            if k==14:return milk
            if k>=15:return trim
            if k==13:return navy
            if k==1:return trim if up==1 else navy
            return navy if up==1 else milk
        for s in (-1,1):
            for lines in (wing,tail):
                stripes=[]
                for up in (1,-1):
                    bands=[b.pts(plane(air,s,up,lines,x,t) for t in pp) for x,*_ in lines]
                    stripes.append(bands)
                    for idx in range(len(bands)-1):
                        for k in range(len(pp)-1):
                            b.poly([bands[idx][k],bands[idx+1][k],bands[idx+1][k+1],bands[idx][k+1]],wingcolor(idx,k,up,lines is tail),True,s*up<0)
                a,d=stripes
                for p in [0,-1]:
                    for idx in range(len(a)-1):
                        b.poly([a[idx][p],d[idx][p],d[idx+1][p],a[idx+1][p]],trim if p else navy,False,(s>0)==bool(p))
                for k in range(len(pp)-1):
                    b.poly([a[-1][k],d[-1][k],d[-1][k+1],a[-1][k+1]],trim,False,s<0)
            lamp(s*6.492,-2.676,.47,.086,.234,.084,nav_red if s<0 else nav_green)
            lamp(s*6.431,-3.58,.46,.057,.124,.054,nav_white)
            # Roundel and two striped bars on the inner wing.
            for up in (1,-1):
                if s==up: continue
                def badge(x,y,h=0):
                    x+=3.02
                    y-=1.68
                    rear,front,*_=linear(wing,x)
                    return plane(air,s,up,wing,x,(y-front)/(rear-front),.027+h)
                def rectangle(x0,x1,y0,y1,h,c):
                    b.face([badge(x0,y0,h),badge(x1,y0,h),badge(x1,y1,h),badge(x0,y1,h)],c,s*up<0)
                rectangle(-1.004,1.004,-.244,.244,0,navy)
                rectangle(-.968,.968,-.198,.198,.009,milk)
                rectangle(-.96,.96,-.057,.057,.017,red)
                def disc(r,h,c):
                    center=badge(0,0,h)
                    for k in range(28):
                        b.face([center,badge(r*cos(k*pi/14),r*sin(k*pi/14),h),badge(r*cos((k+1)*pi/14),r*sin((k+1)*pi/14),h)],c,s*up<0)
                disc(.596,.03,milk)
                disc(.56,.042,navy)
                star=[badge((.508 if j%2==0 else .201)*sin(j*pi/5),(.508 if j%2==0 else .201)*cos(j*pi/5),.069) for j in range(10)]
                b.face(star,milk,s*up>0)
        # A single tall swept fin with gold crest, squadron number and star.
        fin=[(.16,-2.21,-6.266,.16),(.663,-2.883,-6.39,.132),
             (1.354,-3.937,-6.474,.105),(2.696,-5.055,-6.635,.062),
             (2.754,-5.087,-6.641,.062),(3.151,-5.471,-6.691,.039),
             (3.179,-5.611,-6.684,.036)]
        def tip(s,y,z,off=0):
            _,_,x=linear(fin,z)
            return (s*(x+off),y,z)
        def finp(s,row,t):
            z,a,b,h=row
            return tip(s,b+(a-b)*t,z)
        tt=(0,.103,.187,.234,.779,.93,1.)
        for s in [-1,1]:
            for k,(cur,nxt) in enumerate(zip(fin,fin[1:])):
                for j,(a,a1) in enumerate(zip(tt,tt[1:])):
                    color=trim if k>3 or j==5 else milk if k==3 else graphite if j==2 else navy
                    b.face([finp(s,cur,a),finp(s,cur,a1),finp(s,nxt,a1),finp(s,nxt,a)],color,s<0)
            # Squadron number, drawn locally as a compact block stencil.
            glyphs={1:('010','110','010','010','111'),2:('111','001','111','100','111'),
                    3:('111','001','111','001','111'),4:('101','101','111','001','001')}
            for j,bits in enumerate(glyphs[number]):
                for k,c in enumerate(bits):
                    if c=='0':continue
                    y=-5.495+s*(k-1)*.19
                    z=2.38-.195*j
                    b.face([tip(s,y+s*du,z+dv,.031) for du,dv in [(-.096,-.099),(.096,-.099),(.096,.099),(-.096,.099)]],trim)
            z=1.129
            for n in range(3):
                y=-5.874+n*.612
                star=[tip(s,y+s*(.238 if j%2==0 else .09)*sin(j*pi/5),z+(.238 if j%2==0 else .09)*cos(j*pi/5),.035) for j in range(10)]
                b.face(star,milk,True)
        for k,(cur,nxt) in enumerate(zip(fin,fin[1:])):
            for u in [0.,1.]:
                b.face([finp(-1,cur,u),finp(1,cur,u),finp(1,nxt,u),finp(-1,nxt,u)],trim if u else graphite,bool(u))
        b.face([finp(-1,fin[-1],0),finp(1,fin[-1],0),finp(1,fin[-1],1),finp(-1,fin[-1],1)],trim)
        lamp(0,-6.63,3.166,.091,.104,.082,nav_white)
        return b.emit('Flight  /  %02d  •  display jet'%number)

    # Shared transform keeps the diamond aligned while each airframe has
    # independent subtle rocking. All cues use native keys, with no handlers.
    flight=obj('Flight  /  ceremonial pass')
    flight.empty_display_size=4
    flight['Direction']='South end to north end'
    flight['Midfield frame']=121
    for n,(x,y,z) in enumerate([(0,17,.7),(-15,0,.06),(15,0,-.14),(0,-17,-.68)],1):
        craft=bird(n)
        craft.parent=flight
        craft.location=(x,y,z)
        for frame in range(1,282,8):
            t=(frame-121)/24
            craft.rotation_euler=(.019+.011*sin(n*1.1+1.11*t),
                .04*cos(n*2.71+.92*t)+.026*sin(n+.5*t)+.012*sin(2.8*t+n),
                .012*cos(.6*t+1.2*n))
            craft.keyframe_insert('rotation_euler',frame=frame)
        for frame,hidden in [(1,False),(281,True)]:
            craft.hide_render=hidden
            craft.hide_viewport=hidden
            craft.keyframe_insert('hide_render',frame=frame)
            craft.keyframe_insert('hide_viewport',frame=frame)

    def cam(name,lens):
        body=bpy.data.cameras.new(name)
        body.clip_start=.25
        body.clip_end=3500
        body.lens=lens
        body.passepartout_alpha=.86
        return obj(name,body)
    def face(cam,target,frame=None):
        d=Vector(target)-cam.location
        q=d.to_track_quat('-Z','Y')
        cam.rotation_mode='QUATERNION'
        if q.dot(cam.rotation_quaternion)<0:q.negate()
        cam.rotation_quaternion=q
        if frame is not None:cam.keyframe_insert('rotation_quaternion',frame=frame)
    overhead=cam('10   Flyover  |  The Big House',27)
    overhead.location=(-9,-3,242)
    face(overhead,(0,0,79))
    shoulder=cam('11   Flyover  |  Diamond',29)
    fan=cam('12   Flyover  |  West stands',26)
    fan.location=(-62,0,16)
    front=cam('13   Flyover  |  Lead',41)
    front.parent=flight
    front.data.clip_end=105

    for frame in range(1,282,4):
        dt=frame-121
        t=dt/24
        rise=max(t-1.5,0)
        flight.location=(0,4.6*dt,150+rise*rise*2.5)
        flight.rotation_euler=(atan(5*rise/110.4),0,0)
        flight.keyframe_insert('location',frame=frame)
        flight.keyframe_insert('rotation_euler',frame=frame)
        # Pan through the approach and let the group cross the frame.
        overhead.location.y=-3+88*sin(atan(dt/34))
        overhead.keyframe_insert('location',frame=frame)
        # Ease the tight tracking view to a stop above each scoreboard.
        follow_y=4.6*dt/(1+(dt/16)**6)**(1/6)
        arc=.775+.178*sin(atan(t))
        shoulder.location=(-9*cos(arc),follow_y+9*sin(arc),212+4*sin(.7*t))
        shoulder.keyframe_insert('location',frame=frame)
        face(shoulder,(0,follow_y,150),frame)
        # A second moving view stays with the lead plane.
        arc=.76+.13*sin(.7*t)
        front.location=(-22*cos(arc),17+22*sin(arc),4.8+1.55*sin(t))
        front.keyframe_insert('location',frame=frame)
        face(front,(0,17,.74),frame)
        # Spectator zooms in, then tilts back to the stadium on departure.
        settle=min(1,max(0,(frame-186)/78))
        settle=settle**2*(3-2*settle)
        upward=flight.location-Vector((0,0,26*(1-1/(1+(dt/30)**4))))
        view=(upward-fan.location).normalized().lerp((.38,.92,-.12),settle)
        face(fan,fan.location+view,frame)
        fan.data.lens=26+34/(1+(dt/31)**2)
        fan.data.keyframe_insert('lens',frame=frame)
    scene.frame_set(scene.frame_current)
    return col
