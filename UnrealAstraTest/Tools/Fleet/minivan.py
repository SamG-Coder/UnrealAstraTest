# SPDX-License-Identifier: GPL-2.0-or-later
"""Family minivan, dimensions in metres. +X is the nose."""
import bpy
from math import sin,cos,pi,sqrt,exp,hypot,atan2
from mathutils import Vector
from functools import lru_cache

def finish_mat(name, color, metal=0, rough=.35, coat=0, glow=0, transmission=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    n=m.node_tree
    bs=n.nodes.get('Principled BSDF')
    for key,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),
                      ('Coat Weight',coat),('Coat Roughness',.105),('Emission Color',(*color,1)),
                      ('Emission Strength',glow),('Transmission Weight',transmission)]:
        bs.inputs[key].default_value=value
    if transmission:
        bs.inputs['IOR'].default_value=1.08
    return m
paint=finish_mat('Dusk pearl',(.104,.194,.268),.63,.283,.48)
bright=finish_mat('Polished trim',(.71,.75,.8),.95,.142)
rim=finish_mat('Diamond turned alloy',(.69,.698,.71),.83,.215,.22)
dark=finish_mat('Anthracite alloy',(.09,.1,.115),.69,.285)
black=finish_mat('Piano black',(.006,.007,.009),.24,.19,.28)
rubber=finish_mat('Window seal',(.008,.009,.012),0,.47)
tyre=finish_mat('Touring radial',(.016,.016,.019),.035,.59)
shadow=finish_mat('Gap',(.002,.0025,.003),0,.71)
shadow.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.085
satin=finish_mat('Vent fins',(.009,.01,.011),.25,.34)
satin.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.145
leather=finish_mat('Graphite hide',(.046,.048,.055),0,.56)
cloth=finish_mat('Woven insert',(.083,.082,.086),0,.67)
glass=finish_mat('Solar control glass',(.49,.654,.63),0,.047,.275,transmission=.98)
privacy=finish_mat('Privacy glass',(.036,.043,.049),0,.062,.201,transmission=.954)
optic=finish_mat('Optical glass',(.66,.73,.82),.035,.107,.3,transmission=.94)
reflect=finish_mat('Reflector',(.22,.24,.28),.86,.16,.25)
white=finish_mat('Daylight',(.98,.983,1),.1,.18,.36,2.25)
red=finish_mat('Ruby',(.47,.005,.018),.32,.19,.55,.24)
lit=finish_mat('Stop lamp',(.94,.008,.023),.14,.163,.46,.95)
amber=finish_mat('Amber marker',(.95,.233,.008),.3,.25,.3,.13)

def mesh(name,v,f,m,smooth=True,bevel=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(f))
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    if bevel:
        mod=ob.modifiers.new('Radiused edge','BEVEL')
        mod.width=bevel
        mod.segments=4
        mod.harden_normals=True
        ob.modifiers.new('Surface normals','WEIGHTED_NORMAL')
    return ob

def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def net(name,m,us,vs,fn,flip=False):
    w=len(vs)
    f=[(j,j+w,j+w+1,j+1) for i in range(len(us)-1) for j in range(i*w,(i+1)*w-1)]
    if flip:f=[p[::-1] for p in f]
    return mesh(name,[fn(u,v) for u in us for v in vs],f,m)

