# SPDX-License-Identifier: GPL-2.0-or-later
"""Graphite three-row SUV. Distances in metres. X forward, Z up."""
import math
from math import sin,cos,pi,sqrt,exp
import bpy


def mat(name,c,m=0,r=.4,light=0,glass=0):
    a=bpy.data.materials.new(name)
    if not a.node_tree: a.use_nodes=True
    a.diffuse_color=(*c,1)
    bs=a.node_tree.nodes.get("Principled BSDF").inputs
    bs['Base Color'].default_value=(*c,1)
    bs['Roughness'].default_value=r
    bs['Metallic'].default_value=m
    if light:
        bs['Emission Color'].default_value=(*c,1)
        bs['Emission Strength'].default_value=light
    if glass:
        nodes=a.node_tree.nodes
        links=a.node_tree.links
        clear=nodes.new('ShaderNodeBsdfTransparent')
        clear.inputs[0].default_value=(.94,.97,1,1)
        mixnode=nodes.new('ShaderNodeMixShader')
        mixnode.inputs[0].default_value=glass
        links.new(nodes.get('Principled BSDF').outputs[0],mixnode.inputs[1])
        links.new(clear.outputs[0],mixnode.inputs[2])
        links.new(mixnode.outputs[0],nodes.get('Material Output').inputs[0])
        clear.location=(-60,-420)
        mixnode.location=(290,50)
        nodes.get('Material Output').location=(545,50)
    return a
paint=mat("Petrol mica",(.037,.081,.128),.78,.209)
for name,v in [('Coat Weight',.68),('Coat Roughness',.115)]:
    paint.node_tree.nodes.get("Principled BSDF").inputs[name].default_value=v
piano=mat("Piano black",(.012,.014,.017),.38,.19)
seal=mat("Rubber",(.009,.011,.014),.05,.52)
gap=mat("Panel gap",(.002,.003,.005),0,.78)
trim=mat("Textured graphite",(.035,.039,.043),.16,.46)
silver=mat("Cut aluminium",(.57,.59,.62),.88,.205)
dark=mat("Gunmetal",(.115,.134,.15),.8,.28)
chrome=mat("Brightwork",(.74,.785,.81),.96,.13)
disc=mat("Rotor",(.22,.215,.20),.74,.36)
tyre=mat("Tire",(.021,.023,.026),.01,.59)
glass=mat("Solar glass",(.046,.057,.062),.51,.064,glass=.56)
backglass=mat("Privacy tint",(.013,.019,.022),.49,.07,glass=.27)
lens=mat("Lamp crystal",(.05,.066,.07),.85,.062,glass=.72)
ice=mat("Projector",(.38,.58,.77),.53,.11)
drl=mat("Running light",(.82,.95,1),.08,.15,3)
amber=mat("Indicator",(1,.23,.018),.33,.18,.23)
red=mat("Garnet lens",(.34,.008,.012),.29,.17)
tail=mat("Rear LED",(1,.018,.01),.19,.25,.76)
hide=mat("Leather",(.052,.045,.04),0,.54)
thread=mat("Piping",(.17,.152,.132),.15,.41)
S=(-1,1)
def obj(n,d):
    ob=bpy.data.objects.new(n,d)
    bpy.context.collection.objects.link(ob)
    return ob
def mesh(n,V,F,m,s=True,b=0):
    d=bpy.data.meshes.new(n)
    d.from_pydata(V,[],F)
    d.update()
    o=obj(n,d)
    d.materials.append(m)
    if s:
        d.polygons.foreach_set("use_smooth",[True]*len(F))
    if b:
        mod=o.modifiers.new('Edge radius','BEVEL')
        mod.width=b
        mod.segments=3
        mod.harden_normals=True
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def grid(n,m,A,B,f,rev=False):
    V=[f(a,b) for a in A for b in B]
    l=len(B)
    F=[(k,k+l,k+l+1,k+1)[::(-1 if rev else 1)] for i in range(len(A)-1) for j in range(l-1) for k in [i*l+j]]
    return mesh(n,V,F,m)
def surf(n,m,f,i=32,j=8,rev=False):
    return grid(n,m,seq(0,1,i),seq(0,1,j),f,rev)
