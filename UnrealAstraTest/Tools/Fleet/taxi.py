# SPDX-License-Identifier: GPL-2.0-or-later
"""Full-size city taxi. All distances are metres."""
from math import pi, sin, cos, sqrt, exp, atan2
import bpy
from mathutils import Vector

TAU=pi*2
def group(name):
    global parts
    parts=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(parts)

def material(name, color, rough=.31, metal=0., coat=0., transparent=0.):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get("Principled BSDF")
    for n,val in [('Base Color',(*color,1)), ('Roughness',rough), ('Metallic',metal),
                  ('Coat Weight',coat), ('Coat Roughness',.12)]:
        bs.inputs[n].default_value=val
    if transparent:
        nodes=m.node_tree.nodes
        mix=nodes.new("ShaderNodeMixShader")
        clear=nodes.new("ShaderNodeBsdfTransparent")
        clear.inputs[0].default_value=(.92,.974,1.,1)
        mix.inputs[0].default_value=transparent
        m.node_tree.links.new(bs.outputs[0],mix.inputs[1])
        m.node_tree.links.new(clear.outputs[0],mix.inputs[2])
        m.node_tree.links.new(mix.outputs[0],nodes.get("Material Output").inputs[0])
    return m

yellow=material('Medallion yellow • acrylic',(1.,.455,.0001),.145,.326,.15)
yellow_bs=yellow.node_tree.nodes.get('Principled BSDF')
yellow_bs.inputs['Base Color'].default_value=(1.,.459,0.,1.)
yellow_bs.inputs['IOR'].default_value=1.28
yellow_bs.inputs['Specular Tint'].default_value=(1.,.918,.254,1.)
gold=material('Recess gold',(.54,.192,.002),.31,.15,.25)
gap=material('Panel shadow',(.013,.006,.002),.54)
rubber=material('Tire compound',(.014,.015,.017),.535)
black=material('EPDM molding',(.014,.015,.019),.36,.08)
dark=material('Air intake',(.002,.0025,.003),.63)
charcoal=material('Graphite metallic',(.061,.063,.072),.245,.75)
steel=material('Brushed steel',(.296,.28,.263),.44,.8)
alloy=material('Silver enamel',(.53,.534,.55),.244,.76,.23)
chrome=material('Polished brightwork',(.86,.89,.93),.141,.93)
glass=material('Solar green',(.015,.031,.036),.115,.54,.42,.42)
clear=material('Lens cover',(.057,.074,.091),.093,.44,.61,.921)
amber=material('Turn signal',(.99,.245,.005),.2,.39,.4)
red=material('Ruby lens',(.524,.001,.003),.142,.499,.36)
oxblood=material('Tail reflector',(.162,.002,.004),.171,.43,.25)
vinyl=material('Charcoal seat vinyl',(.054,.05,.047),.55)
trim=material('Door card',(.026,.027,.029),.55)
ink=material('Checker inlay',(.004,.003,.002),.48)
ink.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.105
checker=material('Roof light diffuser',(.99,.531,.001),.18,.31,.096)

def mesh(name,verts,faces,mat,smooth=True,bevel=0.):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.materials.append(mat)
    if smooth:
        data.polygons.foreach_set('use_smooth',[True]*len(faces))
    ob=bpy.data.objects.new(name,data)
    parts.objects.link(ob)
    if bevel:
        mod=ob.modifiers.new("Edge fillet","BEVEL")
        mod.width=bevel
        mod.segments=4
        mod.harden_normals=True
        ob.modifiers.new('Panel normals','WEIGHTED_NORMAL')
    return ob

def grid(name,rows,mat,loop=False,caps=False,flip=False,bevel=0.):
    n=len(rows[0])
    faces=[]
    for j in range(len(rows)-1):
        for i in range(n if loop else n-1):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(n*(len(rows)-1),n*len(rows)))])
    return mesh(name,[v for r in rows for v in r], [f[::-1] for f in faces] if flip else faces,mat,not bevel,bevel)

