"""Michigan Stadium | animated, optional game crowd for the kickoff scenes.

The single crowd mesh carries one point per seat. Its Geometry Nodes modifier
picks among unlinked native fan models, so a saved .blend needs no scripts
or frame handlers. Reuse the returned collection in all kickoff scenes.
"""
import bpy
from math import sin, cos, pi, copysign, atan2, hypot, tau
from mathutils import Vector
from random import Random


def _wardrobe():
    palette = {
        'Maize': 'FFCB05', 'Lemon': 'FFD62D', 'Gold': 'F6B616',
        'Michigan blue': '00234B', 'Indigo': '102D55', 'Midnight': '091A32',
        'White': 'F6F7EF', 'Heather': '939CAB', 'Khaki': 'B69569',
        'Denim': '314965', 'Jeans': '202E45', 'Sneakers': 'E4E7ED',
        'Coffee': '361F15', 'Raven': '1C1512', 'Honey': 'BA854B',
        'Chestnut': '71361D', 'Silver': 'BEC1B7',
        '01': '673920', '02': '915030', '03': 'B97143', '04': 'D89567',
        '05': 'E9A579', '06': 'F8BE98', 'Lip': '661C19', 'Shadow': '201813',
        'Poms': 'FFE143'
    }
    materials = {}
    for name, rgb in palette.items():
        mat = bpy.data.materials.new('Supporters  |  ' + name)
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        color = tuple((int(rgb[i:i+2], 16) / 255.)**2.2 for i in (0, 2, 4)) + (1,)
        mat.diffuse_color = color
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = .76
        bsdf.inputs['Specular IOR Level'].default_value = .19
        materials[name] = mat
    return materials


