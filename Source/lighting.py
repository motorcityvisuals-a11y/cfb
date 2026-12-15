def build_lighting():
    stage=coll('10  Cameras & daylight')
    def camera(name,eye,target,lens,near=.75):
        ca=bpy.data.cameras.new(name)
        ca.lens=lens
        ca.clip_end=2800
        ca.clip_start=near
        ca.passepartout_alpha=.55
        o=bpy.data.objects.new(name,ca)
        stage.objects.link(o)
        o.location=eye
        o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        return o
    scene.camera=camera('01   The Big House  |  southwest aerial',(-360,-228,356),(0,0,-14),45,3)
    camera('02   Inside the bowl  |  west rim',(-89,-46,54),(3,9,8),19.1,.6)
    camera('03   Touchline  |  Block M',(-27,-11,2.6),(32,0,11.35),22,.1)
    camera('04   North end  |  upper deck',(-13,106,24),(3,5,7),26,.3)
    camera('05   Stadium plan  |  north up',(0,0,500),(0,0,0.0),35,3)
    camera('06   Main Street  |  west arcade',(-147,-114,28),(-101,-43,27),26,.3)
    camera('07   South stand  |  both towers',(-35,-251,222),(0,1,8),37,1)
    scene.frame_start=1
    scene.frame_end=7
    for o in list(stage.objects):
        if o.type!="CAMERA": continue
        idx=int(o.name[:2])
        scene.timeline_markers.new(o.name[5:],frame=idx).camera=o
        if idx==5:
            o.data.type='ORTHO'
            o.data.ortho_scale=503
    scene.frame_set(1)
    world=bpy.data.worlds.new('Late summer • clear sky')
    scene.world=world
    world.use_nodes=True
    nd=world.node_tree.nodes
    link=world.node_tree.links.new
    bg=nd.get('Background')
    tc=nd.new('ShaderNodeTexCoord')
    sep=nd.new('ShaderNodeSeparateXYZ')
    link(tc.outputs['Normal'],sep.inputs[0])
    inv=nd.new('ShaderNodeMath')
    inv.operation='MULTIPLY'
    inv.inputs[1].default_value=-1
    link(sep.outputs[2],inv.inputs[0])
    ramp=nd.new('ShaderNodeValToRGB')
    link(inv.outputs[0],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(1.13,1.34,1.54,1)
    ramp.color_ramp.elements[1].color=(.125,.355,.81,1)
    ramp.color_ramp.elements.new(.32).color=(.35,.68,1.22,1)
    link(ramp.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=.66
    for i,node in enumerate((tc,sep,inv,ramp,bg,nd.get('World Output'))):node.location=(i*310-1100,0)
    sun=bpy.data.lights.new('Sun • Ann Arbor',type='SUN')
    sun.energy=3.55
    sun.angle=radians(3.3)
    sun.color=(1.0,.893,.742)
    o=bpy.data.objects.new('Afternoon sun',sun)
    stage.objects.link(o)
    o.location=(-105,-142,185)
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES'
    scene.cycles.device='GPU'
    scene.cycles.samples=40
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.025
    scene.render.resolution_x=2400
    scene.render.resolution_y=1600
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    scene.render.filepath='//Michigan Stadium.png'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.12
    scene.world.color=(.78,.84,.96)
