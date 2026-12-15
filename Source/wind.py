"""Portable, ten-second wind cycle for the Michigan Stadium meshes.

Run animate_wind(scene) once on the stadium before creating linked variants.
All motion lives in Blender shape keys, without Python drivers or cache files.
"""
from array import array
from math import cos, sin, pi, sqrt


def _wind_panels(mesh):
    """Read the 20 by 13 patches and the two sets of 50 stars from site.py."""
    slots = {i for i, mat in enumerate(mesh.materials) if mat and mat.name.startswith("Flag •")}
    # Each white halyard shares the cloth material. Its caps have five sides
    # and its side walls extend to the cleat below the hanging flag.
    cloth = [face for face in mesh.polygons if face.material_index in slots
             and len(face.vertices) in (4,10) and min(mesh.vertices[k].co.z for k in face.vertices)>31]
    if len(cloth) != 16 * 360:
        raise ValueError("The sixteen flag panels no longer match site.py")
    panels = []
    for n in range(16):
        faces = cloth[n*360:(n+1)*360]
        cells = [tuple(p.vertices) for p in faces[:260]]
        if any(len(c) != 4 for c in cells):
            raise ValueError("Expected each flag stripe to consist of quads")
        origin = tuple(mesh.vertices[cells[0][0]].co)
        # The stars follow the local deformed cloth, on both sides. Store the
        # surface coordinates of their tips once, in units of grid cells.
        stars = []
        row = 260
        for j in range(9):
            for i in range(6-j%2):
                for side in (-1, 1):
                    for k, vid in enumerate(faces[row].vertices):
                        radius = .036 if k%2 == 0 else .015
                        u = 20*((1+2*i+j%2)/30 + radius*sin(pi*k/5)/3.46)
                        v = 13*((1+j)*.7/13 - radius*cos(pi*k/5)/1.85)
                        a, b = u-int(u), v-int(v)
                        stars.append((vid*3, 14*int(u)+int(v), a, b, side))
                    row += 1
        panels.append((origin, cells, stars))
    return panels, cloth


def _wind_grid(origin, phase):
    """Integrate unit tangents so the fabric retains its length during gusts."""
    x0, y0, z0 = origin
    # Slightly different local turbulence, with the same prevailing wind.
    seed = x0*.231 + y0*.185
    gust = 2*phase - x0*.089 + .4*sin(seed)
    gust2 = 3*phase - x0*.173 + y0*.063
    heading = -.244 + .082*sin(phase) + .123*sin(gust) + .046*sin(gust2) + .033*cos(seed)
    sag = .342 + .153*cos(gust) + .055*sin(gust2)
    strength = .95 + .21*sin(gust2) - .08*cos(gust)
    swell = seed - 8*phase + .53*sin(gust)
    ripple = 3.6*seed - 13*phase + .53*cos(gust2)
    flutter = 1.2*seed - 18*phase
    grid = [None]*(21*14)
    for j in range(14):
        v = j/13
        x, y, z = x0, y0, z0-v*1.85
        grid[j] = (x,y,z)
        for i in range(1,21):
            u = (i-.5)/20
            bend = 7.8*u + swell - .56*v
            fold = 13.6*u + ripple + .92*v
            flick = 20.4*u + flutter - 1.58*v
            amplitude = min(1., 5.8*u)*strength
            az = heading + amplitude*((.33+.22*u)*sin(bend) +
                                      .27*u*sin(fold) + .175*u*u*sin(flick))
            pitch = (-sag*(1-u)**1.4 + .078*sin(gust-2.6*u)
                     + .08*sin(bend+.75) + .102*u*cos(fold) + .077*u*u*sin(flick))
            step = 3.56/20
            x += step*cos(pitch)*cos(az)
            y += step*cos(pitch)*sin(az)
            z += step*sin(pitch)
            grid[14*i+j] = (x,y,z)
    return grid


def _wind_flags(coords, panels, phase):
    for origin,cells,stars in panels:
        grid = _wind_grid(origin,phase)
        for i,cell in enumerate(cells):
            pt = i + i//13
            for vid,k in zip(cell,(pt,pt+14,pt+15,pt+1)):
                p = vid*3
                coords[p],coords[p+1],coords[p+2] = grid[k]
        for p,k,u,v,side in stars:
            x,y,z = grid[k]
            xx,yy,zz = grid[k+14]
            a,b,c = grid[k+1]
            d,e,f = grid[k+15]
            # Bilinear interpolation with a small offset along the local normal.
            x += v*(a-x)
            y += v*(b-y)
            z += v*(c-z)
            dx,dy,dz = xx+v*(d-xx)-x, yy+v*(e-yy)-y, zz+v*(f-zz)-z
            offset = side*.010/sqrt(dx*dx+dy*dy)
            coords[p] = x + u*dx - offset*dy
            coords[p+1] = y + u*dy + offset*dx
            coords[p+2] = z + u*dz


