"""Object-space finishes. No third-party images or material libraries required."""
def build_finishes():
    for name,m in materials.items():
        masonry=name.startswith('Brick |')
        turf=name.startswith('Turf')
        cast=name.startswith(('Concrete |','Track |','Landscape | Bluegrass'))
        glass=name.startswith('Glass |')
        if not (masonry or turf or cast or glass): continue
        color=tuple(m.diffuse_color)
        def shade(f): return tuple(min(x*f,1.0) for x in color[:3])+(1.,)
        nt=m.node_tree
        bs=nt.nodes.get('Principled BSDF')
        bs.location=(460,80)
        nt.nodes.get('Material Output').location=(810,80)
        L=nt.links.new
        def node(t,x,y):
            o=nt.nodes.new('ShaderNode'+t)
            o.location=(x,y)
            return o
        C=node('TexCoord',-1570,140)
        xyz=C.outputs['Object']
        if glass:
            sep=node('SeparateXYZ',-990,210)
            L(xyz,sep.inputs[0])
            norm=node('MapRange',-750,210)
            L(sep.outputs[2],norm.inputs[0])
            norm.inputs[1].default_value=28
            norm.inputs[2].default_value=43.5
            ramp=node('ValToRGB',-460,290)
            ramp.color_ramp.elements[0].color=shade(.49)
            ramp.color_ramp.elements[1].color=shade(1.66)
            L(norm.outputs[0],ramp.inputs[0])
            L(ramp.outputs[0],bs.inputs['Base Color'])
            bs.inputs['Coat Weight'].default_value=.35
            bs.inputs['Coat Roughness'].default_value=.087
            continue
        if masonry:
            if 'plaza' not in name:
                ax=node('SeparateXYZ',-1300,370)
                L(xyz,ax.inputs[0])
                norm=node('NewGeometry',-1550,-120)
                comp=node('SeparateXYZ',-1300,-115)
                L(norm.outputs['Normal'],comp.inputs[0])
                absolute=node('Math',-1090,-120)
                absolute.operation='ABSOLUTE'
                L(comp.outputs[0],absolute.inputs[0])
                test=node('Math',-903,-110)
                test.operation='GREATER_THAN'
                test.inputs[1].default_value=.69
                L(absolute.outputs[0],test.inputs[0])
                diff=node('Math',-1070,315)
                diff.operation='SUBTRACT'
                L(ax.outputs[1],diff.inputs[0])
                L(ax.outputs[0],diff.inputs[1])
                f=node('Math',-701,190)
                f.operation='MULTIPLY_ADD'
                L(test.outputs[0],f.inputs[0])
                L(diff.outputs[0],f.inputs[1])
                L(ax.outputs[0],f.inputs[2])
                co=node('CombineXYZ',-514,287)
                L(f.outputs[0],co.inputs[0])
                L(ax.outputs[2],co.inputs[1])
                xyz=co.outputs[0]
            wall=node('TexBrick',-280,240)
            L(xyz,wall.inputs['Vector'])
            wall.offset=.5
            wall.offset_frequency=2
            for tag,value in [('Scale',1),('Mortar Size',.0042),('Mortar Smooth',.024),('Brick Width',.223),('Row Height',.079),('Color1',shade(.72)),('Color2',shade(1.18)),('Mortar',tuple(.67*c+.33*p for c,p in zip(color,linear('C1A78D'))))]:
                wall.inputs[tag].default_value=value
            L(wall.outputs['Color'],bs.inputs['Base Color'])
            bump=node('Bump',80,-90)
            bump.invert=True
            bump.inputs['Strength'].default_value=.42
            bump.inputs['Distance'].default_value=.0031
            L(wall.outputs['Fac'],bump.inputs['Height'])
            L(bump.outputs['Normal'],bs.inputs['Normal'])
            continue
        grain=node('TexNoise',-810,110)
        L(xyz,grain.inputs[0])
        grain.inputs['Scale'].default_value=32 if turf else 6
        grain.inputs['Detail'].default_value=3.2
        grain.inputs['Roughness'].default_value=.65
        shade_ramp=node('ValToRGB',-466,280)
        L(grain.outputs['Fac'],shade_ramp.inputs[0])
        rough=cast and 'Bluegrass' in name or turf and any(k in name for k in ['spruce','rye','run-off','coaching'])
        for n,mul in enumerate((.5,1.33) if rough else (.78,1.2)):
            c=shade_ramp.color_ramp.elements[n]
            c.color=shade(mul)
            c.position=.32+.36*n
        b=node('Bump',90,-188)
        b.inputs['Strength'].default_value=.44 if turf else .21
        b.inputs['Distance'].default_value=.008 if turf else .012
        L(grain.outputs[0],b.inputs['Height'])
        L(b.outputs['Normal'],bs.inputs['Normal'])
        if rough:
            diffuse=node('TexNoise',-820,-320)
            L(xyz,diffuse.inputs[0])
            diffuse.inputs['Scale'].default_value=.68
            diffuse.inputs['Detail'].default_value=5.26
            modulation=node('MapRange',-470,-136)
            L(diffuse.outputs[0],modulation.inputs[0])
            modulation.inputs[3].default_value=.54
            modulation.inputs[4].default_value=1.47
            tint=node('MixRGB',40,310)
            tint.blend_type='MULTIPLY'
            tint.inputs[0].default_value=1
            L(modulation.outputs[0],tint.inputs[2])
            L(shade_ramp.outputs[0],tint.inputs[1])
            L(tint.outputs[0],bs.inputs['Base Color'])
        else: L(shade_ramp.outputs[0],bs.inputs['Base Color'])