def span(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def angles(n):
    return [TAU*i/n for i in range(n)]
def blend(a,b,t):
    return a+(b-a)*t
def saturate(t):
    return max(0.,min(t,1.))
def ease(t):
    t=saturate(t)
    return t*t*(3-2*t)
def sp(a,p):
    return abs(a)**p*(1 if a>=0 else -1)

def cube(name,loc,size,mat,r=.0,rot=(0.,0.,0.)):
    x,y,z=[d/2 for d in size]
    ob=grid(name,[[(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)] for h in [-z,z]],mat,True,True,bevel=r)
    ob.location=loc
    ob.rotation_euler=rot
    return ob

def oval(name,loc,rad,mat,n=32):
    x,y,z=rad
    return grid(name,[[(loc[0]+x*cos(a)*cos(t),loc[1]+y*sin(a)*cos(t),loc[2]+z*sin(t)) for a in angles(n)] for t in span(-pi/2,pi/2,16)],mat,True)

def wire(name,pts,mat,r=.003,loop=False):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=r
    data.bevel_resolution=2
    path=data.splines.new('POLY')
    path.points.add(len(pts)-1)
    path.points.foreach_set('co',[f for pt in pts for f in (*pt,1.)])
    path.use_cyclic_u=loop
    data.materials.append(mat)
    ob=bpy.data.objects.new(name,data)
    parts.objects.link(ob)
    return ob

def spline(data,steps=8):
    p=[Vector(data[0])]+[Vector(v) for v in data]+[Vector(data[-1])]
    out=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for t in span(0,1,steps)[:-1]:
            out.append(tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d)))))
    return out+[data[-1]]

group('01 • Coachwork')
axles=(-1.39,1.61)
def shoulder(x):
    return 1.005-.018*x-.155*max(0,x-.95)**2/2.4-.042*max(0,-x-1.8)**2
def deck(x,y):
    v=abs(y)/.914
    return (shoulder(x)+.047*(1-v*v)+(.019*ease((x-1.)/.5)*ease((.636-abs(y))/.102)))
def width(x,z):
    return (.979-.021*max(0,abs(x)-1.88)**2-.009*max(0,x-1.7)**2
            -.049*((z-.69)/.444)**2-.012*ease((.445-z)/.035)+.009*ease((.335-z)/.055))
def sweep(x,y):
    u=abs(y)
    return x-(1 if x>0 else -1)*ease((abs(x)-1.985)/.55)*(.071*u**2+.162*(u/.956)**12)
def wheel_edge(x):
    dist=min(abs(x-ax) for ax in axles)
    if dist>.418:
        return .23+.151*ease((x-1.932)/.16)+.188*ease((-x-1.732)/.155)
    return .338+.407*sqrt(max(0,1-(dist/.418)**2))

xs=span(-2.54,2.53,282)
for ax in axles:
    xs=[x for x in xs if abs(x-ax)>.426]
    xs+=[ax+.418*cos(a) for a in span(0,pi,100)]+[ax-.419,ax+.419]
xs.sort()
for s in [-1,1]:
    rows=[]
    for x in xs:
        h=shoulder(x)
        a=wheel_edge(x)
        w=width(x,h-.088)
        # Run the upper body skin around the opening for the interior.
        inside=ease((x+1.841)/.247)*ease((1.177-x)/.178)
        row=[(sweep(x,y),y*s,deck(x,y)) for y in span(.813*inside,.872,57)]
        for t in span(0,pi/2,12)[1:]:
            y=.872+(w-.872)*sin(t)
            row.append((sweep(x,y),s*y,h+.004-.008*sin(t)-.084*(1-cos(t))))
        for i in range(1,64):
            z=blend(h-.088,a,i/63)
            d=min(sqrt((x-ax)**2+max(0,z-.338)**2) for ax in axles)
            y=width(x,z)+.021*ease((.493-d)/.075)-.005*ease((.421-d)/.009)
            row.append((sweep(x,y),s*y,z))
        rows.append(row)
    grid('Quarter panels and coach skin',rows,yellow,flip=s>0)
    for end in (rows[0],rows[-1]):
        # Close the rolled upper corners against the end panels.
        face=[(x,y,z) for x,y,z in end[54:80]]
        grid('End cap corner',[face,[(x,y,.69) for x,y,z in face]],yellow,flip=s*end[0][0]<0)
    for ax in axles:
        arc=[(ax-.418,.303 if ax<0 else .227)]+[(ax+.418*cos(t),.338+.407*sin(t)) for t in span(pi,0,84)]+[(ax+.418,.279 if ax>0 else .227)]
        grid('Rolled arch edge',[[(sweep(x,y),s*y,z) for y in (width(x,z)+.014,.913,.887)] for x,z in arc],yellow)
        grid('Inner wheelhouse',[[(x,s*y,z+.005) for y in [.913,.598]] for x,z in arc],dark)
        mesh('Wheel well back',[(x,s*.599,z+.006) for x,z in arc],[tuple(range(len(arc)))],dark,False)
        wire('Fender bead',[(sweep(x,width(x,z)+.016),s*(width(x,z)+.016),z) for x,z in arc],yellow,.004)
    cube('Sill protector',(.11,.916*s,.254),(2.137,.07,.087),black,.019)
    wire('Hood cut',[(sweep(x,.827),s*.827,deck(x,.827)+.001) for x in span(1.,2.53,72)],gap,.0025)
    wire('Decklid edge',[(sweep(x,.707),s*.707,deck(x,.707)) for x in span(-2.54,-1.55,46)],gap,.0027)
