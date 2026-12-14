# SPDX-License-Identifier: GPL-2.0-or-later
"""Five-door city hatch, in meters. Longitudinal datum at bumper midpoint."""
import bpy
from math import pi, sin, cos, atan2, exp, sqrt
from mathutils import Vector
from bisect import bisect_right

def material(name,c,metal=0,r=.32,coat=0,glass=0):
    m=bpy.data.materials.new(name)
    b=m.node_tree.nodes['Principled BSDF']
    for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.12)]:
        b.inputs[k].default_value=v
    if glass:
        t=m.node_tree
        mix=t.nodes.new('ShaderNodeMixShader')
        tr=t.nodes.new('ShaderNodeBsdfTransparent')
        tr.inputs[0].default_value=(.85,.92,.95,1)
        mix.inputs[0].default_value=glass
        t.links.new(b.outputs[0],mix.inputs[1])
        t.links.new(tr.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs[0])
    m.diffuse_color=(*c,1)
    return m

paint=material('Carmine enamel',(.36,.017,.019),.55,.223,.54)
shadow=material('Inset copper',(.33,.045,.003),.47,.33,.42)
rubber=material('Weatherstrip',(.012,.013,.016),0,.42)
black=material('Panel gap',(.003,.002,.002),0,.61)
tire=material('Carbon black rubber',(.016,.016,.019),0,.56)
piano=material('Piano black',(.011,.012,.015),.31,.23,.25)
glass=material('Solar glazing',(.032,.041,.047),.41,.14,.75,.65)
cloth=material('Charcoal cloth',(.037,.038,.041),0,.82)
trim=material('Graphite',(.025,.028,.033),.1,.43)
metal=material('Cast alloy',(.52,.53,.56),.77,.245,.23)
chrome=material('Satin nickel',(.76,.76,.76),.9,.14)
steel=material('Gunmetal',(.111,.112,.117),.7,.35)
white=material('Reflector',(.49,.52,.56),.39,.14,.46)
amber=material('Amber',(.86,.169,.003),.19,.235,.45)
red=material('Ruby acrylic',(.53,.003,.008),.38,.17,.63)
wine=material('Lamp housing',(.115,.002,.005),.3,.23,.6)
lens=material('Lamp glass',(.062,.069,.074),.13,.095,.33,.879)

