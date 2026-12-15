"""Concourse and display setting. The model ends at the stadium gates."""
def build_site():
    b=Batch('07  Grounds  |  plazas & gates')
    rng=random.Random(104)
    z=16.79
    granite=mat('Concrete | Exposed aggregate','#BFB9AB',0,.91)
    edge=mat('Concrete | Chamfered curb','#E2DDCF',.07,.73)
    line=mat('Concrete | Expansion joint','#958E83',0,.8)
    flagstone=mat('Concrete | Sandstone','#C7AE91',0,.81)
    plaza=mat('Brick | Herringbone plaza','#A36C56',0,.81)
    turf=mat('Landscape | Bluegrass','#6E873D',0,.91)
    border=mat('Landscape | Low hedges','#38532D',0,.9)
    mulch=mat('Landscape | Bark mulch','#5A4433',0,.92)
    zinc=mat('Landscape | Galvanized','#8E9396',.52,.37)
    cast=mat('Landscape | Cast iron','#202A33',.42,.5)
    opal=mat('Landscape | Opal glass','#FEF5DB',.02,.39,.3)
    glass=mat('Landscape | Doors','#1A2936',.25,.3)
    roof=mat('Landscape | Membrane','#D3CEBC',.07,.71)
    backdrop=mat('Display | Pale slate','#CBD2D8',0,.95)
    deep=mat('Display | Shadow line','#263746',.24,.56)
    # Connect rectangular block edges to the rounded seating perimeter.
    def contour(a,x,y,r,h):
        j=int(a//24)%4
        u=a%24
        sx,sy=[(1,1),(-1,1),(-1,-1),(1,-1)][j]
        if j%2: u=24-u
        if u<=5: return (sx*x,sy*(y-r)*u/5,h)
        if u>=19: return (sx*(x-r)*(24-u)/5,sy*y,h)
        t=(u-5)/14*pi/2
        return (sx*(x-r+r*cos(t)),sy*(y-r+r*sin(t)),h)
    def lap(inner,outer,m):
        for i in range(96):
            b.face([contour(i,*inner),contour(i,*outer),contour(i+1,*outer),contour(i+1,*inner)],m)
    def curve(r,h):return (19+r,45+r,r,h)
    def curb(t,h):return (119+t,152+t,22+t,h)
    lap(curve(55.8,z),curve(76.9,z),pavement)
    lap(curve(76.9,z),curve(77.1,z),line)
    lap(curve(77.1,z),curve(78.65,z),flagstone)
    lap(curve(78.65,z),curve(78.85,z),line)
    lap(curve(78.85,z),curb(-2,z),granite)
    lap(curb(-2,z),curb(-1.78,z),line)
    lap(curb(-1.78,z),curb(-.26,z),pavement)
    lap(curb(-.26,z),curb(0,z-.11),edge)
    # Slender site plinth. Beneath field level the surround is recessed.
    lap(curb(0,z-.11),curb(0,z-1.64),pavement)
    lap(curb(0,z-1.64),curb(-.2,z-1.8),edge)
    lap(curb(-.2,z-1.8),curb(-.49,z-1.8),iron)
    lap(curb(-.49,z-1.8),curb(-.49,z-2.6),deep)
    lap(curb(-.49,z-2.6),curb(-2,z-2.6),deep)
    lap(curb(-2,z-2.6),curb(-2,-1.3),deep)
    b.face([contour(i,*curb(-2,-1.3)) for i in range(96)][::-1],deep)
    b.finish('Stadium site • paving & limestone edge')
    b=Batch('10  Cameras & daylight')
    lap(curb(-5,z-2.6),(3200,3200,500,z-2.6),backdrop)
    bg=b.finish('Studio floor  |  hide for transparent site')
    bg.hide_select=True
    # Let the far end of the studio table blend into the horizon.
    nd=backdrop.node_tree.nodes
    link=backdrop.node_tree.links.new
    geo=nd.new('ShaderNodeNewGeometry')
    length=nd.new('ShaderNodeVectorMath')
    length.operation='LENGTH'
    link(geo.outputs[0],length.inputs[0])
    fade=nd.new('ShaderNodeMapRange')
    link(length.outputs['Value'],fade.inputs[0])
    fade.inputs[1].default_value=203
    fade.inputs[2].default_value=350
    sky=nd.new('ShaderNodeEmission')
    sky.inputs[0].default_value=(.746,.884,1.016,1)
    mix=nd.new('ShaderNodeMixShader')
    link(fade.outputs[0],mix.inputs[0])
    link(nd.get('Principled BSDF').outputs[0],mix.inputs[1])
    link(sky.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nd.get('Material Output').inputs[0])
    for idx,n in enumerate([geo,length,fade,sky,mix,nd.get('Material Output')]):
        n.location=(idx*255-1000,450)
    b=Batch('07  Grounds  |  plazas & gates')
    for i in range(96):
        for l in (.0,.5):
            v=Vector(contour(i+l,*curve(78.87,z+.006)))
            w=Vector(contour(i+l,*curb(-2,z+.006)))
            r=(w-v).cross(Vector((0,0,1))).normalized()*.016
            b.face([v-r,v+r,w+r,w-r],line)
    b.finish('Plaza joints • radial paving')
    trees=[]
    def plot(x,y,width,depth,layer=turf,h=.15):
        b.box((x,y,z+h*.5),(width,depth,h),edge)
        b.box((x,y,z+h),(width-.39,depth-.39,.052),layer)
    def tree(x,y,h,grate=True):
        if grate:
            b.box((x,y,z+.037),(1.86,1.86,.074),cast)
            b.rod((x,y,z+.069),(x,y,z+.08),.68,mulch,12)
            for k in (-1,1):
                for j in range(9):
                    b.box((x+j*.195-.785,y+k*.756,z+.081),(.064,.227,.02),zinc)
        trees.append((x,y,z,h))
    # Four entrance plazas and perimeter garden beds.
    for s in (-1,1):
        for t in (-1,1):
            plot(100*s,113*t,21,37,turf)
            plot(68*s,137*t,34,14,turf)
            plot(75*s,107*t,19,13,turf)
            for x,y,h in [(98,98,10.6),(103,107,12),(94,116,9.1),(105,125,12.4),(77,136,11.4),(56,136,9.4),(70,109,9),(78,104,8.4)]:
                tree((x+rng.uniform(-1.6,1.6))*s,(y+rng.uniform(-1,1))*t,h+rng.uniform(-1,1),False)
            b.box((62*s,126*t,z+.014),(54,6,.027),plaza)
            for x in (41,48,55,62,69,76,83):
                b.box((x*s,126*t,z+.034),(.17,6,.014),limestone)
            for x,y in ((88,127),(47,140),(81,117),(88,101)):
                tree(x*s,y*t,rng.uniform(6,10))
            for i in range(6):
                x=97.6+rng.uniform(-3,3)
                y=100+4.9*i
                b.sphere((x*s,y*t,z+.59),(1.73,1.6,1.17),border)
        for y in (-82,-73,-64,64,73,82):
            tree(111.4*s,y,rng.uniform(5.5,7.3))
        for i in range(7):
            x=(i-3)*6.1
            plot(x,s*129.55,4.24,7.15)
        for y in (-49,-35,-21,-7,7,21,35,49):
            b.box((115*s,y,z+.058),(2.8,1.55,.12),pavement)
            b.rod((115*s,y,z),(115*s,y,z+6.2),.088,cast,10)
            b.rod((115*s,y,z),(115*s,y,z+.61),.18,cast,10)
            b.rod((115*s,y,z+6.22),(116.1*s,y,z+6.22),.069,cast)
            b.box((116.07*s,y,z+6.19),(.76,.38,.15),cast)
            b.box((116.07*s,y,z+6.1),(.67,.32,.057),opal)
    b.finish('Stadium gardens • parkways, grates & lights')
    # The perimeter wall has brick piers and iron pickets.
    def fence(a,c,n,gates=()):
        x,y=a
        dx,dy=(c[0]-x)/n,(c[1]-y)/n
        length=math.hypot(dx,dy)
        angle=atan2(dy,dx)
        def center(v,h):
            return (x+v*dx,y+v*dy,z+h)
        for i in range(n+1):
            b.box(center(i,1.47),(.63,.63,2.94),brick)
            b.box(center(i,2.98),(.78,.78,.15),limestone)
            b.box(center(i,.19),(.79,.79,.38),brick)
            b.box(center(i,2.68),(.7,.7,.083),limestone)
            if i%2==0 or i in gates:
                b.rod(center(i,3.06),center(i,3.26),.119,cast)
                b.sphere(center(i,3.365),.224,opal)
            if i==n:continue
            gate=i in gates
            if not gate:
                b.box(center(i+.5,.263),(length,.41,.526),brick,angle)
                b.box(center(i+.5,.55),(length,.48,.094),limestone,angle)
            else:
                b.box(center(i+.5,2.69),(length,.31,.52),night,angle)
                b.box(center(i+.5,2.97),(length,.37,.07),maize,angle)
            for h in (.69,2.06,2.24):
                b.box(center(i+.5,h),(length,.065,.068),cast,angle)
            num=round(length/.196)
            for k in range(1,num):
                b.box(center(i+k/num,1.199 if gate else 1.476),(.025,.028,2.28 if gate else 1.8),cast,angle)
    for s in (-1,1):
        fence((-87,145*s),(87,145*s),30,(2,3,4,5,14,15,24,25,26,27))
        for t in (-1,1):
            fence((87*t,145*s),(113*t,120*s),6,(2,3))
            fence((113*t,120*s),(113*t,56*s),11,(4,5))
    b.finish('Brick piers, globe lights & iron entrance gates')
    # Low brick concession and service buildings beyond the end stands.
    for s in (-1,1):
        for x0 in (-35,35):
            a=-math.copysign(.267,s*x0)
            x,y=x0*1.075,124.3*s
            if s>0:x,y=x0*1.095,128.5
            def rect(u,v,h,w,d,t,m):
                b.box((x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h),(w,d,t),m,a)
            for u in (-5.04,5.04):
                rect(u,0,2.61,9.93,7.92,5.22,brick)
                rect(u,0,5.24,10.06,8.13,.19,limestone)
                rect(u,0,5.39,9.76,7.95,.15,roof)
                for d in (-1,1):
                    rect(u,3.985*d,2.1,2.37,.09,4.25,glass)
                    rect(u,4.3*d,4.16,3.26,1.13,.15,iron)
                    rect(u,4.91*d,4.19,3.43,.12,.14,night)
                    for f in [-1.23,0,1.23]:
                        rect(u+f,4.059*d,2,.067,.062,4,cast)
                    for f in (-3.75,3.75):
                        rect(u+f,4*d,2.47,.51,.266,5.01,brick)
                        rect(u+f,4.2*d,3,.18,.18,.59,opal)
                for a1 in (0,1,2):
                    rect(u+a1-1,-1.92,5.88,.91,1.34,.97,zinc)
                    rect(u+a1-1,-1.92,6.37,.7,.7,.027,iron)
    b.finish('North & south • service pavilions')
    exec(compile((ROOT/'foliage.py').read_text(),'foliage.py','exec'),globals())
    grove(trees)


    # The sixteen standards are shown dressed for a veterans recognition game.
    b=Batch('08  Rim  |  flags')
    red=mat('Flag • old glory red','#B52640',0,.78)
    white=mat('Flag • white','#FCF9EB',0,.78)
    blue=mat('Flag • blue field','#1B325D',0,.78)
    for t in (-1,1):
        for s in (-1,1):
            for k,degrees in enumerate((12,24,36,48)):
                a=radians(degrees)
                x=s*(19+75.26*sin(a))
                y=t*(45+75.26*cos(a))
                p=Vector((x,y,0))
                def pole(h):return p+Vector((0,0,h))
                b.rod(pole(23.88),pole(35.47),.088,alum,10)
                b.rod(pole(23.8),pole(26.65),.146,iron,10)
                b.sphere(pole(35.51),.138,maize)
                b.rod(pole(26.7)+Vector((.083,.043,0)),pole(35.4)+Vector((.083,.043,0)),.015,white,5)
                ph=rng.uniform(0,6.28)
                angle=.99+rng.uniform(-.13,.13)
                def pt(u,v):
                    # Coordinates are fractions from the hoist & top edge.
                    length=.09+u*3.46
                    wave=.21*sin(2*pi*u*1.45+ph+v*.37)*min(u*4,1)+.23*u*u
                    h=35.23-v*1.85-.32*u-.17*sin(pi*u)+.13*u*sin(6.5*u+v*1.9+ph)
                    return (x+length*cos(angle)-wave*sin(angle),y+length*sin(angle)+wave*cos(angle),h)
                for i in range(20):
                    for j in range(13):
                        m=blue if j<7 and i<8 else red if j%2==0 else white
                        b.face([pt(i/20,j/13),pt((i+1)/20,j/13),pt((i+1)/20,(j+1)/13),pt(i/20,(j+1)/13)],m)
                for j in range(9):
                    for i in range(6-j%2):
                        u,v=(1+2*i+j%2)*.4/12,(1+j)*.7/13
                        c=Vector(pt(u,v))
                        cross=Vector((-sin(angle),cos(angle),0))
                        vec=Vector((cos(angle),sin(angle),0))
                        star=[]
                        for l in range(10):
                            radius=.036 if l%2==0 else .015
                            star.append(radius*(sin(pi*l/5)*vec+Vector((0,0,cos(pi*l/5)))))
                        for f in [-1,1]: b.face([c+w+.012*cross*f for w in star],white)
    b.finish('Sixteen flagpoles • veterans recognition display')
