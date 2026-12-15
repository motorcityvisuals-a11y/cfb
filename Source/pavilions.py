"""Michigan Stadium • the east stadium club and west press building.

The straight portions share a 30-foot bay. At each end the envelope turns
concentrically with the seating bowl, including each course and window mullion.
Coordinate s measures station along an 80 m guide radius, not world Y.
"""

def build_pavilions():
    import random
    import math
    rng = random.Random(1927)
    brick = mat('Brick | Stadium red', '#AC6046', 0, 0.78)
    band = mat('Brick | Piers & belt courses', '#854433', 0, 0.8)
    arch = mat('Brick | Arch surround', '#9A513D', 0, 0.78)
    reveal = mat('Brick | Recessed masonry', '#8B4B38', 0, 0.84)
    cap = mat('Millwork | Buff limestone coping', '#D2C3AB', 0, .69)
    clad = mat('Millwork | Blue enamel', '#213952', .32, .36)
    slate = mat('Millwork | Zinc fascia', '#344D64', .38, .41)
    dark = mat('Millwork | Anodized frames', '#182735', .58, .33)
    light = mat('Millwork | Brushed alloy', '#93A4AD', .64, .27)
    steel = mat('Millwork | Structure', '#536777', .37, .46)
    zinc = mat('Millwork | Flashing', '#BCC1C1', .4, .39)
    membrane = mat('Millwork | Roof membrane', '#DAD9D0', .03, .77)
    felt = mat('Millwork | Roof walk pads', '#A8A9A3', .12, .67)
    chair = mat('Club | Navy chairbacks', '#153560', .05, .52)
    vinyl = mat('Club | Navy upholstery', '#233E6B', .12, .48)
    step = mat('Club | Precast concrete', '#95999A', 0, .73)
    stripe = mat('Club | Maize nosing', '#FFCB05', .1, .42)
    lamp = mat('Club | LED lenses', '#F1F7FC', .2, .18, .7)
    amber = mat('Club | Bronze lanterns', '#FFE19F', .2, .18, .85)
    grille = mat('Millwork | Air return', '#273A45', .33, .43)
    windows = [mat('Glass | Lodge %d' % (j+1), col, .36, .13) for j, col in
               enumerate(('#2E4B5B','#456578','#385367','#3F6176','#2C4252','#547383'))]
    shade = mat('Glass | Spandrel', '#172E44', .37, .2)
    highlights = mat('Glass | Reflection', '#7193A3', .42, .16)
    bay = 9.144
    edge = bay * 6.5
    ground = 16.8
    crown = 43.6
    end = 86.6
    for sign in (1, -1):
        east = sign == 1
        coll = '04  East pavilion' if east else '05  West pavilion'
        prefix = 'East  /  ' if east else 'West  /  '
        b = Batch(coll)

        def out(name):
            b.finish(prefix + name)

        def loc(x,s,z):
            if abs(s) <= 45:
                return (sign*x, s, z)
            a = (abs(s)-45) / 80
            return (sign*(19+(x-19)*math.cos(a)), math.copysign(45+(x-19)*math.sin(a),s), z)

        def face(points, m):
            if sign < 0:
                points = points[::-1]
            b.face([loc(x,s,z) for x,s,z in points],m)

        def bar(a,c,r,m,n=5):
            b.rod(loc(*a), loc(*c), r, m, n)

        def spans(s0,s1,step=4):
            s0,s1 = sorted((s0,s1))
            for l,r in ((s0,min(-45,s1)),(max(-45,s0),min(45,s1)),(max(45,s0),s1)):
                if l >= r:
                    continue
                count = 1 if l >= -45 and r <= 45 else math.ceil((r-l)/step)
                for i in range(count):
                    yield l+(r-l)*i/count, l+(r-l)*(i+1)/count

        def solid(x0,x1,s0,s1,z0,z1,m):
            """Ruled hexahedra forming a slab along the guide."""
            x0,x1 = sorted((x0,x1))
            z0,z1 = sorted((z0,z1))
            for l,r in spans(s0,s1):
                if l >= -45 and r <= 45:
                    b.box((sign*(x0+x1)*.5,(l+r)*.5,(z0+z1)*.5),
                          (x1-x0,r-l,z1-z0),m)
                else:
                    v = [(x0,l,z0),(x1,l,z0),(x1,r,z0),(x0,r,z0),
                         (x0,l,z1),(x1,l,z1),(x1,r,z1),(x0,r,z1)]
                    for idx in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                        face([v[i] for i in idx],m)

        def flat(x0,x1,s0,s1,z0,z1,m):
            """Rectilinear arcade along the street frontage."""
            b.box((sign*(x0+x1)*.5,(s0+s1)*.5,(z0+z1)*.5),
                  (abs(x1-x0),abs(s1-s0),abs(z1-z0)),m)

        def skin(x0,x1,s0,s1,z0,z1,m):
            """Angled curtain wall, facing the field."""
            for l,r in spans(s0,s1):
                face([(x0,l,z0),(x1,l,z1),(x1,r,z1),(x0,r,z0)],m)

        def framed_arch(mapping, half, radius, bottom, spring, top, thickness, sill, glazed, n=14):
            """Open arched bay with deep soffit and proud ring.
            mapping(depth, across, height) returns a triplet in world coordinates.
            """
            def panel(q,m):
                if sign < 0:
                    q=q[::-1]
                b.face([mapping(*v) for v in q],m)

            def extrude(poly, f, k, m):
                panel([(f,v,z) for v,z in poly],m)
                panel([(k,v,z) for v,z in reversed(poly)],m)
                for (v,z),(vv,zz) in zip(poly,poly[1:]+poly[:1]):
                    panel([(f,v,z),(k,v,z),(k,vv,zz),(f,vv,zz)],m)

            def upright(a,c,z0,z1,f,k,m):
                extrude([(a,z0),(c,z0),(c,z1),(a,z1)],f,k,m)

            for a,c in ((-half,-radius),(radius,half)):
                upright(a,c,bottom,top,0,-thickness,brick)
            if sill > bottom:
                upright(-radius,radius,bottom,sill,0,-thickness,brick)
                upright(-radius-.04,radius+.04,sill-.12,sill,.065,-thickness,cap)
            trim = min(.26,radius*.17)
            for a,c in ((-radius-trim,-radius),(radius,radius+trim)):
                upright(a,c,sill,spring,.055,-.015,arch)
            for i in range(n):
                a=math.pi*(1-i/n)
                c=math.pi*(1-(i+1)/n)
                def at(theta,r):
                    return r*math.cos(theta), spring+r*math.sin(theta)
                p=at(a,radius)
                q=at(c,radius)
                extrude([p,q,(q[0],top),(p[0],top)],0,-thickness,brick)
                extrude([p,q,at(c,radius+trim),at(a,radius+trim)],.055,-.015,arch if i%4 else band)
                if glazed:
                    panel([(-thickness,0,spring),(-thickness,*q),(-thickness,*p)],glazed)
            if glazed:
                panel([(-thickness,-radius,sill),(-thickness,radius,sill),
                       (-thickness,radius,spring),(-thickness,-radius,spring)],glazed)

        # Rear arcades. Main St is an open loggia, the east club has an
        # enclosed glazed upper arcade and its own additional elevator.
        for i in range(-6,7):
            c = i*bay
            def street(u,v,z):
                return (sign*(113+u), c+v, z)
            framed_arch(street,bay/2,2.73,ground,22.2,26.75,1.12,ground,None)
            framed_arch(street,bay/2,2.82,26.75,32.1,36.55,1.12,27.55,windows[(i+4)%6] if east else None)
            if east:
                for j in range(-2,3):
                    yy = j*.94
                    flat(111.83,111.99,c+yy-.042,c+yy+.042,27.55,
                         32.1+math.sqrt(2.82**2-yy**2),dark)
                for h,t,m in [(29.1,.08,steel),(31.6,.55,clad),(33.05,.08,steel)]:
                    w=math.sqrt(2.82**2-max(0,h-32.1)**2)
                    flat(111.82,112,c-w,c+w,h,h+t,m)
            else:
                flat(112.05,112.85,c-2.73,c+2.73,ground,18,cap)
                flat(112.06,112.93,c-2.76,c+2.76,17.95,18.07,slate)
                flat(112,112.11,c-2.84,c+2.84,28.52,28.6,steel)
                for k in range(13):
                    v=c+(k-6)*.425
                    flat(112.01,112.065,v-.025,v+.025,27.54,28.55,steel)
            for d in (-1,1):
                y=c+d*2.55
                flat(112.24,112.56,y-.14,y+.14,20.4,20.94,dark)
                flat(112.29,112.52,y-.15,y+.15,20.46,20.88,amber)
            for j in range(-4,5):
                flat(112.87,113.33,c+j-.21,c+j+.21,36.02,36.51,arch)
            # Back wall and concourse openings.
            if i != 0 or not east:
                flat(104.1,104.35,c-bay/2,c+bay/2,16.78,25.78,brick)
                flat(104.32,104.48,c-3,c+3,16.8,19.85,shade)
                flat(104.33,104.78,c-3.22,c+3.22,19.88,20.35,clad)
                flat(104.35,104.7,c-3.1,c+3.1,17.72,17.84,zinc)
                for j in (-2,-1,0,1,2):
                    flat(104.46,104.54,c+1.2*j-.055,c+1.2*j+.055,16.8,19.84,steel)
            else:
                flat(104.1,104.35,-bay/2,bay/2,20.2,25.78,brick)
            if i != 6:
                s=c+bay/2
                flat(112.84,113.18,s-.36,s+.36,ground,36.5,brick)
                flat(112.85,113.22,s-.39,s+.39,ground,17.08,arch)
                if not east:
                    flat(102.4,112.03,s-.14,s+.14,33.2,33.91,steel)
                    flat(102.4,112.03,s-.22,s+.22,33.91,33.99,slate)
        for z,h,m,depth in [(26.57,.17,arch,113.13),(36.44,.32,arch,113.42),(36.76,.14,cap,113.48)]:
            flat(111.71,depth,-edge-.22,edge+.22,z,z+h,m)
        for d in (-1,1):
            flat(111.71,113.23,d*(edge-.4),d*(edge+.26),ground,36.73,brick)
        out('Street arcade  •  13 double-height arches')

        # Curved terminal stair towers. Solid end caps, a recessed strip
        # of glazing, and three blind arches at each return.
        for d in (-1,1):
            def pair(a,c):
                return sorted((d*a,d*c))
            def seg(x0,x1,l,r,z0,z1,m):
                solid(x0,x1,*pair(l,r),z0,z1,m)
            seg(102.8,110.72,55.3,74.3,ground,crown-.4,brick)
            seg(103.3,110.56,74.3,78.2,ground,crown-3.18,windows[2])
            seg(102.8,110.69,78.2,end-.31,ground,crown-.4,brick)
            for i in range(3):
                center = 55.3+(i+.5)*19/3
                def shallow(u,v,z):
                    return loc(111.09+u,d*center+v,z)
                framed_arch(shallow,19/6,1.81,ground,39.05,crown-.38,.25,18.25,reveal,10)
                seg(110.94,111.22,center-3.15,center-2.92,ground,crown-.46,arch)
            def outer(u,v,z):
                return loc(111.09+u,d*82.4+v,z)
            def terminal(u,v,z):
                return loc(106.95-d*v, d*(end+u),z)
            for mapping,half in ((outer,4.2),(terminal,4.15)):
                framed_arch(mapping,half,1.14,ground,39.34,crown-.36,.27,18.2,windows[3],12)
                for k in (-1,0,1):
                    p0=mapping(-.23,k*.56,18.2)
                    p1=mapping(-.23,k*.56,39.34+math.sqrt(1.14**2-(k*.56)**2))
                    b.rod(p0,p1,.045,dark,5)
                for z in [21.6,26.6,31.45,36.3,39.15]:
                    b.rod(mapping(-.21,-1.14,z),mapping(-.21,1.14,z),.048,dark,5)
            for k in range(5):
                v = 74.3 + k*3.9/4
                seg(110.49,110.65,v-.04,v+.04,ground,crown-3.18,dark)
            for z in (21.38,26.38,31.23,36.08):
                seg(110.75,111.115,55.3,74.3,z,z+.39,band)
                for k in (0,1):
                    seg(110.75,111.116,78.2+k*5.34,81.26+k*5.34,z,z+.39,band)
                    seg(102.8+k*5.29,105.81+k*5.29,end-.28,end+.024,z,z+.39,band)
                seg(110.55,110.925,81.25,83.55,z-.06,z+.45,clad)
                seg(105.79,108.11,end-.36,end-.11,z-.06,z+.45,clad)
                seg(110.44,110.68,74.3,78.2,z-.06,z+.45,clad)
            seg(110.38,110.73,74.3,78.2,ground,17.02,zinc)
            seg(110.41,110.74,74.3,78.2,19.35,19.56,zinc)
            for t in (74.3,78.2):
                seg(110.33,110.85,t-.09,t+.09,ground,40.4,arch)
            for l,r in ((55.3,74.3),(78.2,end)):
                seg(102.65,111.21,l-.08,r+.08,crown-1.04,crown-.68,arch)
                seg(102.54,111.32,l-.13,r+.13,crown-.68,crown-.35,band)
                seg(102.43,111.44,l-.19,r+.19,crown-.35,crown-.2,arch)
                seg(102.39,111.48,l-.23,r+.23,crown-.2,crown-.09,cap)
                seg(102.78,111.07,l+.11,r-.11,crown-.09,crown-.045,membrane)
                for x in (102.47,111.23):
                    seg(x,x+.19,l-.14,r+.14,crown-.11,crown+.14,cap)
                for u in (l,r):
                    seg(102.47,111.42,u-.12,u+.12,crown-.11,crown+.14,cap)
                for k in range(5):
                    x=rng.uniform(103.8,109.7)
                    s=d*rng.uniform(l+1,r-1)
                    bar((x,s,crown-.1),(x,s,crown+.55),.078,steel,7)
                    bar((x,s,crown+.49),(x,s,crown+.58),.14,zinc,7)
            seg(102.8,110.7,74.2,78.33,crown-3.4,crown-3.12,slate)
            # End doorway and protective overhang.
            seg(105.1,108.8,end-.06,end+.066,ground,18.9,clad)
            seg(105.35,108.55,end+.05,end+.085,ground+.15,18.68,shade)
            seg(106.91,106.99,end+.05,end+.116,ground,18.82,light)
            seg(104.89,109.04,end+.03,end+.8,18.86,19.04,steel)
            # Air terminal & service ladder.
            for h in (0,1):
                x=104.1+h*.44
                bar((x,d*81,crown-.1),(x,d*81,crown+1.6),.041,light)
            for h in range(5):
                bar((104.1,d*81,crown+h*.32),(104.54,d*81,crown+h*.32),.037,light)
        if east:
            # Additional lift by the Jack Roth club entrance.
            for s in (32.05,40.98):
                flat(106,114.2,s-1.64,s+1.64,ground,crown-.15,brick)
                flat(105.89,114.31,s-1.75,s+1.75,crown-.2,crown+.04,cap)
                flat(106.19,114.01,s-1.45,s+1.45,crown+.04,crown+.078,membrane)
                for z in (21.38,26.38,31.23,36.08,42.3):
                    flat(105.96,114.25,s-1.665,s+1.665,z,z+.21,arch)
            flat(106.6,113.5,33.69,39.34,ground,40.64,windows[3])
            for s in (33.69,35.58,37.46,39.34):
                flat(113.44,113.61,s-.055,s+.055,ground,40.67,steel)
            for z in (19.3,21.38,26.38,31.23,36.08,40.58):
                flat(106.55,113.73,33.68,39.35,z,z+.33,clad)
            flat(113.45,114.95,33.57,39.47,19.46,19.77,steel)
        out('Stair towers  •  arched lights and glass lifts')

        # Transfer deck and concourses. The central passage to the tunnel
        # remains clear at grade on the east side.
        rear = 111.46 if east else 104.24
        tip = 92.1 if east else 89.65
        low = 35.16 if east else 30.81
        high = 42.2
        roof = 40.58
        solid(94.27,103.07,-end,end,25.41,26.08,steel)
        solid(94.24,103.18,-end,end,26.08,26.23,step)
        solid(103.07,111.9,-edge,edge,25.68,26.23,step)
        for i in range(-9,10):
            s=i*bay
            for x in (96.6,102.3):
                if not east or i:
                    solid(x-.4,x+.4,s-.4,s+.4,ground,26.14,brick)
                    solid(x-.57,x+.57,s-.57,s+.57,ground,17.43,arch)
                support = x if x>100 else (100.98 if east else 98.91)
                solid(support-.33,support+.33,s-.36,s+.36,26.1,low+.03,steel)
            solid(94.36,103,s-.2,s+.2,24.87,25.48,slate)
            if i < 9 and (i or not east):
                bar((96.65,s,23.4),(96.65,s+bay*.5,25.42),.145,steel)
                bar((96.65,s+bay,23.4),(96.65,s+bay*.5,25.42),.145,steel)
        # An enclosed corridor wraps behind both levels of club chairs.
        for x,z0,z1 in ([(101.55,26.2,30.84),(99.3,30.82,35.2)] if east else [(99.1,26.22,30.9)]):
            solid(x,103,-end,end,z0,z1,shade)
            solid(x-.1,x+.1,-end,end,z0,z0+.83,clad)
            solid(x-.1,x+.1,-end,end,z1-.53,z1,slate)
            for j in range(-41,42):
                solid(x-.12,x+.1,2.05*j-.039,2.05*j+.039,z0+.8,z1-.5,steel)
        solid(102.85,rear,-55.4,55.4,26.21,roof-.2,clad)
        solid(rear-.05,rear+.12,-55.4,55.4,roof-.25,41.96,slate)
        for z in (28.14,32.19,37.43):
            solid(rear+.01,rear+.11,-55.3,55.3,z,z+2.12,windows[2])
            for i in range(-32,33):
                s=i*1.71
                solid(rear+.09,rear+.19,s-.035,s+.035,z,z+2.12,dark)
        if east:
            for s in range(-54,55,6):
                solid(110.82,111.61,s-.16,s+.16,37.4,41.99,slate)
        out('Transfer structure and concourses')

        # Individually contoured seat pans and folded backs on stepped
        # concrete risers. Each section has a clear stair at both ends.
        def club_deck(x,z,rows,sections,halfspan,seats):
            pitch = .81
            rise = .378
            span = 2*halfspan/sections
            depth=rows*pitch
            solid(x,103.12,-halfspan,halfspan,z-.46,z-.03,clad)
            solid(x-.29,x+.1,-halfspan,halfspan,z-.67,z+.33,clad)
            solid(x-.32,x+.1,-halfspan,halfspan,z+.33,z+.378,
                  stripe if z < 28 else light)
            solid(x-.1,x+.02,-halfspan,halfspan,z+.88,z+.95,steel)
            for i in range(sections*5+1):
                s=-halfspan+i*span/5
                solid(x-.09,x+.01,s-.035,s+.035,z+.35,z+.91,steel)
            for row in range(rows):
                xx=x+row*pitch
                zz=z+row*rise
                solid(xx,xx+pitch,-halfspan,halfspan,z-.06,zz,step)
                solid(xx,xx+.055,-halfspan,halfspan,zz-.047,zz,light)
                for section in range(sections):
                    s0=-halfspan+span*section
                    d=(span-1.23)/seats
                    # Half-step inserts in the aisles.
                    if row < rows-1:
                        solid(xx+.41,xx+.81,s0-.56,s0+.56,zz,zz+.19,step)
                    for i in range(seats):
                        s=s0+.615+(i+.5)*d
                        a=s-d*.44; c=s+d*.44
                        front=xx+.16
                        back=xx+.57
                        h=zz+.41
                        v=[(front,a,h-.09),(front,c,h-.09),(front,c,h),(front,a,h),
                           (back,a,h),(back,c,h),(back+.067,c+.02,h+.43),(back+.067,a-.02,h+.43),
                           (back+.146,a-.02,h+.43),(back+.146,c+.02,h+.43),
                           (back+.14,c,zz),(back+.14,a,zz),(back,a,zz),(back,c,zz)]
                        faces=[(0,3,2,1),(3,4,5,2),(4,7,6,5),(7,8,9,6),(8,11,10,9),
                               (4,12,11,8,7),(5,6,9,10,13),(0,4,3),(1,2,5),(12,13,10,11),
                               (12,4,5,13),(0,1,5,4)]
                        if sign<0:
                            faces=[f[::-1] for f in faces]
                        b.shell([loc(*point) for point in v],faces,chair if i%4 else vinyl)
            solid(x+depth,102.91,-halfspan,halfspan,z-.06,z+rise*(rows-1),step)
            for i in range(1,sections):
                s=i*span-halfspan
                for j in (0,rows-1):
                    bar((x+j*pitch+.2,s,z+j*rise),(x+j*pitch+.2,s,z+j*rise+.93),.035,light)
                bar((x+.2,s,z+.93),(x+(rows-1)*pitch+.2,s,z+(rows-1)*rise+.93),.036,light)
            for d in (-1,1):
                s=d*halfspan
                solid(x,102.97,s-.09,s+.09,z-.42,z+.55,clad)
                bar((x,s,z+.93),(x+depth,s,z+.93+rows*rise),.041,light)
            for j in range(-int(halfspan/4),int(halfspan/4)+1):
                s=4*j
                bar((x+4.2,s,z-.39),(x+2.08,s,z-.89),.073,steel)
                bar((x+.05,s,z-.39),(x+2.08,s,z-.89),.073,steel)
                if z > 29:
                    bar((x+2.08,s,z-.89),(x+2.08,s,z-.37),.071,steel)

        if east:
            club_deck(94.45,26.28,7,16,86.4,17)
            out('Jack Roth Stadium Club  •  level 300')
            club_deck(94.62,30.88,4,16,86.4,14)
            # The center sections of the upper level are enclosed.
            for j in range(-12,12):
                s=1.8*j
                skin(94.24,93.97,s,s+1.8,31.33,35.17,windows[(j+24)%6])
                bar((94.23,s,31.32),(93.96,s,35.17),.047,steel)
            solid(94.02,94.18,-21.6,21.6,33.84,33.95,steel)
            out('Jack Roth Stadium Club  •  level 400')
        else:
            club_deck(94.45,26.28,5,8,38.4,17)
            for d in (-1,1):
                for x0,x1,z0,z1,m in [(94.15,94.45,25.71,26.57,clad),(94.15,94.49,26.57,26.65,stripe),
                                      (94.28,94.39,27.18,27.25,steel)]:
                    solid(x0,x1,d*38.4,d*end,z0,z1,m)
                for i in range(25):
                    s=d*(38.4+i*2)
                    solid(94.27,94.39,s-.04,s+.04,26.6,27.21,steel)
            out('West chairbacks  •  press level terrace')

        # Cantilevered, inclined glass facade. Recessed dark returns between
        # bands of blue glass and the aluminum spandrels give depth at field level.
        rake = .101
        def front(z):
            return tip+(high-z)*rake
        solid(front(low)-.02,103.16,-end,end,low-.33,low+.03,clad)
        solid(front(low)+.32,103.13,-end,end,low,roof-.07,shade)
        solid(tip+.32,103.15,-end,end,roof-.46,roof-.05,steel)
        levels = [(36.02,38.45)] if east else [(31.65,33.72),(35.23,37.33),(38.72,40.56)]
        gaps=[(low,levels[0][0])]+[(levels[i-1][1],levels[i][0]) for i in range(1,len(levels))]+[(levels[-1][1],high)]
        for z0,z1 in gaps:
            skin(front(z0),front(z1),-end,end,z0,z1,clad)
            for z in (z0,z1-.06):
                skin(front(z)-.052,front(z+.06)-.052,-end,end,z,z+.06,slate)
            if z1-z0 > 1.5:
                z=(z1+z0)*.5
                skin(front(z)-.042,front(z+.042)-.042,-end,end,z,z+.042,dark)
        pane_count=108
        step_s=2*end/pane_count
        for k in range(pane_count):
            s=-end+k*step_s
            for j,(z0,z1) in enumerate(levels):
                tint=windows[rng.choice((0,1,2,2,3,4,5))] if k%9 else shade
                x0=front(z0)+.056
                x1=front(z1)+.056
                skin(x0,x1,s,s+step_s,z0,z1,tint)
                skin(x0-.034,x0-.05,s,s+step_s,z0,z0+.18,shade)
                z=z1-.39
                skin(front(z)+.04,front(z+.33)+.04,s,s+step_s,z,z+.33,
                     windows[4] if k%5 else highlights)
                skin(front(z)+.012,front(z+.06)+.012,s,s+step_s,z,z+.06,steel)
            trim=.074 if k%3 == 0 else .032
            skin(front(low)-.066,tip-.066,s-trim,s+trim,low,high,steel if k%3==0 else slate)
            for side in (-1,1):
                t=s+side*trim
                return_face=[(front(low)-.066,t,low),(front(low)+.08,t,low),(tip+.08,t,high),(tip-.066,t,high)]
                face(return_face if side<0 else return_face[::-1],steel)
        for d in (-1,1):
            s=d*end
            for z0,z1 in gaps:
                solid(front(z1),102.91,s-.062,s+.062,z0,z1,clad)
            for z0,z1 in levels:
                solid(front(z0),102.96,s-.048,s+.048,z0,z1,windows[3])
                for k in range(7):
                    x=front(z0)+1.58*k
                    solid(x,x+.082,s-.097,s+.097,z0,z1,steel)
            if east:
                solid(94.1,103.1,s-.09,s+.09,25.58,26.83,clad)
                solid(94.1,103.1,s-.09,s+.09,28.6,30.89,clad)
                solid(94.1,103.1,s-.09,s+.09,32.58,35.16,clad)
                for x in (94.33,97.52,101.3):
                    solid(x,x+.13,s-.067,s+.067,26.58,35.21,steel)
            solid(tip-.08,102.91,s-.124,s+.124,high-.13,high+.025,zinc)
        solid(tip-.1,tip+.44,-end,end,high-.135,high+.034,zinc)
        out('Inclined curtain wall  •  suite glazing and mullions')

        # White membrane, raised curbs, strips of walk pads, press penthouse.
        solid(tip+.25,103.02,-end,end,roof-.08,roof,membrane)
        solid(103,rear,-55.35,55.35,roof-.08,roof,membrane)
        solid(tip+.25,tip+.42,-end,end,roof-.09,high-.075,clad)
        solid(rear-.19,rear+.23,-55.36,55.36,41.91,42.06,zinc)
        for d in (-1,1):
            s=d*end
            solid(102.58,102.89,d*55.26,s,roof,high-.08,clad)
            solid(102.52,102.96,d*55.26,s,high-.08,high+.025,zinc)
        for i in range(-42,43):
            s=i*2.
            solid(tip+2.74,tip+3.82,s-.975,s+.975,roof,roof+.027,felt)
        if not east:
            flat(tip+.23,105.7,-16.8,16.8,roof-.32,42.71,slate)
            flat(tip+.17,105.81,-16.92,16.92,42.71,42.83,membrane)
            for x in (tip+.17,105.56):
                flat(x,x+.22,-16.94,16.94,42.83,43.09,zinc)
            for s in (-16.79,16.79):
                flat(tip+.18,105.75,s-.116,s+.116,42.83,43.09,zinc)
                for x in (92.6,94.25,101.4):
                    flat(x,x+1.32,s-.074,s+.074,roof,42.58,steel)
                for x in (92,94,102.8):
                    bar((x,s,42.78),(x,s,43.61),.085,steel)
            for i in range(9):
                x=rng.uniform(93,103)
                s=rng.uniform(-14,14)
                bar((x,s,42.83),(x,s,43.08),.175,steel)
                bar((x,s,43.08),(x,s,43.14),.21,zinc)
            for s in (-4.8,4.8):
                bar((102.4,s,42.83),(102.4,s,45.17),.047,steel)
        out('Roof  •  flashings and service walks')

        # Air handlers with visible condenser fans, louvres, duct elbows
        # and feeder conduits. East and west have unequal mechanical layouts.
        def plant(x,s,width,length,height):
            l=s-length/2
            r=s+length/2
            a=x-width/2
            c=x+width/2
            z=roof+.16
            h=z+height
            solid(a-.13,c+.13,l-.14,r+.14,roof,z,dark)
            solid(a,c,l,r,z,h,zinc)
            solid(a-.045,c+.045,l-.045,r+.045,h,h+.075,membrane)
            solid(a-.016,a+.05,l+.12,r-.12,z+.18,h-.14,grille)
            for j in range(6):
                t=z+.23+(height-.42)*j/6
                solid(a-.048,a+.012,l+.12,r-.12,t,t+.045,light)
            for k in range(1,4):
                y=l+k*length/4
                solid(a-.055,c+.041,y-.038,y+.038,z,h+.08,light)
            n=3 if length>5 else 2
            radius=min(.65,width*.36,length*.37/n)
            for k in range(n):
                y=l+length*(k+.5)/n
                bar((x,y,h+.056),(x,y,h+.16),radius+.078,light,12)
                bar((x,y,h+.15),(x,y,h+.18),radius,grille,12)
                bar((x,y,h+.176),(x,y,h+.236),radius*.25,steel,7)
                for j in (0,1,2):
                    a0=math.pi*j/3
                    dx=math.cos(a0)*radius
                    ds=math.sin(a0)*radius
                    bar((x-dx,y-ds,h+.195),(x+dx,y+ds,h+.195),.023,light,4)
            solid(c,c+.76,s-.45,s+.45,z+.14,z+.66,light)
            solid(c+.59,c+1.13,s-.46,s+.46,roof,z+.66,light)
            solid(c+.59,c+1.13,s-.47,s+.47,z+.63,z+.704,zinc)
        for d in (-1,1):
            if east:
                for s in (7,15.5,24,46.8):
                    plant(105.4,d*s,2.7,5.84,1.42)
                for s in (6.6,14.9):
                    plant(100.34,d*s,2.58,5.52,1.26)
                for x in (101.94,103.45):
                    for y in range(0,23,2):
                        bar((x,d*y,roof+.025),(x,d*y,roof+.95),.037,light)
                    for h in (.51,1.01):
                        bar((x,0,roof+h),(x,d*22,roof+h),.045,zinc)
                for s in (28.8,39.7):
                    solid(99.9,106.05,d*s,d*(s+1.48),roof+.13,roof+.97,zinc)
                    for k in range(6):
                        x=100.15+k*1.08
                        solid(x,x+.045,d*(s-.04),d*(s+1.52),roof+.13,roof+1.02,light)
            else:
                for s in (23.3,33.5,48.6):
                    plant(98.62,d*s,3.19,6.4,1.48)
            for s in (59.8,68,76.6):
                plant(99.11 if east else 98.25,d*s,2.48,5.12 if s<75 else 3.4,1.38)
            for x in (tip+4.18,tip+4.51):
                for l,r in spans(*sorted((d*17,d*84)),step=3.2):
                    bar((x,l,roof+.16),(x,r,roof+.16),.069,light,6)
        out('Mechanical  •  louvres, chillers and ductwork')

        # Two banks per sideline. The flared latticework supports individual
        # LED luminaires and a narrow catwalk behind the parapet.
        for d in (-1,1):
            for x,h in ((.18,2.07),(.39,1.79),(1.28,.97),(2.54,.29)):
                for l,r in spans(*sorted((d*17.6,d*84.84)),step=2.1):
                    bar((tip+x,l,roof+h),(tip+x,r,roof+h),.046,light)
            for i in range(35):
                s=d*(17.6+i*1.974)
                bar((tip+.24,s,roof+2.12),(tip+2.48,s,roof+.01),.059,light)
                bar((tip+.24,s,roof+2.12),(tip+.42,s,roof),.057,light)
                bar((tip+.5,s,roof+.22),(tip+1.33,s,roof+1.09),.04,steel)
                if i%2 == 0 and i<34:
                    bar((tip+.32,s,roof+1.9),(tip+2.52,s+d*1.95,roof+.06),.045,steel)
                solid(tip+2.28,tip+2.65,s-.12,s+.12,roof,roof+.12,steel)
            for i in range(67):
                s=d*(17.99+i)
                z=high+.51
                bar((tip+.21,s,high-.01),(tip+.21,s,z),.054,steel)
                solid(tip-.185,tip+.37,s-.387,s+.387,z-.212,z+.207,dark)
                solid(tip-.239,tip-.17,s-.347,s+.347,z-.179,z+.172,light)
                for k in (-1,1):
                    y=s+k*.165
                    skin(tip-.243,tip-.333,y-.146,y+.146,z-.142,z+.126,lamp)
                solid(tip-.38,tip+.17,s-.414,s+.414,z+.17,z+.23,steel)
        out('Lighting  •  field-side LED arrays and trusses')