class _Fan:
    """Connected rings for each moving part. Every pose has the same topology."""
    def __init__(self, number):
        self.number = number
        r = Random(8833 + number)
        self.maize = number < 48
        self.shirt = (r.choice(('Maize', 'Maize', 'Lemon', 'Gold')) if self.maize
                      else r.choice(('Michigan blue', 'Indigo', 'Midnight')) if number < 80
                      else 'White' if number < 90 else 'Heather')
        self.trim = 'Michigan blue' if self.maize or number >= 80 else 'Maize'
        self.pants = r.choice(('Jeans', 'Denim', 'Midnight', 'Khaki'))
        self.skin = r.choice(('01', '02', '03', '04', '04', '05', '05', '06', '06'))
        self.hair = r.choice(('Coffee', 'Raven', 'Honey', 'Chestnut', 'Silver', 'Coffee'))
        self.cap = r.choice((None, None, self.shirt, self.trim, None, 'Michigan blue', 'Maize'))
        self.long = r.random() < .30
        self.pom = (number % 4 == 0)
        self.gesture = number % 5
        self.leading = r.choice((-1, 1))
        self.angle = r.uniform(-.16, .16)
        self.lean = r.uniform(-.033, .033)
        self.jump = r.uniform(.06, .21)
        self.breadth = r.uniform(.88, 1.035)
        self.jersey = r.choice(('M','M','M','M','M','1','2','7','12','17','21',''))
        self.spread = r.uniform(-.035,.064)
        self.warmup = r.random() < .24
        self.verts, self.faces, self.colors = [], [], []

    def pose(self, e):
        self.verts.clear()
        self.faces.clear()
        self.colors.clear()
        skin, shirt, trim = self.skin, self.shirt, self.trim
        V = Vector
        # Squat a little on the downbeat. The boots leave the step on big jumps.
        z = self.jump * (max(0., (e - .79) / .21)**1.6)
        bend = .065 * max(0, 1. - e / .71)
        sway = self.lean * sin(tau * (e + .23))
        torso = V((sway, .009 + bend * .7, z - bend))
        head = torso + V((sway * .3, -.027 - .03*(1-e), 1.595))
        eyes = self.angle + self.leading*.15*(e-.5)
        fwd = V((sin(eyes), -cos(eyes), 0))
        side = V((cos(eyes), sin(eyes), 0))
        # Rows are (offset along axis, radius across, radius front-back).
        def loft(origin, rows, color, n=6, X=V((1,0,0)), Y=V((0,1,0)), Z=V((0,0,1))):
            first = len(self.verts)
            for j, (h, w, d) in enumerate(rows):
                center = origin + h * Z
                for k in range(n):
                    a = tau*(k+.5)/n
                    self.verts.append(center + X*(cos(a)*w) + Y*(sin(a)*d))
                if j:
                    m = color[j-1] if isinstance(color, tuple) else color
                    b = first+(j-1)*n
                    for k in range(n):
                        l = (k+1)%n
                        self.faces.append((b+k, b+l, b+l+n, b+k+n))
                        self.colors.append(m)
            last = first+(len(rows)-1)*n
            self.faces.extend((tuple(reversed(range(first, first+n))), tuple(range(last,last+n))))
            self.colors.extend((color[0],color[-1]) if isinstance(color,tuple) else (color,color))

        def limb(p, q, rows, col, n=5):
            axis = (q-p).normalized()
            tangent = axis.cross(V((1,0,0))).normalized()
            loft(p, rows, col, n, tangent.cross(axis), tangent, axis)

        for s in (-1,1):
            boot = V((.10*s, -.014, .064+z))
            knee = V((.091*s, -.018-.14*(bend/.065)**.5, .47+z-bend*.48))
            hip = torso + V((.089*s, 0, .88))
            loft(boot+V((0,-.024,0)), ((-.061,.068,.129),(.009,.08,.14),(.049,.057,.091)), 'Sneakers')
            limb(boot, knee, ((-.02,.069,.078),(.442,.084,.088)), self.pants)
            limb(knee, hip, ((-.02,.083,.085),(.475,.107,.119)), self.pants)
        b = self.breadth
        loft(torso, ((.805,.216*b,.147),(1.04,.205*b,.141),(1.36,.238*b,.143),
                     (1.415,.187*b,.108),(1.454,.098,.088)),
             (shirt, shirt, shirt, trim), 8)
        # Alternating collegiate block letters, varsity numbers and plain tees.
        glyphs = {
            'M': [(0,0),(16,0),(16,7),(12,7),(12,20),(22.5,7.6),(33,20),(33,7),
                  (29,7),(29,0),(45,0),(45,7),(41,7),(41,25),(45,25),(45,32),
                  (32.4,32),(22.5,20.4),(12.6,32),(0,32),(0,25),(4,25),(4,7),(0,7)],
            '1': [(1,0),(15,0),(15,5),(11,5),(11,32),(5,32),(1,28),(1,23),
                  (5,25),(5,5),(1,5)],
            '2': [(0,0),(16,0),(16,6),(6,6),(6,13),(13,13),(16,16),(16,29),
                  (13,32),(3,32),(0,29),(0,22),(6,22),(6,26),(10,26),(10,19),(3,19),(0,16)],
            '7': [(1,0),(7,0),(16,26),(16,32),(0,32),(0,22),(6,22),(6,26),(10,26)]
        }
        for i,glyph in enumerate(self.jersey):
            size,mid = (.00405,22.5) if glyph=='M' else (.00445,8)
            xoff = (i-(len(self.jersey)-1)*.5)*.088
            start = len(self.verts)
            self.verts.extend(torso+V((((x-mid)*size+xoff)*b,-.133,1.143+y*size))
                              for x,y in glyphs[glyph])
            self.faces.append(tuple(range(start, len(self.verts))))
            self.colors.append(trim)
        loft(torso, ((1.42,.067,.07),(1.546,.073,.078)), skin)
        loft(head, ((-.119,.065,.073),(-.044,.095,.113),(.065,.10,.115),(.12,.079,.083)),skin,8,side,-fwd)
        loft(head - fwd*.005, ((.043,.107,.126),(.099,.106,.121),(.143,.066,.077)),self.hair,8,side,-fwd)
        if self.long:
            loft(head - .089*fwd, ((-.228,.118,.049),(.075,.112,.07)), self.hair, 7,side,-fwd)
        if self.cap:
            loft(head, ((.066,.116,.132),(.118,.112,.126),(.159,.053,.066)), self.cap,8,side,-fwd)
            loft(head+fwd*.112, ((.059,.124,.092),(.07,.12,.09)), self.cap,6,side,-fwd)
        # Small face details, slightly open mouth during the chant.
        for s in (-1,1):
            loft(head + side*(s*.094), ((-.044,.014,.024),(.013,.016,.023)), skin,5,side,-fwd)
            loft(head + fwd*.104 + side*(s*.042), ((-.012,.012,.007),(.005,.014,.007)), 'Shadow',4,side,-fwd)
        loft(head + fwd*.104, ((-.039,.018,.028),(-.007,.013,.001)), skin,4,side,-fwd)
        loft(head + fwd*.104, ((-.065-e*.017,.026,.012),(-.058+e*.009,.032,.011)), 'Lip',5,side,-fwd)
        for s in (-1,1):
            # Variations include two fists up, rhythmic clapping, a one-arm
            # wave and pom-poms. Bend each elbow as the shoulder rotates.
            lead = self.leading == s
            clap = self.gesture == 1 and not self.pom
            u = min(1., e*1.08)
            if self.gesture in (0,3) and not lead:
                u *= .34
            theta = .29 + u*(1.93 if clap else 2.61)
            wrist_angle = 1.59+1.63*u
            armspread = -.028 if clap else .016 + u*self.spread
            inward = (-.119 + .059*sin(e*tau*2.1)) if clap else -.073+.125*u
            if self.gesture == 4:
                inward += .052*sin(e*tau*1.7)
            shoulder = torso + V((.174*b*s, -.003, 1.359))
            elbow = shoulder + .301*V((s*armspread/.301, -sin(theta), -cos(theta))).normalized()
            wrist = elbow + .263*V((s*inward/.263, -sin(wrist_angle), -cos(wrist_angle))).normalized()
            limb(shoulder, elbow,
                 ((-.041,.085,.086),(.146,.079,.076),(.172,.079,.077),
                  (.199,.071,.072),(.199,.052,.052),(.321,.049,.049)),
                 (shirt,trim,shirt,shirt,shirt if self.warmup else skin))
            limb(elbow, wrist, ((-.023,.054,.052),(.244,.036,.039),(.273,.052,.05),(.333,.045,.043)),
                 (shirt,trim,skin) if self.warmup else skin)
            if self.pom and lead:
                center = wrist + (wrist-elbow)*.35
                # Faceted tassels, irregular edges break up their silhouette at distance.
                start = len(self.verts)
                loft(center, ((-.122,.041,.053),(0,.138,.124),(.118,.051,.039)), ('Maize','Poms'),10)
                for j in range(start, len(self.verts), 2):
                    self.verts[j] = center + (self.verts[j]-center)*.48
        return self.verts

    def create(self, animated, still, materials):
        verts = self.pose(0.)
        mesh = bpy.data.meshes.new('Fan %03d • home section'%self.number)
        mesh.from_pydata(verts, [], self.faces)
        palette = list(dict.fromkeys(self.colors))
        for name in palette:
            mesh.materials.append(materials[name])
        mesh.polygons.foreach_set('material_index', [palette.index(c) for c in self.colors])
        mesh.update()
        model = bpy.data.objects.new('Cheer %03d'%self.number, mesh)
        animated.objects.link(model)
        still.objects.link(bpy.data.objects.new('Watch %03d'%self.number, mesh.copy()))
        model.shape_key_add(name='Ready', from_mix=False)
        poses = 13
        keys = mesh.shape_keys
        keys.use_relative = False
        for i in range(1,poses+1):
            k = model.shape_key_add(name='Rise %02d'%i, from_mix=False)
            k.interpolation = 'KEY_CATMULL_ROM'
            k.data.foreach_set('co', [a for p in self.pose(i/poses) for a in p])
        self.animate(keys, keys.key_blocks[-1].frame)

    def animate(self, keys, highest):
        r = Random(15551+self.number)
        phase, phase2 = r.random()*tau, r.random()*tau
        lag = r.uniform(-1, 15)
        energy = r.uniform(.69, 1.21) if not self.pom else 1.22
        bpm = 148
        for f in range(1, 962, 3):
            t = f-lag
            def fade(a,b):
                u = max(0., min(1., (t-a)/(b-a)))
                return u*u*(3.-2.*u)
            fly = fade(112,135) * (1.-fade(161,223))
            music = fade(231,318) * (1.-fade(903,992))
            roar = fade(638,673) * (1.-fade(865,914))
            beat = tau*(f-241)*bpm/2880.
            bob = .5+.5*cos(beat+.49*sin(phase)+.21*sin(phase2+f*.054))
            drift = .5+.5*sin(f*.069+phase+.41*sin(f*.042+phase2))
            restless = .5+.5*sin(f*.193+phase2)
            prep = .024+.11*drift+.076*restless
            cheer = fly*(.53+.26*restless+.15*drift)
            cheer += music*(.20+.28*drift+.21*bob+.05*restless)
            cheer += roar*(.04+.291*bob)
            level = min(1., prep + energy*cheer)
            keys.eval_time = highest*level
            keys.keyframe_insert(data_path='eval_time', frame=f, group='Game timing')
        ad = keys.animation_data
        curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
        for curve in curves:
            curve.modifiers.new('CYCLES')