cube('Underframe',(0,0,.306),(4.5,1.33,.138),dark,.045)
for sign,end in [(-1,-2.54),(1,2.53)]:
    grid('End panel',[[(sweep(end,y)-sign*.016*t,y,blend(.426,deck(end,y),t)) for y in span(-.916,.916,100)] for t in span(0,1,20)],yellow,flip=sign<0)
    for s in [-1,1]:
        grid('Fender return',[[(sweep(end,y)-sign*.016*t,s*y,blend(.41,deck(end,y)-.09*t*.4,t)) for y in span(.909,.95,16)] for t in span(0,1,20)],yellow,flip=s*sign<0)

# Continuous molded bumper covers with a soft rubbing rib.
def bumper(side,sg,xoff,yoff,z,t):
    x0=2.012 if side>0 else 1.792
    x1=2.65+xoff
    w=.997+yoff
    if t<=0:
        return (side*blend(x0,x1-.296,t+1),sg*w,z)
    return (side*(x1-.296+.296*sp(sin(t),.72)),sg*w*sp(cos(t),.72),z)
for side in [-1,1]:
    for sg in [-1,1]:
        profile=[(-.272,-.245,.181),(-.119,-.073,.186),(-.074,-.042,.199),(-.039,-.027,.228),(-.025,-.019,.253),(-.013,-.014,.285),(-.006,-.009,.338),(-.004,-.006,.389),(-.002,-.005,.414),(-.004,-.005,.425),(.002,0,.433),(.003,0,.444),(.003,0,.492),(.001,-.002,.503),(-.01,-.01,.514),(-.049,-.019,.522),(-.128,-.05,.533),(-.236,-.093,.536)]
        def cover(d,f,z,t):
            return bumper(side,sg,d,f,z+(.145-.037*ease((.412-z)/.234) if side<0 else .083),t)
        ts=span(-1,0,30)[:-1]+span(0,pi/2,84)
        grid('Wraparound fascia',[[cover(d,f,z,t) for t in ts] for d,f,z in profile],yellow,flip=side*sg<0)
        wire('Bumper parting line',[cover(-.004,-.005,.425,t) for t in ts],gold,.0028)
        # Molded rub strips feather into the end cap at each end.
        rib=[t for t in ts if -.905<t<1.176]
        grid('Raised bumper strip',[[cover(.003+.012*ease((t+.91)/.075)*ease((1.176-t)/.084)*k,.012*ease((t+.91)/.075)*ease((1.176-t)/.084)*k,z,t) for t in rib] for z,k in [(.437,0),(.439,.7),(.444,1),(.476,1),(.483,.71),(.486,0)]],yellow,flip=side*sg<0)

group('02 • Greenhouse and glazing')
def cab(t):
    return (-1.69+.49*t+.082*t*t,1.05-.535*t-.169*t*t,.889-.108*t-.041*t*t,1.008+.468*t)
def flank(u,t,d=0.):
    a,b,w,z=cab(t)
    x=blend(a,b,u)
    return (x,w+d-.035*(2*u-1)**4,z-.033*x*(1-t)-.037*(2*u-1)**4*t)
def screen(u,t,d=0.,side=1):
    a,b,w,z=cab(t)
    x=b if side==1 else a
    return (x+side*(d+(.129-.061*t)*(1-u*u)),u*(w-.035),z-.033*x*(1-t)-.037*t+.038*(1-u*u))