def line(n,m,P,r,closed=False):
    d=bpy.data.curves.new(n,'CURVE')
    d.dimensions='3D'
    d.bevel_depth=r
    d.bevel_resolution=2
    d.use_fill_caps=True
    sp=d.splines.new("POLY")
    sp.points.add(len(P)-1)
    sp.points.foreach_set('co',[a for p in P for a in (*p,1)])
    sp.use_cyclic_u=closed
    d.materials.append(m)
    return obj(n,d)
def path(n,m,f,r,N=48):
    return line(n,m,[f(t) for t in seq(0,1,N)],r)
def cube(n,m,p,d,b=.01,rot=(0,0,0)):
    V=[(i*d[0]/2,j*d[1]/2,k*d[2]/2) for k in S for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=mesh(n,V,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m,False,b)
    o.location=p
    o.rotation_euler=rot
    return o
def ell(n,m,p,d):
    return grid(n,m,seq(0,2*pi,36),seq(-pi/2,pi/2,18),lambda a,b:(p[0]+d[0]*cos(a)*cos(b),p[1]+d[1]*sin(a)*cos(b),p[2]+d[2]*sin(b)))
def mix(a,b,t):return a+(b-a)*t
def interp(P,t):
    for (x,y),(a,b) in zip(P,P[1:]):
        if t<=a:return mix(y,b,max(0,(t-x)/(a-x)))
    return P[-1][1]
def spow(x,p):return math.copysign(abs(x)**p,x)
def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def skirt(x):return .298+.022*smooth((abs(x)-1.94)/.28)
def H(x):return 1.252-.067*smooth((x-.87)/1.53)-.017*smooth((-x-1.85)/.46)
def Y(x,z):
    band=smooth((1.05-abs(x))/.35)
    chine=.526+.025*x+.075*band
    return (1.001-.073*((z-.91)/.66)**2-.036*smooth((z-1.10)/.15)
            -.016*smooth((abs(x)-2)/.25)+.016*exp(-((z-1.14)/.041)**2)
            -.043*smooth((z-chine)/.069)*smooth((1.06-z)/.30)*band
            +.021*exp(-((z-chine)/.044)**2)*band
            +.043*exp(-((abs(x)-1.49)/.55)**4))
def side(x,z,d=0):return (x,s*(Y(x,z)+d),z)
def nose(e,u,z):
    return e*(2.25+(1-abs(u)**9)**.61*(.211-.038*u*u-.05*((z-.65)/.65)**2)-.014*(1-abs(u)**2)*smooth((z-1.01)/.15))
def end(e,u,z,d=0):
    return (nose(e,u,z)+e*d*(1-.85*abs(u)**7),u*Y(e*2.25,z),z)
def lid(x,u):
    a=abs(u)
    edge=Y(x,H(x))
    z=H(x)+.051*(1-u*u)**.59
    z+=smooth((x-.41)/.52)*(.025*exp(-((a-.796)/.11)**2)+.018*exp(-((a-.525)/.063)**2)-.010*exp(-((a-.654)/.062)**2))
    return (x+(nose(1,u,z)-2.25)*spow(x/2.25,5),u*mix(edge,Y(x,z),abs(x/2.25)**12),z)
# Keep the center open so the cabin floor and seats remain visible through glass.
for a,b in [(-2.25,-2.163),(.731,2.25)]:
    grid('Bonnet and deck',paint,seq(a,b,64),seq(-1,1,124),lid)
for s in S:
    grid('Shoulder',paint,seq(-2.163,.731,90),seq(.87*s,s,24),lid,s<0)
for e in S:
    grid('Fascia',paint,seq(-1,1,144),seq(0,1,46),lambda u,t:end(e,u,mix(skirt(2.25),lid(e*2.25,u)[2],t)),e<0)
for s in S:
    path('Shut line',gap,lambda t:lid(.86+1.39*t,s*(.805-.132*t)),.003)
def arc(x,w=.457,h=.526):
    u=abs(abs(x)-1.49)/w
    return .411+h*(max(0,1-u**3.1))**(1/3.1) if u<=1 else skirt(x)
# Continuous side skins above wheel openings.
for s in S:
    for i,(lo,hi) in enumerate([(-2.25,-1.947),(-1.947,-1.033),(-1.033,1.033),(1.033,1.947),(1.947,2.25)]):
        A=seq(lo,hi,int((hi-lo)*62))
        if i in (1,3):
            A=[(lo+hi)/2+.457*spow(sin(q),.66) for q in seq(-pi/2,pi/2,106)]
        grid("Flank",paint,A,seq(0,1,50),lambda x,t:side(x,mix(arc(x) if i in (1,3) else skirt(x),H(x),t)),s>0)
        if i%2==0:
            grid("Sill cladding",trim,A,seq(0,1,12),lambda x,t:side(x,skirt(x)+.153*t,.018+.008*sin(pi*t)),s>0)
            grid("Lower roll",trim,A,seq(0,1,10),lambda x,t:(x,s*(Y(x,skirt(x))+.018-.221*t),skirt(x)-.047*sin(t*pi/2)),s<0)
    for e in S:
        xc=e*1.49
        def arch(a,k,d=0):
            t=min(pi,max(0,a))
            x=xc+(.457+.082*k)*spow(cos(t),.65)
            z=.411+(.526+.092*k)*spow(sin(t),.65)-.105*abs(t-a)
            return side(x,z,.034+.012*sin(pi*k)-.032*k**5+d)
        A=[-1,-.52,-.2]+seq(0,pi,104)+[pi+.2,pi+.52,pi+1]
        grid("Fender flare",trim,A,seq(0,1,12),lambda a,k:arch(a,k),s<0)
        grid("Wheelhouse liner",seal,A,seq(0,1,5),lambda a,t:arch(a,0,-.424*t),s>0)
        grid("Wheelhouse backing",seal,A,seq(0,1,5),lambda a,t:tuple(mix(v,w,t) for v,w in zip(arch(a,0,-.422),(xc,.563*s,.434))),s<0)
        line("Arch reveal",gap,[arch(a,1,.002) for a in A],.004)
        line("Flare bevel",seal,[arch(a,.68,.0005) for a in A],.0015)
        if e>0:
            path('Marker',amber,lambda t:arch(.365+.241*t,.48,.002),.009)
    surf('Sill blade',dark,lambda q,t:side(mix(-.934+.139*t,.934-.134*t,q),.358+.056*t,.03+.004*t),56,4,s>0)
    path("Lower door gap",gap,lambda t:side(-.311,.304+.162*t,.019+.008*sin(pi*t)),.0038)
    path('Sill spear',dark,lambda t:side(-.984+1.968*t,.424+.01*t,.027),.011)
    for X,D in [(.87,.044),(-.265,-.046),(-1.435,.49)]:
        path('Door gap',gap,lambda t:side(X+D*(smooth((t-.30)/.59) if D>.2 else t),mix(H(X),.461,t),.001),.0038)
    for x in [-1.245,-.096]:
        y=Y(x,1.118)
        ell("Handle pocket",piano,(x,s*(y-.004),1.118),(.071,.019,.047))
        cube('Flush grip',piano,(x,s*(y+.018),1.121),(.188,.04,.036),.016)
        cube('Grip highlight',dark,(x,s*(y+.038),1.125),(.151,.005,.009),.002)
    if s>0:
        path("Fuel door",gap,lambda t:side(-1.795+.105*spow(cos(2*pi*t),.43),1.086+.082*spow(sin(2*pi*t),.43),.001),.003,72)
for x in [-1.49,1.49]:
    cube("Subframe",seal,(x,0,.321),(.46,1.42,.142),.048)
    line("Axle",dark,[(x,-.875,.435),(x,.875,.435)],.057)
    ell("Differential",trim,(x,0,.351),(.191,.212,.16))
cube("Floorpan",seal,(0,0,.32),(4.59,1.28,.122),.055)
cube("Cabin tub",trim,(0,0,.375),(2.054,1.82,.20),.056)
# Daylight opening, wraparound windshield and blacked-out pillars.
def W(t):return .946-.171*t+.023*sin(t*pi)
def Z(t):return 1.245+.537*t
def X(e,t):return (.777-.61*t+.024*sin(t*pi)) if e>0 else (-2.202+.211*t-.029*sin(t*pi))
def sideglass(q,t,d=0):
    x=mix(X(-1,t),X(1,t),q)
    return (x,s*(W(t)+.021*sin(pi*q)+d),Z(t)+.027*sin(pi*q)*t)
def windshield(e,u,t,d=0):
    return (X(e,t)+e*(.141-.054*t)*max(0,1-u*u)**.54+e*d,u*W(t),Z(t)+(.046+.006*t)*(1-u*u)**.61)
for e in S:
    grid('Windshield' if e==1 else 'Tailgate glazing',glass if e==1 else backglass,seq(-1,1,96),seq(0,1,28),lambda u,t:windshield(e,u,t),e<0)
    for u0,u1,t0,t1 in [(-1,-.965,0,1),(.965,1,0,1),(-1,1,0,.084),(-1,1,.935,1)]:
        grid("Ceramic frit",piano,seq(u0,u1,64),seq(t0,t1,12),lambda u,t:windshield(e,u,t,.003),e<0)
    for t in [0,1]:
        path('Glass seal',seal,lambda q:windshield(e,q*2-1,t,.004),.012,90)
for s in S:
    for a,b,m in [(0,.071,paint),(.071,.274,backglass),(.274,.309,piano),(.309,.64,backglass),(.64,.692,piano),(.692,.97,glass),(.97,1,paint)]:
        def G(q,t,d=0):
            return sideglass(q+.087*sin(pi*q)*t,t,d)
        grid("Side glazing" if m in [glass,backglass] else "Pillar",m,seq(a,b,20),seq(0,1,26),lambda q,t:G(q,t,.006 if m in [paint,piano] else 0),s>0)
        path("Moulding",seal,lambda t:G(a,t,.006),.009)
    for t0,t1 in [(0,.04),(.94,1)]:
        grid('Upper frame',piano,seq(0,1,80),seq(t0,t1,4),lambda q,t:sideglass(q,t,.005),s>0)
    surf('Swept quarter post',paint,lambda q,t:sideglass(.213+.092*q+.074*t+.021*sin(t*pi),t,.012),8,24,s>0)
    path("Quarter trim",silver,lambda t:sideglass(.302+.071*t+.022*sin(pi*t),.038+.88*t,.015),.006)
    path("Belt trim",dark,lambda q:sideglass(q,.036,.009),.008)
    path("Roof gutter",paint,lambda q:sideglass(q,1),.024)
    for e in S:
        path('Post',paint,lambda t:windshield(e,s,t),.037 if e>0 else .053)
for x in [.1,-.68]:
    path('Wiper blade',seal,lambda t:windshield(1,x+.68*t,.102+.036*t,.016),.009)
    path('Wiper arm',piano,lambda t:windshield(1,x+.35*t,.045+.074*t,.028),.009)
def roof(q,u):
    x=mix(windshield(-1,u,1)[0],windshield(1,u,1)[0],q)
    return (x,u*(W(1)+.021*sin(pi*q)),Z(1)+.052*(1-u*u)**.61+.027*sin(pi*q)+.016*sin(pi*q)*(1-u*u))
surf("Roof",paint,lambda q,t:roof(q,t*2-1),64,76)
for s in S:
    def rail(q,a):
        h=smooth(q*7)*smooth((1-q)*7)
        return (-2.08+2.28*q,s*.674+.032*spow(cos(a),.46),1.813+.080*h+.021*sin(pi*q)+(.042-.018*h)*spow(sin(a),.49))
    grid("Raised roof rail",piano,seq(0,1,100),seq(0,pi*2,32),rail,True)
    for x in [-1.97,-.995,.089]:
        cube('Roof rail base',trim,(x,s*.674,1.846),(.119,.066,.078),.019)
    for u in [.30,.49]:
        path("Roof channel",paint,lambda t:roof(.05+t*.874,s*u),.009)
cube("Spoiler",paint,(-2.092,0,1.784),(.275,1.576,.079),.039,(0,-.10,0))
cube("Aerial",paint,(-1.657,0,1.865),(.173,.063,.074),.03,(0,.19,0))
cube("High mount brake lamp",red,(-2.215,0,1.782),(.016,.612,.027),.008)
path("Tailgate wiper",seal,lambda t:windshield(-1,-.59+.79*t,.118,.023),.011)
# Mirrors and cabin
for s in S:
    line("Mirror pedestal",trim,[(.718,s*.93,1.284),(.706,s*.998,1.27),(.674,s*1.082,1.35)],.039)
    cube("Mirror housing",paint,(.662,s*1.095,1.37),(.175,.281,.147),.066,(0,0,-.14*s))
    cube("Mirror bezel",trim,(.595,s*1.105,1.37),(.057,.248,.13),.028,(0,0,-.14*s))
    cube("Mirror glass",chrome,(.564,s*1.111,1.373),(.011,.206,.092),.005,(0,0,-.14*s))
    path("Turn signal strip",silver,lambda q:(.742-.034*q*q,s*(1.045+.169*q),1.356),.007)
    for x in [-.194,-1.068,-1.794]:
        y=s*.438
        cube('Seat cushion',hide,(x+.136,y,.724),(.502,.482,.156),.066)
        cube('Seat back',hide,(x,y,1.007),(.192,.48,.627),.09,(0,-.186,0))
        cube('Head restraint',hide,(x-.076,y,1.425),(.156,.283,.212),.069,(0,-.104,0))
        for h in S:
            cube("Bolster",hide,(x+.057,y+.196*h,1.012),(.179,.101,.57),.049,(0,-.186,0))
            cube("Headrest post",silver,(x-.076,y+.079*h,1.318),(.016,.016,.064),.006)
            line('Seat piping',thread,[(x+.133,y+.15*h,.82),(x+.055,y+.15*h,1.26)],.003)
    cube("Inner door",hide,(0,s*.889,.896),(3.64,.083,.67),.037)
cube("Dash",trim,(.652,0,1.112),(.464,1.715,.224),.086)
cube("Footwell",seal,(.89,0,.817),(.097,1.777,.698),.038)
cube("Third row bulkhead",hide,(-2.105,0,.821),(.128,1.749,.741),.034)
cube("Central console",hide,(.111,0,.811),(.873,.282,.334),.052)
cube("Media screen",piano,(.468,0,1.207),(.056,.413,.19),.027,(0,.202,0))
line('Mirror mount',trim,[(.292,0,1.665),(.336,0,1.73),(.328,0,1.798)],.022)
cube("Rearview mirror",trim,(.282,0,1.66),(.055,.272,.086),.024)
def steering(t,k=1):
    return (.297+.066*k*sin(t),-.44+.183*k*cos(t),1.152+.164*k*sin(t))
path("Leather steering wheel",hide,lambda t:steering(2*pi*t),.018,80)
for a in (0,pi,1.5*pi):path("Steering spoke",dark,lambda t:steering(a,t),.025)
ell("Horn",hide,steering(0,0),(.045,.084,.074))
# Tires and machined six-spoke wheels.
for s in S:
    for e in S:
        xc=e*1.49
        def wp(a,r,y):
            r*=.96+.104*smooth((r-.27)/.102)
            return (xc+r*sin(a),s*(y+.043),.433+r*cos(a))
        def lathe(n,m,prof,N=96):
            grid(n,m,seq(0,2*pi,N),range(len(prof)),lambda a,i:wp(a,*prof[i]),s<0)
        lathe('All-terrain casing',tyre,[(.264,.713),(.31,.699),(.36,.704),(.389,.732),(.398,.761),(.4,.824),(.4,.91),(.393,.941),(.377,.965),(.348,.982),(.313,.988),(.291,.985),(.274,.98),(.261,.97),(.256,.946)],144)
        for r,y,b in [(.281,.983,.003),(.305,.988,.0018),(.344,.983,.002),(.36,.976,.002),(.363,.974,.001)]:
            path('Sidewall rib',tyre,lambda t:wp(t*2*pi,r,y),b,96)
        V=[];F=[]
        for i in range(76):
            for j,(y,w,r0,r1) in enumerate([(.72,.041,.381,.4),(.763,.04,.4,.405),(.809,.04,.405,.405),(.854,.04,.405,.405),(.899,.038,.405,.4),(.941,.027,.4,.38)]):
                k=len(V)
                for b in [-.011,.002]:
                    for q,t in [(-1,0),(1,0),(1,1),(-1,1)]:
                        a=(i+.18*(j%2)+.21*t*(-1)**j+q*.379)*2*pi/76
                        V.append(wp(a,mix(r0,r1,t)+b,y+t*w))
                F.extend([tuple(k+h for h in face[::s]) for face in [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
        mesh("Chevron tread",V,F,tyre,False,.001)
        # Raised sidewall banding and staggered shoulder lugs.
        V=[]; F=[]
        for j in range(76):
            for i in range(3):
                a=(j+i*.18)*2*pi/76
                k=len(V)
                for t,u in [(0,0),(1,0),(1,1),(0,1)]:
                    V.append(wp(a+.012*t+.006*u,.349+.026*t,.984-.016*t))
                F.append((k,k+1,k+2,k+3)[::s])
        mesh("Molded shoulder ribs",V,F,tyre,False)
        line("Valve stem",seal,[wp(.68,.232,.954),wp(.68,.227,1.0)],.005)
        lathe("Wheel barrel",dark,[(.238,.948),(.233,.736),(.26,.734),(.268,.974),(.255,.98),(.238,.948)])
        lathe("Rim",silver,[(.258,.96),(.269,.975),(.267,.983),(.256,.987),(.249,.978),(.245,.95)])
        lathe("Ventilated disc",disc,[(.188,.841),(.212,.848),(.212,.873),(.211,.879),(.107,.879),(.101,.902),(.013,.903)])
        for r in [.123,.134,.198,.206]:
            path('Rotor groove',dark,lambda u:wp(2*pi*u,r,.879),.0008,90)
        cube("Brake caliper",dark,(xc-e*.162,s*.916,.443),(.084,.089,.205),.024)
        for i in range(5):
            a=2*pi*i/5+.03
            for m,offset in [(dark,0),(silver,.006)]:
                V=[];F=[]
                for r,w,y,tw in [(.05,.025,.955,-.12),(.085,.041,.968,-.04),(.142,.038,.985,-.017),(.213,.033,.991,.006),(.256,.039,.978,.026)]:
                    w-=.006 if offset else 0
                    for z,u in [(-1,-1),(-1,1),(0,1),(0,-1)]:
                        V.append(wp(a+tw+u*w/r,r,y+offset+z*(.01 if offset else .04)))
                for h in range(0,16,4):
                    for j in range(4):
                        k=(j+1)%4
                        F.append((h+j,h+k,h+k+4,h+j+4)[::s])
                F.extend([(3,2,1,0)[::s],(16,17,18,19)[::s]])
                mesh("Spoke",V,F,m,False,.003)
            for m,r,y in [(gap,.014,.971),(chrome,.009,.98)]:
                p=wp(a+.612,.061,y)
                ell('Lug',m,p,(r,.009,r))
        lathe("Hub",dark,[(.08,.873),(.087,.944),(.074,.969),(.063,.972),(.03,.973),(.001,.973)])
        lathe("Center cap",silver,[(.03,.97),(.034,.98),(.029,.986),(.001,.986)])
        ell('Cap inset',dark,wp(0,0,.985),(.026,.005,.026))
        ell('Hub boss',silver,wp(0,0,.989),(.011,.003,.011))
# Fascia patches follow the curvature of the bumper.
def panel(n,m,e,rows,d,b=0,edge=seal):
    # Each row is height, left and right perimeter.
    def at(t,q):
        z=mix(rows[0][0],rows[-1][0],t)
        l,r=[interp([(a,p[j]) for a,*p in rows],z) for j in (0,1)]
        return end(e,mix(l,r,q),z,d)
    A=sorted(set(seq(0,1,22)+[(z-rows[0][0])/(rows[-1][0]-rows[0][0]) for z,l,r in rows]))
    grid(n,m,seq(0,1,60),A,lambda q,t:at(t,q),e<0)
    if b:
        line(n+' edge',edge,[at(t,0) for t in A]+[at(1,q) for q in seq(0,1,60)[1:]]+[at(t,1) for t in reversed(A[:-1])]+[at(0,q) for q in seq(1,0,60)[1:-1]],b,True)
def sym(n,m,e,P,d,b=0,edge=seal):
    panel(n,m,e,[(z,-r,r) for z,r in P],d,b,edge)
def pair(n,m,e,P,d,b=0,edge=seal):
    for h in S:
        panel(n,m,e,[(z,min(a*h,c*h),max(a*h,c*h)) for z,a,c in P],d,b,edge)
def bar(m,e,z,w,d,r):
    path("Crossbar",m,lambda t:end(e,w*(2*t-1),z,d),r,82)
for e in S:
    sym('Valance',trim,e,[(.289,.875),(.309,1),(.485,1),(.54,.774),(.687,.571),(.699,.49)],.022,.011,trim)
    for s in S:
        surf("Bumper corner",trim,lambda q,t:side(e*(2.146+.117*q),.306+.168*t,.029-.007*q),9,12,e*s<0)
        surf("Bumper return",trim,lambda q,t:end(e,s*(.91+.09*q),.31+.168*t,.032),16,10,e*s<0)
    sym('Lower air dam',gap,e,[(.296,.56),(.352,.689),(.53,.493),(.567,.438)],.042,.011,piano)
    pair('Bash plate wings',silver,e,[(.31,.546,.723),(.341,.545,.689),(.512,.441,.542),(.539,.433,.51)],.065,.007,silver)
    sym("Skid plate",dark,e,[(.282,.486),(.31,.58),(.424,.491),(.469,.438)],.061,.009,dark)
    sym("Skid plate ridge",silver,e,[(.454,.449),(.478,.467),(.511,.454),(.531,.418)],.073,.004,silver)
    pair("Lower vents",gap,e,[(.311,.292,.468),(.375,.307,.434)],.069,.004)
    for q in [-.403,-.342,.342,.403]:
        path("Vent vane",trim,lambda t:end(e,q,.307+t*.054,.073),.008)
    sym("Undershield rebate",seal,e,[(.307,.28),(.376,.288)],.064,.003,piano)
    for z in [.327,.355]:
        bar(trim,e,z,.279,.069,.006)
    if e<0:continue
    sym('Main intake',gap,1,[(.763,.393),(.786,.454),(.997,.662),(1.066,.69),(1.135,.641),(1.149,.594)],.023,.018,piano)
    # Recessed radiator mesh
    V=[];F=[]
    for row in range(12):
        z=.782+.031*row
        for i in range(-10,11):
            u=i*.072+.036*(row%2)
            if abs(u)>.371+min(.209,z-.778):continue
            k=len(V)
            for b in [1,.835]:
                for j in range(6):
                    a=(j+.5)*pi/3
                    V.append(end(1,u+.041*b*cos(a),z+.0206*b*sin(a),.032))
            F.extend([(k+j,k+(j+1)%6,k+(j+1)%6+6,k+j+6) for j in range(6)])
    mesh('Hexagonal lattice',V,F,seal,False)
    for i,(z,w) in enumerate([(.854,.514),(.951,.589),(1.049,.655)]):
        sym("Grille slat",piano,1,[(z-.019,w-.016),(z+.013,w)],.052,.007,dark)
        for q in [-.76,-.28,.28,.76]:
            path('Staggered bright insert',dark if i%2 else silver,lambda t:end(1,w*(q+.425*(t-.5)),z+.003,.063),.008)
    sym("Center bridge",dark,1,[(.936,.258),(.953,.299),(.974,.278)],.074,.005,piano)
    sym("Center inset",piano,1,[(.945,.168),(.966,.172)],.081)
    sym("Front parking strip",piano,1,[(.592,.498),(.618,.522),(.635,.472)],.031,.004,trim)
    for u in (-.437,-.203,.203,.437):
        ell("Sensor",seal,end(1,u,.611,.035),(.007,.012,.012))
    bar(dark,1,.551,.442,.059,.009)
    pair('Driving light surround',piano,1,[(.513,.636,.948),(.544,.609,.964),(.662,.699,.947),(.69,.772,.91)],.042,.009,trim)
    for s in S:
        for z in [.55,.585,.624]:
            path('Air curtain vane',trim,lambda t:end(1,s*(.694+.226*t),z,.053),.012)
        ell('Fog light',chrome,end(1,s*.854,.606,.065),(.019,.032,.028))
    pair('Brow bezel',piano,1,[(1.027,.701,.907),(1.046,.668,.947),(1.134,.626,.988),(1.157,.677,.996)],.031,.009,dark)
    pair('DRL',drl,1,[(1.089,.702,.88),(1.1,.676,.939),(1.113,.674,.948)],.044,.003,chrome)
    pair('Side marker',amber,1,[(1.086,.943,.96),(1.119,.957,.981)],.049)
    lamp=[(.728,.692,.93),(.751,.659,.959),(.944,.669,.966),(.988,.697,.952),(1.002,.763,.87)]
    pair('Headlamp well',piano,1,lamp,.008,.008,dark)
    for z in [.795,.888]:
        pair('Projector frame',dark,1,[(z-.044,.728,.909),(z-.035,.712,.92),(z+.03,.714,.918),(z+.043,.722,.903)],.022,.005,silver)
    for s in S:
        path("Signature blade",drl,lambda t:end(1,s*(.689+.239*t),.974-.018*t*t,.032),.009)
        path("Brow link",drl,lambda t:end(1,s*(.788+.029*t),1.04+.05*t,.034),.013)
        for z in [.795,.888]:
            for u in [.776,.858]:
                p=end(1,s*u,z,.028)
                ell("Reflector",chrome,p,(.012,.038,.034))
                ell("Optic barrel",seal,(p[0]+.002,p[1],p[2]),(.011,.033,.028))
                ell("Projector optic",ice,(p[0]+.004,p[1],p[2]),(.012,.029,.022))
                ell("Projector core",drl,(p[0]+.014,p[1],p[2]),(.003,.008,.015))
    pair("Clear lens",lens,1,lamp,.069,.005,piano)
# Rear LED clusters, tailgate and integrated exhaust finishers
pair('Tail lamp housing',piano,-1,[(.963,.628,.968),(1.061,.469,1),(1.183,.398,1),(1.203,.467,.946)],.028,.009,piano)
pair('Tail lamp lens',red,-1,[(.985,.657,.951),(1.065,.508,.99),(1.156,.436,.996),(1.181,.484,.974)],.029)
for s in S:
    for z in [1.139,1.071]:
        path("Rear light pipe",tail,lambda t:end(-1,s*(.503+.478*t),z+.016*t,.038),.009)
    path("Reverse strip",silver,lambda t:end(-1,s*(.659+.23*t),1.043,.051),.009)
    path("Gate seam",gap,lambda t:end(-1,s*(.735+.021*sin(pi*t)),.58+t*.647,.056 if t>.613 else .005),.004)
    for m,w,d in [(piano,.082,.004),(red,.061,.008),(tail,.012,.012)]:
        surf("Wraparound tail lamp",m,lambda q,t:side(-2.25+.199*q,1.098+.035*q+w*(2*t-1)*(1-.71*q),d),18,8,s>0)
bar(dark,-1,1.142,.506,.029,.015)
sym("Plate recess",trim,-1,[(.731,.281),(.917,.334),(.947,.305)],.009,.008,piano)
cube("Plate carrier",piano,(-2.475,0,.843),(.021,.471,.139),.011)
cube("Liftgate release",dark,(-2.47,0,.968),(.034,.486,.025),.011)
pair("Rear reflector",red,-1,[(.549,.714,.931),(.586,.674,.917)],.037,.005,piano)
pair("Bumper pocket",piano,-1,[(.349,.701,.869),(.371,.677,.909),(.425,.647,.898),(.437,.657,.872)],.032,.006,trim)
for s in S:
    for z in [.797,.894]:
        ell('Plate rivet',dark,(-2.488,s*.189,z),(.005,.007,.007))
bar(piano,-1,.709,.589,.02,.008)
import sys
from pathlib import Path
