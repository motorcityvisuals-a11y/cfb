# The perimeter is swept along straight sidelines, circular quadrants and straight ends.
R0=16.85
MID=68
NROWS=96
LANDING=2.42
PITCH=(75-R0-LANDING)/NROWS
R1=R0+PITCH*MID
R2=R1+LANDING
def row_r(i):
    return R0+PITCH*i+(LANDING if i>=MID else 0)
def row_z(i):
    if i<=MID: return 1.54+.188*i+.000538*i*i
    return row_z(MID)+(25.3-row_z(MID))*(i-MID)/(NROWS-MID)

def sector(r,j):
    q,k=divmod(j,11)
    half=64+pi*r*.5
    if q%2: k=11-k
    s=12.9*k if k<4 else half-12.9*(11-k) if k>=10 else 45+r*(k-3.5)*pi/12
    return half*q+(half-s if q%2 else s)

def ring(r,s,z):
    l=64+pi*.5*r
    q=int(s//l)%4
    t=s%l
    if q%2: t=l-t
    if t<45: x,y=19+r,t
    elif t>l-19: x,y=l-t,45+r
    else:
        a=(t-45)/r
        x,y=19+r*cos(a),45+r*sin(a)
    return (-x if q in (1,2) else x,-y if q>=2 else y,z)
def pos(r,j,d,z):
    return ring(r,sector(r,j)+d,z)
def pj(r,j,u,z,a=0,b=0):
    s=sector(r,j)+a
    return ring(r,s+u*(sector(r,j+1)-b-s),z)

def slab(b,j,ra,za,rb,zb,m,a=0,c=0,n=None,u0=0,u1=1):
    # traversal along the tier, then radially inwards
    if n is None: n=6 if 3<=j%11<10 and (j//11)%2==0 or 1<=j%11<8 and (j//11)%2==1 else 1
    aa,bb=pj(ra,j,u0,za,a,c),pj(rb,j,u0,zb,a,c)
    for i in range(n):
        u=u0+(u1-u0)*(i+1)/n
        x,y=pj(ra,j,u,za,a,c),pj(rb,j,u,zb,a,c)
        b.face([aa,bb,y,x],m)
        aa,bb=x,y

def band(b,j,r,z,h,t,m,a=0,c=0,n=None):
    slab(b,j,r,z,r,z+h,m,a,c,n)
    slab(b,j,r,z+h,r+t,z+h,m,a,c,n)
    slab(b,j,r+t,z+h,r+t,z,m,a,c,n)
    slab(b,j,r+t,z,r,z,m,a,c,n)
    for k,offset in [(j,a),(j+1,-c)]:
        vs=[pos(R,k,offset,Z) for R,Z in ((r,z),(r+t,z),(r+t,z+h),(r,z+h))]
        b.face(vs if k==j else vs[::-1],m)

def build_bowl():
    global brick,limestone,alum,iron,night,maize,pavement,railing,concrete
    rng=random.Random(1927)
    brick=mat('Brick | Stadium red','#AC6046',0,.78)
    limestone=mat('Indiana limestone','#DACDB9',0,.77)
    alum=mat('Mill finish • aluminium','#AFBAC3',.56,.39)
    iron=mat('Structural steel • graphite blue','#35475A',.46,.45)
    night=mat('Enamel • Michigan blue','#071F41',.22,.37)
    maize=mat('Enamel • Michigan maize','#FFCC08',.1,.39)
    pavement=mat('Concrete | Apron','#BCB5A8',0,.86)
    concrete=mat('Concrete | Riser','#888989',0,.9)
    tread=mat('Concrete | Seating base','#787F86',0,.85)
    railing=mat('Anodised handrail','#D6DBDE',.4,.36)
    stair_tread=mat('Concrete | Aisle steps','#DAD5C9',.02,.8)
    black=mat('Deep reveals','#0A1420',0,.9)
    red=mat('Track | Rubber','#9E493B',0,.86)
    bronze=mat('Impact pad • umber','#572F29',0,.64)
    posts=mat('Rail steel • upper deck','#7D8FA1',.47,.48)
    seats=[mat('Bench • lower %02d'%i,h,.36,.42) for i,h in enumerate(('#8494A7','#7388A0','#7E91AA','#8699AF','#7A8BA0'))]
    silver=[mat('Bench • upper %02d'%i,h,.4,.43) for i,h in enumerate(('#94AEC4','#A4BACD','#9FB4C8'))]
    navy=mat('Bench • navy blue','#1F436F',.15,.46)
    gold=mat('Bench • maize','#FFD11C',.13,.42)
    ticks=mat('Seat numeral plates','#D6DCE0',.3,.46)
    b=Batch('02  Seating bowl  |  terraces')
    c=Batch('03  Bleachers  |  aluminium & enamel')
    d=Batch('03  Bleachers  |  aluminium & enamel')
    w=Batch('02  Seating bowl  |  terraces')
    g=Batch('02  Seating bowl  |  terraces')
    e=Batch('02  Seating bowl  |  terraces')
    # Warm-up apron and retaining wall. Opening at the east 50.
    w.face([ring(R0+.12,k*4*(64+(R0+.12)*pi*.5)/240,-.035) for k in range(240)],red)
    w.finish('Rubber perimeter • team circulation')
    for j in range(44):
        a=2.45 if j==0 else 0
        t=2.45 if j==43 else 0
        band(w,j,R0-.44,-.08,1.76,.49,brick,a,t)
        band(w,j,R0-.49,1.68,.12,.59,limestone,a,t)
        band(w,j,R0-.54,0,.91,.107,bronze,a,t)
        band(w,j,R0-.575,.9,.07,.15,bronze,a,t)
        for u in (.1,.9):
            x,y,z=pj(R0-.49,j,u,1.72,a,t)
            g.rod((x,y,z),(x,y,z+.68),.035,iron)
        for h in (2.06,2.39):
            pts=[pj(R0-.49,j,i/6,h,a,t) for i in range(7)]
            for p,q in zip(pts,pts[1:]):g.rod(p,q,.028,iron,6)
        x,y,z=pos(R0-.26,j,a,1.73)
        if j: w.rod((x,y,z-.12),(x,y,z+.29),.21,brick,8)
    w.finish('Field wall • face brick, padding & stone coping')
    g.finish('Front row safety rails')
    def cut(j,i):
        if j%44==0 and i<19: return 2.46
        if MID<=i<MID+9: return 2.13
        return .72 if i>=MID else .61
    def stripes(j,i,start,end,m):
        if j not in (0,1,42,43) or i>=MID+9: return [(start,end,m)]
        # Horizontal intersections of the maize seating graphic with each row
        v=(i-8+.5)/54*32
        splits=[]
        if 0<=v<=32:
            for (u1,v1),(u2,v2) in zip(outline,outline[1:]+outline[:1]):
                if min(v1,v2)<=v<max(v1,v2):
                    splits.append((u1+(v-v1)*(u2-u1)/(v2-v1)-22.5)*33.5/45)
        low=12.9*(j if j<2 else j-44)
        ys=[low+start,low+end]
        for s in [-20.4,20.4,*splits]:
            if ys[0]<s<ys[1]: ys.append(s)
        out=[]
        for x,y in zip(sorted(ys),sorted(ys)[1:]):
            mid=(x+y)*.5
            yellow=(abs(mid)>20.4 or i<8 or i>=MID or sum(1 for s in splits if s<mid)%2)
            out.append((x-low,y-low,gold if yellow else navy))
        return out
    for j in range(44):
        corner=3<=j%11<10 if j//11%2==0 else 1<=j%11<8
        qname=('North-east','North-west','South-west','South-east')[j//11]
        for i in range(NROWS):
            r=row_r(i)
            z=row_z(i)
            a,t=cut(j,i),cut(j+1,i)
            ra,rb=r+.24,r+.55
            mid=(ra+rb)/2
            length=sector(mid,j+1)-sector(mid,j)
            n=6 if corner else 1
            slab(b,j,r,z,r+PITCH,z,tread,a,t,n)
            slab(b,j,r+PITCH,z,r+PITCH,row_z(i+1),concrete,a,t,n)
            m=rng.choice(silver if i>=MID else seats)
            for l,h,color in stripes(j,i,a+.045,length-t-.045,m):
                if h-l<.01:continue
                band(c,j,ra,z+.338,.074,rb-ra,color,l,length-h,n)
            # continuous folded support and intermittent bench feet
            slab(c,j,r+.425,z,r+.425,z+.338,iron,a+.1,t+.1,n)
            for f in (.025,.975):
                x,y,_=pj(mid,j,f,z,a,t)
                c.box((x,y,z+.17),(.068,.068,.34),alum)
            # one small metal number plate per seating place
            cnt=round((length-t-a)/.465)
            for k in range(cnt):
                s=sector(mid,j)+a+(k+.5)*(length-a-t)/cnt
                x,y,z1=ring(mid,s,z+.414)
                v1=Vector(ring(mid,s+.03,z1))-Vector((x,y,z1))
                v2=Vector((v1.y,-v1.x,0))*.57
                P=Vector((x,y,z1))
                d.face([P-v1-v2,P-v1+v2,P+v1+v2,P+v1-v2],ticks)
        if j%11==10:
            b.finish(qname+' • concrete treads & risers')
            c.finish(qname+' • 96 rows, folded bench sections')
            d.finish(qname+' • seat number plates')
    # The radial stair flights run through the deck except where they flank tunnels.
    for j in range(44):
        for i in range(NROWS):
            r,z=row_r(i),row_z(i)
            dz=row_z(i+1)-z
            a=cut(j,i)
            if j==0 and i<19: continue
            spans=[(-a,a)] if a<1 else [(-a,-1.22),(1.22,a)]
            for lo,hi in spans:
                for n in range(2):
                    r1=r+n*PITCH*.5
                    r2=r1+PITCH*.5
                    zh=z+dz*n*.5
                    b.face([pos(r1,j,lo,zh),pos(r2,j,lo,zh),pos(r2,j,hi,zh),pos(r1,j,hi,zh)],stair_tread)
                    b.face([pos(r2,j,lo,zh),pos(r2,j,lo,zh+dz*.5),pos(r2,j,hi,zh+dz*.5),pos(r2,j,hi,zh)],pavement)
            if i%5==1 and ((i<63 and (j or i>=19)) or 77<=i<=91):
                p=Vector(pos(r+.08,j,0,z))
                q=Vector(pos(r+PITCH*3.72,j,0,row_z(i+3)))
                H=Vector((0,0,.86))
                for x,y in [(p,p+H),(p+H,q+H),(q,q+H)]:
                    g.rod(x,y,.032,railing,6)
        slab(e,j,R1,row_z(MID),R2,row_z(MID),pavement)
        band(e,j,R1-.08,row_z(MID)-.5,.58,.22,night,.78,.78)
        N=7
        for u in range(N+1):
            p=Vector(pj(R1+.06,j,u/N,row_z(MID),.78,.78))
            g.rod(p,p+Vector((0,0,1.06)),.028,railing,6)
            if u:
                for h in (.49,1.06):
                    v=Vector((0,0,h))
                    g.rod(prev+v,p+v,.032,railing,6)
            prev=p
        z=row_z(MID)
        r3=row_r(MID+9)
        for s in (-1,1):
            e.face([pos(R2,j,s*1.22,z),pos(r3,j,s*1.22,z),pos(r3,j,s*1.22,z+2.87),pos(R2,j,s*1.22,z+.25)],concrete)
            points=[]
            for ii in range(10):
                p=Vector(pos(row_r(MID+ii),j,s*1.22,row_z(MID+ii)))
                if ii%3==0:g.rod(p,p+Vector((0,0,.93)),.04,railing,6)
                points.append(p+Vector((0,0,.93)))
            g.rod(points[0],points[-1],.045,railing)
            g.rod(points[0]-Vector((0,0,.47)),points[-1]-Vector((0,0,.47)),.029,railing)
        e.face([pos(R2,j,-1.22,z),pos(r3,j,-1.22,z),pos(r3,j,1.22,z),pos(R2,j,1.22,z)],pavement)
        e.face([pos(r3,j,-1.22,z),pos(r3,j,-1.22,z+2.7),pos(r3,j,1.22,z+2.7),pos(r3,j,1.22,z)],black)
        x,y,_=pos(r3,j,0,z)
        tangent=(Vector(pos(r3,j,.1,z))-Vector(pos(r3,j,-.1,z))).normalized()
        angle=atan2(tangent.y,tangent.x)
        e.box((x,y,z+2.57),(2.6,.39,.41),night,angle)
        center=Vector((x,y,z+2.57))+Vector((-tangent.y,tangent.x,0))*.205
        letter=str((44-j)%44+1)
        label('02  Seating bowl  |  terraces','Portal '+letter,letter,center,.165*len(letter),.24,-tangent,(0,0,1),maize)
    b.finish('44 radial aisles • half steps')
    e.finish('Main cross aisle • 44 entry portals')
    g.finish('Aisle grab rails & upper landings')

    # East sideline tunnel, brick abutments and a pitched concrete ramp.
    x=19+R0
    end=x+PITCH*19
    crest=row_z(19)
    for s in (-1,1):
        for i in range(19):
            h=row_z(i)
            x0=x+i*PITCH
            w.box((x0+PITCH*.5,2.35*s,h*.5),(PITCH+.01,.22,h+.02),brick)
            w.box((x0+PITCH*.5,2.35*s,h+.053),(PITCH+.018,.26,.09),limestone)
        w.rod((x,2.32*s,2.47),(end,2.32*s,crest+.87),.052,railing)
        for i in range(0,19,3):
            q=(x+i*PITCH,2.32*s,row_z(i))
            w.rod(q,(q[0],q[1],q[2]+1),.035,railing)
        w.face([(end,s*2.25,0),(89,s*2.25,16.7),(89,s*2.25,20.6),(end,s*2.25,crest)],brick)
        w.rod((end,s*2.15,2.4),(86.7,s*2.15,16.97),.06,railing)
    w.box((end+.065,0,crest-.27),(.43,4.98,.56),night)
    label('02  Seating bowl  |  terraces','Tunnel • lintel','GO BLUE',(end-.165,0,crest-.25),2.36,.31,(0,-1,0),(0,0,1),maize)
    w.face([(x-.65,-2.48,-.013),(end,-2.48,1.1),(end,2.48,1.1),(x-.65,2.48,-.013)],red)
    w.face([(end,-2.45,1.1),(89,-2.45,16.79),(89,2.45,16.79),(end,2.45,1.1)],red)
    w.face([(end,-2.45,crest-.12),(89,-2.45,20.3),(89,2.45,20.3),(end,2.45,crest-.12)],concrete)
    for i in range(6):
        w.box((end+1+6.8*i,0,crest+.06+2.47*i),(.19,1.7,.08),mat('Service lamps','#FFF6E3',.04,.38,2))
    w.finish('East tunnel • players’ ramp & coping')
    # The upper risers are carried on an exposed system of steel bents.
    for j in range(44):
        band(e,j,75,25.18,1.12,.24,night)
        band(e,j,74.95,26.3,.085,.37,maize)
        band(e,j,75,23.77,1.406,.24,night)
        slab(e,j,74.99,23.77,71.7,22.87,iron)
        slab(e,j,71.7,22.87,row_r(77),19.14,iron)
        slab(e,j,row_r(77),19.14,R2,16.51,iron,1.23,1.23)
        for h in (24.1,24.5,24.9,25.3,25.7,26.1):
            slab(e,j,75.25,h,75.25,h+.054,iron)
        for k in range(4):
            t1=k*.25
            t2=(k+1)*.25
            P=lambda r,t,z:pj(r,j,t,z)
            if j or k:
                for r,top in [(72.7,23.24),(64.3,19.15)]:
                    if k==0 and r<70: continue
                    X,Y,_=P(r,t1,16.79)
                    w.box((X,Y,17.08),(.64,.64,.56),concrete)
                    w.box((X,Y,(top+17.2)/2),(.24,.27,top-17.2),iron)
            w.rod(P(72.7,t1,22.35),P(72.7,t2,22.35),.095,iron,6)
            w.rod(P(72.7,t1,23.05),P(72.7,t2,23.05),.13,iron,6)
            for k1 in range(4):
                w.rod(P(72.7,t1+k1/16,23.09 if k1%2 else 22.35),P(72.7,t1+(k1+1)/16,22.35 if k1%2 else 23.09),.059,posts,5)
            if k: w.rod(P(59.7,t1,16.78),P(73,t1,23.09),.2,iron,6)
            w.rod(P(65,t1,18.97),P(72.7,t1,22.4),.125,posts,6)
            if k==0 and j not in [0,1,2,21,22,23,42,43]:
                p=P(72.7,t1,17)
                q=P(72.7,t2,22.39)
                w.rod(p,q,.063,posts,6)
        if 4<=j<=17 or 26<=j<=39:
            for n in range(4):
                r=65.3
                a=n/4
                h=(n+1)/4
                e.face([pj(r,j,a,16.8),pj(r,j,h,16.8),pj(r,j,h,20.4),pj(r,j,a,20.4)],brick)
    e.finish('Navy parapet • maize cap & cantilevered soffit')
    w.finish('Perimeter steel • bents and open-web girders')
    # Furniture at each team area.
    for s in (-1,1):
        for y in (-22.6,-16.5,-10.4,-4.3,4.3,10.4,16.5,22.6):
            x=s*29.38
            w.box((x,y,.465),(.46,5.64,.085),alum)
            w.box((x+s*.243,y,.731),(.085,5.64,.404),night)
            w.box((x+s*.243,y,.94),(.093,5.65,.04),alum)
            for delta in (-2.35,0,2.35):
                w.box((x,y+delta,.07),(.75,.143,.11),iron)
                w.box((x,y+delta,.254),(.11,.11,.45),alum)
                w.box((x+.25*s,y+delta,.38),(.075,.08,.68),alum)
            for dy in (-2.04,0,2.04):
                block_m(w,(x+s*.195,y+dy,.743),.36,(0,-s,0),(0,0,1),maize)
        for y in (-48,-34,34,48):
            w.rod((s*33.42,y,.001),(s*33.42,y,.91),.35,night,16)
            w.rod((s*33.42,y,.9),(s*33.42,y,.96),.377,iron,16)
            w.rod((s*33.42,y,.956),(s*33.42,y,.97),.237,black,16)
    w.finish('Sidelines • sixteen team benches & bins')
