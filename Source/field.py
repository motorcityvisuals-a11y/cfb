"""Michigan Stadium • field inlays and end-zone equipment. All dimensions in meters."""

def build_field():
    b = Batch('01  Field')
    ft, yd = .3048, .9144
    x, y, end = 80*ft, 50*yd, 60*yd
    stripe = ft/3
    grass = [mat('Turf • spruce', '#397843', roughness=.89),
             mat('Turf • rye', '#41834b', roughness=.89)]
    edge = mat('Turf • run-off', '#3d7d49', roughness=.89)
    coaches = mat('Turf • coaching boxes', '#295e40', roughness=.89)
    white = mat('Turf • white inlay', '#fbfbf5', roughness=.86)
    maize = mat('Turf • varsity maize', '#ffcb05', roughness=.86)
    navy = mat('Turf • midnight blue', '#09244a', roughness=.86)

    def flat(path, paint, h=.009):
        area = sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(path,path[1:]+path[:1]))
        if area<0:
            path = path[::-1]
        b.face([(u,v,h) for u,v in path], paint)

    def tile(x0,y0,x1,y1,paint=white,h=.009):
        flat([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],paint,h)

    # Edge-to-edge panels, tangent radius at the four corners. Turf surface z=0.
    for i in range(-10,10):
        tile(-x,i*5*yd,x,(i+1)*5*yd,grass[i%2],0)
    for s in (-1,1):
        tile(-x,s*y,x,s*(y+stripe),white,0)
        tile(-x,s*(y+stripe),x,s*end,navy,0)
        tile(-x,s*end,x,s*(end+yd),white,0)
        tile(s*x,-end-yd,s*(x+yd),end+yd,white,0)
        tile(s*(x+yd),-52.2,s*32,52.2,edge,0)
        tile(-25.4,s*(end+yd),25.4,s*58.8,edge,0)
        for t in (-1,1):
            arc = [(s*(25.4+6.6*cos(i*pi/40)),t*(52.2+6.6*sin(i*pi/40))) for i in range(21)]
            flat([(25.4*s,52.2*t)]+arc,edge,0)
            tile(s*(x+yd),52.2*t,s*25.4,(end+yd)*t,edge,0)
    b.finish('FieldTurf  /  120 yd × 160 ft  ·  inlaid boundaries')

    # Coaches' and team boxes, extension marks and one-foot dashed limit lines.
    for s in (-1,1):
        a, c = s*(x+6*ft),s*(x+12*ft)
        tile(a,-30*yd,c,30*yd,coaches,.006)
        for u in (a,c):
            tile(u-stripe/2,-30*yd,u+stripe/2,30*yd)
        for t in (-1,1):
            tile(s*(x+yd),30*t*yd,s*31.85,t*(30*yd+stripe))
            for i in range(32,64):
                tile(c-stripe/2,t*(i*yd-ft/2),c+stripe/2,t*(i*yd+ft/2))
            for j in range(35,50,5):
                tile(a-stripe/2,t*j*yd-stripe/2,a+stripe/2,t*j*yd+stripe/2)
        for i in range(-30,31):
            tile(i*yd-ft/2,s*(end+12*ft),i*yd+ft/2,s*(end+12*ft+stripe))

    # Large markings knock out a short segment of line, as on the installed field.
    for k in range(-49,50):
        v = k*yd
        if k%5:
            for u in (20*ft, x-2*ft-stripe):
                for s in (-1,1):
                    tile(s*u,v-stripe/2,s*(u+2*ft),v+stripe/2)
        else:
            a,c = (-x,x)
            if abs(k)<=5:
                spans = [(a,-4.73),(4.73,c)]
            elif abs(k)==25:
                center = 11.5 * (1 if k>0 else -1)
                spans = [(a,center-1.47),(center+1.47,c)]
            else:
                spans = [(a,c)]
            for u,w in spans:
                tile(u,v-stripe/2,w,v+stripe/2)
            for s in (-1,1):
                tile(s*20*ft-stripe/2,v-ft/2,s*20*ft+stripe/2,v+ft/2,white,.011)
    for s in (-1,1):
        tile(-ft,s*47*yd-stripe/2,ft,s*47*yd+stripe/2)
        for t in (-1,1):
            r = .31
            flat([(u+w,s*15*yd+t*(u-w)) for u,w in
                [(-r,-.034),(r,-.034),(r,.034),(-r,.034)]],white,.012 if t>0 else .014)
    b.finish('Yard lines  /  hashes, crosses and coaching limits')

    # Michigan's squared-off jersey numerals. The zero and four have open counters.
    glyphs = {
        0: [[(0,13),(13,0),(53,0),(66,13),(66,50),(49,50),(49,17),(17,17),(17,50),(0,50)],
            [(0,50),(17,50),(17,83),(49,83),(49,50),(66,50),(66,87),(53,100),(13,100),(0,87)]],
        1: [[(12,0),(58,0),(58,16),(44,16),(44,100),(27,100),(10,83),(10,73),(25,73),(25,16),(12,16)]],
        2: [[(0,0),(66,0),(66,24),(49,24),(49,17),(18,17),(18,33),(66,57),(66,87),(53,100),
             (13,100),(0,87),(0,68),(18,68),(18,83),(48,83),(48,67),(0,43)]],
        3: [[(0,13),(13,0),(53,0),(66,13),(66,43),(59,50),(66,57),(66,87),(53,100),(13,100),
             (0,87),(0,70),(18,70),(18,83),(48,83),(48,59),(23,59),(23,42),(48,42),(48,17),(18,17),(18,30),(0,30)]],
        4: [[(40,0),(58,0),(58,18),(66,18),(66,34),(58,34),(58,100),(34,100),(34,89),(40,89),(40,34),(0,34),(0,18),(40,18)],
            [(0,34),(18,34),(40,73),(40,89),(34,89)]],
        5: [[(0,13),(13,0),(53,0),(66,13),(66,49),(53,62),(18,62),(18,83),(64,83),(64,100),
             (0,100),(0,45),(48,45),(48,17),(18,17),(18,28),(0,28)]],
    }
    for s in (-1,1):
        u = s*(x-8*yd)
        for k in range(-40,41,10):
            for index,n in enumerate(((50-abs(k))//10,0)):
                offset = (-1 if index==0 else 1)*.875
                for contour in glyphs[n]:
                    flat([(u-s*(p-50)*6*ft/100, k*yd+s*(offset+(q-33)*6*ft/100))
                          for q,p in contour],white)
            if k:
                t = 1 if k>0 else -1
                w = k*yd+t*1.72
                flat([(u-s*.69,w),(u-s*.233,w),(u-s*.461,w+t*.885)],white)
    b.finish('Jersey numerals  /  both sidelines and directional arrows')

    # Slab serifs, diagonal strokes and clipped corners traced as editable contours.
    # Widths vary substantially in the actual end-zone lockup.
    letters = {
        'M': (114,[[(0,0),(39,0),(39,17),(29,17),(29,66),(57,15),(85,66),(85,17),
                    (75,17),(75,0),(114,0),(114,17),(104,17),(104,83),(114,83),
                    (114,100),(80,100),(57,55),(34,100),(0,100),(0,83),(10,83),(10,17),(0,17)]]),
        'I': (41,[[(0,0),(41,0),(41,17),(30.5,17),(30.5,83),(41,83),(41,100),(0,100),(0,83),(10.5,83),(10.5,17),(0,17)]]),
        'C': (74,[[(0,12),(12,0),(62,0),(74,12),(74,32),(54,32),(54,18),(20,18),(20,82),
                   (54,82),(54,68),(74,68),(74,88),(62,100),(12,100),(0,88)]]),
        'H': (88,[[(0,0),(40,0),(40,17),(30,17),(30,42),(58,42),(58,17),(48,17),(48,0),
                   (88,0),(88,17),(78,17),(78,83),(88,83),(88,100),(48,100),(48,83),(58,83),
                   (58,59),(30,59),(30,83),(40,83),(40,100),(0,100),(0,83),(10,83),(10,17),(0,17)]]),
        'G': (74,[[(0,12),(12,0),(62,0),(74,12),(74,56),(39,56),(39,39),(54,39),(54,18),(20,18),(20,82),
                   (54,82),(54,69),(74,69),(74,88),(62,100),(12,100),(0,88)]]),
        'A': (89,[[(0,0),(39,0),(39,17),(30,17),(32,25),(57,25),(59,17),(50,17),(50,0),(89,0),
                   (89,17),(79,17),(72,42),(17,42),(10,17),(0,17)],
                  [(17,42),(36,42),(44.5,76),(53,42),(72,42),(56,100),(33,100)]]),
        'N': (100,[[(0,0),(40,0),(40,17),(30,17),(30,66),(68,0),(90,0),(90,83),(100,83),
                    (100,100),(60,100),(60,83),(70,83),(70,34),(32,100),(0,100),(0,83),(10,83),(10,17),(0,17)]])
    }
    word = 'MICHIGAN'
    gap = 12
    em = (2*x-2*1.27)/(sum(letters[ch][0] for ch in word)+gap*(len(word)-1))
    for s in (1,-1):
        left = -x+1.27
        for ch in word:
            length,paths = letters[ch]
            for path in paths:
                flat([(s*(left+u*em),s*(55*yd+stripe/2+(v-50)*.065))
                      for u,v in path],maize)
            left += (length+gap)*em
        b.finish('MICHIGAN  /  '+('north' if s>0 else 'south')+' end zone')

    # The center mark is wider than the ten-yard interval. Use a mitered
    # keyline rather than scaling a duplicate, which clips the center notch.
    def inset(path,d):
        def unit(a,c):
            du,dv = c[0]-a[0], c[1]-a[1]
            m = (du*du+dv*dv)**.5
            return du/m,dv/m
        result = []
        for i,p in enumerate(path):
            a,c = unit(path[i-1],p),unit(p,path[(i+1)%len(path)])
            t = d/(1+a[0]*c[0]+a[1]*c[1])
            result.append((p[0]-(a[1]+c[1])*t,p[1]+(a[0]+c[0])*t))
        return result

    def keyline(path,d,paint,h=.009):
        inner = inset(path,d)
        for i in range(len(path)):
            flat([path[i-1],path[i],inner[i],inner[i-1]],paint,h)

    mark = [(0,0),(36,0),(36,18),(28,18),(28,43),(50,14),(72,43),(72,18),
            (64,18),(64,0),(100,0),(100,18),(91,18),(91,52),(100,52),(100,70),
            (70,70),(50,42),(30,70),(0,70),(0,52),(9,52),(9,18),(0,18)]
    mark = [((v-35)*.126,-(u-50)*.126) for u,v in mark]
    keyline(mark,-.167,navy)
    flat(mark,maize)
    b.finish('Block M  /  maize with blue keyline  ·  facing west')

    # Outlined B, solid 1 and G. Both conference marks face the press box.
    letter_b = [(0,0),(98,0),(106,1),(113,5),(117,11),(118,17),(118,37),
                (117,42),(114,46),(108,49),(100,50),(108,51),(113,54),
                (116,59),(117,64),(117,83),(116,89),(112,95),(105,99),(97,100),
                (0,100),(0,79),(11,79),(11,21),(0,21)]
    letter_g = [(203,0),(272,0),(282,1),(290,5),(295,12),(297,21),(297,55),
                (239,55),(239,37),(256,37),(256,26),(255,23),(252,21),
                (223,21),(220,22),(218,25),(218,74),(220,78),(223,79),
                (252,79),(255,78),(256,74),(256,67),(297,67),(297,79),
                (295,88),(290,95),(282,99),(272,100),(203,100),(193,99),
                (185,95),(180,88),(178,79),(178,21),(180,12),(185,5),(193,1)]
    numeral = [(121,0),(174,0),(174,100),(134,100),(121,78),(132,78),(132,21),(121,21)]
    for s in (1,-1):
        def project(path):
            return [(11.5*s+(v-50)*.0265,25*yd*s-(u-148.5)*.024) for u,v in path]
        keyline(project(letter_b),.105,white)
        for j in (20,60):
            keyline(project([(51,j),(73,j),(77,j+1),(79,j+4),(79,j+15),
                             (77,j+18),(73,j+19),(51,j+19)]),-.083,white)
        flat(project(numeral),white)
        flat(project(letter_g),white)
    b.finish('B1G  /  conference marks at the 25s')

    # Box pads, a rolled quarter-turn neck and slightly tapered uprights.
    gold = mat('Uprights • safety yellow','#fff117',metallic=.16,roughness=.33,emission=.115)
    pad = mat('End zones • coated padding','#08224a',roughness=.39)
    orange = mat('End zones • signal orange','#ff4a09',roughness=.53,emission=.16)
    seam = mat('End zones • binding','#153560',roughness=.46)
    for s in (1,-1):
        cy,base = s*(end+.075),s*(end+1.90)
        z = 10*ft-.078
        b.box((0,base,.971),(.64,.64,1.942),pad)
        for h in (.035,.64,1.26,1.9):
            b.box((0,base,h),(.649,.649,.019),seam)
        for a in range(4):
            normal = Vector((sin(a*pi/2),-cos(a*pi/2),0))
            side = Vector((cos(a*pi/2),sin(a*pi/2),0))
            block_m(b,Vector((0,base,1.48))+.324*normal,.445,side,Vector((0,0,1)),maize)
        r = .886
        centers = [(0,base,1.94)]+[(0,base-s*r*(1-cos(i*pi/32)),z-r+r*sin(i*pi/32)) for i in range(17)]+[(0,cy,z)]
        for i in range(len(centers)-1):
            a,c = min(16,max(0,i-1))*pi/32,min(16,i)*pi/32
            def ring(p,angle):
                return [(p[0]+.105*cos(j*pi/10),
                         p[1]+.105*sin(j*pi/10)*cos(angle),
                         p[2]+s*.105*sin(j*pi/10)*sin(angle)) for j in range(20)]
            one,two = ring(centers[i],a),ring(centers[i+1],c)
            for j in range(20):
                b.face([one[j-1],one[j],two[j],two[j-1]],gold)
        half = 9.25*ft+.060
        b.rod((-half-.052,cy,z),(half+.052,cy,z),.078,gold,20)
        for t in (-1,1):
            cx,top = t*half,10.65
            b.rod((cx,cy,z-.065),(cx,cy,z+.205),.091,gold,16)
            b.rod((cx,cy,z+.17),(cx,cy,top),.06,gold,16)
            b.rod((cx,cy,top-.03),(cx,cy,top+.012),.064,gold,16)
            # Soft wind telltales, given a common breeze direction.
            flags = []
            for j in range(17):
                q = j/16
                u,v,w = cx+.67*q,cy+.17*q+.05*sin(q*9),top-.65*q**1.5+.035*sin(q*9)
                flags.append(((u,v-.05,w+.032*sin(q*5)),(u,v+.05,w-.032*sin(q*5))))
            for a,c in zip(flags,flags[1:]):
                b.face([a[0],c[0],c[1],a[1]],orange)
        b.finish('Gooseneck  /  '+('north' if s>0 else 'south')+' uprights and wind ribbons')

    for s in (-1,1):
        for t in (-1,1):
            for px,py in ((x+stripe/2,y+stripe/2),(x+stripe/2,end+stripe/2),(20*ft,end+3*ft)):
                b.box((s*px,t*py,.75*ft),(stripe,stripe,1.5*ft),orange)
                block_m(b,Vector((s*px,t*(py-stripe/2-.001),.335)),.080,Vector((t,0,0)),Vector((0,0,1)),navy)
    b.finish('Twelve marker pylons  /  end lines and goal lines')
