"""Pearl white four-door saloon. Coordinates in metres, nose towards +X."""
import bpy, math
from math import pi, sin, cos, sqrt, exp, radians
from mathutils import Vector

scene=bpy.context.scene

def group(name):
    global coll
    coll=bpy.data.collections.new(name)
    scene.collection.children.link(coll)
def material(name, rgb, met=0, rough=.3, coat=0, glow=0, alpha=1):
    m=bpy.data.materials.new(name)
    if bpy.app.version < (5,0,0): m.use_nodes=True
    m.diffuse_color=(*rgb,alpha)
    shader=m.node_tree.nodes.get('Principled BSDF')
    for inp,val in [('Base Color',(*rgb,1)),('Metallic',met),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.12),('Emission Color',(*rgb,1)),('Emission Strength',glow),('Alpha',alpha)]:
        if inp in shader.inputs: shader.inputs[inp].default_value=val
    if name=="Intake shadow": shader.inputs['Specular IOR Level'].default_value=.012
    if alpha<1:
        if hasattr(m,'surface_render_method'): m.surface_render_method='DITHERED'
    return m
white=material('Nocturne platinum | multilayer',(.28,.321,.383),.34,.245,.62)
silver=material('Polished palladium',(.72,.76,.79),.93,.17,.30)
alloy=material('Diamond turned aluminium',(.52,.55,.56),.82,.245,.25)
titanium=material('Shadow chrome',(.14,.155,.166),.82,.235,.18)
seal=material('Rubber weatherstrip',(.012,.014,.017),.06,.47)
dark=material('Obsidian lacquer',(.008,.011,.015),.38,.22,.45)
black=material('Intake shadow',(.001,.001,.001),0,.88)
gap=material('Panel recess',(.058,.056,.054),.18,.44)
lens=material('Projector glass',(.033,.065,.103),.52,.12,.8)
glass=material('Smoked solar glass',(.016,.026,.031),.14,.149,.27,0,.695)
ice=material('Daylight guide',(.79,.88,1),.2,.18,.22,1.3)
amber=material('Amber prism',(.93,.32,.025),.42,.21,.44,.3)
ruby=material('Garnet crystal',(.38,.008,.012),.32,.22,.5)
red=material('Tail light ribbon',(.88,.018,.015),.36,.24,.42,.52)
tire=material('Sidewall',(.021,.022,.025),0,.51)
tread=material('Tread rubber',(.028,.029,.03),0,.65)
steel=material('Milled rotor',(.26,.255,.24),.74,.39)
caliper=material('Vermilion callipers',(.5,.045,.009),.5,.3)
leather=material('Graphite nappa',(.033,.028,.026),.015,.52)
sand=material('Truffle perforated hide',(.068,.047,.03),.06,.49)
def mesh(name,mat,V,F,smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    me.update()
    me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    ob=bpy.data.objects.new(name,me)
    coll.objects.link(ob)
    return ob
def bevel(ob,r,n=3):
    mod=ob.modifiers.new('Rolled edges','BEVEL')
    mod.width=r
    mod.segments=n
    mod.harden_normals=True
    return ob
def cube(name,mat,center,size,r=0,ang=(0,0,0)):
    V=[(a*size[0]/2,b*size[1]/2,c*size[2]/2) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ob=mesh(name,mat,V,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],False)
    ob.location=center
    ob.rotation_euler=ang
    if r: bevel(ob,r,5)
    return ob
def steps(n,a=0,b=1): return [a+(b-a)*i/n for i in range(n+1)]
def grid(name,mat,rows,flip=False):
    w=len(rows[0])
    F=[(i,i+w,i+w+1,i+1) for j in range(len(rows)-1) for i in range(j*w,j*w+w-1)]
    return mesh(name,mat,[v for row in rows for v in row], [f[::-1] for f in F] if flip else F)
def ball(name,mat,xyz,d,ang=(0,0,0),n=28):
    ob=grid(name,mat,[[(d[0]*cos(b)*cos(a),d[1]*cos(b)*sin(a),d[2]*sin(b)) for a in steps(n,0,2*pi)] for b in steps(n//2,-pi/2,pi/2)],True)
    ob.location=xyz
    ob.rotation_euler=ang
    return ob
def lines(name,mat,paths,r,loop=False,res=2):
    cu=bpy.data.curves.new(name,'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=r
    cu.bevel_resolution=res
    cu.use_fill_caps=True
    for P in paths:
        sp=cu.splines.new('POLY')
        sp.points.add(len(P)-1)
        sp.points.foreach_set('co',[x for p in P for x in (*p,1)])
        sp.use_cyclic_u=loop
    ob=bpy.data.objects.new(name,cu)
    coll.objects.link(ob)
    cu.materials.append(mat)
    return ob
def line(name,m,P,r,loop=False,res=2): return lines(name,m,[P],r,loop,res)
def saturate(x): return max(0,min(1,x))
def ease(x):
    x=saturate(x)
    return x*x*(3-2*x)
def mix(a,b,t): return a*(1-t)+b*t
def interp(x,keys):
    i=0
    while i<len(keys)-2 and keys[i+1][0]<x: i+=1
    a,b=keys[i],keys[i+1]
    p,q=keys[max(i-1,0)],keys[min(i+2,len(keys)-1)]
    l=b[0]-a[0]
    u=saturate((x-a[0])/l)
    return mix(a[1],b[1],ease(u))+l*u*(1-u)*((1-u)*(b[1]-p[1])/(b[0]-p[0])-u*(q[1]-a[1])/(q[0]-a[0]))
def bez(points,n=24):
    p,q,r,s=map(Vector,points)
    return [p*(1-t)**3+q*(3*t*(1-t)**2)+r*(3*t*t*(1-t))+s*t**3 for t in steps(n)]
def fillet(P,f=.12,n=5,div=1):
    P=[Vector(p) for p in P]
    out=[]
    for i,b in enumerate(P):
        a,c=P[i-1],P[(i+1)%len(P)]
        t=f if isinstance(f,(float,int)) else f[i]
        u=f if isinstance(f,(float,int)) else f[(i+1)%len(P)]
        A,B=b.lerp(a,t),b.lerp(c,t)
        out.extend([A*(1-v)**2+b*(2*v*(1-v))+B*v*v for v in steps(n)[:-1]])
        out.extend([B.lerp(c.lerp(b,u),v) for v in steps(div)[:-1]])
    return out
def strip(name,mat,A,B,flip=False):
    return grid(name,mat,[A+[A[0]],B+[B[0]]],flip)
group('01  |  Coachwork')
wheel=1.475
axle=.366
limit=2.018
def crown(x):
    return interp(x,[(-2.09,1.009),(-1.81,1.015),(-1.38,1.025),(-.35,1.02),(.99,1.011),(1.57,.98),(1.89,.934),(2.09,.9)])
def shoulder(x): return crown(x)-.086
def low(x):
    return .156+.026*ease((abs(x)-1.55)/.63)+.036*ease((-x-1.55)/.63)
def side(x,z):
    rel=z-shoulder(x)
    base=interp(rel,[(-.9,.835),(-.78,.872),(-.74,.898),(-.72,.902),(-.71,.899),(-.65,.901),(-.575,.915),(-.54,.918),(-.47,.916),(-.33,.923),(-.19,.94),(-.128,.944),(-.114,.946),(-.106,.945),(-.055,.929),(-.018,.914),(0,.898)])
    dx=abs(x)-wheel
    dist=math.hypot(dx,max(0,z-axle))-.407
    flare=exp(-(dx/.54)**2)
    arch=.018*(1-ease((dist-.028)/.016))+.016*(1-ease((dist-.018)/.085))
    sill_height=.319+.038*ease((.98-x)/1.9)
    blade=ease((1.092-abs(x))/.286)*interp(z-sill_height,[(-.21,0),(-.125,-.009),(-.095,-.013),(-.025,.001),(-.002,.008),(.006,.007),(.036,-.002),(.17,-.004),(.305,0)])
    return base+blade+flare*(.017+.010*ease((z-.55)/.23))+arch-.012*ease((abs(x)-1.84)/.28)
def sidepoint(x,z,k,d=0): return (x,k*(side(x,z)+d),z)
def sill(x):
    dx=abs(abs(x)-wheel)
    if dx<=.40700001: return axle+sqrt(max(0,.407**2-dx*dx))
    return low(x)
def deck(x,t):
    u=abs(t)
    crease=interp(u,[(0,0),(.194,.003),(.219,.003),(.248,-.005),(.305,-.012),(.45,-.014),(.61,-.016),(.705,-.019),(.77,-.016),(.81,-.019),(.86,-.028),(.918,-.039),(.961,-.055),(.987,-.071),(1,-.086)])
    lift=.019*exp(-((abs(x)-wheel)/.54)**2)*exp(-((u-.807)/.14)**2)*ease((1-u)/.086)
    if x<-.9: crease=mix(crease,-.024*u*u-.062*u**9,ease((-x-.9)/.63))
    return (x,t*side(x,shoulder(x)),crown(x)+crease+lift)
# Keep the vertical tangency at each lip. The small side panels below the
# hubs end at the arch legs instead of stretching the shoulder quads down.
X=sorted(set(steps(240,-limit,limit)+[k*(wheel+.407*cos(a)) for a in steps(112,0,pi) for k in [-1,1]]))
Z=sorted(set(steps(82)+[.968,.976,.988,.994]))
def flank_panel(rows,k):
    ob=grid('Pressed side panels',white,rows,k>0)
    normals=[]
    eps=.0005
    for row in rows:
        for x,y,z in row:
            nx=side(x-eps,z)-side(x+eps,z)
            nz=side(x,z-eps)-side(x,z+eps)
            normals.append(Vector((nx,k*2*eps,nz)).normalized())
    ob.data.normals_split_custom_set_from_vertices(normals)
for k in [-1,1]:
    flank_panel([[sidepoint(x,mix(max(axle,sill(x)),shoulder(x),v),k) for v in Z] for x in X],k)
    for a,b in [(-limit,-wheel-.407),(-wheel+.407,wheel-.407),(wheel+.407,limit)]:
        flank_panel([[sidepoint(x,mix(low(x),axle,v),k) for v in steps(26)] for x in X if a<=x<=b],k)
    for a in [-wheel,wheel]:
        arch=[(a-.407,z) for z in steps(26,low(a-.407),axle)[:-1]]+[(a+.407*cos(u),axle+.407*sin(u)) for u in steps(112,pi,0)]+[(a+.407,z) for z in steps(26,axle,low(a+.407))[1:]]
        grid('Folded wheel return',white,[[sidepoint(x,z,k,-d) for x,z in arch] for d in [0,.004,.019]],k<0)
        grid('Wheel tub',seal,[[sidepoint(x,z,k,-d) for x,z in arch] for d in [.018,.05,.38]],k<0)
        mesh('Inner fender',black,[(x,k*.60,z) for x,z in arch],[tuple(range(len(arch)))],False)
    grid('Lower rocker',white,[[sidepoint(x,low(x)+z,k,d) for z,d in [(.093,-.006),(.072,.003),(.046,.017),(.038,.018),(.014,.012),(-.006,.002),(-.017,-.046)]] for x in steps(86,-1.068,1.068)],k<0)
    line('Sill brightwork',alloy,[sidepoint(x,low(x)+.034,k,.017) for x in steps(82,-1.062,1.062)],.005)
cube('Floor pan',seal,(0,0,.184),(4.49,1.25,.093),.035)
cube('Undertray',seal,(0,0,.191),(2.17,1.69,.082),.035)
def cabin_edge(d,t):
    return (1.045-.21*t*t) if d>0 else (-1.959+.17*t*t)
rim=.904
for k in [-1,1]:
    grid('Shoulder roll',white,[[deck(x,k*t) for t in steps(20,rim,1)] for x in X],k<0)
for d in [-1,1]:
    grid('Bonnet' if d>0 else 'Trunk',white,[[deck(mix(cabin_edge(d,t/rim),d*limit,u),t) for t in steps(144,-rim,rim)] for u in steps(68)],d<0)

# Each bumper is laid out in the same curvilinear chart as its lamps and intake panels.
def reach(d,z):
    if d>0: return interp(z,[(.16,.357),(.19,.386),(.219,.398),(.238,.387),(.264,.374),(.319,.384),(.38,.402),(.437,.405),(.551,.382),(.61,.371),(.659,.362),(.765,.349),(.81,.339),(.85,.322),(.92,.294)])
    return interp(z,[(.19,.275),(.25,.308),(.31,.344),(.47,.401),(.54,.41),(.58,.409),(.62,.389),(.648,.356),(.72,.356),(.875,.366),(.957,.365),(1.02,.345)])
def face(d,y,z,h=0):
    w=side(d*limit,min(z,shoulder(d*limit)))
    t=y/w
    if d<0:
        pocket=.051*ease((.389-abs(y)-.252*(.83-z))/.056)*ease((z-.64)/.049)*ease((.844-z)/.045)
        h-=pocket
    return (d*(limit+reach(d,z)*sqrt(max(0,1-.28*t*t-.72*t**6))+h),y,z)
def fascia(d,t,z,h=0):
    return face(d,t*side(d*limit,min(z,shoulder(d*limit))),z,h)
def enddeck(d,t,u):
    x,y,z=deck(d*limit,t)
    if d>0:
        # Match the bonnet tangent at the leading edge of the wing.
        z1=mix(.831-.020*t*t,z,ease((abs(t)-.77)/.23))
        span=reach(d,z)*sqrt(max(0,1-.28*t*t-.72*t**6))
        slope=(z-deck(limit-.001,t)[2])*1000
        z=mix(z,z1,ease(u))+span*(slope*u*(1-u)**2+.24*u*u*(1-u))
        return fascia(d,t,z,(u-1)*reach(d,z)*sqrt(max(0,1-.28*t*t-.72*t**6)))
    fall=.033*(1-t*t)**1.4
    z-=fall*(.69*u+.12*u*u+.19*u**10)
    z+=.03*ease((u-.264)/.708)*(1-t**4)

    return fascia(d,t,z,(u-1)*reach(d,z)*sqrt(max(0,1-.28*t*t-.72*t**6)))
T=[sin(a) for a in steps(154,-pi/2,pi/2)]
for d in [-1,1]:
    grid('Bumper cover',white,[[fascia(d,t,mix(low(d*limit),enddeck(d,t,1)[2],v)) for t in T] for v in steps(86)],d>0)
    grid('Nose rollover' if d>0 else 'Deck return',white,[[enddeck(d,t,u) for t in T] for u in steps(42)],d<0)
    grid('Valance underside',seal,[[fascia(d,t,low(d*limit),-u*reach(d,low(d*limit))*sqrt(max(0,1-.28*t*t-.72*t**6))) for t in T] for u in [0,1]],d<0)
group('02  |  Greenhouse and brightwork')
# Stations across the roof include the two cowl lines and the radiused roof rails.
# Each row describes the centre and the outside edge of the same section.
stations=[
(0,1.045,1.011,.835,.98,.829),
(.04,.966,1.067,.753,1.035,.807),
(.195,.436,1.369,.250,1.314,.65),
(.247,.235,1.438,.074,1.382,.619),
(.295,.077,1.462,-.057,1.401,.61),
(.43,-.355,1.479,-.392,1.412,.606),
(.558,-.735,1.468,-.718,1.4,.61),
(.64,-.986,1.433,-.94,1.372,.626),
(.693,-1.144,1.392,-1.066,1.306,.657),
(.824,-1.53,1.24,-1.375,1.155,.719),
(.959,-1.89,1.049,-1.728,1.012,.806),
(1,-1.959,1.013,-1.789,.982,.833)]
axes=[[(p[0],p[i]) for p in stations] for i in range(1,6)]
def roof(u,t):
    x,z,x1,z1,w=[interp(u,K) for K in axes]
    q=abs(t)
    def raw(x,z,x1,z1,w):
        return Vector((mix(x,x1,t*t),t*w,mix(z,z1,.56*t*t+.44*q**10)))
    p=raw(x,z,x1,z1,w)
    if u<.04 or u>.959:
        d=1 if u<.04 else -1
        base=Vector(deck(cabin_edge(d,t),rim*t))
        p+=(base-raw(*stations[0 if d>0 else -1][1:]))*ease(1-min(u,1-u)/.04)
    return p
def flank(u,v,k,h=0):
    # Taper the rear quarter glass into a rounded point over the wheel.
    u+=.036*ease((u-.70)/.10)*ease((1-u)/.17)*sin(pi*v)**.87
    upper=roof(u,k)
    lower=Vector(deck(upper[0],k*rim))
    p=lower.lerp(upper,v)
    p.y+=k*(h+.019*sin(pi*v)*ease(min(u,1-u)/.16))
    return p
def skyglass(u,t,h=.002):
    p=roof(u,t)
    n=Vector((.58 if u<.35 else -.49,.30*t,1)).normalized()
    return p+n*h
for a,b,m,label in [(0,.026,dark,'Wiper plenum'),(.026,.232,glass,'Curved windscreen'),(.232,.248,dark,'Windscreen frit'),(.248,.678,white,'Swept roof'),(.678,.695,dark,'Rear frit'),(.695,.937,glass,'Backlight'),(.937,.958,dark,'Lower frit'),(.958,1,white,'Boot header')]:
    grid(label,m,[[roof(u,t) for t in steps(62,-.892,.892)] for u in steps(32,a,b)],True)
for k in [-1,1]:
    for a,b in [(0,.248),(.248,.678),(.678,1)]:
        for t0,t1,m in [(.892,.917,dark if b!=.678 else white),(.917,1,white)]:
            grid('Roof cant rail',m,[[roof(u,k*t) for t in steps(10,t0,t1)] for u in steps(48,a,b)],k>0)
    line('Roof ditch',gap,[skyglass(u,k*.933,.0005) for u in steps(104,.012,.98)],.0019)
    # Lacquer B pillars and a separate fixed rear quarter light.
    for a,b,m in [(0,.033,white),(.033,.056,dark),(.056,.377,glass),(.377,.417,dark),(.417,.682,glass),(.682,.700,dark),(.700,.776,glass),(.776,.80,dark),(.80,1,white)]:
        for c,d,mt in [(0,.041,white),(.041,.092,dark),(.092,.835,m),(.835,.899,dark),(.899,1,white)] if .033<=a<.80 else [(0,1,m)]:
            grid('Door glazing' if mt==glass else 'Window framing',mt,[[flank(u,v,k) for v in steps(16,c,d)] for u in steps(40,a,b)],k<0)
    contour=fillet([(.033,.041),(.033,.898),(.80,.898),(.80,.041)],[.026,.048,.081,.033],7,60)
    line('Black window reveal',dark,[flank(u,v,k,.001) for u,v in contour],.010,True)
    line('Window surround',silver,[flank(u,v,k,.006) for u,v in contour],.007,True)
    line('Belt moulding',silver,[flank(u,.041,k,.007) for u in steps(90,.043,.795)],.008)
    line('Door frame junction',seal,[flank(.397,v,k,.002) for v in steps(36)],.0028)
    line('Rear door frame joint',gap,[flank(.701,v,k,.002) for v in steps(36)],.0022)
    line('Windscreen wiper',seal,[skyglass(.016+.009*t,k*(.84-.81*t),.004) for t in steps(20)],.007)
    line('Wiper linkage',dark,[skyglass(.006+.015*t,k*(.25+.204*t),.006) for t in steps(18)],.006)

group('03  |  Doors and mirrors')
for k in [-1,1]:
    # Shut lines follow the pressings all the way over the shoulders.
    for i,(start,end) in enumerate([(.007,.9),(.397,-.316),(.701,-.857)]):
        x=roof(start,k)[0]
        path=[deck(x,k*t) for t in steps(15,rim,1)]
        if i==2: keys=[(.226,end),(.27,-.942),(.38,-.988),(.61,-1.083),(.78,-1.182),(.859,-1.156),(shoulder(x),x)]
        elif i==1: keys=[(.226,end),(.49,-.337),(.73,-.336),(shoulder(x),x)]
        else: keys=[(.226,end),(.43,.893),(.69,.917),(.82,.904),(shoulder(x),x)]
        path+=[sidepoint(interp(z,keys),z,k,.001) for z in steps(67,shoulder(x),.226)]
        line('Door panel reveal',gap,path,.00235)
    line('Door lower reveal',gap,[sidepoint(x,.226,k,.001) for x in steps(74,-.857,.9)],.0023)
    for x in [-.99,-.128]:
        z=shoulder(x)-.084
        y=k*side(x,z)
        ball('Handle pocket',alloy,(x,y,z),(.079,.008,.045))
        ball('Shadow behind handle',gap,(x,y+k*.004,z),(.08,.007,.015))
        cube('Pull handle',white,(x,y+k*.023,z),(.221,.035,.035),.014)
        cube('Handle satin blade',silver,(x,y+k*.040,z+.003),(.21,.008,.018),.004)
        cube('Keyless pad',dark,(x-.058,y+k*.045,z+.002),(.007,.003,.006),.001)
    line('Mirror pedestal',dark,[(.703,k*.835,1.019),(.698,k*.904,1.016),(.668,k*.992,1.04)],.023)
    ball('Mirror gusset',dark,(.706,k*.825,1.034),(.098,.047,.054))
    def mirror(a,b):
        return (.657+.087*cos(a)*cos(b)-.035*sin(a)*cos(b),k*(1.004+.124*sin(a)*cos(b)),1.066+.067*sin(b))
    for a,b,m in [(-pi/2,-.36,dark),(-.36,-.23,seal),(-.23,pi/2,white)]:
        grid('Wing mirror',m,[[mirror(u,v) for u in steps(48,0,2*pi)] for v in steps(12,a,b)],k>0)
    ball('Mirror bezel',dark,(.60,k*1.003,1.069),(.026,.105,.053),(0,0,-k*.29))
    ball('Mirror silvering',silver,(.587,k*1.003,1.069),(.016,.098,.047),(0,0,-k*.29))
    line('Mirror indicator',amber,[mirror(a,-.195) for a in steps(32,.084,1.99)],.0044)
    for d in [-1,1]:
        path=[Vector(deck(x,k*(.735+.084*t)))+Vector((0,0,.001)) for t in steps(76) for x in [mix(cabin_edge(d,.735/rim),limit*d,t)]]
        path+=[Vector(enddeck(d,k*mix(.819,.665,t),t))+Vector((.001*d,0,.001)) for t in steps(28)]
        line('Hood cut' if d>0 else 'Decklid cut',gap,path,.002)
    line('Front corner seam',gap,[fascia(1,k*(1-.067*t*t),.634-.006*t+.018*t**7,.001) for t in steps(23)],.002)
    line('Fender to bumper',gap,[sidepoint(x,.634-.053*(limit-x),k,.0005) for x in steps(22,1.808,limit)],.002)
# Filler flap on the left rear fender.
line('Fuel filler',gap,[sidepoint(x,z,-1,.001) for x,z in fillet([(-1.677,.813),(-1.457,.813),(-1.457,.929),(-1.677,.929)],.23,7,9)],.002,True)

group('04  |  Passenger compartment')
cube('Carpet',leather,(-.34,0,.283),(2.62,1.62,.153),.067)
cube('Parcel shelf',leather,(-1.60,0,.912),(.765,1.612,.124),.047)
cube('Instrument panel',leather,(.808,0,.891),(.56,1.633,.179),.085)
cube('Central tunnel',leather,(-.035,0,.522),(1.502,.288,.302),.065)
cube('Armrest',sand,(-.16,0,.675),(.46,.246,.123),.041)
cube('Infotainment',dark,(.604,0,.987),(.053,.323,.159),.021,(0,.16,0))
cube('Interior mirror',dark,(.372,0,1.303),(.043,.234,.066),.021)
line('Screen mount',seal,[(.372,0,1.303),(.451,0,1.348)],.012)
for k in [-1,1]:
    cube('Door liner',leather,(-.351,k*.821,.652),(2.534,.107,.605),.046)
    for x in (-1.12,-.123):
        y=.415*k
        cube('Seat base',sand,(x+.197,y,.492),(.506,.527,.171),.077)
        cube('Backrest',leather,(x,y,.817),(.173,.498,.629),.079,(0,-.223,0))
        cube('Seat facing',sand,(x+.054,y,.818),(.105,.383,.564),.048,(0,-.225,0))
        for s in [-1,1]:
            ball('Side bolster',sand,(x+.067,y+.211*s,.82),(.084,.071,.29),(0,-.21,0))
            line('Headrest post',alloy,[(x-.066,y+s*.073,1.071),(x-.103,y+s*.073,1.185)],.007)
        cube('Head restraint',sand,(x-.097,y,1.204 if x>-.8 else 1.142),(.164,.277,.173),.063,(0,-.16,0))
        line('Upholstery piping',leather,[(x-.178,y+u,1.207+.075*sqrt(max(0,1-(u/.135)**2))) for u in steps(34,-.135,.135)],.002)
line('Steering wheel',leather,[(.397+.049*sin(t),-.415+.178*cos(t),.881+.171*sin(t)) for t in steps(60,0,2*pi)],.018)
cube('Steering boss',leather,(.397,-.415,.88),(.104,.181,.122),.041)
for t in [0,pi,pi*1.5]:
    line('Steering spoke',titanium,[(.398,-.415,.881),(.397+.049*sin(t),-.415+.178*cos(t),.881+.171*sin(t))],.02)

# All wheel dimensions measured outboard from the hub plane.
def build_wheel(x,k):
    def polar(r,a,w):
        r*=.366/.352
        return (x+r*cos(a),k*(.829+w),axle+r*sin(a))
    def turn(name,m,profile,n=88):
        return grid(name,m,[[polar(r,a,w) for a in steps(n,0,2*pi)] for r,w in profile],k<0)
    turn('245 / 40 R20',tire,[(.247,-.109),(.264,-.119),(.288,-.123),(.311,-.12),(.33,-.113),(.342,-.103),(.347,-.095),(.347,.095),(.342,.103),(.33,.113),(.311,.12),(.288,.123),(.265,.121),(.256,.116),(.247,.105),(.247,-.109)],112)
    for r,w in [(.265,.121),(.274,.122),(.304,.121),(.312,.12),(.33,.113)]:
        turn('Sidewall rib',tread,[(r-.001,w),(r,w+.0014),(r+.001,w)])
    ribs=[]
    for j in range(136):
        if j%34<8: continue
        a=j*2*pi/136
        ribs.append([polar(.311,a,.12),polar(.32,a+.009,.118),polar(.328,a+.012,.114)])
    lines('Raised sidewall texture',tread,ribs,.00073,res=1)
    # Opposing shoulder cuts and continuous water channels.
    V=[]; F=[]
    for j in range(72):
        for i,(w0,w1) in enumerate([(-.106,-.064),(-.058,-.025),(-.02,.02),(.025,.058),(.064,.106)]):
            a=(j+.31*(i%2))*2*pi/72
            idx=len(V)
            for w in steps(6,w0,w1):
                r=.352-.011*ease((abs(w)-.082)/.032)
                b=a+.024*(abs(w)-abs(w0))/.036
                V.extend([polar(r-.006,b,w),polar(r,b,w),polar(r,b+.078,w),polar(r-.006,b+.078,w)])
            for l in range(6):
                off=idx+4*l
                F.extend([(off+h,off+4+h,off+5+h,off+1+h) for h in range(3)])
            F.extend([(idx,idx+1,idx+2,idx+3),(idx+27,idx+26,idx+25,idx+24)])
    mesh('Individual tread blocks',tread,V,F,False)
    turn('Inner barrel',titanium,[(.241,.111),(.231,.078),(.229,-.096),(.237,-.109),(.25,-.109),(.252,.105)])
    turn('Bright rim flange',alloy,[(.259,.106),(.26,.115),(.257,.12),(.25,.12),(.248,.115),(.244,.114),(.237,.09),(.231,.079)])
    turn('Polished rim',silver,[(.257,.12),(.255,.121),(.25,.121)])
    turn('Vented carbon steel disc',steel,[(.068,.027),(.18,.027),(.184,.032),(.184,.048),(.18,.051),(.068,.051),(.068,.027)])
    turn('Brake bell',titanium,[(.003,.031),(.105,.031),(.105,.056),(.095,.066),(.003,.066)])
    for r in [.115,.123,.153,.172]:
        turn('Rotor scoring',titanium,[(r,.0513),(r+.0007,.0513)])
    rings=[]
    for a in steps(26,0,2*pi)[:-1]:
        for r,b in [(.136,a),(.149,a+.022),(.163,a+.055)]:
            rings.append([polar(r+.0024*cos(t),b+.015*sin(t),.0514) for t in steps(9,0,2*pi)[:-1]])
    lines('Drilled vent patterns',seal,rings,.0016,True,0)
    cube('Opposed piston caliper',caliper,polar(.159,2.91 if x>0 else .25,.043),(.083,.068,.19),.028,(0,.238 if x>0 else -.238,0))
    cube('Caliper bridge',titanium,polar(.165,2.91 if x>0 else .25,.077),(.039,.009,.089),.004,(0,.238 if x>0 else -.238,0))
    # Cambered spokes. The satin leading face is flanked by bright milled chamfers.
    for a in steps(5,.194,2*pi+.194)[:-1]:
        def rib(r,w,s,depth):
            p=a+.085*(r-.05)/.20
            r*=.366/.352
            s*=1.442
            return (x+r*cos(p)-s*sin(p),k*(.829+w+depth),axle+r*sin(p)+s*cos(p))
        rows=[(.044,.106,.023),(.077,.107,.018),(.111,.109,.019),(.179,.119,.022),(.22,.122,.025),(.246,.111,.026)]
        prof=[(-1,-.033),(-1,-.009),(-.85,-.003),(-.43,0),(.84,-.003),(1,-.006),(1,-.033)]
        for f,g,m in [(0,1,titanium),(1,2,silver),(2,3,titanium),(3,4,alloy),(4,5,silver),(5,6,titanium)]:
            grid('Forged blade',m,[[rib(r,w,s*b,d) for s,d in prof[f:g+1]] for r,w,b in rows],k>0)
        line('Blade ridge',silver,[rib(r,w,-b*.43,.0003) for r,w,b in rows],.001)
        P=polar(.042,a+.60,.115)
        ball('Lug recess',seal,P,(.013,.006,.013),n=14)
        ball('Wheel nut',silver,polar(.042,a+.6,.12),(.0085,.006,.0085),n=12)
    turn('Hub pad',alloy,[(.022,.118),(.05,.115),(.06,.11),(.061,.069),(.006,.069)])
    turn('Centre cap ring',silver,[(.024,.112),(.025,.121),(.023,.123),(.020,.122)])
    ball('Hub badge',dark,polar(0,0,.119),(.021,.004,.021))
    line('Hub motif',alloy,[polar(.013,a,.123) for a in [0,pi/2,pi,3*pi/2]],.0017,True)
    line('Valve stem',seal,[polar(.228,4.89,.092),polar(.241,4.89,.098)],.004)
for x in [-wheel,wheel]:
    for k in [-1,1]:
        group('05  |  '+('Front' if x>0 else 'Rear')+' wheel '+('left' if k>0 else 'right'))
        build_wheel(x,k)

group('06  |  Radiator grille and apron')
def contour_panel(name,d,polygon,mat,h=.008,f=.11,center=None):
    """Conforming panel made of concentric rings, with a separate edge for the bezel."""
    pts=fillet(polygon,f,7,14)
    center=Vector(center) if center else sum(pts,Vector((0,0)))/len(pts)
    def P(v):
        return [face(d,*center.lerp(p,v),h) for p in pts]
    grid(name,mat,[a+[a[0]] for a in (P(t) for t in steps(26,.002,1))])
    strip(name+' | reveal',seal,[face(d,*p,.0003) for p in pts],P(1))
    return pts
def bezel(name,d,pts,profile):
    # Offset the same outline in its local normal plane, preserving edge thickness.
    normals=[]
    mean=sum(pts,Vector((0,0)))/len(pts)
    for i,p in enumerate(pts):
        tangent=(pts[(i+1)%len(pts)]-pts[i-1]).normalized()
        n=Vector((-tangent.y,tangent.x))
        normals.append(n if n.dot(p-mean)>0 else -n)
    for (a,h,m),(b,g,_) in zip(profile,profile[1:]):
        strip(name,m,[face(d,*(p+n*a),h) for p,n in zip(pts,normals)],[face(d,*(p+n*b),g) for p,n in zip(pts,normals)])
def lattice(name,d,polygon,dx,dz,depth,wire,chrome=False):
    # Clip each segment against all edges of a convex intake opening.
    cell=[(-.5,0),(-.25,.49),(.25,.49),(.5,0),(.25,-.49),(-.25,-.49)]
    if chrome: cell=[(-.5,0),(-.42,.18),(-.27,.24),(-.10,.43),(0,.5),(.10,.43),(.27,.24),(.42,.18),(.5,0),(.42,-.18),(.27,-.24),(.10,-.43),(0,-.5),(-.1,-.43),(-.27,-.24),(-.42,-.18)]
    cen=sum(a for a,b in polygon)/len(polygon),sum(b for a,b in polygon)/len(polygon)
    planes=[]
    for j,(y,z) in enumerate(polygon):
        Y,Z=polygon[j-1]
        a,b=z-Z,Y-y
        if a*(cen[0]-y)+b*(cen[1]-z)<0: a,b=-a,-b
        planes.append((a,b,a*y+b*z))
    def clip(y,z,Y,Z):
        lo,hi=0,1
        for a,b,c in planes:
            t=a*y+b*z-c
            u=a*Y+b*Z-c
            if t<0 and u<0: return
            if t<0: lo=max(lo,t/(t-u))
            if u<0: hi=min(hi,t/(t-u))
        if lo>=hi: return
        return [(mix(y,Y,s),mix(z,Z,s)) for s in (lo,hi)]
    paths=[]; glints=[]
    for i in range(-17,18):
        for j in range(-18,19):
            y=cen[0]+dx*(j+(.5 if i%2 else 0))*(1 if chrome else 1.5)
            z=cen[1]+dz*i*(.50 if chrome else .49)
            chain=[]
            def flush():
                if len(chain)>1:
                    paths.append([face(d,a,b,depth) for a,b in chain])
                    if chrome: glints.append([face(d,a,b+.0009,depth+.0022) for a,b in chain])
                chain.clear()
            for (a,b),(u,v) in zip(cell,cell[1:1+len(cell)//2] if chrome else cell[1:5]):
                pair=clip(y+a*dx,z+b*dz,y+u*dx,z+v*dz)
                if pair:
                    if not chain: chain.append(pair[0])
                    chain.append(pair[1])
                else: flush()
            flush()
    lines(name,titanium if chrome else dark,paths,wire,res=1)
    if chrome: lines('Polished diamond facets',titanium,glints,wire*.56,res=1)
def paired(half): return [(-a,b) for a,b in half[::-1]]+half
main=paired([(.268,.796),(.456,.783),(.527,.719),(.331,.441),(.293,.429)])
pts=contour_panel('Radiator core',1,main,black,.007,[.22,.18,.14,.27,.22,.22,.27,.14,.18,.22])
bezel('Sculpted grille frame',1,pts,[(-.006,.009,dark),(-.003,.027,titanium),(0,.036,silver),(.004,.038,alloy),(.019,.028,silver),(.021,.024,seal),(.023,.018,white),(.032,-.001,white)])
lattice('Diamond cells',1,main,.072,.043,.019,.0034,True)
lower=paired([(.396,.351),(.449,.341),(.573,.224)])
pts=contour_panel('Lower duct',1,lower,black,.007,.15)
bezel('Apron rolled edge',1,pts,[(-.004,.009,dark),(0,.021,dark),(.005,.026,white),(.024,.013,white),(.037,-.001,white)])
lattice('Apron cells',1,lower,.068,.034,.018,.0032)
for k in [-1,1]:
    port=[(k*y,z) for y,z in [(.542,.402),(.681,.477),(.838,.498),(.87,.264),(.77,.273)]]
    pts=contour_panel('Flanking vent',1,port,black,.009,[.11,.18,.22,.18,.22])
    bezel('Brake duct chamfer',1,pts,[(-.006,.009,dark),(0,.024,titanium),(.005,.028,white),(.021,.019,white),(.033,-.001,white)])
    lattice('Brake cooling cells',1,port,.061,.034,.018,.003)
    for z in [.364,.425]:
        line('Air vane',titanium,[face(1,k*y,z,.023) for y in steps(32,.641 if z<.4 else .631,.841)],.005)
    line('Bumper blade',alloy,[face(1,k*y,.207+.096*saturate((y-.52)/.36),.01) for y in steps(48,.49,.87)],.007)
grid('Lower lip',dark,[[face(1,y,z,h) for y in steps(96,-.637,.637)] for z,h in [(.212,.009),(.205,.019),(.19,.02),(.18,.009),(.177,-.02)]])
line('Bright spoiler edge',silver,[face(1,y,.212,.016) for y in steps(88,-.578,.578)],.006)

group('07  |  Headlamp optics')
clear=material('Optical polycarbonate',(.078,.09,.105),.28,.14,.44,0,.12)
for k in [-1,1]:
    outline=[(k*y,z) for y,z in [(.506,.774),(.761,.789),(.914,.803),(.864,.627),(.526,.625),(.492,.707)]]
    pts=contour_panel('Headlamp recess',1,outline,dark,.013,[.075,.14,.042,.123,.088,.12])
    bezel('Bi-colour lamp trim',1,pts,[(-.006,.012,titanium),(-.003,.023,alloy),(.001,.024,seal),(.005,.011,seal),(.007,-.001,seal)])
    for i,(y,r) in enumerate([(.606,.026),(.696,.029),(.78,.03)]):
        z=.733+.006*i
        def optic(a,b,h):
            return face(1,k*(y+r*a*cos(b)),z+r*a*sin(b),h)
        for a,b,m in [(1.17,1.43,titanium),(.97,1.17,silver),(.90,.97,ice),(.76,.90,alloy)]:
            grid('Projector retaining ring',m,[[optic(u,v,.042-.022*(u-.79)) for v in steps(40,0,2*pi)] for u in steps(3,a,b)])
        grid('Aspheric projector',lens,[[optic(u,v,.043+.009*(1-u*u)) for v in steps(36,0,2*pi)] for u in steps(8,.001,.78)])
        line('Projector catchlight',ice,[optic(.52,v,.052) for v in steps(12,1.87,2.9)],.0018)
    path=bez([(.535,.682),(.648,.681),(.768,.689),(.802,.697)])+bez([(.802,.697),(.83,.704),(.847,.751),(.859,.779)])
    line('DRL reflector',silver,[face(1,k*y,z,.032) for y,z in path],.014)
    line('LED daylight blade',ice,[face(1,k*y,z,.043) for y,z in path],.008)
    line('Corner amber marker',amber,[face(1,k*mix(.899,.856,t),mix(.785,.697,t),.03) for t in steps(17)],.006)
    line('Upper eyelid',alloy,[face(1,k*y,.765+.026*(y-.5)/.4,.026) for y in steps(40,.551,.892)],.003)
    lines('Lower lens fluting',titanium,[[face(1,k*y,.649,.022),face(1,k*(y+.002),.663,.022)] for y in steps(34,.549,.804)],.0017)
    ctr=Vector((k*.711,.716))
    grid('Lens cover',clear,[[face(1,*ctr.lerp(p,u),.024+.044*(1-u*u)) for p in pts+[pts[0]]] for u in steps(22,.002,1)])
# Bonnet lip and emblem
line('Bonnet hem',gap,[Vector(enddeck(1,t,.977))+Vector((.001,0,.001)) for t in steps(86,-.665,.665)],.002)
for k in [-1,1]:
    line('Bonnet jewel',silver,[Vector(enddeck(1,k*t,.764+.11*(1-t/.088)))+Vector((0,0,.003)) for t in steps(16,0,.088)],.004)

group('08  |  Decklid and rear fascia')
# The rear licence recess is inset into the steel itself, below the continuous garnish.
pts=contour_panel('Rear diffuser',-1,paired([(.548,.375),(.789,.364),(.871,.306),(.841,.219)]),dark,.009,.12)
bezel('Diffuser rim',-1,pts,[(-.01,.011,titanium),(.002,.024,dark),(.007,.021,white),(.021,-.002,white)])
vent=paired([(.360,.320),(.421,.266)])
pts=contour_panel('Diffuser vent',-1,vent,black,.017,.118)
lattice('Rear diffuser mesh',-1,vent,.047,.022,.022,.0024)
for k in [-1,1]:
    for x in [.131,.273,.385]:
        y=k*x
        line('Diffuser rib',titanium,[face(-1,y,z,h) for z,h in [(.266,.016),(.248,.029),(.212,.032),(.207,-.089)]],.008)
    outline=[(k*y,z) for y,z in [(.429,.331),(.724,.33),(.794,.254),(.774,.237),(.524,.24)]]
    pts=contour_panel('Exhaust aperture',-1,outline,black,.024,.22)
    bezel('Cast outlet',-1,pts,[(-.016,.024,titanium),(-.005,.043,silver),(.005,.043,alloy),(.012,.032,titanium),(.014,.014,titanium)])
    line('Outlet divider',titanium,[face(-1,k*y,z,.031) for y,z in [(.594,.314),(.628,.244)]],.004)
    pts=contour_panel('Bumper reflector',-1,[(k*y,z) for y,z in [(.454,.397),(.73,.393),(.783,.376),(.476,.377)]],ruby,.012,.19)
    bezel('Reflector gasket',-1,pts,[(0,.012,seal),(.003,.006,seal),(.005,-.001,seal)])
    line('Reflector prism',red,[face(-1,k*y,.385,.012) for y in steps(18,.49,.741)],.003)
    # Trunk-mounted lamp and wrapped quarter panel lens share a single emissive light pipe.
    outline=[(k*y,z) for y,z in [(.282,.863),(.683,.876),(.912,.894),(.865,.788),(.408,.77)]]
    pts=contour_panel('Smoked tail housing',-1,outline,dark,.013,.079)
    bezel('Tail housing trim',-1,pts,[(-.005,.012,ruby),(.001,.018,dark),(.004,.015,seal),(.007,-.001,seal)])
    outline=[(k*y,z) for y,z in [(.319,.852),(.678,.861),(.908,.883),(.85,.796),(.43,.78)]]
    contour_panel('Garnet lens',-1,outline,ruby,.018,.075)
    path=bez([(.35,.846),(.391,.808),(.423,.797),(.483,.798)])+bez([(.483,.798),(.7,.803),(.784,.806),(.806,.868)])
    line('Rear light guide',red,[face(-1,k*y,z,.025) for y,z in path],.009)
    line('Upper light guide',red,[face(-1,k*y,.845+.021*t,.023) for t in steps(56) for y in [.356+.536*t]],.005)
    line('Reverse lamp bezel',titanium,[face(-1,k*y,.826+.007*t,.021) for t in steps(41) for y in [.419+.332*t]],.008)
    lines('Crystal reversing array',alloy,[[face(-1,k*y,.824+.007*t,.028),face(-1,k*y,.83+.007*t,.028)] for t in steps(34) for y in [.421+.327*t]],.0027)
    lines('Rear markers',ruby,[[face(-1,k*y,.817,.027),face(-1,k*y,.85,.027)] for y in steps(10,.805,.86)],.0034)
    line('Trunk seam',gap,[face(-1,k*y,z,.002) for y,z in bez([(.299,.614),(.492,.614),(.504,.602),(.538,.766)])],.0026)
    line('Lens division',seal,[face(-1,k*y,z,.03) for y,z in [(mix(.538,.578,t),mix(.767,.872,t)) for t in steps(19)]],.004)
    line('Upper deck joint',gap,[face(-1,k*mix(.578,.59,t),mix(.875,enddeck(-1,.665,1)[2],t),.002) for t in steps(15)],.0025)
    line('Rear bumper seam',gap,[sidepoint(x,.645-.028*t,k,.001) for t in steps(29) for x in [-limit+.221*t]],.0023)
    line('Corner bumper seam',gap,[fascia(-1,k*t,mix(.645,.783,ease((1-t)/.103)),.001) for t in steps(39,.897,1)],.0023)
    for y in [.307,.712]:
        line('Reversing sensor',gap,[face(-1,k*y+.011*cos(a),.541+.011*sin(a),.001) for a in steps(24,0,2*pi)],.0016,True)
    line('Front sensor',gap,[face(1,k*.376+.01*cos(a),.401+.01*sin(a),.001) for a in steps(22,0,2*pi)],.0012,True)
    line('Headlamp washer',gap,[face(1,k*y,z,.001) for y,z in fillet([(.7,.609),(.767,.61),(.767,.571),(.7,.57)],.24,5,4)],.00135,True)
line('Boot lower seam',gap,[face(-1,y,.614,.001) for y in steps(40,-.299,.299)],.0026)
line('Trunk garnish',alloy,[face(-1,y,.865+.012*abs(y/.65)**2,.023) for y in steps(90,-.68,.68)],.01)
line('Decklid bright edge',silver,[face(-1,y,.871+.012*abs(y/.65)**2,.024) for y in steps(90,-.68,.68)],.004)
ball('Reversing camera',dark,face(-1,0,.841,.011),(.019,.036,.017))
line('Decklid emblem',alloy,[face(-1,.042*cos(a),.923+.025*sin(a),.003) for a in steps(40,0,2*pi)],.0027,True)
line('Jewel inset',alloy,[face(-1,.029*cos(a),.923+.018*sin(a),.003) for a in [0,pi/2,pi,3*pi/2]],.0027,True)
# Roof glass and fin
def sunroof(u,t,h=.004):
    return roof(u,t)+Vector((0,0,h))
grid('Sliding roof',lens,[[sunroof(u,t) for t in steps(58,-.723,.723)] for u in steps(42,.288,.542)],True)
line('Sunroof seal',dark,[sunroof(u,t) for u,t in fillet([(.288,-.723),(.288,.723),(.542,.723),(.542,-.723)],.026,8,40)],.006,True)
grid('Shark fin aerial',white,[[(-1.023+.079*v+(.219-.184*v)*(.5+.5*cos(a)),.041*(1-.89*v)*sin(a),1.422+.08*v+.018*cos(a)*(1-v)) for a in steps(28,0,2*pi)] for v in steps(13)])
ball('Aerial tip',white,(-.927,0,1.502),(.018,.005,.004))
import sys
from pathlib import Path
