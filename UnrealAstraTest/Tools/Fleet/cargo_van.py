# SPDX-License-Identifier: GPL-2.0-or-later
"""Long-wheelbase high roof panel van. Body stations are in meters."""
import bpy
from math import sin, cos, pi, sqrt, copysign
from mathutils import Vector
from bisect import bisect_right

def mat(name,color,r=.35,m=0,coat=0):
    a=bpy.data.materials.new(name)
    bs=a.node_tree.nodes['Principled BSDF']
    a.diffuse_color=(*color,1)
    for key,v in [('Base Color',a.diffuse_color),('Metallic',m),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.17)]:
        bs.inputs[key].default_value=v
    return a

paint=mat('Porcelain white 2K',(.53,.515,.495),.235,.12,.42)
rub=mat('Tire rubber',(.014,.015,.017),.61)
trim=mat('Textured charcoal',(.016,.017,.019),.51)
black=mat('Seals',(.005,.006,.007),.39)
dark=mat('Through slots',(.001,.001,.001),.8)
chrome=mat('Bright work',(.72,.74,.78),.17,.95)
steel=mat('Zinc',(.34,.34,.35),.31,.8)
silver=mat('Painted steel',(.59,.59,.58),.27,.55,.18)
cloth=mat('Seat fabric',(.138,.141,.142),.8)
red=mat('Ruby reflector',(.354,.001,.002),.2,.32,.55)
amber=mat('Turn signals',(.94,.21,.012),.22,.36,.52)
lens=mat('Lens facets',(.57,.62,.65),.2,.58,.51)
dark.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.03
trim.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.29
glass=mat('Heat absorbing windscreen',(.019,.03,.034),.075,.12,.32)
tree=glass.node_tree
mix=tree.nodes.new('ShaderNodeMixShader')
mix.inputs[0].default_value=.63
transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
transparent.inputs[0].default_value=(.73,.84,.86,1)
tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
tree.links.new(transparent.outputs[0],mix.inputs[2])
tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])

def mesh(name,vs,faces,m,smooth=True,b=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],faces)
    me.materials.append(m)
    if smooth:
        for f in me.polygons: f.use_smooth=True
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    if b:
        be=ob.modifiers.new('Edge radius','BEVEL')
        be.width,be.segments=b,4
        be.harden_normals=True
        ob.modifiers.new('Planar highlights','WEIGHTED_NORMAL')
    return ob

