"""Michigan Stadium, paired 2023 video boards.

Modeled after the U-M Athletics elevations and Ideal Contracting's completion
photograph. The cabinet and active display dimensions use the published feet.
Cladding, foundations and service hardware are inferred from photographs.
"""

def build_boards():
    import math
    b = Batch('06  Video boards')
    ft = .3048
    W, H = 179*ft, 62*ft
    w, h = 152*ft, 55*ft
    depth = 5.6
    display_z = .16 + h*.5
    side = (W+w)/4
    wing = (W-w)/2
    base_z = 27.10
    grade = 16.8-base_z
    post_depth = 4.40

    navy = mat('Boards | Enamel blue', '#082343', .12, .48)
    ribs = mat('Boards | Standing seam', '#1C344E', .17, .56)
    profile = mat('Boards | Blue perimeter extrusions', '#122942', .32, .40)
    shadow = mat('Boards | Recessed steel', '#0B1522', .1, .65)
    slot = mat('Boards | Black acoustic scrim', '#071528', 0, .81)
    grille = mat('Boards | Acoustic fins', '#253954', .14, .58)
    tube = mat('Boards | White galvanized columns', '#B9C5CE', .31, .46)
    steel = mat('Boards | Hot dip steel', '#7B8C9B', .53, .47)
    concrete = mat('Boards | Anchor piers', '#B6B6AF', .04, .85)
    alloy = mat('Boards | Walkway mesh', '#485967', .43, .5)
    roof = mat('Boards | Roof flashing', '#394858', .26, .65)
    light = mat('Boards | Work light glass', '#ECEFDB', .15, .27, .37)
    gold = mat('Boards | Maize signage', '#FFCB05', .04, .44, .22)
    number = mat('Boards | Auxiliary clock digits', '#F9FBFD', 0, .54, .95)
    bezel = mat('Boards | Clock shroud', '#0B0D11', .08, .7)
    dark = mat('Boards | Inactive display', '#212934', .11, .7)
    video = mat('Boards | LED navy', '#001F40', 0, .78, .66)
    video_dark = mat('Boards | LED deep blue', '#001731', 0, .78, .60)
    video_mid = mat('Boards | LED wing', '#06305C', 0, .74, .60)
    video_line = mat('Boards | LED stripe', '#1D456C', 0, .74, .65)
    video_maize = mat('Boards | LED block M', '#FFCB05', 0, .66, .93)

    # Each cabinet is drawn as seen looking out from midfield. d increases
    # toward the street and z is measured from the bottom face of the casing.
    for sign, end in ((1, 'North'), (-1, 'South')):
        def p(x, d, z):
            return (x*sign, sign*(120.45+d), base_z+z)
        def box(x, d, z, dx, dd, dz, m):
            b.box(p(x, d, z), (dx, dd, dz), m)
        def bar(a, c, r=.04, m=steel, n=8):
            b.rod(p(*a), p(*c), r, m, n)
        def poly(vertices, d, m):
            pts = list(vertices)
            if sum(x*v-z*u for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1])) < 0:
                pts.reverse()
            face = [p(x, d, z) for x,z in pts]
            b.face(face, m)

        # Eight large steel piers. The outer two replaced the former end
        # cantilevers in 2023. Base rings, stiffeners and anchors stay editable.
        cols = [(i-3.5)*20*ft for i in range(8)]
        for i, x in enumerate(cols):
            r = .945 if i in (0,7) else .775
            box(x, post_depth, grade+.105, 3.05, 3.05, .27, concrete)
            def upright(z1,z2,rad,m):
                bar((x,post_depth,z1), (x,post_depth,z2),rad,m,40)
            upright(grade+.21,grade+.30,r+.33,steel)
            upright(grade+.29,.2,r,tube)
            upright(-.50,-.31,r+.08,steel)
            upright(-.32,.11,r+.12,profile)
            upright(grade+1.72,grade+1.755,r+.018,tube)
            for j in range(18):
                phi = math.tau*j/18
                u,v = math.cos(phi), math.sin(phi)
                cx,cd = x+u*(r+.198),post_depth+v*(r+.198)
                bar((cx,cd,grade+.295), (cx,cd,grade+.422),.052,steel,6)
                if j%2 == 0:
                    phi += math.pi/18
                    u,v = math.cos(phi), math.sin(phi)
                    b.box(p(x+u*(r+.10),post_depth+v*(r+.10),grade+.57),
                          (.225,.045,.54),tube,phi)
        b.finish(end+' | Eight columns and anchor piers')

        # Interior cantilever and perimeter undercarriage. The front beam
        # leaves narrow shadow gaps above the parapet like the real elevation.
        for d in (.15, 2.20, 4.4, depth-.14):
            box(0,d,-.075,W-.16,.17,.15,profile)
            box(0,d,-.395,W-.16,.17,.11,profile)
            for j in range(-18,18):
                x = j*(W-.16)/36.
                bar((x,d,-.39),(x+(W-.16)/36,d,-.08),.04,ribs,6)
        for x in cols:
            for dx in (-.6,.6):
                box(x+dx,depth*.5,-.165,.15,depth-.14,.29,ribs)
                box(x+dx,depth*.5,-.335,.255,depth-.14,.073,profile)
            for d in (.24,2.2,depth-.19):
                box(x,d,-.2,1.35,.19,.38,profile)
        for x in range(-24,25,4):
            box(x,depth*.5,-.075,.068,depth-.18,.135,steel)
            box(x,1.22,-.186,.54,.40,.17,alloy)
            box(x,1.22,-.277,.455,.33,.021,light)
        for d in (3.18,3.30,3.42):
            bar((-25,d,-.32),(25,d,-.32),.047,alloy)
        # Service platform and ladder facing the central break in the bowl.
        box(0,.065,-1.56,3.85,1.68,.115,alloy)
        for x in (-1.89,-.96,0,.96,1.89):
            bar((x,-.745,-1.55),(x,-.745,-.485),.04,tube)
            bar((x,.83,-1.55),(x,.83,-.15),.045,steel)
        for z in (-1.02,-.485):
            bar((-1.9,-.745,z),(1.90,-.745,z),.036,tube)
            for x in (-1.89,1.89):
                bar((x,-.745,z),(x,.83,z),.036,tube)
        for x in (-1.66,1.66):
            bar((x,-.68,-1.55),(x,.92,-.24),.07,alloy)
        for x in (-1.04,-.34):
            bar((x,1.0,-1.58),(x,1.0,.20),.032,tube)
        for j in range(6):
            z = -1.42 + .27*j
            bar((-1.04,1.0,z),(-.34,1.0,z),.024,steel)
        b.finish(end+' | Trusses, conduits and camera perch')

        # Cabinet with thin panel joints on the street elevation and the sides.
        box(0,depth/2,H/2,W-.08,depth-.08,H-.08,navy)
        for i in range(1,24):
            x = W*(i/24-.5)
            box(x,depth-.038,H/2,.024,.021,H-.14,profile)
        for z in [H*i/5 for i in range(1,5)]:
            box(0,depth-.038,z,W-.1,.021,.024,profile)
        for s in (-1,1):
            for d in (.15,1.47,2.8,4.13,depth-.15):
                box(s*(W/2-.04),d,H/2,.04,.052,H-.04,ribs)
            for z in [H*i/5 for i in range(1,5)]:
                box(s*(W/2-.04),depth/2,z,.035,depth-.13,.042,profile)
            for z in (2.36,8.34,14.75):
                box(s*(W/2-.016),3.82,z,.076,1.91,1.19,shadow)
                for j in range(9):
                    box(s*(W/2+.035),3.82,z+(j-4)*.122,.055,1.82,.055,ribs)
            for d in (.066,depth-.066):
                box(s*(W/2-.061),d,H/2,.13,.132,H,profile)
        for z in (.065,H-.065):
            box(0,depth/2,z,W+.09,depth+.09,.13,profile)
        box(0,.02,H-.984,W-.21,.155,1.933,navy)
        box(0,.013,display_z,w+.188,.142,h+.185,shadow)
        # The rear is a plain panel with a single painted Block M.
        block_m(b,p(0,depth-.017,H*.49),16.22,(-sign,0,0),(0,0,1),gold)
        b.finish(end+' | Navy paneling and street Block M')

        # Full-height acoustic towers, auxiliary displays and smaller Block Ms.
        for s in (-1,1):
            x = s*side
            box(x,.006,H/2,wing-.14,.155,H-.28,slot)
            for j in range(23):
                xx = x+(j-11)*(wing-.38)/22
                box(xx,-.075,H/2,.039,.055,H-.40,grille)
            for j in (0,1,2,3,4,5):
                z = 2.15+j*(H-2.5)/5
                box(x,-.091,z,wing-.18,.035,.044,profile)
            for u in (-1,1):
                box(x+u*(wing/2-.077),-.06,H/2,.102,.18,H-.17,profile)
            block_m(b,p(x,-.131,H*.54),2.28,(sign,0,0),(0,0,1),gold)
            # Game clock on the left and play clock on the right.
            text = '12:00' if s == -1 else '40'
            scale = .65 if s == -1 else .85
            cx = x + (.125 if s == -1 else -.04)
            width = 3.69 if s == -1 else 2.55
            z = 1.055
            box(cx,-.146,z,width,.143,1.78,steel)
            box(cx,-.221,z,width-.116,.094,1.649,bezel)
            box(cx,-.296,z+.837,width+.04,.275,.07,profile)
            for j,char in enumerate(text):
                tx = cx + (j-(len(text)-1)*.5)*scale
                if char == ':':
                    for off in (-.224,.224):
                        box(tx,-.281,z+off,.116,.023,.116,number)
                    continue
                lit = {'1':'bc','2':'abdeg','0':'abcdef','4':'bcfg'}[char]
                for idx, position in enumerate('abcdefg'):
                    dx,dz = ((0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0))[idx]
                    bar_w = scale*.615 if dx==0 else scale*.119
                    bar_h = scale*.12 if dx==0 else scale*.653
                    box(tx+dx*scale*.359,-.281,z+dz*scale*.363,
                        bar_w,.023,bar_h,number if position in lit else dark)
        b.finish(end+' | Speaker grilles and auxiliary clocks')

        # Roof edge, hatches, safety rails, antennae and four lighting gantries.
        box(0,depth/2,H+.036,W-.21,depth-.19,.087,roof)
        for j in range(-24,25):
            x = j*(W-.55)/48
            box(x,depth/2,H+.092,.047,depth-.29,.037,alloy)
        for d in (.12,depth-.12):
            box(0,d,H+.115,W,.118,.17,profile)
        for d in (1.1,4.73):
            for z in (.54,1.014):
                bar((-26.5,d,H+z),(26.5,d,H+z),.021,steel)
            for j in range(-13,14):
                x = 26.5*j/13
                bar((x,d,H+.08),(x,d,H+1.034),.028,steel)
        for x in (-26.5,26.5):
            for z in (.54,1.014):
                bar((x,1.1,H+z),(x,4.73,H+z),.021,steel)
        for x in (-24,-14,-5,5,14,24):
            for d in (2.03,3.9):
                box(x,d,H+.191,1.36,1.09,.21,alloy)
                box(x,d,H+.319,1.52,1.21,.077,steel)
                for i in range(-3,4):
                    box(x+i*.183,d,H+.369,.117,.979,.032,alloy)
        for x in (-21.33,-7.11,7.11,21.33):
            for dx in (-.39,.39):
                box(x+dx,.421,H+.547,.074,.084,.94,steel)
                bar((x+dx,1.055,H+.107),(x+dx,.416,H+.752),.036,steel)
            box(x,.412,H+.648,1.055,.647,.694,alloy)
            box(x,.394,H+1.039,1.314,.972,.121,steel)
            box(x,.088,H+.664,.932,.109,.533,shadow)
            for dx in (-.174,.174):
                bar((x+dx,.056,H+.66),(x+dx,-.094,H+.621),.174,profile,12)
                bar((x+dx,-.094,H+.621),(x+dx,-.106,H+.618),.14,light,12)
            for j in range(4):
                box(x,.74,H+.435+j*.105,.907,.042,.046,shadow)
        for x in (-16.45,0,16.45):
            d = 3.45
            height = 3.64 if abs(x)>1 else 4.3
            box(x,d,H+.14,.55,.55,.12,alloy)
            bar((x,d,H+.18),(x,d,H+height),.038,steel)
            for dx in (-.53,.53):
                bar((x+dx,d,H+.15),(x,d,H+1.49),.015,steel,6)
            bar((x,d,H+height-.035),(x,d,H+height+.13),.075,tube)
        b.finish(end+' | Roof access, beacons and lighting')

        # The LED image is a separate editable mesh. Mirrored tonal wings
        # frame an unscreened maize M in the pre-game graphic.
        x0, half = w*.5, h*.5
        def artwork(vertices,d,m):
            poly([(x,z+display_z) for x,z in vertices],d,m)
        artwork([(-x0,-half),(x0,-half),(x0,half),(-x0,half)],-.071,video)
        for s in (-1,1):
            def wing_panel(x0p,x1p,depth_offset,material):
                for up in (1,-1):
                    artwork([(s*x0p,0),(s*x1p,0),
                             (s*(x1p+5.5),up*half),(s*(x0p+5.5),up*half)],
                            depth_offset,material)
            wing_panel(9.34,12.34,-.078,video_mid)
            wing_panel(12.34,12.56,-.078,video_line)
            wing_panel(13.6,17.48,-.078,video_dark)
            wing_panel(15.54,15.72,-.087,video_line)
            wing_panel(16.00,16.37,-.087,video_maize)
            wing_panel(17.24,17.48,-.087,video_line)
            for j in range(-5,6):
                z = j*1.21
                width = .62 if j%5==0 else .28
                artwork([(s*(x0-.38),z-.044),(s*(x0-.38-width),z-.044),
                         (s*(x0-.38-width),z+.044),(s*(x0-.38),z+.044)],
                        -.09,video_line)
        block_m(b,p(0,-.102,display_z),16.00,(sign,0,0),(0,0,1),video_maize)
        b.finish(end+' | LED artwork • 152 × 55 ft')

        # Custom slab-serif stadium lettering. Contours permit a physical
        # return on each gold letter without relying on installed typefaces.
        glyphs = {
            'M':(124,[[(0,0),(50,0),(50,20),(40,20),(40,60),(62,31),
                       (84,60),(84,20),(74,20),(74,0),(124,0),(124,20),
                       (113,20),(113,80),(124,80),(124,100),(84,100),
                       (62,70),(40,100),(0,100),(0,80),(11,80),(11,20),(0,20)]]),
            'I':(52,[[(0,0),(52,0),(52,20),(39,20),(39,80),(52,80),
                      (52,100),(0,100),(0,80),(13,80),(13,20),(0,20)]]),
            'C':(82,[[(15,0),(67,0),(82,15),(82,38),(56,38),(56,24),
                       (53,21),(29,21),(26,24),(26,76),(29,79),(53,79),
                       (56,76),(56,62),(82,62),(82,85),(67,100),(15,100),
                       (0,85),(0,15)]]),
            'H':(104,[[(0,0),(46,0),(46,20),(36,20),(36,40),(68,40),
                        (68,20),(58,20),(58,0),(104,0),(104,20),(94,20),
                        (94,80),(104,80),(104,100),(58,100),(58,80),(68,80),
                        (68,60),(36,60),(36,80),(46,80),(46,100),(0,100),
                        (0,80),(10,80),(10,20),(0,20)]]),
            'G':(86,[[(15,0),(71,0),(86,15),(86,55),(44,55),(44,37),
                       (60,37),(60,24),(57,21),(29,21),(26,24),(26,76),
                       (29,79),(57,79),(60,76),(60,66),(86,66),(86,85),
                       (71,100),(15,100),(0,85),(0,15)]]),
            'A':(104,[[(0,0),(44,0),(44,19),(36,19),(39,30),(65,30),
                        (68,19),(60,19),(60,0),(104,0),(104,20),(95,20),
                        (72,100),(32,100),(9,20),(0,20)]]),
            'N':(106,[[(0,0),(46,0),(46,20),(36,20),(36,57),(72,0),
                        (96,0),(96,80),(106,80),(106,100),(60,100),
                        (60,80),(70,80),(70,43),(34,100),(0,100),
                        (0,80),(10,80),(10,20),(0,20)]]),
            'S':(82,[[(14,0),(68,0),(82,14),(82,46),(68,60),(29,60),
                       (26,63),(26,76),(29,79),(54,79),(57,76),(57,69),
                       (82,69),(82,86),(68,100),(14,100),(0,86),(0,54),
                       (14,40),(53,40),(56,37),(56,24),(53,21),(28,21),
                       (25,24),(25,31),(0,31),(0,14)]]),
            'T':(94,[[(22,0),(72,0),(72,20),(60,20),(60,79),(74,79),
                       (74,64),(94,64),(94,100),(0,100),(0,64),(20,64),
                       (20,79),(34,79),(34,20),(22,20)]]),
            'D':(95,[[(0,0),(77,0),(95,18),(95,82),(77,100),(0,100),
                       (0,80),(11,80),(11,20),(0,20)]]),
            'U':(104,[[(26,0),(78,0),(94,16),(94,80),(104,80),(104,100),
                        (58,100),(58,80),(68,80),(68,26),(63,21),(41,21),
                        (36,26),(36,80),(46,80),(46,100),(0,100),(0,80),
                        (10,80),(10,16)]]),
            ' ':(39,[])
        }
        # Bridge the counters to their contours in two places, giving the
        # letters actual openings and keeping every extrusion watertight.
        cutouts = {
            'D': ([(37,21),(64,21),(69,26),(69,74),(64,79),(37,79)], 1, 4, 1, 4),
            'A': ([(43,48),(61,48),(52,82)], 4, 5, 0, 1)
        }
        text = 'MICHIGAN STADIUM'
        tracking = 10.5
        span = sum(glyphs[ch][0]+tracking for ch in text)-tracking
        xpos = -span*.5
        for ch in text:
            width, contours = glyphs[ch]
            def points(path):
                return [((xpos+x)*26.2/span, H-1.738+.01494*z) for x,z in path]
            for contour in contours:
                path = points(contour)
                outer = list(range(len(path)))
                boundaries = [outer]
                caps = [outer]
                if ch in cutouts:
                    hole, i, j, u, v = cutouts[ch]
                    inner = list(range(len(path),len(path)+len(hole)))
                    path += points(hole)
                    boundaries.append(inner[::-1])
                    caps = [outer[i:j+1]+inner[u:v+1][::-1],
                            outer[j:]+outer[:i+1]+(inner[v:]+inner[:u+1])[::-1]]
                vertices = [p(x,d,z) for d in (-.193,-.044) for x,z in path]
                n = len(path)
                faces = caps + [[k+n for k in reversed(cap)] for cap in caps]
                for ring in boundaries:
                    for a,c in zip(ring,ring[1:]+ring[:1]):
                        faces.append([c,a,a+n,c+n])
                b.shell(vertices,faces,gold)
            xpos += width+tracking
        b.finish(end+' | MICHIGAN STADIUM channel letters')