for s in [-1,1]:
    def sidepoint(u,t,d):
        x,y,z=flank(u,t,d)
        return x,s*y,z
    def sidepane(name,left,right,bottom,top,depth,mat):
        def pane(u,t):
            k=blend(bottom,top,t)
            x=blend(left(k),right(k),u)
            k-=.047*max(0,(abs(u-.5)-.405)/.095)**3*t**5
            k+=.02*max(0,(abs(u-.5)-.405)/.095)**3*(1-t)**5
            return sidepoint(x,k,depth)
        grid(name,[[pane(u,t) for u in span(0,1,48)] for t in span(0,1,28)],mat,flip=s>0)
        return [pane(u,0.) for u in span(0,1,48)]+[pane(1.,t) for t in span(0,1,28)]+[pane(u,1.) for u in span(1,0,48)]+[pane(0.,t) for t in span(1,0,28)]
    def mid(t):
        a,b,w,z=cab(t)
        return (-.143-.071*t-a)/(b-a)
    for lo,hi in [(lambda t:0.,lambda t:.167-.072*t),(lambda t:mid(t)-.018,lambda t:mid(t)+.018),(lambda t:.963,lambda t:1.)]:
        grid('Pillar',[[sidepoint(blend(lo(t),hi(t),u),t,.001) for u in span(0,1,12)] for t in span(-.066,1,34)],yellow,flip=s>0)
    for a,b in [(-.076,.083),(.923,1.)]:
        grid('Window rail',[[sidepoint(u,t,0) for u in span(0,1,76)] for t in span(a,b,7)],yellow,flip=s>0)
    for lo,hi in [(lambda t:.161-.074*t,lambda t:mid(t)-.014),(lambda t:mid(t)+.014,lambda t:.969)]:
        pts=sidepane('Tempered side glass',lo,hi,.069,.939,.003,glass)
        wire('Window seal',pts,black,.013,True)
    wire('Quarter light divider',[sidepoint((-.807-.074*t-cab(t)[0])/(cab(t)[1]-cab(t)[0]),t,.006) for t in span(.07,.94,25)],black,.012)
    wire('B post seam',[sidepoint(mid(t),t,.002) for t in span(-.02,1,41)],gap,.0024)
    wire('Stainless belt reveal',[sidepoint(u,.049,.01) for u in span(.144,.97,75)],chrome,.005)
    for side in [s]:
        # Front and rear glazing are gently barrel curved.
        for l,r in [(-1.,-.942),(.942,1.)]:
            grid('Painted screen surround',[[screen(u,t,.001,side) for u in span(l,r,8)] for t in span(-.054,1,50)],yellow,flip=side<0)
        for a,b in [(-.068,.036),(.928,1.)]:
            grid('Header',[[screen(u,t,0,side) for u in span(-1,1,64)] for t in span(a,b,8)],yellow,flip=side<0)
        grid('Laminated glass',[[screen(u,t,.002,side) for u in span(-.95,.95,80)] for t in span(.028,.944,40)],glass,flip=side<0)
        for u in (-.95,.95):
            wire('Frit edge',[screen(u,t,.003,side) for t in span(.03,.944,40)],black,.016)
        for t in (.032,.939):
            wire('Frit edge',[screen(u,t,.003,side) for u in span(-.95,.95,64)],black,.0185)
        for side_edge in [-1,1]:
            wire('Screen corner',[screen(side_edge*(.835+.115*sin(a)),.832+.107*cos(a),.003,side) for a in span(0,pi/2,24)],black,.02)
        if side<0:
            for t in span(.15,.81,10):
                wire('Defroster',[screen(u,t,.004,side) for u in span(-.92,.92,36)],steel,.00069)
def roof(u,v):
    x,y,z=flank(u,1.)
    return (x+.068*(1-v*v)*(2*u-1)**7,v*y,z+.038*(1-v*v)+.018*(1-(2*u-1)**6)*(1-v**8))
