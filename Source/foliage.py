"""Deciduous shade trees for the Michigan Stadium concourse."""

def grove(points):
    """Place (east, north, ground elevation, total height) trees, in metres."""
    points = list(points)
    if not points:
        return []
    rng = random.Random(24601)
    uniform = rng.uniform
    group = '09  Landscape  |  trees'
    b = Batch(group)
    tau = 2*pi
    golden = pi*(3-sqrt(5))
    up = Vector((0,0,1))
    sun = Vector((-.5,-.65,1)).normalized()

    def radial(a):
        return Vector((cos(a),sin(a),0))

    # The aggregate crowns carry fine variations in color and relief.
    # Sprays beyond the envelope make small shadows and break up the silhouette.
    def grain(name,tone,is_bark=False):
        key = 'Arboretum  /  '+name
        if key in materials:
            return materials[key]
        m = mat(key,tone,roughness=.87 if is_bark else .78)
        tree = m.node_tree
        shader = tree.nodes.get('Principled BSDF')
        def node(kind,x,y):
            nd = tree.nodes.new('ShaderNode'+kind)
            nd.location=(x,y)
            return nd
        link = tree.links.new
        uv = node('TexCoord',-1230,180)
        source = uv.outputs['Object']
        if is_bark:
            scale = node('VectorMath',-1050,180)
            scale.operation='MULTIPLY'
            scale.inputs[1].default_value=(4,4,.56)
            link(source,scale.inputs[0])
            source = scale.outputs[0]
        noise = node('TexNoise',-840,180)
        link(source,noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=6.5 if is_bark else 4.9
        noise.inputs['Detail'].default_value=2.5
        noise.inputs['Roughness'].default_value=.66
        colors = node('ValToRGB',-570,260)
        ramp = colors.color_ramp
        ramp.interpolation='EASE'
        for n,amount in enumerate((.35,1.6)):
            element=ramp.elements[n]
            element.position=.36+n*.28
            element.color=tuple(min(v*amount,1) for v in linear(tone)[:3])+(1,)
        link(noise.outputs['Fac'],colors.inputs['Fac'])
        link(colors.outputs['Color'],shader.inputs['Base Color'])
        relief = node('Bump',-370,-45)
        relief.inputs['Strength'].default_value=.4 if is_bark else .67
        relief.inputs['Distance'].default_value=.025 if is_bark else .18
        link(noise.outputs['Fac'],relief.inputs['Height'])
        link(relief.outputs['Normal'],shader.inputs['Normal'])
        return m

    bark = grain('Furrowed bark','#645044',True)
    # Crown mass, shoot shadow, middle foliage, sunlit tips.
    palette = [
        ('Oak',        '#355a32','#355934','#527a3c','#7c9b44'),
        ('Sugar maple','#57702e','#52682e','#78933d','#a1ae4b'),
        ('Elm',        '#426739','#3d643d','#5e8645','#91a94d'),
        ('Basswood',   '#64772e','#5e6d29','#8c9c38','#b3b657'),
        ('Honeylocust','#878134','#86722c','#bd9e38','#d5b74d'),
        ('Red maple',  '#835329','#86512b','#b8642f','#d68843'),
    ]
    shades=[]
    for name,base,shade,mid,tip in palette:
        shades.append([grain(name+' canopy',base)] +
            [mat('Arboretum  /  '+name+' '+tag,color,roughness=.76,emission=.045)
             for tag,color in (('lower leaves',shade),('shoots',mid),('new growth',tip))])

    def shoot(path,radii,sides):
        """Tube swept through perpendicular rings with a consistent seam."""
        verts,faces=[],[]
        tangent=(path[1]-path[0]).normalized().orthogonal().normalized()
        for i,(p,r) in enumerate(zip(path,radii)):
            axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            tangent=(tangent-tangent.dot(axis)*axis).normalized()
            cross=axis.cross(tangent)
            for j in range(sides):
                t = tau*j/sides
                v = p+r*(1+.055*cos(5*t+i*.8))*(cos(t)*tangent+sin(t)*cross)
                verts.append(tuple(v))
            if i:
                for j in range(sides):
                    a=(i-1)*sides+j
                    c=(i-1)*sides+(j+1)%sides
                    faces.append((a,c,c+sides,a+sides))
        b.smooth.extend(range(len(b.f),len(b.f)+len(faces)))
        faces.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(verts)-sides,len(verts)))])
        b.shell(verts,faces,bark)

    def crown(origin,radius,swatches):
        rx,ry,rz = radius*uniform(.85,1.12),radius*uniform(.88,1.14),radius*uniform(.83,1.19)
        phase = uniform(0,tau)
        def shell_point(a,z):
            d=sqrt(max(0,1-z*z))
            uneven=1+.126*d*sin(3*a+phase+z)+.091*d*cos(5*a+z*3.7)+.092*sin(z*6.8+phase)
            return origin+uneven*Vector((rx*d*cos(a),ry*d*sin(a),rz*z))
        k = 7
        verts,faces=[],[]
        for i in range(5):
            for j in range(k):
                v=shell_point(phase+j*tau/k+(i%2)*.24,sin(pi*(i-2)/6))
                verts.append(tuple(v))
                if i:
                    a=(i-1)*k+j
                    c=(i-1)*k+(j+1)%k
                    faces.append((a,c,c+k,a+k))
        verts.extend([tuple(shell_point(0,-1)),tuple(shell_point(0,1))])
        for j in range(k):
            a,c=j,(j+1)%k
            faces.extend([(5*k,c,a),(5*k+1,4*k+a,4*k+c)])
        b.smooth.extend(range(len(b.f),len(b.f)+len(faces)))
        b.shell(verts,faces,swatches[0])

        # Each spray starts inside its parent canopy. Light is allowed to pass
        # through the natural gaps between sprays at the edge of the crown.
        count = 48
        for j in range(count):
            a = phase+j*golden+uniform(-.18,.18)
            z = 2*(j+uniform(.08,.92))/count-1
            p=shell_point(a,z)
            outward=(p-origin).normalized()
            axis=(outward+uniform(-.55,.55)*up+uniform(-.65,.65)*radial(a+pi/2)).normalized()
            tangent=axis.orthogonal().normalized()
            theta=uniform(-pi,pi)
            side=cos(theta)*tangent+sin(theta)*axis.cross(tangent)
            if axis.cross(side).z<0:
                side=-side
            base=p-radius*uniform(.145,.25)*outward
            u=radius*uniform(.35,.54)*axis
            v=radius*uniform(.085,.16)*side
            score = .45*outward.dot(sun)+.26*z+uniform(-.78,.78)
            color=swatches[3 if score>.5 else 1 if score<-.22 else 2]
            b.face([tuple(q) for q in (base,base+.32*u-v,base+.68*u-.7*v,
                                       base+u,base+.62*u+.83*v,base+.29*u+.92*v)],color)

    def specimen(index,kind):
        # Build a local ten-metre specimen. One linked mesh per growth habit
        # keeps the file small, even when the boulevard is planted densely.
        spread = uniform(.84,1.15)
        drift = radial(uniform(0,tau))*uniform(.07,.44)
        phase=uniform(0,tau)
        limb=lambda z: z*up+drift*(z/7)**1.8+.065*sin(.9*z)*radial(phase+.4*z)
        shoot([limb(z) for z in (0,.24,1.4,2.6,3.4,4.6,5.9,7.1,8.55)],
              [.268,.185,.161,.147,.124,.105,.081,.05,.023],10)
        for j in range(5):
            d=radial(phase+j*tau/5+uniform(-.23,.23))
            shoot([.51*up,.18*d+.14*up,uniform(.37,.52)*d+.014*up],[.092,.11,.012],5)

        for i in range(11):
            t=i/10
            a=phase+golden*i+uniform(-.29,.29)
            f=radial(a)
            side=radial(a+pi/2)
            start=limb(2.55+4.4*t+uniform(-.17,.17))
            reach=spread*(1.65+1.05*sin(pi*(t+.07))-.65*t)*uniform(.83,1.13)
            end=limb(4.52+t*3.53+uniform(-.25,.25))+f*reach
            bend=start.lerp(end,.4)+uniform(-.32,.32)*side+uniform(-.16,.17)*up
            fork=start.lerp(end,.74)+uniform(-.16,.16)*side-.19*up
            shoot([start,bend,fork,end],[.089-.029*t,.062,.048,.024],7)
            for j in (-1,0,1):
                knot = fork if j else end
                tip = end + j*uniform(.67,1.18)*side + (.28-.67*abs(j))*f + uniform(-.13,.58)*up
                branch=knot.lerp(tip,.54)+.16*radial(a+1.1*j)-.13*up
                shoot([knot,branch,tip],[.036,.023,.009],5)
                crown(tip,uniform(.92,1.39)*sqrt(spread),shades[kind])
        crown(limb(8.62),1.36,shades[kind])
        height=max(v[2] for v in b.v)
        tree=b.finish('Canopy  /  '+palette[kind][0]+'  ·  '+str(index+1).zfill(2))
        return tree,height

    order=(0,2,1,3,0,1,2,4,0,3,1,5,2,0,1,2)
    stock,planted=[],[]
    for i,(x,y,z,h) in enumerate(points):
        if i<len(order):
            ob,height=specimen(i,order[i])
            stock.append((ob,height))
        else:
            original,height=stock[(7*i+i//len(order))%len(order)]
            ob=original.copy()
            coll(group).objects.link(ob)
        ob.location=(x,y,z)
        ob.rotation_euler=(0,0,uniform(0,tau))
        ob.scale=(uniform(.92,1.07)*h/height,uniform(.92,1.07)*h/height,h/height)
        planted.append(ob)
    return planted
