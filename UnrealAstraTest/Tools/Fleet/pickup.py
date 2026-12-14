# SPDX-License-Identifier: GPL-2.0-or-later
"""Crew cab with a short bed. All dimensions in metres."""
import bpy, bmesh
from math import *
from mathutils import Vector

def material(name, color, metal=0, rough=.32, coat=0, glow=0, glass=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get("Principled BSDF").inputs
    for key,val in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),
                    ('Coat Weight',coat),('Coat Roughness',.11),('Transmission Weight',glass),
                    ('Emission Color',(*color,1)),('Emission Strength',glow)]:
        p[key].default_value=val
    return m

paint=material('Bronze metallic',(.161,.074,.038),.65,.25,.95)
chrome=material('Brightwork',(.72,.735,.76),.94,.17,.27)
alloy=material('Machined alloy',(.74,.745,.75),.85,.167,.46)
gun=material('Smoked nickel',(.12,.135,.15),.86,.28)
steel=material('Burnished steel',(.25,.24,.23),.81,.36)
dark=material('Black gloss',(.009,.012,.015),.36,.23,.59)
seal=material('Weatherstrip',(.008,.009,.01),0,.46)
liner=material('Bed liner',(.013,.015,.018),.1,.6)
black=material('Recess',(.003,.004,.005),0,.68)
tire=material('All terrain rubber',(.02,.019,.02),0,.66)
tread=material('Rubber lugs',(.027,.027,.028),0,.61)
leather=material('Charcoal leather',(.038,.035,.032),0,.53)
glass=material('Heat absorbing glass',(.78,.84,.815),.015,.059,.14,0,.99)
smoke=material('Privacy glass',(.47,.52,.52),.04,.071,.17,0,.96)
lens=material('Projector lens',(.14,.17,.21),.55,.125,.92)
white=material('Daylight',(.84,.93,1),.13,.14,.5,3.5)
amber=material('Amber',(.95,.29,.012),.35,.2,.7,.72)
red=material('Ruby',(.35,.003,.008),.36,.2,.91)
led=material('LED stop',(.97,.006,.02),.1,.21,.65,3)

def group(name):
    global col
    col=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)

def obj(n,d,m):
    o=bpy.data.objects.new(n,d)
    col.objects.link(o)
    d.materials.append(m)
    return o

def mesh(n,v,f,m,b=0,recalc=True,smooth=True):
    d=bpy.data.meshes.new(n)
    d.from_pydata(v,[],f)
    if recalc:
        bm=bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(d)
        bm.free()
    d.update()
    o=obj(n,d,m)
    if smooth:
        for p in d.polygons:p.use_smooth=True
    if b:
        a=o.modifiers.new('Rolled edges','BEVEL')
        a.width=b
        a.segments=4
        a.harden_normals=True
        o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
    return o

def grid(n,rows,m,wrap=False,reverse=False):
    w=len(rows[0])
    f=[]
    for i in range(len(rows)-1):
        for j in range(w if wrap else w-1):
            a=i*w+j
            b=i*w+(j+1)%w
            q=(a,b,b+w,a+w)
            f.append(q[::-1] if reverse else q)
    return mesh(n,sum(rows,[]),f,m,recalc=False)

def solid(n,lo,hi,m,b=0):
    k=len(lo)
    return mesh(n,lo+hi,[list(range(k)),list(range(k,2*k))]+
        [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,b,smooth=bool(b))

def box(n,c,d,m,b=.012,ang=0):
    x,y,z=[t/2 for t in d]
    o=solid(n,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z)],
            [(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],m,min(b,x*.96,y*.96,z*.96))
    o.location=c
    o.rotation_euler.y=ang
    return o

def pipe(n,points,r,m,loop=False):
    d=bpy.data.curves.new(n,'CURVE')
    d.dimensions='3D'
    d.bevel_depth=r
    d.bevel_resolution=3
    d.use_fill_caps=True
    s=d.splines.new("POLY")
    s.points.add(len(points)-1)
    for p,v in zip(s.points,points):p.co=(*v,1)
    s.use_cyclic_u=loop
    return obj(n,d,m)

def rounded(points,r=.035,k=6):
    out=[]
    for i,p in enumerate(points):
        q=Vector(p)
        a=Vector(points[i-1])-q
        b=Vector(points[(i+1)%len(points)])-q
        u=q+a.normalized()*min(r,a.length*.49)
        v=q+b.normalized()*min(r,b.length*.49)
        for j in range(k+1):
            t=j/k
            out.append(tuple(u*(1-t)**2+2*q*t*(1-t)+v*t*t))
    return out