grid('Crowned roof',[[roof(u,v) for u in span(0,1,80)] for v in span(-1,1,62)],yellow)
for s in (-1,1):
    wire('Roof channel',[roof(u,s*.944) for u in span(.01,.99,52)],gold,.0038)
    for line in [[(-1.247,1.068),(-1.24,.953),(-1.208,.866),(-1.05,.772),(-.943,.609),(-.902,.434),(-.897,.251)],
                 [(-.143,1.025),(-.115,.911),(-.102,.712),(-.101,.436),(-.123,.252)],
                 [(.983,.995),(1.014,.927),(1.028,.814),(1.019,.46),(.99,.252)]]:
        path=[]
        for x,z in spline(line):
            y=width(x,z)
            if z>shoulder(x)-.088:
                q=saturate((shoulder(x)+.004-z)/.092)
                y=.872+(width(x,shoulder(x)-.088)-.872)*sqrt(max(0,1-(1-q)**2))
            path.append((x,s*y,z))
        wire('Door margin',path,gap,.0031)
    for x0,x1 in [(-.859,-.112),(-.092,.987)]:
        x=(x0+x1)/2
        cube('Body side molding',(x,s*.984,.586),(x1-x0,.031,.069),black,.015)
        cube('Upper molding bead',(x,s*1.,.608),(x1-x0-.021,.005,.006),charcoal,.002)
    for x in [-.964,.064]:
        y=width(x,.907)
        oval('Handle cup',(x,s*y,.893),(.093,.009,.043),gold)
        cube('Handle foot',(x,s*(y+.013),.92),(.22,.03,.044),black,.014)
        cube('Door pull',(x,s*(y+.028),.924),(.167,.045,.041),black,.019)
        oval('Key barrel',(x+.086,s*(y+.031),.923),(.01,.003,.01),steel)
    cube('Mirror bracket',(.838,s*.939,1.064),(.142,.166,.055),black,.023,(0,0,s*-.34))
    cube('Power mirror',(.798,s*1.022,1.114),(.139,.207,.141),black,.055,(0,0,-s*.19))
    cube('Mirror glass',(.732,s*1.034,1.114),(.014,.156,.091),chrome,.006,(0,0,-s*.19))
    oval('Fender marker',(1.159,s*.979,.707),(.019,.005,.014),amber)
    wire('Wiper arm',[screen(s*u,t,.016,1) for u,t in [(.533,.041),(.472,.083),(.318,.119)]],black,.007)
    wire('Wiper blade',[screen(u,.097+.053*abs(u),.017,1) for u in span(s*.046,s*.781,24)],black,.008)
wire('Fuel flap',[(x,width(x,z)+.002,z) for a in angles(60) for x,z in [(-1.865+.082*sp(cos(a),.667),.883+.082*sp(sin(a),.667))]],gap,.0028,True)

group('03 • Passenger compartment')
cube('Floor pan',(-.025,0,.361),(2.72,1.788,.192),trim,.069)
cube('Instrument panel',(.837,0,.948),(.469,1.59,.135),trim,.067)
oval('Instruments',(.672,-.414,1.012),(.172,.229,.081),trim)
cube('Parcel shelf',(-1.381,0,1.036),(.542,1.647,.081),trim,.036)
cube('High brake light',(-1.507,0,1.093),(.125,.32,.057),black,.021)
cube('Stop lens',(-1.569,0,1.096),(.012,.282,.034),red,.005)
cube('Day night mirror',(.501,0,1.346),(.054,.23,.071),black,.018)
wire('Mirror stem',[(.509,0,1.348),(.467,0,1.425)],charcoal,.01)
wire('Steering rim',[(.535+.056*sin(a),-.426+.174*cos(a),1.014+.162*sin(a)) for a in angles(64)],black,.017,True)
cube('Airbag',(.556,-.426,1.01),(.082,.255,.106),trim,.03,(0,.35,0))
for s in [-1,1]:
    cube('Door lining',(-.151,.839*s,.727),(2.164,.084,.538),trim,.041)
    for x in [-.953,.036]:
        y=.442*s
        cube('Seat cushion',(x+.18,y,.567),(.494,.573,.153),vinyl,.072)
        cube('Seat back',(x,y,.844),(.205,.553,.599),vinyl,.091,(0,-.16,0))
        cube('Headrest',(x-.059,y,1.207),(.189,.294,.232),vinyl,.078,(0,-.07,0))
        for k in (-1,1):
            cube('Bolster',(x+.064,y+k*.205,.856),(.153,.13,.495),trim,.058,(0,-.16,0))
            wire('Headrest post',[(x-.06,y+k*.085,z) for z in (1.106,1.159)],steel,.008)

group('04 • Checker beacon')
cube('Magnetic base',(-.284,0,1.548),(.351,.502,.043),black,.021)
cube('Beacon gasket',(-.284,0,1.568),(.339,.493,.025),yellow,.011)
def beacon(t,a):
    return (-.284+(.169-.042*t)*sp(cos(a),.287),(.246-.046*t)*sp(sin(a),.287),1.568+.123*t)
grid('Translucent taxi sign',[[beacon(t,a) for a in angles(64)] for t in [0,.35,.69,.89,1]],checker,True,True,bevel=.012)
for row in range(3):
    for col in range(13):
        if (row+col)%2: continue
        for side in (-1,1):
            grid('Check',[[(-.284+side*((.169-.042*t)*(1-abs(y)**7)**(1/7)+.002),(.246-.046*t)*y,1.568+.123*t) for y in span(-.935+1.87*col/13,-.935+1.87*(col+1)/13,4)] for t in [.096+row*.264,.096+(row+1)*.264]],ink,flip=side<0)