def _seats(scene):
    # Start at the centers of the individual bench markers. This skips all
    # radial aisles, tunnels, the cross aisle, and the opening to the field.
    for ob in sorted(scene.objects, key=lambda o: o.name):
        if ob.type=='MESH' and 'seat number plates' in ob.name:
            mat = ob.matrix_world
            for p in ob.data.polygons:
                x,y,z = mat @ p.center
                yield x,y,z-.414,.264
    # Additional chairbacks at the Jack Roth Club and west pavilion.
    for end,x,z,rows,sections,halfspan,seats in (
            (1,94.45,26.28,7,16,86.4,17), (1,94.62,30.88,4,16,86.4,14),
            (-1,94.45,26.28,5,8,38.4,17)):
        span = 2*halfspan/sections
        d = (span-1.23)/seats
        for row in range(rows):
            xx = x+.12+row*.81
            zz = z+row*.378
            for section in range(sections):
                for i in range(seats):
                    s = -halfspan+span*section+.615+(i+.5)*d
                    if abs(s)<=45:
                        yield end*xx,s,zz,0.
                    else:
                        a = (abs(s)-45)/80
                        yield end*(19+(xx-19)*cos(a)),copysign(45+(xx-19)*sin(a),s),zz,0.


def _points(scene):
    r = Random(106601)
    positions, rotations, profiles, scales, attendance, bearings = [], [], [], [], [], []
    cameras = [o.matrix_world.translation for o in scene.objects if o.type=='CAMERA']
    for x,y,z,offset in _seats(scene):
        ox = x-min(max(x,-19),19)
        oy = y-min(max(y,-45),45)
        radius = hypot(ox,oy)
        ox,oy = ox/radius,oy/radius
        x -= offset*ox
        y -= offset*oy
        if any(abs(v.z-z-1.32)<2.6 and (v.x-x)**2+(v.y-y)**2<3.3**2 for v in cameras):
            continue
        # Maize-out in the northwestern student corner, mixed home colors
        # around the remaining bowl with more navy in the club tiers.
        student = x < -13 and y > 38
        maize = (.94 if student else .37 if not offset else .61
                 + .035*sin(.25*y+.28*x) + .03*cos(.1*x-.4*z))
        q = r.random()
        if q<maize:
            idx = 4*r.randrange(12) if student and r.random()<.38 else r.randrange(48)
        else:
            idx = r.randrange(48,80) if q<(.976 if student else .924) else r.randrange(80,96)
        positions.append((x,y,z))
        rotations.extend((0.,0.,atan2(-ox,oy)+r.uniform(-.115,.115)))
        attendance.append(r.random())
        profiles.append(idx)
        h = r.uniform(.898,1.082)
        w = r.uniform(.89,1.015)
        scales.extend((w,w,h))
        bearings.append(atan2(x/94., y/120.))
    mesh = bpy.data.meshes.new('Michigan • individual seat anchors')
    mesh.from_pydata(positions, [], [])
    for name, kind, values in (('fan','INT',profiles), ('turn','FLOAT_VECTOR',rotations),
                               ('build','FLOAT_VECTOR',scales), ('arrival','FLOAT',attendance),
                               ('bearing','FLOAT',bearings)):
        a = mesh.attributes.new(name, kind, 'POINT')
        a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',values)
    mesh.update()
    return mesh