def rect(x,z,w,h,r=.025):
    return rounded([(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],r)

def panel(n,path,fn,m,d=.02,b=.003,offset=0):
    # Split each face along the sweep to retain curvature across the nose,
    # windshield surround, tailgate and bumper.
    ext=[fn(x,y,offset) for x,y in path]
    if fn.__name__ in ('nose','bumper','N','B','T','tail'):
        x0=min(x for x,y in path)
        x1=max(x for x,y in path)
        verts=[]
        faces=[]
        for x in sorted(set([round(x,6) for x,y in path]+lin(x0,x1,max(4,int((x1-x0)/.018))))):
            x=max(x0+.00001,min(x,x1-.00001))
            if verts and x-prev<.00009: continue
            hits=[mix(y,w,(x-u)/(v-u)) for (u,y),(v,w) in zip(path,path[1:]+path[:1]) if min(u,v)<=x<max(u,v)]
            if len(hits)<2:continue
            l,h=min(hits),max(hits)
            if h-l<.00001:continue
            a=len(verts)
            verts.extend([fn(x,l,offset-d),fn(x,h,offset-d),fn(x,h,offset),fn(x,l,offset)])
            if a:
                faces.extend([(a+i-4,a+(i+1)%4-4,a+(i+1)%4,a+i) for i in range(4)])
            prev=x
        k=len(verts)
        return mesh(n,verts,faces+[(0,1,2,3),(k-4,k-3,k-2,k-1)],m,b)
    return solid(n,[fn(x,y,offset-d) for x,y in path],ext,m,b)

def trim(n,path,fn,m,r=.006,offset=0,loop=True):
    return pipe(n,[fn(x,y,offset) for x,y in path],r,m,loop)

def disk(n,c,r,d,m,axis=1,b=.002,k=48):
    def circle(t):
        a=[Vector((r*cos(i*tau/k),r*sin(i*tau/k),t)) for i in range(k)]
        for p in a:
            p[axis],p.z=p.z,p[axis]
        return a
    o=solid(n,circle(-d/2),circle(d/2),m,b)
    o.location=c
    return o

def mix(a,b,t):return a+(b-a)*t
def clamp(t):return min(1,max(0,t))
def interp(t,p):
    for (a,u),(b,v) in zip(p,p[1:]):
        if t<=b:return mix(u,v,clamp((t-a)/(b-a)))
    return p[-1][1]

group("Frame and suspension")
axles=[-1.80,2.045]
R=.469
for s in (-1,1):
    box('Ladder rail',(0,.575*s,.527),(5.63,.155,.195),black,.024)
    for x in axles:
        pipe('Damper',[(x-.13,.56*s,.745),(x+.07,.795*s,.425)],.038,steel)
        pipe('Control arm',[(x-.31,.49*s,.4),(x,.89*s,.398),(x+.31,.49*s,.4)],.044,black)
for x in axles:
    disk('Axle',(x,0,.46),.067,1.91,black)
    disk('Final drive',(x,0,.46),.152,.268,seal,b=.04)
disk('Prop shaft',(.11,0,.462),.054,3.78,gun,0)
box('Floor pan',(.265,0,.645),(2.68,1.92,.263),seal,.056)
box('Engine bay',(2.05,0,.969),(1.41,1.48,.916),black,.058)
box('Pickup box support',(-1.927,0,.695),(1.826,1.498,.206),black)
disk('Spare',(-2.345,0,.523),.421,.215,tire,2,.045)

def wheel(x,s):
    y=.925*s
    def pos(a,r,h):return x+r*cos(a),y+s*h,R+r*sin(a)
    def lathe(n,p,m):
        grid(n,[[pos(a*tau/128,r,h) for a in range(128)] for r,h in p],m,True,s>0)
    def disc(n,r,h,d,m,b=.002):disk(n,(x,y+h*s,R),r,d,m,1,b,80)
    side=[(.269,.113),(.276,.132),(.294,.143),(.314,.147),(.34,.15),(.384,.149),
          (.419,.143),(.437,.135),(.445,.123),(.45,.102),(.452,.08),(.454,0)]
    lathe('Sidewall',side+[(r,-h) for r,h in side[-2::-1]]+[side[0]],tire)
    for r,h in ((.286,.138),(.302,.145),(.34,.15),(.405,.146),(.423,.142)):
        lathe('Raised bead',[(r+.002*cos(t*pi/6),h+.002*sin(t*pi/6)) for t in range(13)],tread)
    verts=[]
    faces=[]
    for j in range(68):
        for row in range(6):
            h=(row-2.5)*.046
            a=tau*(j+.27*(row%2))/68
            points=[(-.018,-.020),(.013,-.02),(.017,-.015),(.011,.001),(.018,.02),(-.014,.02),(-.018,.015),(-.012,0)]
            base=len(verts)
            for dr in [-.024,0]:
                for u,v in points:
                    l=h+v
                    r=R-max(0,abs(l)-.09)*.268+dr
                    verts.append(pos(a+(u+v*.15*(-1 if h>0 else 1))/R,r,l))
            faces += [[base+t for t in range(8)],[base+t+8 for t in range(8)]]
            faces += [(base+i,base+(i+1)%8,base+(i+1)%8+8,base+i+8) for i in range(8)]
    mesh('Staggered tread',verts,faces,tread,.00135)
    disc('Shadow',.272,-.09,.046,black)
    disc('Vented rotor',.207,.039,.026,steel)
    disc('Rotor hat',.104,.059,.025,gun)
    for j in range(68):
        a=tau*j/68
        for sign in [-1,1]:
            p=[(.39,-.01,.154),(.412,-.017,.153),(.449,-.017,.138),(.457,.015,.129),(.424,.015,.149),(.407,.009,.15)]
            solid('Shoulder lug',[pos(a+u/r,r,sign*(h-.016)) for r,u,h in p],
                [pos(a+u/r,r,sign*h) for r,u,h in p],tread,.001)
    box('Caliper',(x-.16,y+s*.054,.51),(.085,.064,.167),gun,.025)
    lathe('Wheel barrel',[(.277,-.118),(.277,.121),(.273,.144),(.264,.146),(.258,.138),(.257,-.118),(.277,-.118)],alloy)
    lathe('Polished lip',[(.276,.133),(.277,.148),(.274,.151),(.266,.15),(.263,.143)],chrome)
    disc('Hub',.102,.103,.048,alloy,.011)
    disc('Inset',.058,.128,.008,gun)
    disc('Centre cap',.046,.134,.012,chrome)
    disc('Cap crown',.036,.141,.005,alloy)
    for i in range(6):
        a=tau*i/6
        disk('Lug seat',pos(a,.072,.128),.017,.008,gun)
        disk('Hex nut',pos(a,.072,.137),.011,.017,chrome,1,.001,6)
        for sign in [-1,1]:
            def point(u,v,t):
                return pos(a+sign*atan2(v,u),hypot(u,v),t)
            p=[(.074,.012,.13),(.122,.012,.145),(.25,.047,.148),(.264,.073,.145),
               (.247,.088,.138),(.207,.066,.141),(.114,.043,.142),(.082,.047,.135)]
            solid('Forked spoke',[point(u,v,h-.042) for u,v,h in p],[point(u,v,h) for u,v,h in p],alloy,.005)
            pipe('Diamond cut', [point(u,v,h) for u,v,h in p[1:4]],.002,chrome)

for x in axles:
    for s in (-1,1):
        group(('Front' if x>0 else 'Rear')+(' left' if s>0 else ' right')+' • 22 inch')
        wheel(x,s)
        # Uniform tire and rim size adjustment, keeping contact at ground level
        for part in col.objects:
            part.scale=(1.044,1.,1.044)
            part.location.x=x+(part.location.x-x)*1.044
            part.location.z*=1.044
            part.location.y+=.018*s


group('Body • stamped panels')
# Vary the panel section around the axles. The same arch curve drives the
# clearance cut, molded lip, and inner wheelhouse.
def arch(ax,t,gap=0):
    a=pi*t
    return (ax+(.565+gap)*copysign(abs(cos(a))**.706,cos(a)),.496+(.594+gap)*abs(sin(a))**.706)
def top(x):
    if x<-.939:return 1.546
    return interp(x,[(-.939,1.503),(1.39,1.47),(2.23,1.461),(2.57,1.443),(2.73,1.42),(2.817,1.376)])
def width(x,z):
    u=min(abs(x-a) for a in axles)
    r=(u**2.82+(abs(z-.496)*.94)**2.82)**(1/2.82)
    fl=exp(-((r-.586)/.185)**2)
    w=interp(z,[(.48,.957),(.525,.99),(.587,1.001),(.772,1.029),(.81,1.025),(.856,1.003),(.884,1.002),(1.017,1.016),(1.19,1.033),(1.35,1.031),(1.408,1.027),(1.45,1.011),(1.504,.999),(1.55,.965)])
    return w+.023*exp(-((z-.83+.041*(x-.12)**2)/.09)**2)*exp(-((x-.14)/1.32)**8)+.081*fl+.021*exp(-((u-.06)/.715)**4)*exp(-((z-1.315)/.19)**2)-.053*clamp((abs(x)-2.7)/.15)**2
def side(x,z,o=0):return x,s*(width(x,z)+o),z
def lin(a,b,k):return [mix(a,b,i/k) for i in range(k+1)]
for s in (-1,1):
    for ax,left,right in [(-1.8,-2.856,-.967),(2.045,-.936,2.817)]:
        arc=[arch(ax,i/112) for i in range(112,-1,-1)]
        bottom=[(x,.496) for x in lin(left,ax-.565,110)[:-1]]+arc+[(x,.496) for x in lin(ax+.565,right,32)[1:]]
        rows=[]
        for x,z0 in bottom:
            rows.append([side(x,z) for z in lin(z0,top(x),96)])
        grid('Quarter panel' if ax<0 else 'Cab and front fender',rows,paint,reverse=s<0)
        if ax<0:
            panel('Wheelhouse backing',[(ax-.565,.497)]+arc[1:-1]+[(ax+.565,.497)],lambda x,z,o:(x,s*.748,z),black,.023,.002)
        grid('Wheel tub',[[side(x,z,-.006),(x,.718*s,z-.009)] for x,z in arc],liner)
        grid('Arch molding',[[side(*arch(ax,i/112,h),o) for i in range(113)] for h,o in
             [(-.006,-.039),(-.006,.003),(.001,.013),(.022,.014),(.038,.009),(.042,-.003)]],seal)
        trim('Rolled shoulder',[arch(ax,i/112,.068) for i in range(113)],side,paint,.005,0,False)
        edge=[p[-1] for p in rows]
        grid('Upper return',[edge,[(x,y-.053*s,z+.003) for x,y,z in edge],
            [(x,y-.1*s,z-.028) for x,y,z in edge]],paint)
    box('Panel gap',(-.951,.91*s,.98),(.057,.148,.956),black)
    for x in [-.936,-.967,2.817,-2.856]:
        grid('Folded edge',[[side(x,z),side(x,z,-.095)] for z in lin(.496,top(x),76)],paint)
    for a,b in [(-.916,-.89),(.232,.211),(1.43,1.404)]:
        trim('Door shut line',[(mix(a,b,(z-.528)/.96)-.027*exp(-((z-.544)/.108)**2),z)
            for z in lin(.525,top(b),98)],side,black,.005,.001,False)
    trim('Sill seam',[(x,.562) for x in lin(-.922,1.392,80)],side,black,.004,.001,False)
    for x in [-.676,.429]:
        z=1.337
        y=width(x,z)
        panel('Handle cup',rect(x,z,.213,.073,.036),side,dark,.012,.002,.007)
        for dx in [-.098,.098]:
            box('Pull base',(x+dx,s*(y+.018),z),(.067,.056,.05),chrome,.018)
        box('Chrome pull',(x,s*(y+.05),z),(.277,.043,.043),chrome,.018)
        disk('Lock', (x-.091,s*(y+.072),z),.012,.004,gun)
    box('Rocker',( .234,.937*s,.497),(2.515,.105,.07),paint,.029)
    box('Step rail',(.202,1.041*s,.424),(2.48,.215,.089),seal,.041)
    box('Nerf bar',(.202,1.138*s,.422),(2.309,.059,.072),chrome,.026)
    for x in [-.459,.749]:
        box('Step mount',(x,.889*s,.415),(.118,.335,.071),gun)
        for dy in lin(.977,1.112,7):
            box('Step grip',(x,s*dy,.468),(.942,.011,.009),liner,.003)
    box('Fender tag',(1.735,1.072*s,1.325),(.181,.022,.033),chrome,.009)
    if s<0:trim('Fuel filler',rect(-1.152,1.1,.212,.243,.055),side,black,.004,.002)

group('Cargo box')
# Leave a true wheel opening beneath each raised tub.
box('Box floor',(-1.883,0,.826),(1.873,1.423,.115),paint)
box('Bed mat',(-1.874,0,.893),(1.782,1.423,.033),liner)
for y in lin(-.56,.56,17):
    box('Load rib',(-1.871,y,.913),(1.707,.042,.022),liner,.01)
for s in [-1,1]:
    for x0,x1 in [(-2.751,-2.375),(-1.225,-1.078)]:
        x=(x0+x1)/2
        w=x1-x0
        box('Outer floor',(x,s*.788,.842),(w,.335,.129),liner)
        box('Bed side lower',(x,s*.874,1.023),(w,.121,.26),liner)
        for y in lin(.63,.84,4):
            box('Outer rib',(x,s*y,.913),(w-.026,.042,.022),liner,.01)
    box('Box wall',(-1.919,s*.91,1.313),(1.86,.141,.423),paint,.032)
    box('Inner bed',(-1.9,s*.848,1.303),(1.786,.06,.421),liner,.024)
    box('Tub inner side',(-1.8,s*.669,1.009),(1.172,.154,.328),liner,.064)
    box('Tub cover',(-1.8,s*.771,1.14),(1.172,.29,.068),liner,.03)
    for x in [-2.357,-1.243]:
        box('Tub flange',(x,s*.777,1.026),(.067,.304,.238),liner,.025)
    for x in lin(-2.209,-1.391,6):box('Tub rib',(x,s*.727,1.167),(.046,.176,.027),liner)
    box('Rail cap',(-1.916,s*.89,1.548),(1.858,.17,.038),dark,.016)
    for x in [-2.611,-1.166]:
        trim('Tie down',rect(x,1.038,.095,.099,.031),lambda u,v,o:(u,.804*s,v),gun,.009)
box('Bulkhead',(-1.012,0,1.211),(.091,1.831,.668),paint,.019)
box('Headboard',(-1.06,0,1.217),(.031,1.683,.601),liner,.009)
for y in lin(-.765,.765,18):box('Stiffener',(-1.081,y,1.214),(.027,.048,.533),liner)

group('Bonnet')
def hood(x,y):
    h=top(x)
    t=abs(y)/width(x,h)
    return h+interp(t,[(0,.082),(.371,.078),(.415,.08),(.462,.104),(.52,.109),(.586,.105),(.665,.055),(.704,.043),(.838,.04),(.94,.033),(.98,.02),(1,0)])*(1-.62*clamp((x-2.699)/.118))
grid('Power dome',[[(x,t*width(x,top(x)),hood(x,t*width(x,top(x)))) for t in lin(-1,1,129)] for x in lin(1.151,2.817,74)],paint,reverse=True)
for s in [-1,1]:
    pipe('Hood seam',[(x,.733*s,hood(x,.733)+.001) for x in lin(1.39,2.817,74)],.004,black)
grid('Leading edge',[[(x,y,mix(1.334,hood(2.817,y),t)) for y in lin(-.987,.987,99)] for x,t in [(2.826,0),(2.834,.69),(2.817,1)]],paint)

group('Greenhouse')
def cabin(x,z,o=0):return x,s*(1.001-.232*(z-1.465)-.063*(z-1.465)**2+o),z
shape=rounded([(-.933,1.447),(-.563,1.448),(1.535,1.444),(1.476,1.544),(.775,2.059),(.546,2.105),(-.839,2.103)],.141,12)
window=rounded([(-.766,1.582),(-.566,1.503),(1.335,1.491),(1.279,1.592),(.708,1.979),(.484,2.027),(-.723,2.027)],.097,12)
for s in [-1,1]:
    # Exterior door skins around the daylight opening
    grid('Door frame',[[cabin(mix(x,u,t),mix(z,v,t),0) for (x,z),(u,v) in zip(shape,window)] for t in lin(0,1,16)],paint,True,s>0)
    grid('Window channel',[[cabin(x,z,o) for x,z in window] for o in [0,-.042]],seal,True)
    trim('Glass channel',window,cabin,seal,.027,-.005)
    trim('Bright surround',window,cabin,chrome,.012,.014)
    for x in [-.867,.211]:
        trim('Upper door joint',[(mix(x,x+(.095 if x<0 else .009),t),mix(1.467,2.07,t)) for t in lin(0,1,29)],cabin,black,.005,.007,False)
    rear=rounded([(-.73,1.603),(-.55,1.535),(.151,1.534),(.137,1.998),(-.684,1.998)],.058)
    front=rounded([(.289,1.529),(1.277,1.522),(1.244,1.576),(.675,1.959),(.476,1.995),(.278,1.995)],.052)
    for path,m in [(rear,smoke),(front,glass)]:
        panel('Side lite',path,cabin,m,.006,.001,.009)
        trim('Glazing seal',path,cabin,dark,.019,.009)
    panel('Pillar',rect(.214,1.775,.108,.511),cabin,dark,.016,.002,.024)
    trim('A post',[(mix(1.459,.728,t),mix(1.495,2.039,t)) for t in lin(0,1,32)],cabin,paint,.048,-.019,False)
def wind(t,v):
    return (mix(1.527,.681,t)+.098*(1-v*v)+.032*sin(pi*t),(.964-.139*t)*v,mix(1.478,2.053,t)+.026*(1-v*v))
grid('Windshield',[[wind(t,v) for v in lin(-1,1,52)] for t in lin(0,1,32)],glass)
for t in [0,1]:
    pipe('Glass seal',[wind(t,v) for v in lin(-1,1,62)],.021,dark)
for s in [-1,1]:
    pipe('Pillar return',[wind(t,s) for t in lin(0,1,32)],.04,paint)
    pipe('Wiper',[wind(.121,s*v) for v in lin(.043,.814,26)],.009,black)
    pipe('Arm',[wind(.078,s*.26),wind(.122,s*.49)],.009,gun)
def roof(x,y):
    return 2.142-.036*(y/.826)**2-.035*(x/.835)**4
grid('Crowned roof',[[(x,y,roof(x,y)) for y in lin(-.831,.831,54)] for x in lin(-.812,.752,54)],paint,reverse=True)
grid('Roof return',[[(.752,y,roof(.752,y)) for y in lin(-.831,.831,66)],
        [(.76,y,2.038) for y in lin(-.831,.831,66)]],paint,reverse=True)
box('Headliner',(-.054,0,2.039),(1.587,1.604,.071),leather,.046)
for s in [-1,1]:
    pipe('Cant rail',[(x,.816*s,roof(x,.816)-.023) for x in lin(-.81,.703,48)],.039,paint)
    pipe('Drip channel',[(x,.761*s,roof(x,.761)) for x in lin(-.8,.668,48)],.009,seal)
    for y in [.26,.53]:
        pipe('Roof stamping',[(x,y*s,roof(x,y*s)-.019) for x in lin(-.709,.398,41)],.022,paint)
def back(y,z,o=0):return -.945+.139*(z-1.443)-o,y,z
grid('Rear cab',[[back(y,z,0) for y,z in edge] for edge in [rect(0,1.76,1.669,.654,.108),rect(0,1.776,1.603,.455,.054)]],paint,True,True)
for s in [-1,1]:
    def corner(z,a):
        x,y,_=back(.799*s,z)
        w=abs(cabin(0,z)[1])
        return x+(.077-.077*cos(a)),s*(.799+(w-.799)*sin(a)),z-.017*sin(a)**2
    grid('Rounded C post',[[corner(z,a) for a in lin(0,pi/2,18)]+[cabin(-.734,z-.017)] for z in lin(1.454,2.072,41)],paint,False,s<0)
    pipe('C post crown',[corner(2.064,a) for a in lin(0,pi/2,18)]+[cabin(-.728,2.055)],.015,paint)
    grid('Rounded cant rail',[[ (x,s*(.799+.056*sin(a)),roof(x,.799)-.056+.056*cos(a)) for a in lin(0,pi/2,13)] for x in lin(-.802,.673,64)],paint,False,s<0)
grid('Roof trailing lip',[[(-.812-.048*sin(a),y,roof(-.812,y)-.051+.051*cos(a)) for y in lin(-.801,.801,52)] for a in lin(0,pi/2,16)],paint)
box('Rear firewall',(-.871,0,1.164),(.129,1.896,.705),seal,.029)
panel('Rear window',rect(0,1.776,1.608,.476,.055),back,smoke,.009,.001,.017)
trim('Rear gasket',rect(0,1.776,1.608,.476,.055),back,black,.015,.018)
trim('Slider',rect(0,1.766,.514,.405,.008),back,seal,.016,.024)
panel('Third brake',rect(0,2.059,.48,.068),back,red,.034,.004,.037)
for y in [-.146,0,.146]:
    panel('Stop light',rect(y,2.059,.107,.022),back,led,.01,.001,.043)
box('Aerial foot',(.165,-.639,2.132),(.178,.069,.028),dark)
box('Fin',(.126,-.639,2.159),(.052,.047,.087),dark,.019,-.42)


group("Cab interior and mirrors")
for s in [-1,1]:
    for x in [-.494,.463]:
        box('Seat cushion',(x,.459*s,1.027),(.529,.611,.17),leather,.068)
        box('Seat back',(x-.171,.459*s,1.353),(.173,.554,.658),leather,.082,-.139)
        for v in [-1,1]:
            disk('Post',(x-.224,.459*s+v*.082,1.693),.012,.134,gun,2)
            box('Seat bolster',(x-.109,.459*s+v*.244,1.33),(.184,.127,.592),leather,.054,-.139)
        box('Head restraint',(x-.241,.459*s,1.799),(.166,.309,.235),leather,.061,-.134)
    box('Door card',(.16,.899*s,1.134),(2.19,.12,.618),leather,.052)
    panel('Mirror base',rounded([(1.059,1.499),(1.324,1.465),(1.061,1.673)],.04),cabin,dark,.039,.003,.042)
    pipe('Arm',[(1.17,.992*s,1.508),(1.155,1.166*s,1.549),(1.098,1.206*s,1.627)],.05,seal)
    box('Mirror housing',(1.096,1.197*s,1.655),(.179,.302,.197),dark,.054)
    box('Mirror cover',(1.122,1.197*s,1.688),(.154,.304,.142),chrome,.048)
    panel('Mirror glass',rect(1.198*s,1.663,.253,.151,.043),lambda y,z,o:(.991-o,y,z),lens,.022,.002)
    box('Turn repeater',(1.198,1.24*s,1.661),(.014,.182,.021),alloy,.006)
box('Console',(.416,0,1.123),(.898,.268,.262),leather,.06)
box('Dash',(1.19,0,1.337),(.556,1.842,.279),seal,.078)
box('Cluster',(1.167,.475,1.436),(.398,.48,.163),seal,.069)
pipe('Steering wheel',[(.879+.067*sin(a),.473+.192*cos(a),1.426+.18*sin(a)) for a in lin(0,tau,64)[:-1]],.021,leather,True)
box('Steering boss',(.871,.473,1.426),(.114,.173,.133),seal,.04)
pipe('Spokes',[(.879,.293,1.426),(.862,.473,1.386),(.879,.664,1.426)],.026,gun)
box('Mirror',(.802,0,1.966),(.058,.258,.076),seal,.023)
pipe('Mount',[(.802,0,1.956),(.919,0,1.985)],.018,dark)

group('Front fascia')
def nose(y,z,o=0):
    return 2.872-.034*y*y-.105*abs(y)**8+o,y,z
def face(n,path,m,o=0,b=.002,d=.014):
    return panel(n,path,nose,m,d,b,o)
def symmetric(half):
    return half+[(-y,z) for y,z in reversed(half)]
box('Front support',(2.729,0,1.075),(.136,1.94,.608),paint,.066)
face('Apron',rect(0,1.068,2.037,.598,.111),paint,-.022,.006,.106)
mouth=rounded(symmetric([(.712,1.356),(.783,1.31),(.771,1.012),(.664,.854),(.612,.836)]),.044)
face('Grille aperture',mouth,black,.018,.003,.093)
trim('Grille surround',mouth,nose,chrome,.019,.037)
# Staggered expanded-metal grille
for j in range(17):
    z=.852+.029*j
    span=.577 if j<2 else (.662 if j<6 else .735)
    trim('Wire weave',[(y,z+.009*(-1)**(i+j)) for i,y in enumerate(lin(-span,span,54))],nose,gun,.003,.032,False)
for y in lin(-.569,.569,9):
    trim('Upright',[(y,.862),(y,1.349)],nose,seal,.006,.038,False)
for i,(z,w) in enumerate([(.906,.675),(1.012,.767),(1.118,.775),(1.223,.775),(1.331,.734)]):
    path=rounded(symmetric([(w-.132,z+.018),(w-.097,z+.031),(w,z+.031),(w,z-.028),(w-.084,z-.028),(w-.113,z-.015)]),.011)
    face('Grille crossbar',path,chrome,.064,.005,.046)
    trim('Rolled chrome',[(y,z+.011) for y in lin(-w+.111,w-.111,32)],nose,alloy,.006,.068,False)
for s in [-1,1]:
    def N(u,z,o=0):return nose(u*s,z,o)
    def light(n,path,m,o,d=.014,b=.002):panel(n,path,N,m,d,b,o)
    shape=rounded([(.667,1.347),(.974,1.347),(1.01,1.297),(1.001,1.017),(.957,.946),(.702,.918),(.664,.997)],.042)
    light('Light bucket',shape,dark,.045,.09)
    trim('Perimeter gasket',shape,N,seal,.012,.046)
    for h in [1.032,1.222]:
        for u in [.746,.867]:
            light('Reflector',rect(u,h,.108,.092),gun,.054)
            trim('Bezel',rect(u,h,.105,.09),N,chrome,.004,.057)
            light('Optic',rect(u,h,.088,.071),lens,.061)
            disk('Projector',N(u,h,.066),.024,.008,lens,0,.003)
    strip=[(.698,.949),(.93,.978),(.949,.997),(.949,1.083),(.928,1.106),(.855,1.106)]
    upper=[(.855,1.144),(.934,1.144),(.953,1.165),(.953,1.283),(.936,1.309),(.705,1.309)]
    for p in [upper,strip]:
        trim('Lightguide',p,N,alloy,.023,.062,False)
        trim('Daylight signature',p,N,white,.016,.075,False)
    light('Indicator',rect(.988,1.204,.035,.112,.011),amber,.088)
    light('Repeater',rect(.928,1.125,.139,.018,.005),amber,.078)
    for z in lin(1.164,1.252,5):trim('Lens rib',[(.972,z),(1.004,z)],N,chrome,.002,.091,False)
    box('Side marker',(2.781,s*.998,1.216),(.067,.031,.082),amber,.011)
def bumper(y,z,o=0):return 2.953-.035*y*y-.079*y**8+o,y,z
box('Front valance',(2.71,0,.514),(.324,2.084,.228),seal,.073)
box('Bumper return',(2.717,0,.66),(.269,2.148,.256),chrome,.067)
panel('Front bumper',rect(0,.658,2.132,.269,.082),bumper,chrome,.163,.012)
trim('Bumper cap',[(y,.805) for y in lin(-1.034,1.034,71)],bumper,dark,.017,-.011,False)
lower=rounded(symmetric([(.574,.665),(.691,.53),(.624,.498)]),.04)
panel('Intake',lower,bumper,seal,.03,.003,.019)
panel('Lower grille',rect(0,.608,.662,.078),bumper,black,.014,.003,.029)
trim('Inlet grille',[(u,.608) for u in lin(-.315,.315,30)],bumper,seal,.006,.033,False)
trim('Lower surround',lower,bumper,gun,.007,.024)
for y in [-.213,0,.213]:
    trim('Reinforcement',[(y,.578),(y,.645)],bumper,seal,.006,.035,False)
for s in [-1,1]:
    def B(y,z,o=0):return bumper(s*y,z,o)
    box('Chrome wing',(2.69,1.04*s,.662),(.216,.074,.233),chrome,.036)
    p=rounded([(.715,.741),(.998,.741),(.994,.604),(.803,.594)],.044)
    panel('Fog recess',p,B,black,.034,.003,.024)
    trim('Fog surround',p,B,chrome,.012,.025)
    panel('Lamp',rect(.871,.673,.149,.066),B,lens,.014,.002,.037)
    for y in [.825,.871,.917]:
        panel('LED',rect(y,.673,.035,.032),B,white,.007,.001,.044)
    panel('Recovery socket',rect(.463,.594,.156,.115),B,black,.026,.003,.025)
    trim('Hook',[(.456,.55),(.462,.624),(.478,.616),(.478,.567)],B,gun,.015,.041,False)
    disk('Parking aid',B(.312,.724,.001),.015,.004,gun,0)
    disk('Sensor face',B(.312,.724,.003),.012,.003,chrome,0)

group('Tailgate and rear hardware')
def tail(y,z,o=0):return -2.877+.023*y*y-o,y,z
box('Tailgate',(-2.819,0,1.144),(.115,1.761,.802),paint,.036)
box('Tailgate liner',(-2.756,0,1.204),(.023,1.678,.616),liner)
for y in lin(-.759,.759,19):box('Stamping',(-2.741,y,1.211),(.023,.047,.537),liner)
box('Gate cap',(-2.821,0,1.544),(.121,1.722,.043),dark,.016)
panel('Pressing',rounded(symmetric([(.833,1.462),(.838,1.177),(.73,1.098),(.696,1.063)]),.034),tail,paint,.047,.006,.029)
panel('Lower gate',rounded(symmetric([(.667,1.041),(.761,.915)]),.035),tail,paint,.047,.006,.02)
trim('Gap',[(y,.864) for y in lin(-.846,.846,41)],tail,black,.006,.017,False)
panel('Latch bezel',rect(0,1.433,.411,.123,.044),tail,dark,.052,.004,.041)
panel('Grip',rect(0,1.439,.252,.056),tail,gun,.014,.003,.05)
disk('Camera',(-2.931,0,1.393),.013,.008,lens,0)
for s in [-1,1]:
    def T(y,z,o=0):return -2.874+.068*clamp((y-.916)/.164)**2-o,s*y,z
    box('Rear corner',(-2.787,.921*s,1.15),(.134,.191,.759),paint,.045)
    box('Wrap around',(-2.8,1.01*s,1.198),(.166,.067,.513),red,.028)
    trim('Side marker',[(x,z) for x,z in [(-2.797,.98),(-2.737,1.217),(-2.737,1.405),(-2.811,1.405)]],lambda x,z,o:(x,s*1.045,z),led,.009,0,False)
    panel('Lamp seal',rect(.948,1.199,.207,.561,.042),T,seal,.063,.003,.016)
    panel('Tail lamp',rect(.947,1.201,.179,.517,.038),T,red,.04,.003,.027)
    panel('Backup light',rect(.903,1.046,.049,.107),T,alloy,.018,.002,.039)
    for z in lin(1.008,1.082,5):trim('Prism',[(.886,z),(.922,z)],T,chrome,.002,.042,False)
    for p in [[(.877,1.441),(.99,1.441),(1.009,1.414),(1.009,1.34),(.99,1.323),(.877,1.323)],
              [(.877,1.287),(.941,1.283),(.962,1.257),(.962,.997),(.944,.973),(.881,.973)]]:
        trim('Light pipe',p,T,led,.011,.047,False)
    trim('Tailgate gap',[(.838,.779),(.838,1.538)],T,black,.006,.004,False)
box('Rear bumper',(-2.78,0,.682),(.366,2.111,.267),chrome,.063)
box('Bumper pad',(-2.796,0,.817),(.301,2.035,.037),seal,.018)
def rb(y,z,o=0):return -2.966-o,y,z
panel('Plate pocket',rounded(symmetric([(.396,.812),(.31,.617)]),.031),rb,seal)
panel('Plate backing',rect(0,.717,.355,.153),rb,liner,.019,.002,.013)
for s in [-1,1]:
    box('Corner step',(-2.934,.911*s,.69),(.115,.274,.139),black,.028)
    box('Step inset',(-2.857,1.042*s,.69),(.21,.063,.143),black,.021)
    trim('Step rim',rect(s*.913,.69,.269,.135),rb,gun,.008,.024)
    for y in [.49,.701]:disk('Parking aid',(-2.967,s*y,.723),.014,.009,gun,0)
box('Tow frame',(-2.757,0,.525),(.225,1.298,.078),seal,.018)
box('Receiver',(-2.904,0,.501),(.265,.108,.098),gun)
panel('Opening',rect(0,.501,.075,.069,.006),rb,black,.011,.001,.078)
trim('Flange',rect(0,.501,.101,.089,.011),rb,steel,.009,.073)
disk('Exhaust tip',(-2.824,.72,.494),.058,.317,chrome,0)
disk('Bore',(-2.994,.72,.494),.053,.006,black,0)
pipe('Tailpipe lip',[(-2.997,.72+.056*cos(a),.494+.056*sin(a)) for a in lin(0,tau,52)[:-1]],.004,alloy,True)

import sys
from pathlib import Path