def _wind_ribbons(mesh):
    slots = {i for i,m in enumerate(mesh.materials) if m and m.name.startswith('End zones • signal orange')}
    faces = [face for face in mesh.polygons if face.material_index in slots]
    if len(faces) != 32:
        raise ValueError("Expected two 16-segment ribbons on each goalpost")
    ribbons = []
    for start in (0,16):
        cells = [tuple(face.vertices) for face in faces[start:start+16]]
        a,b = (tuple(mesh.vertices[cells[0][k]].co) for k in (0,3))
        ribbons.append((a,b,cells))
    return ribbons,faces


def _wind_tails(coords, ribbons, phase):
    for left,right,cells in ribbons:
        x,y,z = ((a+b)*.5 for a,b in zip(left,right))
        seed = .83*x+.15*y
        gust = 2*phase-x*.089+.4*sin(seed)
        heading = -.244 + .082*sin(phase) + .15*sin(gust)
        for i,cell in enumerate(cells):
            u=(i+.5)/16
            a=9.3*u-12*phase+seed
            b=15.4*u-19*phase+1.8*seed
            pitch=-.23-.86*u+.19*sin(gust)+.16*sin(a)+.21*u*cos(b)
            az=heading+.47*sin(a+.9)+.33*u*sin(b)
            ds=.98/16
            x+=ds*cos(pitch)*cos(az)
            y+=ds*cos(pitch)*sin(az)
            z+=ds*sin(pitch)
            twist=.74*sin(a)*u+.33*sin(b)
            w=.05*cos(twist)
            dx,dy,dz=-w*sin(heading),w*cos(heading),.05*sin(twist)
            end_l=(x-dx,y-dy,z-dz)
            end_r=(x+dx,y+dy,z+dz)
            for vid,point in zip(cell,(left,end_l,end_r,right)):
                p=vid*3
                coords[p],coords[p+1],coords[p+2]=point
            left,right=end_l,end_r


def _wind_weight(t):
    """Cardinal cubic blend; the four active shapes sum to exactly one."""
    t=abs(t)
    if t<1:
        return 1 - 2.5*t*t + 1.5*t*t*t
    if t<2:
        return -.5*(t-1)*(t-2)*(t-2)
    return 0.


def animate_wind(scene):
    """Bake native cyclic motion, leaving lighting, cameras and frame range intact."""
    flags = [o for o in scene.objects if o.type=='MESH' and o.name.startswith('Sixteen flagpoles')]
    goals = [o for o in scene.objects if o.type=='MESH' and 'uprights and wind ribbons' in o.name]
    if len(flags)!=1 or len(goals)!=2:
        raise ValueError("Could not find the stadium's flags and both uprights")
    if any(ob.data.shape_keys is not None for ob in flags+goals):
        raise ValueError("The flags or goalposts already have shape keys")
    period,step=240,4
    for ob in flags+goals:
        if ob.data.users > 1:
            ob.data=ob.data.copy()
        mesh=ob.data
        parts,faces=(_wind_panels(mesh) if ob in flags else _wind_ribbons(mesh))
        deform=_wind_flags if ob in flags else _wind_tails
        # The source varies material by face. Smooth the cloth by joining
        # coincident edges after deformation, keeping the original data editable.
        group=ob.vertex_groups.new(name='Fabric')
        ids=[]
        for f in faces:
            if len(f.vertices)==4:
                ids.extend(f.vertices)
                f.use_smooth=True
        group.add(ids,1.,'REPLACE')
        weld=ob.modifiers.new(name='Fabric seams',type='WELD')
        weld.merge_threshold=.00002
        weld.vertex_group=group.name
        coords=array('f',[0.])*(3*len(mesh.vertices))
        mesh.vertices.foreach_get('co',coords)
        ob.shape_key_add(name='Basis',from_mix=False)
        for t in range(0,period,step):
            deform(coords,parts,2*pi*t/period)
            key=ob.shape_key_add(name='Breeze %03d'%(t+1),from_mix=False)
            key.data.foreach_set('co',coords)
            key.slider_min=-.125
            # Sparse support, with the poses on either side of the seam repeated.
            # Integer frames carry exact weights, including the endpoint at 241.
            for center in (t-period,t,t+period):
                if -step*2<=center<=period+step*2:
                    for delta in range(-step*2-1,step*2+2):
                        key.value=_wind_weight(delta/step)
                        key.keyframe_insert(data_path='value',frame=1+center+delta,group='Wind')
        mesh.shape_keys.animation_data.action.name='Wind  /  '+ob.name
        mesh.update()
    scene.frame_set(scene.frame_current)
    return {'flags':16,'ribbons':4,'poses':period//step,'period':period}