def _scatter(obj, animated, still):
    tree = bpy.data.node_groups.new('Go Blue!  |  cheer by seat', 'GeometryNodeTree')
    tree.is_modifier = True
    socket = tree.interface.new_socket
    socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    density = socket(name='Attendance',in_out='INPUT',socket_type='NodeSocketFloat')
    density.min_value = 0
    density.max_value = 1
    density.default_value = .988
    density.subtype = 'FACTOR'
    density.description = 'Share of occupied seats. Set to zero to clear the stands'
    moving = socket(name='Cheering',in_out='INPUT',socket_type='NodeSocketBool')
    moving.default_value = True
    moving.description = 'Jump, clap, and wave poms to the timeline. Disable to hold a quiet pose'
    def node(node_type,x,y,label=''):
        n = tree.nodes.new(node_type)
        n.location = x,y
        n.label = label
        return n
    wire = tree.links.new
    inp = node('NodeGroupInput',-1290,470)
    out = node('NodeGroupOutput',1130,460)
    def attribute(name,kind,x,y):
        n = node('GeometryNodeInputNamedAttribute',x,y)
        n.data_type = kind
        n.inputs['Name'].default_value = name
        return n.outputs['Attribute']
    def math_node(op,x,y,a,b=None):
        n = node('ShaderNodeMath',x,y)
        n.operation = op
        wire(a,n.inputs[0])
        if isinstance(b, (int,float)):
            n.inputs[1].default_value = b
        elif b is not None:
            wire(b,n.inputs[1])
        return n.outputs[0]
    # A traveling wave makes adjacent sections bounce in unison while the
    # native shape-key poses vary the timing of each individual gesture.
    clock = node('GeometryNodeInputSceneTime',-1300,70)
    drift = math_node('MULTIPLY',-1100,85,clock.outputs['Frame'],-tau/256)
    angle = attribute('bearing','FLOAT',-1100,-115)
    phase = math_node('ADD',-920,85,angle,drift)
    wave = math_node('COSINE',-750,85,phase)
    crest = math_node('MAXIMUM',-580,85,wave,0.)
    bump = math_node('POWER',-410,85,crest,11.)
    lift = node('ShaderNodeValue',-575,-152,'Section wave • m').outputs[0]
    for f,v in ((1,.005),(114,.014),(137,.17),(215,.008),(320,.08),
                (616,.075),(674,.175),(870,.175),(960,.012)):
        lift.default_value = v
        lift.keyframe_insert(data_path='default_value',frame=f)
    height = math_node('MULTIPLY',-225,85,bump,lift)
    vec = node('ShaderNodeCombineXYZ',-45,55)
    wire(height,vec.inputs['Z'])
    offset = node('GeometryNodeSetPosition',170,525,'Seat wave')
    wire(inp.outputs['Geometry'],offset.inputs['Geometry'])
    wire(inp.outputs['Cheering'],offset.inputs['Selection'])
    wire(vec.outputs[0],offset.inputs['Offset'])
    motion = node('GeometryNodeSwitch',345,-80,'Pick fan library')
    motion.input_type = 'GEOMETRY'
    wire(inp.outputs['Cheering'],motion.inputs['Switch'])
    for j,lib in enumerate((still,animated)):
        c = node('GeometryNodeCollectionInfo',55,-235-j*250)
        c.inputs['Collection'].default_value = lib
        c.inputs['Separate Children'].default_value = True
        c.inputs['Reset Children'].default_value = True
        wire(c.outputs[0],motion.inputs['True' if j else 'False'])
    arrival = attribute('arrival','FLOAT',155,790)
    present = math_node('LESS_THAN',465,630,arrival,inp.outputs['Attendance'])
    inst = node('GeometryNodeInstanceOnPoints',845,460,'One instance per occupied seat')
    inst.inputs['Pick Instance'].default_value = True
    wire(present,inst.inputs['Selection'])
    wire(offset.outputs[0],inst.inputs['Points'])
    wire(motion.outputs[0],inst.inputs['Instance'])
    wire(attribute('fan','INT',583,128),inst.inputs['Instance Index'])
    rotation = node('FunctionNodeEulerToRotation',607,-83)
    wire(attribute('turn','FLOAT_VECTOR',365,-280),rotation.inputs[0])
    wire(rotation.outputs[0],inst.inputs['Rotation'])
    wire(attribute('build','FLOAT_VECTOR',603,-277),inst.inputs['Scale'])
    wire(inst.outputs['Instances'],out.inputs[0])
    modifier = obj.modifiers.new('Fans','NODES')
    modifier.node_group = tree


def install_crowd(scene):
    """Install once, then share this collection across the game scenes."""
    collection = bpy.data.collections.new('12  Crowd  |  fans')
    scene.collection.children.link(collection)
    obj = bpy.data.objects.new('Crowd  •  Attendance & Cheering', _points(scene))
    collection.objects.link(obj)
    still = bpy.data.collections.new('Fan library  |  standing')
    animated = bpy.data.collections.new('Fan library  |  cheering')
    materials = _wardrobe()
    for i in range(96):
        _Fan(i).create(animated,still,materials)
    _scatter(obj, animated, still)
    return collection