for side in (-1,1):
    for i in range(5):
        ht=.122+(i%2)*.306
        grid('Checker return',[[(-.284+(.169-.042*t)*u, side*((.246-.046*t)*(1-abs(u)**7)**(1/7)+.001),1.568+.123*t) for u in span(-.69+i*.277,-.413+i*.277,5)] for t in (ht,ht+.306)],ink)
cube('Call light cap',(-.284,0,1.692),(.108,.053,.01),black,.004)

for ax,label in zip(axles,['Rear','Front']):
    for s in (-1,1):
        group('05 • '+label+' wheel '+('left' if s>0 else 'right'))
        def wp(r,a,d):
            return (ax+r*cos(a),s*(.844+d),.349+r*sin(a))
        def lathe(name,profile,mat,n=96):
            grid(name,[[wp(r,a,d) for a in angles(n)] for r,d in profile],mat,True,flip=s>0)
        def ring(name,r,d,radius,mat):
            lathe(name,[(r+radius*cos(t),d+radius*sin(t)) for t in span(0,TAU,9)],mat)
        tire_profile=[(.225,-.093),(.236,-.106),(.255,-.113),(.282,-.118),(.311,-.113),(.325,-.106),(.337,-.095),(.343,-.078),(.344,-.062)]
        lathe('Highway radial',tire_profile+[(.345,0)]+[(r,-d) for r,d in reversed(tire_profile)]+[tire_profile[0]],rubber,144)
        # Embossed sidewall dashes and mold marks.
        for a in angles(36):
            wire('Sidewall embossing',[wp(.3,t,.117) for t in span(a,a+.107,5)],rubber,.00085)
        for r,d,radius in [(.241,.109,.002),(.26,.114,.0015),(.265,.116,.0008),(.293,.117,.001),(.302,.116,.001),(.308,.114,.0012),(.322,.108,.0012)]:
            ring('Mold rib',r,d,radius,rubber)
        # Stagger the shoulder and centre tread blocks along the circumference.
        verts,faces=[],[]
        for j in range(88):
            for k,(ya,yb) in enumerate([(-.099,-.059),(-.054,-.022),(-.017,.017),(.022,.054),(.059,.099)]):
                q=len(verts)
                for inner in [True,False]:
                    for i in range(4):
                        d=ya if i in (0,1) else yb
                        a=TAU*(j+(.91 if i in (1,2) else 0)+k*.36)/88+abs(d)*.524
                        r=.349-.015*(d/.099)**6-(.009 if inner else 0)
                        verts.append(wp(r,a,d))
                for f in [(4,5,6,7),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)]:
                    faces.append(tuple(q+i for i in (f if s>0 else f[::-1])))
        mesh('Siped tread',verts,faces,rubber,False)
        lathe('Alloy barrel',[(.204,-.103),(.219,-.103),(.228,-.099),(.229,.082),(.24,.103),(.238,.11),(.23,.111),(.223,.104),(.215,.073),(.204,.057),(.204,-.103)],alloy)
        ring('Polished lip',.232,.11,.0042,chrome)
        ring('Bead seat',.22,.086,.003,steel)
        lathe('Vented disc',[(.041,.013),(.172,.013),(.175,.021),(.175,.035),(.171,.038),(.041,.038),(.041,.013)],steel)
        for r in (.106,.124,.158,.166):
            ring('Rotor wear line',r,.038,.0007,charcoal)
        cube('Caliper',(ax-.144,.889*s,.362),(.063,.059,.147),charcoal,.024)
        lathe('Pentagonal hub',[(.001,.031),(.084,.043),(.092,.062),(.075,.086),(.054,.091),(.001,.091)],alloy)
        for a in angles(5):
            a+=pi/2
            spoke=[]
            for r,hw,d in [(.043,.034,.091),(.074,.044,.095),(.102,.037,.096),(.148,.029,.103),(.202,.033,.107),(.222,.037,.105)]:
                spoke.append([(ax+r*cos(a)-w*sin(a),s*(.844+h),.349+r*sin(a)+w*cos(a)) for w,h in [(-hw*.83,d-.047),(hw*.83,d-.047),(hw,d-.011),(hw*.75,d),(-hw*.75,d),(-hw,d-.011)]])
            grid('Cast spoke',spoke,alloy,True,True,flip=s>0,bevel=.005)
            for side in (-1,1):
                wire('Spoke highlight',[(ax+r*cos(a)-side*w*sin(a),s*(.844+d),.349+r*sin(a)+side*w*cos(a)) for r,w,d in [(.079,.031,.094),(.107,.025,.097),(.149,.019,.103),(.203,.023,.107)]],chrome,.00125)
            a+=pi/5
            oval('Nut socket',wp(.054,a,.089),(.016,.007,.016),dark,18)
            oval('Chrome lug',wp(.054,a,.096),(.011,.011,.011),chrome,12)
        oval('Centre cap',wp(0,0,.092),(.037,.009,.037),chrome)
        ring('Centre cap trim',.034,.098,.002,charcoal)
        oval('Monogram',wp(0,0,.101),(.022,.003,.011),charcoal)