def box(name,m,loc,size,r,tilt=0):
    verts=[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ob=mesh(name,verts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,True,r)
    ob.location=loc
    ob.rotation_euler.y=tilt
    return ob

def ball(name,m,c,sz):
    return net(name,m,seq(0,2*pi,32),seq(-pi/2,pi/2,16),lambda a,b:(c[0]+sz[0]*cos(a)*cos(b),c[1]+sz[1]*sin(a)*cos(b),c[2]+sz[2]*sin(b)))

def cord(name,m,points,r,loop=False):
    cu=bpy.data.curves.new(name,'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=r
    cu.bevel_resolution=3
    cu.use_fill_caps=True
    sp=cu.splines.new('POLY')
    sp.points.add(len(points)-1)
    sp.points.foreach_set('co',[i for p in points for i in (*p,1)])
    sp.use_cyclic_u=loop
    ob=bpy.data.objects.new(name,cu)
    cu.materials.append(m)
    bpy.context.collection.objects.link(ob)
    return ob

def lerp(a,b,t):
    return a+(b-a)*t

def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)

def spline(data):
    xs,ys=zip(*data)
    slopes=[(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(len(xs)-1)]
    d=[slopes[0]]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[slopes[-1]]
    @lru_cache(None)
    def at(x):
        if x<=xs[0]:return ys[0]
        for i,b in enumerate(xs[1:]):
            if x<=b:
                delta=b-xs[i]
                t=(x-xs[i])/delta
                return lerp(ys[i],ys[i+1],t*t*(3-2*t))+delta*t*(1-t)*((1-t)*d[i]-t*d[i+1])
        return ys[-1]
    return at

def rounding(pts,f=.25,n=6):
    coords=[]
    for i,p in enumerate(pts):
        a,b=pts[i-1],pts[(i+1)%len(pts)]
        for t in seq(0,1,n):
            coords.append(tuple(x+f*((y-x)*(1-t)**2+(z-x)*t*t) for x,y,z in zip(p,a,b)))
    return coords

def insert(name,m,mapper,pts,depth=.01,r=.003,edge=None,f=.25):
    # Tessellate towards the centre to follow the curves of the panels.
    shape=rounding(pts,f)
    cen=[sum(a)/len(a) for a in zip(*pts)]
    loop=[]
    for p,q in zip(shape,shape[1:]+shape[:1]):
        for t in seq(0,1,int(1+hypot(q[0]-p[0],q[1]-p[1])/.018))[:-1]:
            loop.append(tuple(lerp(a,b,t) for a,b in zip(p,q)))
    net(name,m,loop+loop[:1],seq(0,1,9),lambda p,t:mapper(lerp(p[0],cen[0],t),lerp(p[1],cen[1],t),depth))
    if r:cord(name+' surround',edge or m,[mapper(*p,depth) for p in loop],r,True)

F,R=1.742,-1.49
axles=[F,R]
def radius(x,z):
    return hypot(min(abs(x-F),abs(x-R)),max(z-.375,0))
def floor_z(x):
    d=min(abs(x-F),abs(x-R))
    return .375+sqrt(.435**2-d*d) if d<=.435 else .229+.071*smooth(1.98,2.4,abs(x))
def top(x):
    return 1.257-.028*x-.19*smooth(1.17,2.56,x)
side_profile=spline([(.2,.902),(.236,.952),(.286,.972),(.31,.973),(.316,.968),(.34,.97),(.6,.996),(.881,1.005),(1.055,1.011),(1.084,1.021),(1.10,1.02),(1.23,.987),(1.35,.96)])
def width(x,z):
    # Shoulder spear, recessed door scallops and rolled wheel lips
    d=radius(x,z)
    u=z+.021*x
    m=smooth(.464,.69,d)*smooth(2.29,1.99,abs(x))
    k=(z-.477+.016*x)/.094
    scallop=.021*smooth(-.22,.36,k)*exp(-max(0,k-.36)*1.02)
    y=lerp(.997-.026*(z-.65)**2,side_profile(u)-scallop,m)
    y+=.023*(1-smooth(.446,.52,d))-.008*(1-smooth(.435,.445,d))
    y-=.046*smooth(2.0,2.32,abs(x))
    y-=.034*smooth(top(x)-.141,top(x),z)
    return y
def S(x,z,o=0):return (x,s*(width(x,z)+o),z)

# End cap coordinate p measures distance along bumper from centre to fender.
front_shape=spline([(.22,2.457),(.278,2.536),(.31,2.56),(.335,2.563),(.36,2.536),(.448,2.535),(.56,2.562),(.645,2.554),(.699,2.513),(.786,2.512),(.898,2.473),(.98,2.411)])
rear_shape=spline([(.229,2.49),(.327,2.561),(.47,2.568),(.536,2.547),(.57,2.478),(.9,2.49),(1.13,2.473),(1.33,2.427)])
def end(e,p,z,o=0):
    a=min(1,max(0,(abs(p)-.691)/.465))
    k=a*pi/2
    b=min(abs(p)/.691,1)
    x0=(front_shape if e==1 else rear_shape)(z)
    y0=width(e*2.235,z)
    if e<0:
        # Integrated license recess
        x0-=.067*smooth(.397,.294,abs(p))*smooth(.703,.774,z)*smooth(.956,.904,z)
    X=2.235+(x0-2.235-.063+o)*cos(k)+.063*(1-b*b)
    Y=.691*b+(y0-.691+o)*sin(k)
    return (e*X,(1 if p>=0 else -1)*Y,z)
def N(p,z,o=0):return end(1,p,z,o)
def T(p,z,o=0):return end(-1,p,z,o)
def cap(e,p):
    return top(2.235*e)-(.112 if e>0 else .012)*(1-min(1,abs(p)/1.156)**3)
def base(e,p):
    return lerp(.229,.229+.071*smooth(1.98,2.4,2.235),smooth(.65,1.156,abs(p)))
for e in [-1,1]:
    net('Front fascia' if e>0 else 'Liftgate and bumper',paint,seq(-1.156,1.156,224),seq(0,1,90),
        lambda p,t:end(e,p,lerp(base(e,p),cap(e,p),t)),e<0)
    def lower_panel(p,t):
        a=Vector(end(e,p,base(e,p)-.034,.007))
        b=Vector((e*2.12,a.y*.716,.236))
        return a.lerp(b,t)
    net('Bumper undertray',rubber,seq(-1.156,1.156,122),seq(0,1,9),lower_panel)
    net('Lower valance',rubber,seq(-1.156,1.156,122),[(-.046,.018),(-.028,-.018),(-.004,-.03),(.007,-.034)],lambda p,t:end(e,p,base(e,p)+t[1],t[0]))
xs=seq(-2.235,R-.43501,22)
for i,x in enumerate(axles[::-1]):
    xs.extend(x-.435*cos(a) for a in seq(0,pi,96))
    xs.extend(seq(x+.43501,2.235 if i else F-.43501,20 if i else 146))
for s in [-1,1]:
    net('Stamped bodyside',paint,xs,seq(0,1,85),lambda x,t:S(x,lerp(floor_z(x),top(x),t)),s>0)
    for x0 in axles:
        arch=[(x0-.435,.23)]+[(x0-.435*cos(a),.375+.435*sin(a)) for a in seq(0,pi,96)]+[(x0+.435,.23)]
        net('Painted arch return',paint,arch,[0,.009,.028],lambda p,o:S(*p,-o))
        net('Wheelhouse liner',shadow,arch,[.023,.38],lambda p,o:S(*p,-o))
        net('Inner tub',rubber,arch,[0,1],lambda p,t:(lerp(p[0],x0,t),s*.645,lerp(p[1],.35,t)))
    box('Rocker cap',rubber,(.126,s*.895,.231),(2.355,.115,.055),.019)
box('Undertray',shadow,(0,0,.253),(4.49,1.39,.095),.06)
box('Cabin floor',leather,(-.5,0,.375),(3.45,1.81,.095),.03)

# Greenhouse perimeter and curved bonnet
def xf(t):return 1.286-.935*t+.138*t*(1-t)-.12*t**7
def xr(t):return -2.235+.157*t+.09*t**8
def cabin(x,t,o=0):
    z=lerp(top(x),1.812-.042*(x+.66)**2,t)
    y=lerp(width(x,top(x)),.793,t)+.025*sin(t*pi)-.036*t**12
    return (x,s*(y+o),z)
def window(e,q,t,o=0):
    x=(xf if e>0 else xr)(t)
    _,y,z=cabin(x,t)
    if e<0:
        X,Y,Z=T(1.156*q,cap(-1,1.156*q))
        return (x+(X+2.235)*(1-t)-.12*(1-q**4)*t-.038*sin(pi*t)*(1-q*q)-o,
                lerp(Y,q*abs(y),t),z+(Z-top(-2.235))*(1-t)+.041*t*(1-q*q))
    return (x+(.134-.04*t)*(1-q*q)+.047*sin(t*pi)*(1-q*q)+o,
            abs(y)*q,z+(.053-.008*t)*(1-q**2)+o*.94)
def hood(a,q,o=0):
    A=Vector(window(1,q,0))
    B=Vector(N(q*1.156,cap(1,q*1.156)))
    p=A.lerp(B,a)
    x=lerp(xf(0),2.235,a)
    ridge=abs(q)-.54-.105*(1-a)
    p.z+=.029*a**4*(1-a**6)*(1-q**6)+top(x)-lerp(top(xf(0)),top(2.235),a)+(.061*(1-q*q)+.021*exp(-ridge**2/.007)+.009*exp(-((abs(q)-.24)/.035)**2))*sin(pi*a)
    p.y+=q*(width(x,top(x))-lerp(width(xf(0),top(xf(0))),width(2.235,top(2.235)),a))
    p.z+=o
    return p
s=1
net('Sculpted hood',paint,seq(0,1,77),seq(-1,1,145),hood)
def roof(a,q,o=0):
    p=Vector(window(-1,q,1)).lerp(Vector(window(1,q,1)),a)
    p.z+=.042*(xf(1)-xr(1))**2*a*(1-a)+.023*(1-q**6)+o
    return p
net('Canopy',paint,seq(0,1,96),seq(-1,1,80),roof)
for e in [-1,1]:
    v=.897 if e>0 else .929
    net('Laminated windscreen' if e>0 else 'Rear screen',glass if e>0 else privacy,seq(-v,v,90),seq(.036,.94,45),lambda q,t:window(e,q,t),e<0)
    for a,b,m in [(0,.036,black),(.94,.964,black),(.964,1,paint)]:
        net('Glass header',m,seq(-v,v,80),seq(a,b,4),lambda q,t:window(e,q,t),e<0)
    for s in [-1,1]:
        for a,b,m in [(v,v+.019,black),(v+.019,1,paint)]:
            net('Pillar',m,seq(a,b,10),seq(0,1,42),lambda q,t:window(e,s*q,t),e*s<0)
        cord('Screen edging',rubber,[window(e,s*v,t,.002) for t in seq(.025,.958,42)],.006)
for s in [-1,1]:
    cord('Bonnet shutline',shadow,[hood(a,s*(.81+.028*a),.001) for a in seq(0,1,70)],.003)
    def A(t):return xr(t)
    def B(t):return -1.003+.063*t
    def C(t):return .167-.047*t
    def D(t):return xf(t)
    for left,right,lw,rw,m in [(A,B,.203,.049,privacy),(B,C,.052,.059,privacy),(C,D,.061,.048,glass)]:
        def leftwin(t):
            return left(t)+lw+(.095*(1-sqrt(max(0,1-((max(0,.266-t))/.212)**2)))+.109*(1-sqrt(max(0,1-((max(0,t-.673))/.235)**2))) if left==A else 0)
        def rightwin(t):
            return right(t)-rw-(.135*(1-sqrt(max(0,1-(max(0,.264-t)/.21)**2))) if right==D else 0)
        def patch(n,mat,l,r,low,high,depth=0):
            net(n,mat,seq(0,1,34),seq(low,high,61),lambda a,t:cabin(lerp(l(t),r(t),a),t,depth),s>0)
        patch('Lower belt',paint,left,right,0,.054)
        patch('Roof cant rail',paint,left,right,.908,1)
        patch('Door glass',m,leftwin,rightwin,.054,.908)
        patch('Pillar',paint if left==A else black,left,leftwin,.054,.908)
        patch('Pillar',paint if right==D else black,rightwin,right,.054,.908)
        path=[cabin(leftwin(t),t,.004) for t in seq(.054,.908,54)]
        path+=[cabin(x,.908,.004) for x in seq(leftwin(.908),rightwin(.908),36)]
        path+=[cabin(rightwin(t),t,.004) for t in seq(.908,.054,54)]
        path+=[cabin(x,.054,.004) for x in seq(rightwin(.054),leftwin(.054),36)]
        cord('Window gasket',black,path,.014,True)
        for t in [.054,.915]:
            cord('Daylight chrome',bright,[cabin(x,t,.016) for x in seq(leftwin(t) if left==A else left(t),rightwin(t) if right==D else right(t),40)],.007)
        if left==A:cord('Quarter glass chrome',bright,[cabin(leftwin(t),t,.016) for t in seq(.054,.915,50)],.007)
    for f in [B,C]:
        cord('Door cut',shadow,[cabin(f(t),t,.003) for t in seq(0,1,42)],.003)
    cord('Quarterlight divider',black,[cabin(.984-.069*t,t,.008) for t in seq(.06,.31,17)],.018)
    def cutline(points):
        path=[]
        for a,b in zip(points,points[1:]):
            path.extend(S(lerp(a[0],b[0],t),lerp(a[1],b[1],t),.001) for t in seq(0,1,32))
        cord('Door shutline',shadow,path,.0032)
    cutline([(-1.003,top(-1.003)),(-1.016,1.051),(-.993,.922),(-.88,.431),(-.844,.361),(-.79,.333),(.92,.333),(1.076,.341),(1.182,.871),(1.186,1.025),(1.153,top(1.153))])
    cutline([(.167,top(.167)),(.181,.93),(.168,.334)])
    for m,r,o in [(rubber,.009,-.002),(dark,.002,.006)]:
        cord('Sliding track',m,[S(x,1.069-.021*x,o) for x in seq(-2.104,-1.014,84)],r)
    for x in [-.015,.354]:
        h=1.067-.021*x
        ball('Finger pocket',dark,S(x,h,.003),(.081,.01,.05))
        box('Pull handle',paint,S(x,h,.036),(.239,.048,.04),.021)
        box('Handle brightwork',bright,S(x,h-.009,.06),(.192,.009,.009),.004)
        for dx in [-.084,.084]:ball('Mount',paint,S(x+dx,h,.017),(.029,.029,.018))
    cord('Roof channel',rubber,[roof(a,s*.861,.002) for a in seq(0,1,93)],.007)
    for m,h,r in [(rubber,.017,.017),(bright,.026,.012)]:
        cord('Longitudinal rail',m,[roof(a,s*.82,h*(1-(2*a-1)**8)) for a in seq(.022,.976,80)],r)
    # Mirrors
    cord('Mirror foot',rubber,[(.95,s*.94,1.172),(.962,s*1.043,1.293),(.956,s*1.101,1.319)],.044)
    box('Mirror lower',black,(.955,s*1.119,1.321),(.154,.231,.082),.04)
    box('Mirror shell',paint,(.958,s*1.119,1.369),(.153,.236,.136),.054)
    box('Mirror seal',rubber,(.893,s*1.119,1.355),(.033,.218,.146),.016)
    box('Mirror glass',reflect,(.874,s*1.119,1.356),(.008,.187,.117),.004)
    cord('Repeater',bright,[(1.035,s*1.113,1.345),(1.032,s*1.196,1.345),(1.012,s*1.224,1.345),(.963,s*1.238,1.345)],.007)
    # Cabin trim
    for x in [.614,-.323,-1.272]:
        box('Seat cushion',leather,(x,s*.47,.633),(.497,.481,.167),.078)
        box('Seatback',leather,(x-.213,s*.47,.944),(.194,.494,.632),.087,-.142)
        box('Seat inset',cloth,(x-.117,s*.47,.983),(.036,.318,.437),.017,-.142)
        box('Head restraint',leather,(x-.271,s*.47,1.343),(.194,.32,.252),.078,-.088)
        for y in [.389,.549]:cord('Post',bright,[(x-.269,s*y,1.164),(x-.269,s*y,1.314)],.012)
    box('Inner door card',leather,(-.449,s*.866,.982),(3.25,.134,.384),.052)
box('Centre jump seat',leather,(-1.488,0,.933),(.19,.495,.609),.075,-.142)
box('Centre headrest',leather,(-1.544,0,1.266),(.17,.26,.21),.076)
box('Dashboard',leather,(1.227,0,1.062),(.507,1.833,.278),.111)
box('Console',rubber,(.783,0,.717),(.899,.36,.349),.054)
cord('Steering rim',rubber,[(.888+.063*sin(a),.473+.184*cos(a),1.143+.174*sin(a)) for a in seq(0,2*pi,60)],.019,True)
box('Airbag',leather,(.893,.473,1.14),(.09,.201,.118),.041)
box('Interior mirror',black,(.618,0,1.638),(.065,.262,.082),.027)
for i in [-1,1]:
    cord('Wiper blade',rubber,[window(1,q,.051+i*.014+.039*q*q,.008) for q in seq(.43*i-.396,.43*i+.396,48)],.009)
    cord('Wiper arm',black,[window(1,.43*i+.31,.034,.015),window(1,.43*i,.052+i*.014,.015)],.009)
cord('Tail wiper',rubber,[window(-1,q,.17+.019*cos(5*q),.016) for q in seq(-.062,.625,48)],.014)
ball('Wiper spindle',black,window(-1,0,.17,.022),(.027,.034,.034))
net('Rear spoiler',paint,seq(-1,1,72),seq(0,1,20),lambda q,a:Vector(window(-1,q,1))+Vector((-.136*a*(1-q**8),0,.022*sin(a*pi)-.014*a)))
cord('Spoiler lip',paint,[Vector(window(-1,q,1))+Vector((-.136*(1-q**8),0,-.014)) for q in seq(-1,1,80)],.021)
cord('Third stop',red,[Vector(window(-1,q,1))+Vector((-.156,0,-.021)) for q in seq(-.222,.222,30)],.009)
ball('Antenna',paint,(-1.75,0,1.864),(.108,.044,.036))
box('Fin',paint,(-1.785,0,1.898),(.09,.033,.082),.016,-.4)

# Two-tone, five split-spoke alloys. Profiles are radial distance and axial offset.
angles=seq(0,2*pi,128)
for x in axles:
    for s in [-1,1]:
        def W(a,r,d):
            return (x+r*sin(a),s*(.858+d),.375+r*cos(a))
        def turn(n,m,profile):
            net(n,m,angles,profile,lambda a,p:W(a,*p),s>0)
        profile=[(.258,-.103),(.267,-.115),(.309,-.122),(.34,-.119),(.356,-.111),(.37,-.098),(.375,-.084)]
        for d in [-.066,-.023,.023,.066]:
            profile.extend([(.375,d-.005),(.369,d-.004),(.369,d+.004),(.375,d+.005)])
        profile.extend((r,-d) for r,d in profile[:7][::-1])
        turn('All season tyre',tyre,profile)
        for rad in [.282,.339,.343]:
            turn('Sidewall embossing',tyre,[(rad-.0007,.12),(rad,.123),(rad+.0007,.12)])
        for r in [.271,.278,.349,.352]:
            turn('Moulded line',tyre,[(r-.001,.117),(r,.12),(r+.001,.117)])
        # shoulder blocks
        vv,ff=[],[]
        for i in range(92):
            for d0,d1 in [(-.101,-.072),(-.06,-.03),(-.016,.016),(.03,.06),(.072,.101)]:
                j=len(vv)
                for d in [d0,d1]:
                    for a in [0,.055]:
                        for r in [.367,.375]:
                            vv.append(W(i*2*pi/92+a+abs(d)*.72,r-max(0,abs(d)-.081)*.31,d))
                ff.extend(tuple(j+h for h in face) for face in [(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)])
        mesh('Tread blocks',vv,ff,tyre,False)
        turn('Barrel',dark,[(.268,.102),(.267,-.112),(.221,-.112),(.234,.093)])
        turn('Rim flange',rim,[(.239,.089),(.247,.105),(.258,.114),(.264,.113),(.267,.108),(.267,.098)])
        turn('Inboard',shadow,[(.24,-.07),(.001,-.07)])
        turn('Disc',reflect,[(.19,.031),(.19,.044),(.044,.044)])
        for rad in [.159,.17,.181]:
            turn('Rotor scoring',dark,[(rad,.045),(rad+.0009,.045)])
        turn('Hat',dark,[(.102,.043),(.084,.065),(.03,.068)])
        box('Caliper',dark,(x+.148,s*.915,.38),(.072,.066,.155),.017)
        turn('Centre',rim,[(.078,.046),(.073,.093),(.058,.103),(.031,.103),(.03,.11),(.001,.11)])
        for a in seq(0,2*pi,5)[:-1]:
            for side in [-1,1]:
                def spoke(r,t,d):
                    return W(a+side*(.085+(r-.057)*1.386+t/r),r,d+.017*sin((r-.05)*14))
                rs=[.052,.092,.159,.224,.256]
                widths=[.025,.021,.021,.025,.037]
                for name,m,w,d in [('Spoke return',dark,1,.084),('Machined spoke',rim,.752,.102)]:
                    v=[spoke(r,w*widths[i]*t,h) for i,r in enumerate(rs) for t,h in [(-1,d-.029),(1,d-.029),(1,d),(-1,d)]]
                    f=[(i+j,i+(j+1)%4,i+(j+1)%4+4,i+j+4) for i in range(0,16,4) for j in range(4)]
                    mesh(name,v,f if s*side>0 else [p[::-1] for p in f],m,True,.003)
            ball('Lug seat',dark,W(a,.047,.108),(.011,.005,.011))
            ball('Bolt',bright,W(a,.047,.11),(.007,.007,.007))
        turn('Hub medallion',bright,[(.029,.11),(.027,.113),(.025,.113),(.024,.11)])
        turn('Hub insert',dark,[(.024,.11),(.022,.112),(0,.112)])

# Polished grille vanes and dark radiator matrix
for z,w in [(.702,.463),(.758,.514),(.821,.56),(.87,.574)]:
    cord('Radiator slat',satin,[N(q,z+.012*(q/w)**4,.017) for q in seq(-w,w,70)],.005)
for q in seq(-.555,.555,35):
    bottom=.692+max(0,abs(q)-.44)*1.41
    cord('Radiator cross bar',satin,[N(q,z,.015) for z in seq(bottom,.882,21)],.002)
insert('Upper grille',shadow,N,[(-.645,.917),(-.466,.677),(.466,.677),(.645,.917),(.295,.888),(-.295,.888)],.011,.009,bright,.204)
insert('Intake',shadow,N,[(-.661,.332),(-.529,.505),(.529,.505),(.661,.332)],.012,.008,rubber,.251)
for z,w in [(.716,.49),(.776,.529),(.841,.59)]:
    cord('Grille blade',bright,[N(q,z+.022*(q/w)**4,.022) for q in seq(-w,w,80)],.009)
for z,w in [(.339,.632),(.364,.611),(.389,.59),(.414,.571),(.439,.552),(.464,.539),(.489,.51)]:
    cord('Louvre',satin,[N(q,z,.019) for q in seq(-w,w,48)],.005)
for q in seq(-.59,.59,31):
    cord('Intake rib',rubber,[N(q,z,.017) for z in seq(.34,.493-max(0,abs(q)-.51)*1.38,11)],.003)
for s in [-1,1]:
    def front(q,z,o):
        if q<=1.156:return N(q*s,z,o)
        return S(2.235-(q-1.156),z,o)
    def tail(q,z,o):
        if q<=1.156:return T(q*s,z,o)
        return S(-2.235+q-1.156,z,o)
    def strip(name,m,fn,pts,r,d):
        path=[]
        for a,b in zip(pts,pts[1:]):
            for t in seq(0,1,10):
                path.append(fn(lerp(a[0],b[0],t),lerp(a[1],b[1],t),d))
        cord(name,m,path,r)
    lamp=[(.505,.72),(.624,.912),(.953,.969),(1.291,.995),(1.034,.798),(.828,.766)]
    insert('Headlamp well',black,front,lamp,.007,.008,rubber,.176)
    insert('Reflector',reflect,front,[(.572,.766),(.64,.886),(1.156,.966),(.959,.816)],.012,.004,bright)
    insert('Corner vent',rubber,front,[(.692,.48),(.933,.556),(.89,.373),(.746,.37)],.012,.009,dark)
    for p,z,rad in [(.817,.868,.055),(.675,.836,.038),(.814,.438,.038)]:
        for mat,o,r in [(bright,.014,1.1),(black,.018,1),(reflect,.022,.78),(optic,.026,.63)]:
            ball('Projector',mat,front(p,z,o),(.009,rad*r,rad*r))
        ring=[front(p+rad*cos(a),z+rad*sin(a),.029) for a in angles]
        cord('Optical ring',bright,ring,.003,True)
    strip('Signature LED',white,front,[(.54,.741),(.65,.775),(.83,.791),(.893,.81),(.989,.84),(1.106,.948)],.009,.023)
    for z in [.407,.462]:strip('Fin',dark,front,[(.747,z),(.867,z+.006)],.004,.027)
    for x,m in [(F,amber),(R,red)]:
        b=1 if x>0 else -1
        path=[S(x+b*.457*cos(t),.375+.457*sin(t),-.006) for t in seq(.33,.02,24)]
        cord('Marker bezel',rubber,path,.014)
        cord('Marker',m,[(a,c+s*.006,h) for a,c,h in path],.013)
    # Tailgate cut wraps around to the bumper shelf
    strip('Liftgate seam',shadow,tail,[(.82,1.306),(.827,1.123),(.839,.65),(.822,.6),(.757,.579),(0,.579)],.004,.004)
    tailpts=[(.376,1.147),(.504,1.221),(.827,1.239),(1.334,1.229),(1.218,1.084),(.895,1.06),(.555,1.081)]
    insert('Rear lamp housing',black,tail,tailpts,.009,.006,rubber,.225)
    insert('Ruby lens',red,tail,[(.397,1.148),(.54,1.204),(1.278,1.192),(1.195,1.096),(.564,1.094)],.015,.003,red,.186)
    strip('Light pipe',lit,tail,[(.438,1.151),(.791,1.151),(.87,1.11),(1.126,1.121),(1.19,1.168)],.011,.023)
    strip('Reverse',bright,tail,[(.517,1.111),(.764,1.1)],.008,.022)
    strip('Clear lens',reflect,tail,[(.55,1.217),(.899,1.223),(1.225,1.206)],.008,.02)
    strip('Hatch break',rubber,tail,[(.812,1.24),(.824,1.062)],.004,.027)
    insert('Reflector bezel',rubber,tail,[(.471,.319),(.894,.353),(.847,.287),(.532,.271)],.005,.005,black)
    strip('Reflector',red,tail,[(.546,.301),(.835,.322)],.011,.012)
    for fn,h in [(tail,.486),(front,.601)]:
        for p in [.36,.89]:
            cord('Park sonar',dark,[fn(p+.009*cos(a),h+.009*sin(a),.002) for a in angles],.001,True)
insert('Hatch applique',black,T,[(-.516,1.242),(.516,1.242),(.385,1.14),(-.385,1.14)],.005,.003,black,.058)
strip('Latch',bright,T,[(-.117,1.007),(.117,1.007)],.006,.004)
strip('Lower garnish',bright,T,[(-.51,.313),(.51,.313)],.011,.019)
insert('Lower valance',rubber,T,[(-.57,.23),(.57,.23),(.482,.307),(-.482,.307)],.013,.006,rubber)
for x in [-1.412]:
    cord('Fuel flap',rubber,[(x+.081*cos(a),-width(x+.081*cos(a),.953+.104*sin(a))-.001,.953+.104*sin(a)) for a in angles],.002,True)

import sys
from pathlib import Path