def mesh(name,mat,verts,faces,bevel=0,indices=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    ob=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mat if isinstance(mat,list) else [mat]: me.materials.append(m)
    for i,p in enumerate(me.polygons):
        p.use_smooth=True
        if indices: p.material_index=indices[i]
    if bevel:
        b=ob.modifiers.new("Rolled edge","BEVEL")
        b.width=bevel
        b.segments=4
        b.harden_normals=True
        ob.modifiers.new("Face normals","WEIGHTED_NORMAL")
    return ob

def seq(n): return [i/n for i in range(n+1)]
def angles(n): return [i*2*pi/n for i in range(n)]
def grid(name,mat,rows,loop=False,reverse=False,bevel=0):
    n=len(rows[0])
    faces=[]
    for i in range(len(rows)-1):
        for j in range(n if loop else n-1):
            a=i*n+j
            b=i*n+(j+1)%n
            f=[a,b,b+n,a+n]
            faces.append(f[::-1] if reverse else f)
    return mesh(name,mat,[p for row in rows for p in row],faces,bevel)
def cord(name,mat,r,points,closed=False):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=3
    c.use_fill_caps=True
    sp=c.splines.new('POLY')
    sp.points.add(len(points)-1)
    for p,v in zip(sp.points,points): p.co=(*v,1)
    sp.use_cyclic_u=closed
    c.materials.append(mat)
    o=bpy.data.objects.new(name,c)
    bpy.context.scene.collection.objects.link(o)
    return o
def box(name,mat,p,size,b=.005,rot=(0,0,0)):
    x,y,z=[v/2 for v in size]
    ob=mesh(name,mat,[(a,c,d) for d in (-z,z) for a,c in [(-x,-y),(x,-y),(x,y),(-x,y)]],
         [(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],b)
    ob.location=p
    ob.rotation_euler=rot
    return ob
def oval(name,mat,p,size,rot=(0,0,0)):
    ob=grid(name,mat,[[(size[0]*cos(a)*cos(b),size[1]*sin(a)*cos(b),size[2]*sin(b)) for a in angles(48)] for b in [(v-.5)*pi for v in seq(24)]],True)
    ob.location=p
    ob.rotation_euler=rot
    return ob
def smooth(points,cyclic=False,n=8):
    res=[]
    for i in range(len(points)-int(not cyclic)):
        a,b,c,d=[points[k%len(points) if cyclic else max(0,min(k,len(points)-1))] for k in range(i-1,i+3)]
        for j in range(n):
            t=j/n
            res.append(tuple(B+.5*t*((C-A)+t*((2*A-5*B+4*C-D)+t*(3*(B-C)+D-A))) for A,B,C,D in zip(a,b,c,d)))
    if not cyclic: res.append(points[-1])
    return res
def profile(points):
    x,y=zip(*points)
    slopes=[(b-a)/(d-c) for a,b,c,d in zip(y,y[1:],x,x[1:])]
    m=[slopes[0]]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[slopes[-1]]
    def sample(t):
        if t<=x[0]: return y[0]
        if t>=x[-1]: return y[-1]
        i=bisect_right(x,t)-1
        h=x[i+1]-x[i]
        u=(t-x[i])/h
        return y[i]+u*u*(3-2*u)*(y[i+1]-y[i])+h*u*(1-u)*((1-u)*m[i]-u*m[i+1])
    return sample
def clamp(x): return max(0,min(1,x))
def fade(x):
    t=clamp(x)
    return t*t*(3-2*t)

# Body sections. Each end has its own variable-radius corner and overhang.
front=profile([(.205,1.661),(.227,1.765),(.26,1.805),(.31,1.798),(.44,1.795),(.575,1.784),(.658,1.748),(.687,1.701),(.72,1.687),(.784,1.626),(.86,1.478),(.925,1.197),(.97,1.022),(1.04,.899),(1.30,.52),(1.465,.194),(1.523,.01),(1.552,-.23),(1.564,-.436)])
rear=profile([(.205,1.658),(.245,1.762),(.322,1.802),(.41,1.79),(.53,1.785),(.604,1.77),(.665,1.713),(.73,1.699),(.94,1.673),(1.023,1.635),(1.125,1.531),(1.45,1.278),(1.51,1.201),(1.542,1.056),(1.56,.82),(1.564,.487)])
width=profile([(.205,.737),(.237,.78),(.287,.787),(.316,.8),(.49,.814),(.706,.826),(.94,.798),(1.065,.753),(1.27,.694),(1.44,.625),(1.5,.586),(1.54,.499),(1.556,.352),(1.564,.04)])
def section(d,z):
    end=(front if d>0 else rear)(z)
    deep=(.535-.199*fade((z-.72)/.24)) if d>0 else (.395-.129*fade((z-.97)/.24))
    return end,min(deep,.6*(end+.46*d)),3.65-1.33*fade((z-.77)/.35)
axles=(-1.298,1.19)
def distance(x,z):
    return sqrt(min((x-a)**2 for a in axles)+max(0,z-.314)**2)
def base(x): return 1.023-.065*x+.007*x*x
def sculpt(x,z):
    h=z-base(x)
    line=fade((x+1.67)/.27)*fade((1.13-x)/.53)
    band=(.022*exp(-((h+.132)/.058)**2)-.012*exp(-((h+.179)/.025)**2))*line
    scoop=-.027*exp(-((z-.443+.086*x)/.057)**2)*fade((x+.91)/.37)*fade((.77-x)/.38)
    flare=.042*fade((.564-distance(x,z))/.119)
    return band+scoop+flare
def side(x,z):
    d=1 if x>-.46 else -1
    e,l,n=section(d,z)
    u=max(0,(x*d-e+l)/l)
    return (width(z)+sculpt(x,z))*max(0,1-u**n)**(1/n)
def face(d,y,z):
    e,l,n=section(d,z)
    x=e
    for i in range(4):
        x=e-l+l*max(0,1-(abs(y)/(width(z)+sculpt(d*x,z)))**n)**(1/n)
    return x*d
def S(x,z,h=0): return (x,s*(side(x,z)+h),z)
def F(y,z,h=0): return (face(1,y,z)+h,s*y,z)
def R(y,z,h=0): return (face(-1,y,z)-h,s*y,z)
upperL=profile([(1.084,-1.017),(1.118,-1.098),(1.222,-1.161),(1.258,-1.165),(1.343,-1.101),(1.42,-1.031),(1.467,-.951),(1.495,-.846)])
front_light=profile([(.972,.837),(1.003,.812),(1.219,.485),(1.39,.192),(1.465,-.015),(1.495,-.215)])
def upperR(z): return min(front(z)-.238,front_light(z))
def win(x,z):
    if z<.94 or z>1.515: return 0
    left=upperL(z)
    right=upperR(z)
    if left<x<right:
        u=min(x-left,right-x,z-base(x),1.496-z)
        if u<=0:return 0
        if u<.017 or abs(x+.269+.109*(z-1.12))<.062 or abs(x+.894+.12*(z-1.12))<.015 or x>.662: return 1
        return 2
    d=1 if x>right else -1
    y=side(x,z)
    border=width(z)*(.896 if d>0 else .902)
    dz=min(1.51-z,z-(.96 if d>0 else 1.094)-.026*y*y)
    if dz<0 or y>=border:return 0
    return 1 if min(dz,border-y)<.032 else 2

# Clip each panel to the wheel arch; tuck the lip back to the wheel house.
for s in [-1,1]:
    vertices=[]
    polys=[]
    mats=[]
    rim=[]
    prev=[]
    for z in [.205+.735*t for t in seq(165)]+[.94+.575*t for t in seq(168)[1:]]+[1.515+.049*sin(t*pi/2) for t in seq(32)[1:]]:
        xs=[]
        for d in [-1,1]:
            e,l,n=section(d,z)
            vals=[d*(e-l+l*(1-t**n)**(1/n)) for t in seq(104)]
            if d<0: xs=vals
            else: xs += [xs[-1]*(1-t)+vals[-1]*t for t in seq(322)[1:-1]]+vals[::-1]
        row=[]
        for x in xs:
            p=(x,s*side(x,z),z)
            row.append((len(vertices),distance(x,z)-.384))
            vertices.append(p)
        if prev:
            for a,b,c,d in zip(prev,prev[1:],row[1:],row):
                ids=[a,b,c,d]
                if all(v[1]<0 for v in ids): continue
                if all(v[1]>=0 for v in ids):
                    f=[v[0] for v in ids]
                else:
                    f=[]
                    pair=[]
                    for (i,u),(j,v) in zip(ids,ids[1:]+ids[:1]):
                        if u>=0: f.append(i)
                        if (u<0)!=(v<0):
                            f.append(len(vertices))
                            pair.append(len(vertices))
                            vertices.append(tuple(A+(B-A)*u/(u-v) for A,B in zip(vertices[i],vertices[j])))
                    if len(pair)==2: rim.append(pair)
                polys.append(f if s==-1 else f[::-1])
                mats.append(win((vertices[a[0]][0]+vertices[c[0]][0])/2,z-.0016))
        prev=row
    crown=len(vertices)
    vertices.append((-.46,0,1.56405))
    for u,v in zip(prev,prev[1:]):
        polys.append((u[0],v[0],crown) if s<0 else (v[0],u[0],crown))
        mats.append(0)
    for i,j in rim:
        k=len(vertices)
        for a in [i,j]:
            x,y,z=vertices[a]
            vertices.append((x,y-s*.037,z))
        polys.append([i,j,k+1,k])
        mats.append(0)
    mesh('Unit body and greenhouse',[paint,piano,glass],vertices,polys,indices=mats)
    for a in axles:
        arc=[(a-.384,.205)]+[(a-.384*cos(t*pi),.314+.384*sin(t*pi)) for t in seq(120)]+[(a+.384,.205)]
        mesh('Wheelhouse',black,[(x,.502*s,z) for x,z in arc],[list(range(len(arc)))])
        grid('Arch liner',black,[[(x,s*y,z) for x,z in arc] for y in [.5,.62]]+[[S(x,z,-.03) for x,z in arc]])
        cord('Rolled arch',paint,.003,[S(x,z) for x,z in arc])
    cord('Pinch weld',black,.002,[S(x,.301) for x in [-.901+1.69*t for t in seq(100)]])
box('Floor pan',rubber,(-.04,0,.235),(3.29,1.153,.107),.045)
box('Sill core',rubber,(-.052,0,.251),(1.73,1.493,.09),.043)

# Four independent assemblies. Section profiles are measured from axle centre.
def wheel_ring(name,mat,profile,n=96):
    grid(name,mat,[[(ax+r*cos(a),s*(.724+y),.314+r*sin(a)) for a in angles(n)] for y,r in profile],True,s>0)
def wheel_point(angle,r,y): return (ax+r*cos(angle),s*(.724+y),.314+r*sin(angle))
for ax in axles:
    for s in [-1,1]:
        half=[(0,.314),(.013,.314),(.015,.306),(.018,.306),(.020,.314),(.049,.314),(.051,.306),(.054,.306),(.056,.313),(.068,.312),(.078,.31),(.084,.305),(.089,.296),(.094,.277),(.095,.254),(.092,.234),(.088,.223),(.089,.216),(.091,.212),(.084,.204),(.068,.201)]
        wheel_ring('185 touring radial',tire,[(-y,r) for y,r in half[:0:-1]]+half+[(-.068,.201)],128)
        for r in [.241,.245,.281,.284]:
            wheel_ring('Raised lettering border',tire,[(.094,r-.001),(.0957,r),(.094,r+.001)])
        verts=[]
        faces=[]
        for a in angles(78):
            for p in [-1,1]:
                for band in [[(.019,.314,0),(.047,.314,.026)],[(.055,.313,.026),(.072,.312,.041),(.082,.308,.047),(.088,.298,.056)]]:
                    k=len(verts)
                    for y,r,da in band:
                        for b in [0,.007]:
                            verts.append(wheel_point(a+da+b,r+.00036,p*y))
                    for i in range(k,len(verts)-2,2): faces.append((i,i+1,i+3,i+2))
        mesh('Angled sipes',black,verts,faces)
        wheel_ring('Inner barrel',steel,[(-.082,0),(-.082,.202),(.085,.21),(.085,.196),(-.077,.192),(-.077,0)])
        wheel_ring('Turned rim',metal,[(.06,.206),(.084,.215),(.094,.215),(.096,.211),(.096,.206),(.091,.201),(.065,.196),(.06,.206)])
        wheel_ring('Rotor',steel,[(.02,0),(.02,.156),(.029,.156),(.029,.03),(.031,0)])
        for r in [.095,.101,.12,.121,.126,.133,.14,.152]:
            wheel_ring('Rotor score',trim,[(.0293,r),(.0293,r+.0008)])
        box('Caliper',steel,(ax-.12,s*.771,.323),(.072,.041,.131),.018)
        wheel_ring('Wheel centre',metal,[(.06,.006),(.06,.072),(.086,.073),(.094,.061),(.094,0)])
        wheel_ring('Centre cap surround',steel,[(.094,0),(.095,.034),(.098,.03),(.098,0)])
        wheel_ring('Centre cap',chrome,[(.098,.027),(.102,.022),(.103,0)])
        cord('Tyre valve',rubber,.005,[wheel_point(1.892,.202,.076),wheel_point(1.892,.191,.096)])
        for a in angles(5):
            for p in [-1,1]:
                rows=[]
                for r,offset,w,y in [(.057,.011,.02,.093),(.082,.018,.013,.091),(.145,.044,.013,.081),(.191,.061,.016,.094),(.205,.067,.018,.094)]:
                    rows.append([wheel_point(a+p*offset/r+t*w/r,r,y+h) for t,h in [(-1,-.024),(1,-.024),(1,-.004),(.75,0),(-.75,0),(-1,-.004)]])
                grid('Forked spoke',metal,rows,True,bevel=.0014)
            p=wheel_point(a+pi/5,.049,.094)
            oval('Wheel nut recess',trim,p,(.014,.004,.014))
            grid('Hexagonal bolt',chrome,[[wheel_point(a+pi/5,.049,y) if r==0 else (p[0]+cos(u)*r,s*(.724+y),p[2]+sin(u)*r) for u in angles(6)] for y,r in [(.094,.009),(.102,.009),(.103,0)]],True)

# Glazing rubbers cover the edges of each bonded panel.
for s in [-1,1]:
    def seam(path,r=.0024,mat=black,h=.0006):
        cord('Panel reveal',mat,r,[S(x,z,h) for x,z in smooth(path,n=17)])
    def bonnet(d,z): return width(z)*(.896 if d>0 else .902)
    for d,mapper,z0 in [(1,F,.96),(-1,R,1.094)]:
        path=[mapper(bonnet(d,z),z,.001) for z in [z0+.013+(1.508-z0-.013)*t for t in seq(112)]]
        path+=[mapper(bonnet(d,1.508)*(1-t),1.508,.001) for t in seq(42)]
        cord('Glazing gasket',rubber,.005,path)
        cord('Cowl seal',rubber,.005,[mapper(y,z0+.026*y*y,.002) for y in [bonnet(d,z0+.013)*t for t in seq(64)]])
    for start,fn in [(.978,upperR),(1.096,upperL)]:
        cord('Upper door seal',rubber,.005,[S(fn(z),z,.002) for z in [start+(1.495-start)*t for t in seq(96)]])
    cord('Roof drip rail',piano,.005,[S(x,1.495,.002) for x in [upperL(1.495)*(1-t)+upperR(1.495)*t for t in seq(55)]])
    cord('Outer belt molding',rubber,.005,[S(x,base(x),.002) for x in [-1.046+1.791*t for t in seq(90)]])
    for off in [-.058,.058]:
        cord('B pillar trim',rubber,.0035,[S(-.269-.109*(z-1.12)+off,z,.001) for z in [1.043+.451*t for t in seq(44)]])
    cord('Quarter window divider',piano,.012,[S(-.894-.12*(z-1.12),z,.001) for z in [1.091+.397*t for t in seq(36)]])
    seam([(-.264,.302),(-.257,.61),(-.265,1.02),(-.315,1.503)])
    seam([(.638,1.06),(.722,.961),(.766,.788),(.764,.514),(.729,.351),(.657,.307),(.34,.307),(-.628,.309),(-.79,.336),(-.909,.526),(-1.031,.69),(-1.208,.895),(-1.218,1.074),(-1.189,1.227),(-1.122,1.392),(-1.008,1.485)])
    for x in [-1.067,-.094]:
        z=base(x)-.125
        oval('Door pull recess',shadow,S(x,z,-.006),(.059,.017,.051))
        oval('Door pull shadow',shadow,S(x,z,.017),(.119,.017,.022),(0,.054,0))
        oval('Body colour pull',paint,S(x,z+.004,.026),(.112,.023,.020),(0,.054,0))
        cord('Handle parting line',shadow,.0018,[S(x-.084,z+v,.041) for v in [-.007,.024]])
    cord('Mirror bracket',trim,.026,[S(.631,1.003),(.618,.855*s,1.025),(.606,.932*s,1.034)])
    box('Mirror base',rubber,(.627,.777*s,1.03),(.122,.044,.071),.02,(0,.04,-.15*s))
    oval('Mirror shroud',piano,(.603,.941*s,1.062),(.079,.122,.064))
    oval('Mirror shell',paint,(.609,.941*s,1.08),(.08,.123,.064))
    oval('Mirror seal',rubber,(.55,.941*s,1.071),(.033,.111,.059))
    oval('Mirror',chrome,(.535,.943*s,1.071),(.021,.099,.049))
    cord('Aero repeater',white,.004,[(.609+.08*cos(a),s*(.941+.123*sin(a)),1.063) for a in [1.66*t for t in seq(36)]])

# Cockpit and seating
for s in [-1,1]:
    for x in [-.811,.09]:
        y=.356*s
        box('Seat squab',cloth,(x,y,.51),(.474,.467,.168),.08)
        box('Seat back',cloth,(x-.18,y,.807),(.163,.461,.559),.074,(0,-.193,0))
        for p in [-1,1]:
            oval('Bolster',trim,(x-.133,y+p*.188,.812),(.085,.065,.264),(0,-.193,0))
            cord('Headrest post',steel,.008,[(x-.23,y+.075*p,1.005),(x-.25,y+.075*p,1.184)])
        box('Head restraint',cloth,(x-.243,y,1.187),(.16,.278,.218),.073,(0,-.08,0))
    box('Door lining',trim,(-.187,s*.731,.676),(1.83,.076,.557),.035)
    box('Armrest',rubber,(-.073,s*.678,.72),(.587,.068,.082),.038)
    box('Inner B pillar',rubber,(-.293,s*.68,1.144),(.084,.055,.549),.024,(s*.29,-.094,0))
box('Parcel shelf',trim,(-1.268,0,.96),(.46,1.36,.083),.032)
box('Instrument panel',trim,(.668,0,.831),(.532,1.441,.204),.091)
box('Console',trim,(.145,0,.505),(.713,.205,.307),.056)
oval('Cluster cowl',rubber,(.551,.372,.918),(.19,.227,.096))
cord('Steering rim',rubber,.016,[(.357-.064*sin(u),.371+.176*cos(u),.941+.165*sin(u)) for u in angles(84)],True)
for a in [0,pi,1.5*pi]:
    cord('Steering spoke',trim,.022,[(.357,.371,.941),(.357-.064*sin(a),.371+.176*cos(a),.941+.165*sin(a))])
oval('Airbag',rubber,(.354,.371,.942),(.052,.091,.066))
cord('Column',trim,.043,[(.357,.371,.941),(.57,.371,.806)])
box('Interior mirror',rubber,(.143,0,1.384),(.042,.224,.076),.016)
cord('Interior mirror bracket',rubber,.016,[(.143,0,1.384),(.08,0,1.493)])

# Curved detailing follows the bumper and wing surfaces.
def panel(name,mat,mapping,outline,layers,center=None,sub=7):
    path=smooth(outline,True,sub)
    if center is None: center=tuple(sum(k)/len(k) for k in zip(*outline))
    x0,z0=center
    return grid(name,mat,[[mapping(x0+(x-x0)*scale,z0+(z-z0)*scale,h) for x,z in path] for scale,h in layers],True)
def disk(name,mat,mapping,u,v,w,h,layers,facets=0):
    grid(name,mat,[[mapping(u+scale*w*cos(a),v+scale*h*sin(a),dh+facets*(i%2)) for i,a in enumerate(angles(64))] for scale,dh in layers],True)
def across(d):
    def pos(u,z,h=0):
        x=face(d,u,z)
        return (x+d*h,u,z)
    return pos
def curved(d):
    def pos(u,z,h=0):
        e,l,n=section(d,z)
        # Use a second parameter at the outer corners, where the body turns sharply.
        q=1-min(.998,(u/.988)**4.5)
        x=d*(e-l+l*q)
        y=side(x,z)
        r=clamp((u-.414)*1.39)
        return (x+d*h*cos(r),s*(y+h*sin(r)),z)
    return pos

G=across(1)
B=across(-1)
right=[(0,.571),(.328,.571),(.464,.566),(.509,.539),(.542,.489),(.514,.413),(.455,.321),(.389,.299),(0,.292)]
opening=right+[(-y,z) for y,z in right[-2:0:-1]]
panel('Lower bumper surround',paint,G,opening,[(1.12,-.001),(1.085,.005),(1.045,.013),(1.012,.015),(.986,.012),(.97,.006)])
panel('Radiator intake',black,G,opening,[(1,.009),(.95,.003),(.7,.0025),(.4,.002),(.001,.002)])
for y in [-.368,-.167,0,.167,.368]:
    cord('Grille support',rubber,.006,[G(y,.301+t*.265,.008) for t in seq(12)])
for z,w in [(.329,.452),(.376,.481),(.423,.509),(.47,.522),(.517,.509),(.553,.475)]:
    grid('Intake blade',rubber,[[G(y,z+dz+.009*(y/w)**2,h) for y in [(2*t-1)*w for t in seq(96)]] for dz,h in [(-.008,.003),(-.004,.018),(.001,.019),(.003,.018),(.004,.003)]])
box('Lower air dam',rubber,(1.601,0,.213),(.224,1.34,.056),.025)
cord('Bonnet leading edge',black,.0026,[G(y,.774+.002*y*y,.001) for y in [-.456+.912*t for t in seq(128)]])
for s in [-1,1]:
    L=curved(1)
    T=curved(-1)
    duct=[(.589,.34),(.621,.396),(.694,.502),(.761,.538),(.767,.463),(.744,.371),(.686,.34)]
    panel('Brake duct scallop',paint,F,duct,[(1.28,-.001),(1.18,.005),(1.06,.016),(.984,.01),(.96,.003)])
    panel('Brake duct housing',piano,F,duct,[(1,.011),(.92,.009),(.88,.005),(.62,.003),(.27,.003),(.001,.003)])
    panel('Blanking panel',rubber,F,duct,[(.852,.008),(.55,.006),(.001,.006)])
    cord('Side vent vane',trim,.008,[F(.643+.102*t,.412+.022*t,.016) for t in seq(21)])
    cord('Side vent vane',trim,.006,[F(.675+.074*t,.458+.026*t,.016) for t in seq(17)])
    lamp=[(.406,.668),(.432,.714),(.555,.804),(.694,.884),(.773,.901),(.805,.879),(.812,.796),(.769,.722),(.665,.677),(.515,.659)]
    panel('Headlight gasket',rubber,L,lamp,[(1.05,-.001),(1.032,.007),(1.005,.012),(.983,.011),(.958,.006)])
    panel('Headlight reflector housing',chrome,L,lamp,[(.99,.012),(.966,.017),(.91,.009),(.72,.006),(.5,.006),(.28,.005),(.001,.004)])
    for u,z,w,h,col in [(.655,.776,.119,.086,white),(.491,.704,.048,.031,amber)]:
        disk('Optic ring',steel,L,u,z,w,h,[(1,.012),(.94,.02),(.88,.018),(.001,.011)])
        disk('Scalloped reflector',amber if col==amber else chrome,L,u,z,w,h,[(.92,.021),(.885,.026),(.82,.023),(.67,.019),(.37,.017),(.15,.015),(.001,.015)],.0034)
        disk('Bulb recess',steel,L,u,z,w,h,[(.413,.021),(.001,.02)])
        disk('Bulb',amber if col==amber else metal,L,u,z,w,h,[(.34,.021),(.247,.028),(.001,.03)])
        for p in range(-4,5):
            a=.129*p
            cord('Optical flute',col,.00085,[L(u+w*a,z+h*t,.03) for t in [-.69,.68]])
        for radius,colour,thickness in [(.957,steel,.0023),(.855,white,.0016),(.408,steel,.0016)]:
            cord('Circular lens ring',colour,thickness,[L(u+radius*w*cos(a),z+radius*h*sin(a),.027) for a in angles(76)],True)
        for a in angles(28):
            cord('Reflector groove',steel,.00073,[L(u+r*w*cos(a),z+r*h*sin(a),.025) for r in [.417,.68,.828]])
    panel('Clear polycarbonate',lens,L,lamp,[(.99,.016),(.95,.022),(.8,.032),(.61,.039),(.36,.044),(.001,.045)])
    cord('Headlight brightwork',white,.0025,[L(u,z,.022) for u,z in smooth([(.441,.716),(.578,.815),(.707,.88),(.766,.891),(.791,.865)])])
    cord('Hood shut line',black,.0024,[F(y,z,.002) for y,z in smooth([(.455,.774),(.487,.807),(.524,.871),(.586,.931),(.629,.968)],n=18)])
    seam([(1.46,.594),(1.544,.642),(1.599,.692)])
    # Rear cluster includes a clear top band and an inset red reflector.
    tail=[(.517,.756),(.512,.921),(.535,1.011),(.604,1.054),(.766,1.07),(.925,1.053),(.981,1.007),(.945,.94),(.837,.844),(.703,.769)]
    panel('Tail lamp gasket',rubber,T,tail,[(1.039,-.001),(1.016,.009),(.983,.012),(.96,.005)])
    panel('Tail lamp bevel',wine,T,tail,[(1,.012),(.962,.021),(.894,.023),(.76,.021),(.54,.017),(.001,.012)])
    panel('Tail lens',red,T,tail,[(.943,.024),(.864,.03),(.68,.036),(.5,.039),(.26,.042),(.001,.043)])
    clear=[(.545,.88),(.555,.957),(.77,.974),(.801,.968),(.77,.899),(.732,.883)]
    panel('Reverse lens',white,T,clear,[(1.025,.041),(1,.045),(.72,.046),(.33,.047),(.001,.047)])
    for i in range(16):
        u=.56+i*.012
        cord('Prismatic reflector',chrome,.0022,[T(u,.889+v+.004*i/16,.049) for v in [0,.066]])
    for z in [.904,.924,.944]:
        cord('Fluted glass',metal,.002,[T(u,z,.05) for u in [.559+.199*t for t in seq(32)]])
    for z in [.81,.826,.842,.858,.994,1.009]:
        cord('Tail lamp diffuser',wine,.0024,[T(.565+.176*t,z+.013*t,.042) for t in seq(26)])
    cord('Wraparound lens division',wine,.003,[T(u,z,.04) for u,z in smooth([(.771,.973),(.86,.983),(.938,.991),(.963,.995)])])
    reflector=[(.496,.408),(.697,.41),(.702,.366),(.543,.365)]
    panel('Reflector insert',black,R,reflector,[(1.15,.004),(.85,.009),(.001,.005)])
    panel('Bumper reflector',red,R,reflector,[(.98,.01),(.85,.013),(.5,.014),(.001,.015)])
    # Liftgate seam spans the glazing, lamps and rear sill.
    cord('Tailgate shut line',black,.003,[R(y,z,.002) for y,z in smooth([(0,.644),(.365,.646),(.48,.668),(.514,.767),(.504,.948),(.538,1.05),(.611,1.123),(.56,1.398),(.516,1.503)],n=24)])
    seam([(-1.531,.873),(-1.517,.749),(-1.479,.657)])

recess=[(-.413,.344),(-.365,.454),(-.303,.521),(0,.527),(.303,.521),(.365,.454),(.413,.344),(0,.335)]
panel('Registration recess surround',paint,B,recess,[(1.19,-.002),(1.11,.006),(1.045,.012),(1,.01),(.97,.002)])
panel('Rear registration recess',shadow,B,recess,[(.99,.005),(.91,.002),(.53,.002),(.001,.002)])
panel('Rear number plate mounting',paint,B,recess,[(.91,.004),(.76,.004),(.43,.004),(.001,.004)])
# Roof-end spoiler with central stop lamp
grid('Rear spoiler',paint,[[(-1.228-dx+.071*(y/.551)**4,y,z) for dx,dz in [(-.04,-.028),(.089,-.032),(.111,-.029),(.12,-.018),(.109,-.009),(.054,.003),(-.014,.006),(-.05,.005)] for z in [1.524+dz-.024*(y/.551)**4]] for y in [(2*t-1)*.551 for t in seq(88)]],True)
for s in [-1,1]:
    mesh('Spoiler end',paint,[(-1.157-dx,s*.551,1.5+dz) for dx,dz in [(-.04,-.028),(.089,-.032),(.111,-.029),(.12,-.018),(.109,-.009),(.054,.003),(-.014,.006),(-.05,.005)]],[list(range(8))])
box('Stop light gasket',wine,(-1.338,0,1.504),(.043,.336,.04),.017)
box('Centre high stop lamp',red,(-1.36,0,1.504),(.009,.288,.024),.004)
for i in range(-8,9):
    box('Stop lamp segment',wine,(-1.366,i*.015,1.504),(.004,.002,.019),.001)
oval('Aerial mount',rubber,(-1.004,0,1.542),(.054,.036,.031))
cord('Aerial base',rubber,.011,[(-1.004,0,1.554),(-1.038,0,1.603)])
cord('Roof aerial',rubber,.005,[(-1.038,0,1.603),(-1.149,0,1.748)])
# Wiper arms and blades
for d,u,v in [(1,.146,.586),(1,-.468,-.053),(-1,-.267,.066)]:
    W=across(d)
    z=.979 if d>0 else 1.132
    a=u-.128 if d>0 else 0
    oval('Wiper spindle',rubber,W(a,z,.009),(.023,.019,.018))
    cord('Wiper arm',rubber,.009,[W(y,z+h,k) for y,h,k in [(a,0,.019),(a+.043*d,.021,.024),((u+v)/2,.038,.025)]])
    cord('Wiper blade',rubber,.007,[W(u+(v-u)*t,z+.017+.014*sin(pi*t)+.011*t,.017) for t in seq(42)])
for i in range(10):
    z=1.182+i*.027
    cord('Heated rear glass',steel,.00058,[B((2*t-1)*.498,z,.001) for t in seq(44)])
grid('Tailpipe',steel,[[ (x,.429+r*cos(a),.201+r*sin(a)) for a in angles(48)] for x,r in [(-1.48,.038),(-1.778,.038),(-1.784,.034),(-1.774,.031),(-1.531,.03)]],True)
box('Silencer',steel,(-1.411,.359,.205),(.505,.301,.123),.052)

import sys
from pathlib import Path