group('06 • Front brightwork')
def nose(y,z,d=0):
    return (sweep(2.53,y)+d+.044*(.8-z),y,z)
def badge(name,project,y,z,w,h,d,mat,p=.4,tilt=0.,n=80):
    def pt(t,a):
        u,v=t*sp(cos(a),p),t*sp(sin(a),p)
        return project(y+w*u*(1+tilt*v),z+h*v,d+.001*(1-t*t))
    grid(name,[[pt(t,a) for a in angles(n)] for t in span(.0001,1,12)],mat,True,flip=True)
    return [pt(1,a) for a in angles(n)]

outer=badge('Radiator shroud',nose,0,.719,.446,.137,.023,black,.353,.061)
wire('Grille reveal',outer,gap,.006,True)
edge=badge('Intake cavity',nose,0,.716,.417,.111,.028,dark,.337,.064)
wire('Gunmetal grille surround',edge,charcoal,.008,True)
verts,faces=[],[]
for row in range(-6,7):
    for col in range(-19,20):
        y=(col+(row%2)/2)*.022
        z=.716+row*.016
        if (abs(y)/(.406+.245*(z-.716)))**6+(abs(z-.716)/.103)**6>1:
            continue
        q=len(verts)
        for d,scale in [(.031,1.),(.039,1.),(.039,.795),(.031,.795)]:
            for a in angles(6):
                verts.append(nose(y+.01272*scale*sin(a),z+.01067*scale*cos(a),d))
        for j in range(3):
            for i in range(6):
                a=q+j*6+i
                b=q+j*6+(i+1)%6
                faces.append((a,b,b+6,a+6))
mesh('Hexagonal grille mesh',verts,faces,charcoal,False)
oval('Oval emblem frame',(2.583,0,.716),(.013,.084,.039),steel)
oval('Midnight enamel',(2.592,0,.716),(.008,.078,.033),black)
def vent(y,z,d):
    # Invert the bumper sweep to keep the intake flush with the skin.
    t=abs(y/.987)**(2/.72)
    return (2.637+.296*((1-t)**.36-1)+d+.152*(z-.385),y,z)
mouth=badge('Bumper intake',vent,0,.386,.704,.047,.008,dark,.451)
wire('Inlet return',mouth,gold,.006,True)
wire('Painted intake lip',[(x-.002,y*1.006,z+(z-.386)*.115) for x,y,z in mouth],yellow,.005,True)
for y in span(-.543,.543,6):
    wire('Intake divider',[vent(y,z,.017) for z in (.342,.429)],gold,.005)
for z in (.369,.386,.401):
    wire('Horizontal louver',[vent(y,z,.014) for y in span(-.641,.641,41)],charcoal,.002)