def box(name,p,d,m,b=.005,rot=(0,0,0)):
    vs=[(x*d[0]/2,y*d[1]/2,z*d[2]/2) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
    ob=mesh(name,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,True,b)
    ob.location,ob.rotation_euler=p,rot
    return ob

def loft(name,rows,m,loop=False,smooth=True):
    n=len(rows[0])
    return mesh(name,[v for row in rows for v in row],
        [(i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j)
         for i in range(len(rows)-1) for j in range(n if loop else n-1) for k in [(j+1)%n]],m,smooth)

def line(name,vs,r,m,loop=False):
    cu=bpy.data.curves.new(name,'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=r
    cu.bevel_resolution=2
    spl=cu.splines.new('POLY')
    spl.points.add(len(vs)-1)
    for a,v in zip(spl.points,vs): a.co=(*v,1)
    spl.use_cyclic_u=loop
    cu.materials.append(m)
    ob=bpy.data.objects.new(name,cu)
    bpy.context.collection.objects.link(ob)
    return ob

def seq(a,b,n=32):
    return [a+(b-a)*i/n for i in range(n+1)]

def interp(L,t):
    i=min(len(L)-2,max(0,bisect_right(L,(t,999))-1))
    (a,b),(c,d)=L[i:i+2]
    return b+(d-b)*min(1,max(0,(t-a)/(c-a)))

def rounded(pts,r):
    out=[]
    pts=[Vector(p) for p in pts]
    for i,p in enumerate(pts):
        a,b=pts[i-1]-p,pts[(i+1)%len(pts)]-p
        start=p+a.normalized()*min(.46*a.length,r)
        end=p+b.normalized()*min(.46*b.length,r)
        out.extend(start*(1-t)**2+p*(2*t*(1-t))+end*t*t for t in seq(0,1,5))
        q=pts[(i+1)%len(pts)]-b.normalized()*min(.46*b.length,r)
        out.extend(end.lerp(q,t) for t in seq(0,1,1+int(b.length/.024))[1:-1])
    return out

def panel(name,fn,pts,m,r=.02,h=.006,d=0,steps=8):
    edge=rounded(pts,r)
    c=sum(edge,Vector((0,0)))/len(edge)
    rings=[(1,d),(.994,d+.8*h),(.975,d+h)]+[(a,d+h) for a in seq(.94,.0001,steps)]
    return loft(name,[[fn(*c.lerp(v,k),z) for v in edge] for k,z in rings],m,True)

def rect(a,b,z,t):
    return [(a,z),(b,z),(b,t),(a,t)]

def seam(name,fn,pts,m=black,r=.003,b=.035,d=.001):
    line(name,[fn(*p,d) for p in rounded(pts,b)],r,m,True)

def circle(name,p,r,length,m,axis=1,b=.002,n=32):
    vs=[]
    for t in (-1,1):
        for a in seq(0,2*pi,n)[:-1]:
            v=Vector(p)
            v[axis]+=length*t/2
            v[(axis+1)%3]+=r*cos(a)
            v[(axis+2)%3]+=r*sin(a)
            vs.append(v)
    return mesh(name,vs,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,True,b)

# Stations in side elevation. A wrap around each edge joins the sides to
# the crown of the nose and the rear door aperture.
width=[(.33,.96),(.4,.99),(.51,1.002),(.9,1.014),(1.04,1.014),(1.055,1.01),(1.095,.997),(1.116,.998),(1.18,1.002),(1.42,1.002),(1.8,.982),(2.15,.944),(2.4,.912),(2.53,.887),(2.56,.874),(2.585,.852),(2.599,.813),(2.604,.77)]
nose=[(.33,2.855),(.38,2.942),(.49,2.979),(.64,2.993),(.812,2.983),(.879,2.969),(.925,2.922),(1.047,2.909),(1.12,2.88),(1.18,2.836),(1.245,2.755),(1.315,2.608),(1.46,2.298),(1.495,2.25),(2.19,1.553),(2.33,1.395),(2.44,1.26),(2.505,1.159),(2.55,1.06),(2.583,.946),(2.604,.8)]
back=[(.33,-2.9),(.4,-2.936),(1.18,-2.94),(1.63,-2.92),(1.97,-2.884),(2.26,-2.833),(2.49,-2.777),(2.54,-2.759),(2.58,-2.73),(2.604,-2.662)]
axles=[-1.91,2.126]
signs=(-1,1)
def W(z): return interp(width,z)
def F(z): return interp(nose,z)
def B(z): return interp(back,z)
def crown(z): return interp([(.3,.048),(.89,.048),(1.35,.13),(1.5,.104),(2.24,.081),(2.604,.04)],z)
def front(y,z,d=0):
    u=abs(y)/(W(z)-.15)
    return (F(z)-crown(z)*u**2+d,y,z)
def rear(y,z,d=0): return (B(z)+.017*y*y-d,y,z)
def left(z): return B(z)+.017*(W(z)-.11)**2+.11
def right(z): return F(z)-crown(z)-.15

def flank(x,z,d=0):
    return (x,s*(W(z)+d),z)

def wrap(z,a,end,d=0):
    if end==1:
        return (right(z)+(.15+d)*cos(a),s*(W(z)-.15+(.15+d)*sin(a)),z)
    return (left(z)-(.11+d)*cos(a),s*(W(z)-.11+(.11+d)*sin(a)),z)

def levels(a,b):
    return sorted(set(seq(a,b,round((b-a)*28))+[k for L in [width,nose,back] for k,v in L if a<k<b]))
def cab_edge(z):
    return 1.013 + .125*((2.194-z)/.814)**3 + .19*max(0,(1.477-z)/.097)**3

def opening(z):
    return .453*max(0,1-(max(0,z-.367)/.474)**2.44)**(1/2.44)

for s in signs:
    for lo,hi,m in [(.346,.9,trim),(.9,1.475,paint),(1.475,2.211,glass),(2.211,2.604,paint)]:
        Z=levels(lo,hi)
        loft('Windscreen' if m==glass else 'Front skin',[[front(s*t*(W(z)-.15),z) for t in seq(0,1,44)] for z in Z],m)
        loft('Front return',[[wrap(z,a,1) for a in seq(0,pi/2,14)] for z in Z],trim if m==trim else paint)
        loft('D pillar',[[wrap(z,a,-1) for a in seq(0,pi/2,14)] for z in Z],paint)
    # The rear skins turn in to the perimeter seal around the two windows.
    for low,high in [(.346,1.34),(2.414,2.604)]:
        loft('Rear panel',[[rear(s*t*(W(z)-.11),z) for t in seq(0,1,30)] for z in levels(low,high)],paint)
    for side in [0,1]:
        def post(z):
            a,b=(.754-.088*(z-1.34)/1.074,W(z)-.11) if side else (0,.035)
            return [rear(s*y,z) for y in seq(a,b,8)]
        loft('Rear panel',[post(z) for z in levels(1.34,2.414)],paint)
    for lo,hi in [(.346,.841),(.841,.9),(.9,1.38),(1.38,2.194),(2.194,2.604)]:
        Z=levels(lo,hi)
        if lo<.84:
            Z=sorted(set(Z+[.841-.06*(i/16)**3 for i in range(1,16)]))
        for j in range(3 if lo<.84 or lo==1.38 else 2 if lo==.841 else 1):
            rows=[]
            for z in Z:
                if lo<.84:
                    a,b=axles
                    k=opening(z)
                    l,r=[(left(z),a-k),(a+k,b-k),(b+k,right(z))][j]
                elif lo==.841:
                    split=2.432+.179*(z-.841)/.059
                    l,r=[(left(z),split),(split,right(z))][j]
                elif lo==1.38:
                    l,r=[(left(z),cab_edge(z)),(cab_edge(z),right(z)-.078),(right(z)-.078,right(z))][j]
                else: l,r=left(z),right(z)
                rows.append([flank(x,z) for x in seq(l,r,24)])
            loft('Side pressing',rows,glass if lo==1.38 and j==1 else trim if (lo<.84 and j!=1) or (lo==.841 and j==1) else paint)
    # Dark ceramic border follows the windshield crown.
    for a,b in [(1.475,1.522),(2.148,2.211)]:
        loft('Windscreen mask',[[front(s*t*(W(z)-.15),z,.002) for t in seq(0,1,32)] for z in levels(a,b)],black)
    loft('Windscreen mask edge',[[front(s*(W(z)-.15-u),z,.003) for u in seq(0,.035+.024*((z-1.84)/.369)**10,5)] for z in levels(1.475,2.211)],black)
    for lo,hi in [(1.38,1.424),(2.136,2.194)]:
        loft('Window lower gasket',[[flank(x,z,.002) for x in seq(cab_edge(z),right(z)-.078)] for z in levels(lo,hi)],black)
    for j in range(2):
        loft('Glass divider',[[flank([cab_edge(z)+t,right(z)-.078-t][j],z,.0025) for t in seq(0,.036+.06*((z-1.79)/.416)**8,6)] for z in levels(1.38,2.194)],black)
    panel('Quarter glass divider',flank,[(1.519,1.38),(1.55,1.38),(1.343,2.081),(1.312,2.081)],black,.003,.009)
    loft('Rear side window corner',[[flank(cab_edge(2.194-u)+t,2.194-u,.006) for t in seq(-.004,.075*(1-sqrt(max(0,1-((u-.075)/.075)**2))),6)] for u in seq(-.002,.075,14)],paint)
    for z0,k in [(1.475,1),(2.211,-1)]:
        loft('Cab glass corner',[[front(s*(W(z)-.15-t),z,.007) for t in seq(-.004,.082*(1-sqrt(max(0,1-((u-.082)/.082)**2))),6)] for u in seq(-.002,.082,14) for z in [z0+u*k]],paint)
    panel('Mirror triangle',flank,[(1.731,1.384),(right(1.38)-.072,1.384),(right(1.68)-.076,1.68)],trim,.023,.013)
    # Rolling door pressings and waist rail
    for x1,x2 in [(-2.716,-.539),(-.514,.838)]:
        pts=rect(x1,x2,1.424,2.207)
        panel('Blind panel stamp',flank,pts,paint,.081,.013,steps=24)
        seam('Pressed return',flank,pts,paint,.004,.081,.005)
    line('Drip rail',[flank(x,2.523,.003) for x in seq(-2.618,.872)],.011,paint)
    line('Shoulder feature',[flank(x,2.255,.001) for x in seq(-2.633,.914)],.005,paint)
    seam('Slide door shut line',flank,rect(-.529,.865,.405,2.526),b=.011)
    seam('Cab door perimeter',flank,[(.919,2.252),(1.26,2.252),(1.426,2.2),(1.97,1.65),(2.02,1.442),(2.023,.982),(1.775,.892),(1.577,.637),(1.536,.408),(1.123,.408),(.94,1.222)],b=.068)
    for x in (.742,1.063):
        panel('Handle recess',flank,rect(x-.065,x+.065,1.17,1.394),black,.054,.009)
        box('Latch paddle',(x,s*1.021,1.284),(.055,.05,.185),trim,.023)
        circle('Lock barrel',(x,s*1.048,1.228),.012,.005,steel)
    box('Recessed guide',(-1.311,s*1.016,1.464),(1.601,.026,.069),black,.009)
    for z in (1.444,1.485):
        box('Stainless runner',(-1.302,s*1.029,z),(1.505,.016,.012),steel,.004)
    box('End cap',(-2.083,s*1.034,1.464),(.064,.023,.069),trim)
    for a,b in [(-1.485,-.532),(-.521,.859),(.871,1.03),(1.042,1.52)]:
        panel('Side protection',flank,[(a,.463),(b-(.043 if b>1.1 else 0),.463),(b,.694),(a,.694)],trim,.026,.029)
    box('Rocker',(.073,s*.938,.368),(2.797,.096,.079),paint,.034)
    loft('Rear corner guard',[[rear(s*y,z,d) for y in seq(.832,W(z)-.11,5)]+[wrap(z,a,-1,d) for a in seq(.001,pi/2,16)]+[flank(-2.785,z,d)] for z,d in [(.35,.004),(.36,.026),(.41,.039),(.646,.043),(.856,.03),(.875,.025),(.877,0)]],trim)

    panel('Bumper extension',flank,[(-2.824,.353),(-2.418,.369),(-2.36,.685),(-2.258,.871),(-2.824,.871)],trim,.025,.022)

# High roof with narrow stiffening flutes.
box('Roof slab',(-.931,0,2.591),(3.474,1.566,.037),paint,.017)
for y in seq(-.69,.69,6):
    box('Embossed roof channel',(-.95,y,2.611),(3.236,.083,.021),paint,.010)

box('Chassis',(0,0,.421),(5.77,1.411,.197),black,.07)
for s in signs:
    box('Chassis rail',(.071,s*.597,.33),(5.312,.122,.118),trim,.019)
    box('Rocker return',(.063,s*.823,.365),(2.821,.297,.057),trim,.012)
    box('Mirror backing',(1.727,s*1.215,1.551),(.015,.191,.02),black,.004)
    box('Front seat bolster',(1.276,s*.493,1.326),(.066,.289,.537),cloth,.032,(0,-.143,0))
    box('Front seat seam',(1.299,s*.493,1.339),(.023,.282,.011),trim,.004)
    line('Steering spoke',[(1.71,.48,1.331),(1.709,.48+s*.21,1.353)],.019,trim)
box('Fuel tank',(-.81,.35,.327),(.874,.396,.124),trim,.047)
for x in (-1.06,-.555):
    box('Tank strap',(x,.35,.32),(.041,.397,.123),black,.016)
circle('Silencer',(.021,-.305,.34),.075,.729,steel,0,.017)
line('Exhaust run',[(-.32,-.305,.34),(-1.21,-.305,.34),(-1.54,-.423,.358),(-2.35,-.423,.358),(-2.485,-.513,.304),(-2.845,-.513,.303)],.029,steel)
box('Partition',(.861,0,1.552),(.104,1.761,1.768),trim,.044)
box('Dash carrier',(1.988,0,1.323),(.471,1.739,.248),trim,.074)
box('Dash top',(1.977,0,1.448),(.424,1.582,.065),black,.032)
for s in signs:
    box('Seat base',(1.416,s*.493,.979),(.524,.505,.157),cloth,.071)
    box('Backrest',(1.176,s*.493,1.285),(.207,.518,.705),cloth,.102,(0,-.143,0))
    box('Headrest',(1.11,s*.493,1.729),(.166,.321,.254),cloth,.067)
    for y in (-.089,.089): circle('Post',(1.11,s*.493+y,1.605),.011,.152,steel,2)
    box('Mirror sail',(1.869,s*1.028,1.512),(.195,.101,.238),trim,.048)
    for z in (1.459,1.626):
        box('Mirror bracket',(1.845,s*1.128,z),(.066,.251,.044),trim,.017)
    box('Mirror shell',(1.804,s*1.211,1.551),(.18,.185,.361),trim,.055)
    box('Mirror gasket',(1.715,s*1.211,1.551),(.038,.18,.334),black,.019)
    box('Mirror',(1.695,s*1.211,1.562),(.014,.159,.286),chrome,.007)
    box('Repeater',(1.83,s*1.301,1.538),(.081,.013,.092),lens,.006)
    box('Indicator strip',(1.838,s*1.308,1.543),(.065,.01,.028),amber,.004)
line('Steering wheel',[(1.716-.077*sin(a),.48+.214*cos(a),1.318+.2*sin(a)) for a in seq(0,2*pi,64)],.022,black,True)
box('Airbag',(1.711,.48,1.333),(.084,.227,.155),trim,.035)
box('Interior mirror',(1.515,0,2.027),(.061,.242,.08),black,.022)
line('Aerial',[(1.471,0,2.261),(1.265,0,2.611)],.005,black)
line('Aerial mount',[(1.456,0,2.259),(1.466,0,2.276),(1.446,0,2.307)],.014,trim)
line('Mirror arm',[(1.515,0,2.027),(1.585,0,2.107),(1.574,0,2.189)],.014,trim)

# Tires and stamped steel rims. Build the vented disc sector by sector.
for x in axles:
    circle('Axle',(x,0,.365),.074,1.796,black)
    for s in signs:
        def arch(t,r,d):
            return (x+(.453+r)*copysign(abs(cos(t))**(2/2.44),cos(t)),s*(W(.367+(.474+r)*sin(t)**(2/2.44))+d),.367+(.474+r)*sin(t)**(2/2.44))
        def edge(r,d):
            return [(x+.453+r,s*(W(.346)+d),.346)]+[arch(t,r,d) for t in seq(0,pi,80)]+[(x-.453-r,s*(W(.346)+d),.346)]
        loft('Wheelhouse',[edge(0,-.314),edge(0,.014),edge(.007,.03),edge(.016,.035),edge(.059,.028),edge(.077,.018),edge(.083,.002)],trim)
        lip=[edge(.075,.008),edge(.085,.019),edge(.103,.021),edge(.136,.007),edge(.157,-.001)]
        if x>0:
            loft('Front arch cap',[row[:23] for row in lip],trim)
            loft('Front wing lip',[row[22:] for row in lip],paint)
        else:
            loft('Rear wing lip',[row[:64] for row in lip],paint)
            loft('Rear arch cap',[row[63:] for row in lip],trim)
        mesh('Inner liner',edge(0,-.314),[tuple(range(83))],black,False)
        def wheel(r,d,a):
            return (x+r*cos(a),s*(.89+d),.365+r*sin(a))
        def lathe(name,profile,m):
            loft(name,[[wheel(r,d,a) for a in seq(0,2*pi,112)[:-1]] for r,d in profile],m,True)
        prof=[(.204,.085),(.238,.104),(.268,.114),(.295,.115),(.324,.109),(.343,.098),(.355,.083),(.361,.066)]
        lathe('Commercial radial',prof+[(.362,-.066)]+[(r,-d) for r,d in reversed(prof)],rub)
        for r,d in [(.249,.109),(.265,.114),(.297,.115),(.33,.107)]:
            line('Sidewall ridge',[wheel(r,d,a) for a in seq(0,2*pi,96)[:-1]],.0016,rub,True)
        for i in range(56):
            a=2*pi*i/56
            line('Shoulder groove',[wheel(.342,.1,a),wheel(.352,.095,a+.009),wheel(.361,.078,a+.022)],.002,black)
        blocks,faces=[],[]
        for i in range(72):
            for j in range(-2,3):
                t=(i+(j%2)*.42)*pi/36
                k=len(blocks)
                for r in (.353,.365):
                    for d in (-.016,.016):
                        for a in (-.038,.038):
                            blocks.append(wheel(r-.004*(abs(j)==2),j*.036+d,t+a+d*(-1 if j<0 else 1)))
                faces.extend(tuple(k+i for i in face) for face in [(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2),(4,5,7,6)])
        mesh('Siped tread',blocks,faces,rub,False)
        lathe('Rim barrel',[(.221,-.092),(.223,.101),(.22,.112),(.215,.115),(.208,.113),(.204,.096),(.193,.086),(.188,.092),(.186,.099)],silver)
        circle('Drum',(x,s*.919,.365),.207,.074,dark)
        for a in seq(0,2*pi,15)[:-1]:
            rings=[[],[],[],[]]
            for b in seq(0,2*pi,24)[:-1]:
                c,u=cos(b),sin(b)
                k=max(abs(c),abs(u))
                for row,R,T,D in [(0,.019,.119,.076),(1,.019,.119,.091),(2,.022,.14,.098),(3,.03/k,pi/15/k,.099)]:
                    rings[row].append(wheel(.158+R*c,D,a+T*u))
            loft('Pressed wheel vent',rings,silver,True)
        lathe('Hub dome',[(.129,.099),(.124,.102),(.111,.117),(.102,.119),(.087,.118),(.077,.113),(.059,.119)],silver)
        circle('Hub cap',(x,s*1.012,.365),.073,.056,trim,1,.012,48)
        circle('Center plug',(x,s*1.042,.365),.041,.007,black)
        for a in seq(0,2*pi,6)[:-1]:
            circle('Socket',wheel(.094,.12,a),.016,.009,black)
            circle('Hex bolt',wheel(.094,.128,a),.011,.014,steel,1,.001,6)

# Faceted lamps, bumper apertures and radiator shutter.
grille=[(-.651,1.012),(-.568,1.087),(.568,1.087),(.651,1.012),(.521,.749),(-.521,.749)]
panel('Grille surround',front,grille,trim,.069,.052,steps=22)
panel('Intake throat',front,[(x*.89,.935+(z-.935)*.847) for x,z in grille],dark,.058,.014,.051,18)
for j in range(4):
    z=.838+j*.059
    w=.463+j*.028
    loft('Upper grille blade',[[front(y,z+dz,d-.018*(abs(y)/w)**18) for y in seq(-w,w,72)] for dz,d in [(-.009,.064),(-.006,.08),(.003,.081),(.006,.078),(.009,.065)]],trim)
for y in seq(-.41,.41,11):
    line('Vertical fin',[front(y,z,.071) for z in seq(.815,1.046)],.004,trim)
for a,b in [(.409,.545),(.684,.74)]:
    panel('Bumper register',front,rect(-.48,.48,a,b),dark,.026,.012)
    for z in (seq(a+.014,b-.01,3) if a<.6 else []):
        line('Shutter',[front(y,z,.021) for y in seq(-.462,.462)],.006,trim)
    for y in seq(-.43,.43,8):
        line('Strut',[front(y,z,.015) for z in (a,b)],.005,trim)
panel('Plate carrier',front,rect(-.476,.476,.541,.691),trim,.01,.019)
seam('Hood',front,[(-.558,1.095),(.558,1.095),(.815,1.245),(.742,1.452),(-.742,1.452),(-.815,1.245)],r=.003)
for s in signs:
    def face(y,z,d=0):
        if y<=W(z)-.15:
            return front(y*s,z,d)
        return wrap(z,(y-W(z)+.15)/.15,1,d)
    lamp=[(.564,1.054),(.65,1.124),(1.021,1.242),(1.046,1.183),(.993,1.002),(.669,.956)]
    for sc,d,m in [(1,0,black),(.928,.013,chrome),(.85,.019,steel)]:
        panel('Lamp housing',face,[(.765+sc*(y-.765),1.071+sc*(z-1.071)) for y,z in lamp],m,.039,.014,d)
    for y,z,r in [(.805,1.084,.075),(.691,1.049,.045)]:
        for scale,d,m in [(1,.037,chrome),(.87,.04,steel),(.71,.042,lens),(.47,.044,chrome),(.32,.046,trim)]:
            ring=[face(y+r*scale*cos(a),z+r*scale*sin(a),d) for a in seq(0,2*pi,42)[:-1]]
            loft('Reflector',[ring,[face(y,z,d+.007)]*len(ring)],m,True)
        for i in range(-3,4):
            t=r*i*.17
            line('Fresnel',[face(y+t,z+r*j,.051) for j in (-.55,.55)],.0015,lens)
    panel('Side marker',face,[(.937,1.185),(.998,1.207),(.967,1.037),(.933,1.03)],amber,.012,.009,.036)
    line('Light pipe',[face(y,z,.053) for y,z in [(.631,1.039),(.681,.989),(.839,1.012),(.882,1.053)]],.009,lens)
    fog=[(.633,.558),(.72,.831),(.99,.859),(.972,.609)]
    panel('Bumper inlet',face,fog,black,.041,.023)
    panel('Bumper fillet',face,[(.688,.701),(.742,.804),(.962,.842),(.943,.738)],trim,.018,.017,.022)
    for i in range(3):
        line('Air vane',[face(y,.596+i*.038+(y-.67)*.149,.046) for y in seq(.692,.955)],.007,trim)
    circle('Fog lamp bezel',face(.823,.657,.046),.053,.03,trim,0)
    circle('Fog blind',face(.823,.657,.063),.04,.005,black,0)
    panel('Cowl duct',face,rect(.25,.548,1.416,1.456),black,.008,.007)
    for y in seq(.268,.53,10):
        line('Cowl vane',[face(y,z,.009) for z in (1.422,1.451)],.004,trim)
    y=.346*s
    line('Wiper blade',[front(t,1.517-.071*(t-y),.022) for t in seq(y-.309,y+.309)],.009,black)
    line('Arm',[front(y-.207,1.489,.018),front(y,1.516,.033)],.008,trim)

# Rear step, twin load doors, external hinges and wraparound light clusters.
box('Rear step',(-2.931,0,.409),(.19,1.967,.157),trim,.05)
for y in seq(-.761,.761,48):
    box('Anti-slip tread',(-2.976,y,.486),(.078,.013,.008),black,.003)
rearGlass=mat('Tinted cargo glazing',(.012,.017,.019),.117,.43,.45)
for s in signs:
    def aft(y,z,d=0): return rear(y*s,z,d)
    for z,d in [(1.044,.004),(1.113,.002)]:
        line('Door swage edge',[aft(y,z,d) for y in seq(.008,.828)],.005,paint)
    loft('Door swage',[[aft(y,z,d) for y in seq(.008,.828)] for z,d in [(1.024,0),(1.034,.009),(1.045,.011),(1.105,.005),(1.122,0)]],paint)
    seam('Cargo door',aft,[(0,.49),(.835,.49),(.835,1.587),(.748,2.496),(0,2.496)],b=.016,r=.005)
    # A hollow moulding, leaving a clear view into the load space.
    curb=[(.025,1.331),(.764,1.331),(.676,2.423),(.025,2.423)]
    seam('Rear window curb',aft,curb,black,.017,b=.018,d=.006)
    seam('Window lip',aft,[(.042,1.35),(.743,1.35),(.657,2.404),(.042,2.404)],black,.014,b=.074,d=.016)
    panel('Tinted rear pane',aft,[(.045,1.353),(.741,1.353),(.654,2.4),(.045,2.4)],rearGlass,.081,.012,.016,steps=24)
    for h in seq(1.462,2.247,10):
        line('Heater filament',[aft(y,h,.030)for y in seq(.069,.647-.03*(h-1.46),24)],.001,trim)
    panel('Recessed load panel',aft,rect(.064,.764,.734,1.064),paint,.061,.014,steps=18)
    seam("Load bay gasket",aft,[(.035,.458),(.812,.458),(.812,1.29),(.729,2.467),(.035,2.467)],r=.0033,b=.056,d=.007)
    for j in range(3):
        height=1.618+.172*j
        panel('Upper lens segment',aft,rect(.797,.882,height,height+.162),red,.026,.032,steps=15)
        for v in range(8):
            line('Tail light prism',[aft(y,height+.012+.019*v,.041)for y in seq(.806,.865,10)],.003,red)
    panel('Kick strip',aft,rect(.005,.831,.491,.678),trim,.013,.022)
    box('Reflector',(-3.028,s*.68,.416),(.009,.13,.036),red,.004)
    for z in (.827,2.022):
        y=.838 if z<1 else .796
        for t in (-1,1):
            box('Hinge leaf',aft(y+t*.043,z,.025),(.037,.083,.091),steel,.012)
            for h in (-.023,.023):
                circle('Hinge bolt',aft(y+t*.055,z+h,.046),.009,.008,steel,0,.001,6)
        circle('Hinge pin',aft(y,z,.05),.022,.117,chrome,2)
    for lo,hi,m,d in [(.882,1.537,black,.01),(.896,1.522,red,.015),(1.055,1.32,lens,.019),(1.198,1.25,amber,.022)]:
        rows=[]
        for z in levels(lo,hi):
            rows.append([aft(y,z,d) for y in seq(.849,W(z)-.11,6)]+[wrap(z,a,-1,d) for a in seq(.009,pi/2,12)]+[flank(left(z)+.025,z,d)])
        loft('Tail lamp',rows,m)
    for z in seq(.933,1.483,19):
        line('Lens prism',[wrap(z,a,-1,.021 if 1.05<z<1.32 else .016) for a in seq(.02,1.55,14)],.002,chrome if 1.05<z<1.32 else red)
panel('Rear latch recess',rear,rect(-.309,-.038,1.116,1.277),black,.05,.017)
box('Rear handle',rear(-.156,1.214,.036),(.046,.204,.066),trim,.019)
circle('Key',rear(-.242,1.211,.061),.009,.008,steel,0)
panel('High brake lamp housing',rear,rect(-.2,.2,2.508,2.568),black,.02,.02)
panel('Center brake lamp',rear,rect(-.174,.174,2.514,2.555),red,.011,.015,.02)

import sys
from pathlib import Path


box('License recess',(-3.034,0,.501),(.06,.464,.211),trim,.018)
box('Porcelain inset',(-3.069,0,.497),(.019,.366,.157),silver,.009)
for s in [-1,1]:
    circle('Plate screw',(-3.082,.134*s,.542),.009,.009,black,0)
    line('Understep conduit',[(-2.89,.49*s,.412),(-3.041,.49*s,.35),(-3.052,.41*s,.346),(-3.052,0,.346)],.021,steel)
for y in seq(-.373,.373,24):
    box('Serrated step',(-3.047,y,.357),(.043,.009,.022),chrome,.002)