group('07 • Headlights and turn lamps')
for s in (-1,1):
    def lamp(u,z,d):
        y=.455+.485*u+.155*(z-.719)*(1-2*u)
        x=sweep(2.53,min(y,.941))-.177*max(0,(u-.926)/.074)**1.32
        return (x+d+.109*(.828-z),s*(y+.039*u**7+.326*d*u**4),z)
    def area(name,lo,hi,bottom,top,d,mat):
        def at(u,v):
            k=blend(lo,hi,u)
            z=blend(bottom,top,v)-.019*k*k-.013*max(0,(k-.8)/.2)**2*v
            return lamp(k,z,d)
        grid(name,[[at(u,v) for u in span(0,1,54)] for v in span(0,1,14)],mat,flip=s<0)
        return [at(u,0) for u in span(0,1,54)]+[at(1,v) for v in span(0,1,16)]+[at(u,1) for u in span(1,0,54)]+[at(0,v) for v in span(1,0,16)]
    frame=area('Light bucket',0,1,.628,.818,.012,chrome)
    wire('Headlight seal',frame,black,.009,True)
    for u0,w,z0,h,mat in [(.14,.111,.758,.045,amber),(.14,.11,.677,.029,chrome),(.445,.18,.718,.085,chrome),(.707,.071,.715,.087,chrome)]:
        def optic(r,a,d=0.):
            return lamp(u0+w*r*cos(a),z0+h*r*sin(a),.017+.013*r*r+d)
        grid('Parabolic reflector',[[optic(r,a) for a in angles(40)] for r in span(.001,1,14)],chrome,True)
        wire('Polished lens bezel',[optic(1,a) for a in angles(64)],steel,.003,True)
        for a in angles(30):
            wire('Reflector flute',[optic(r,a,.001) for r in span(.34,.96,6)],alloy,.0011)
        oval('Bulb shroud',optic(0,0,.009),(.013,.019,.014),mat)
    area('Corner amber',.779,1,.645,.812,.017,amber)
    for z in (.671,.745):
        for u in span(.793,.988,21):
            wire('Indicator prism',[lamp(u,v,.025) for v in span(z-.027,z+.026,6)],amber,.0017)
    for z in (.639,.659,.701,.712,.734,.758):
        wire('Fluted signal lens',[lamp(u,z,.029) for u in span(.785,.999,38)],gold,.003)
    for u in (.265,.634,.774):
        wire('Headlamp separator',[lamp(u,z,.031) for z in span(.632,.81-.019*u*u,22)],steel,.004)
    for u in span(.013,.986,60):
        wire('Refractor',[lamp(u,z,.037) for z in (.634-.018*u*u,.806-.028*u*u)],alloy if u<.78 else amber,.00073)
    area('Polycarbonate shield',.002,.997,.629,.817,.039,clear)

group('08 • Trunk and rear lamp clusters')
def stern(y,z,d):
    return sweep(-2.54,y)-d+.022*(z-1.038),y,z
for s in (-1,1):
    def tail(u,v,d):
        y=.575+.371*u+(.137-.128*u)*v**1.4
        z=.68+v*(.325-.094*u**3+.024*sin(u*pi))
        x=sweep(-2.54,min(y,.947))-.019*(1-v)+.081*u**14
        return (x-d,s*(y+d*u**4+.022*u**8),z)
    for lo,hi,mat in [(0,.076,black),(.076,.244,alloy),(.244,.31,oxblood),(.31,.745,red),(.745,.787,oxblood),(.787,1,red)]:
        grid('Rear light',[[tail(u,v,.016) for u in span(0,1,62)] for v in span(lo,hi,11)],mat,flip=s>0)
    for k in [0,1]:
        wire('Lamp seal',[tail(u,k,.017) for u in span(0,1,60)],black,.006)
        wire('Lamp seal',[tail(k,v,.017) for v in span(0,1,40)],black,.006)
    for vy,vy1,mat in [(.11,.215,amber),(.409,.588,oxblood),(.725,.789,red)]:
        grid('Reflector band',[[tail(u,v,.019) for u in span(.39,.787,18)] for v in span(vy,vy1,8)],mat,flip=s>0)
    for v in span(.096,.97,31):
        wire('Tail lens prism',[tail(u,v,.018) for u in span(0,1,54)],oxblood if v>.245 else chrome,.0015)
    for u in span(.026,.968,38):
        wire('Tail lens prism',[tail(u,v,.018) for v in span(.32,.97,31)],oxblood,.0009)
    wire('Trunk cut', [stern(s*y,.686,.022) for y in span(.0,.57,50)],gap,.004)
    wire('Valance swage',[bumper(-1,s,-.019,-.018,.384,t) for t in span(.978,1.386,35)],gold,.003)
    wire('Deck face crease',[stern(s*y,.935,.009) for y in span(.344,.671,34)],gold,.004)
    wire('Trunk cut',[stern(s*y,z,.022) for y,z in spline([(.569,.686),(.605,.787),(.676,.958),(.709,1.02)])],gap,.004)
    wire('Exhaust finisher',[(-2.292,s*.729,.348),(-2.519,s*.729,.337)],steel,.038)
    oval('Outlet',(-2.52,s*.729,.337),(.001,.033,.033),dark)
lip=badge('Registration tray',stern,0,.811,.311,.115,.009,gold,.322,.148)
wire('License recess edge',lip,yellow,.009,True)
badge('Inset',stern,0,.809,.231,.093,.013,yellow,.303)
for y in (-.098,.098):
    for z in (.742,.871):
        oval('Plate fastener',stern(y,z,.029),(.005,.006,.006),charcoal)
cube('Trunk release',(-2.586,0,.929),(.073,.738,.047),chrome,.021)
oval('Lock cylinder',(-2.623,0,.927),(.006,.021,.014),steel)

import sys
from pathlib import Path
