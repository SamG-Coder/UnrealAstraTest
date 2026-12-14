# SPDX-License-Identifier: GPL-2.0-or-later
"""Silver four-door midsize sedan. Body stations are measured along X."""
import bpy
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector
from bisect import bisect_right

def material(name, rgb, metal=0, rough=.36, coat=0, transparency=0):
    mat=bpy.data.materials.new(name)
    rgb=(rgb,)*3 if isinstance(rgb,float) else rgb
    mat.diffuse_color=(*rgb,1)
    tree=mat.node_tree
    bs=tree.nodes.get("Principled BSDF")
    for prop,value in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat)]:
        bs.inputs[prop].default_value=value
    if transparency:
        mix=tree.nodes.new('ShaderNodeMixShader')
        clear=tree.nodes.new('ShaderNodeBsdfTransparent')
        clear.inputs[0].default_value=(.87,.94,.94,1)
        mix.inputs[0].default_value=transparency
        tree.links.new(bs.outputs[0],mix.inputs[1])
        tree.links.new(clear.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],tree.nodes.get("Material Output").inputs[0])
    if name=="Shadow": bs.inputs["Specular IOR Level"].default_value=0
    return mat

silver=material('Sterling silver metallic',(.46,.465,.48),.64,.26,.46)
black=material('Satin black polymer',.008,.04,.46)
gap=material('Shadow',.003,0,.64)
rubber=material('Tire compound',.014,0,.56)
metal=material('Brushed alloy',.52,.78,.21,.21)
chrome=material('Plated brightwork',.78,.94,.135)
steel=material('Brake steel',.175,.73,.32)
glass=material('Heat absorbing glass',(.026,.045,.05),.17,.095,.19,.68)
clear=material('Polycarbonate',.18,.53,.14,.45,.77)
red=material('Ruby lens',(.47,.003,.008),.35,.205,.56)
amber=material('Amber reflector',(.99,.25,.018),.38,.21,.3)
cloth=material('Charcoal velour',.081,0,.81)
vinyl=material('Graphite vinyl',.038,.07,.5)
mirror=material('Mirror',.55,.98,.05)

def mesh(name,pts,faces,mat,smooth=True,bev=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(pts,[],faces)
    data.materials.append(mat)
    ob=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(ob)
    if smooth:
        data.polygons.foreach_set('use_smooth',[True]*len(faces))
    if bev:
        mod=ob.modifiers.new('Edge roll','BEVEL')
        mod.width=bev
        mod.segments=4
        mod.harden_normals=True
        ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return ob

def grid(name,rows,mat,loop=False,flip=False):
    n=len(rows[0])
    faces=[]
    for j in range(len(rows)-1):
        for i in range(n if loop else n-1):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n) if flip else (a,a+n,b+n,b))
    return mesh(name,[p for row in rows for p in row],faces,mat)

def tube(name,pts,r,mat,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=r
    data.bevel_resolution=3
    data.use_fill_caps=True
    sp=data.splines.new('POLY')
    sp.points.add(len(pts)-1)
    sp.points.foreach_set('co',[v for p in pts for v in (*p,1)])
    sp.use_cyclic_u=cyclic
    data.materials.append(mat)
    ob=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def extrude(name,front,back,mat,bev):
    n=len(front)
    return mesh(name,front+back,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+
        [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat,True,bev)

def box(name,pos,size,mat,r=.01,tilt=0):
    def ring(z):
        return [(x*size[0]/2,y*size[1]/2,z*size[2]/2) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ob=extrude(name,ring(1),ring(-1),mat,r)
    ob.location=pos
    ob.rotation_euler.y=tilt
    return ob

def seq(a=0,b=1,n=32):
    return [a+(b-a)*i/n for i in range(n+1)]

def oval(name,center,scale,mat):
    x,y,z=center
    a,b,c=scale
    return grid(name,[[(x+a*cos(u)*cos(t),y+b*cos(u)*sin(t),z+c*sin(u))
                       for t in seq(0,2*pi,40)[:-1]] for u in seq(-pi/2,pi/2,22)],mat,True,True)

def blend(a,b,t): return a+(b-a)*t
def sat(x): return min(max(x,0),1)
def fade(x):
    x=sat(x)
    return x*x*(3-2*x)

def profile(p):
    xs,ys=zip(*p)
    d=[(v-u)/(b-a) for (a,u),(b,v) in zip(p,p[1:])]
    m=[d[0]]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(d,d[1:])]+[d[-1]]
    def f(x):
        i=max(0,min(len(p)-2,bisect_right(xs,x)-1))
        w=xs[i+1]-xs[i]
        t=sat((x-xs[i])/w)
        return blend(ys[i],ys[i+1],fade(t))+t*(1-t)*w*((1-t)*m[i]-t*m[i+1])
    return f

def rounded(corners,r=.03):
    pts=[]
    for i,q in enumerate(corners):
        b=Vector(q)
        a=Vector(corners[i-1])-b
        c=Vector(corners[(i+1)%len(corners)])-b
        a*=min(.48,r/a.length)
        c*=min(.48,r/c.length)
        pts.extend(tuple(b+a*(1-t)**2+c*t*t) for t in seq(n=8))
    return pts

# Stamped sides. Crop the lower boundary at both wheel openings.
axles=(-1.35,1.51)
R=.352
A=.414
belt=lambda x: 1.083-.031*x
height=profile([(-2.08,1.085),(-1.75,1.12),(-1.2,1.124),(.72,1.06),
    (1.14,1.035),(1.58,1.001),(1.93,.943),(2.08,.866)])
crown=profile([(0,0),(.63,.018),(.78,.024),(.855,.031),(.91,.038),(.96,.055),(1,.122)])
section=profile([(.21,.821),(.242,.864),(.283,.88),(.31,.883),(.326,.874),(.337,.878),
                 (.404,.895),(.67,.907),(.81,.905),(.91,.899),(1,.866)])
def floor(x): return .225+.116*fade((-x-1.38)/1.02)+.018*fade((x-1.7)/.5)

def width(x,z):
    h=height(x)-.122
    d=min(abs(x-a) for a in axles)
    dist=sqrt(d*d+max(0,z-R)**2)
    t=z+(.94-h)*fade((z-.55)/.355)
    base=section(t)
    base-=.02*fade((z-h+.075)/.075)
    base+=.008*exp(-((z-h+.04)/.021)**2)
    base=blend(base,.935-.028*fade((.4-z)/.2),fade((.544-dist)/.128)*fade((h-z)/.045))
    base-=.019*fade((abs(x)-1.68)/.40)
    return blend(base,.878,fade((abs(x)-1.92)/.16)*fade((z-.56)/.105))

def side(s,x,z,e=0): return (x,s*(width(x,z)+e),z)
def endx(s,y,z,plain=False):
    u=min(1,abs(y)/width(s*2.08,z))
    inset=0
    if s==1 and not plain:
        inset=.041*fade((abs(y)-.458)/.053)*fade((z-.643)/.053)*fade((.85-z)/.026)
        inset+=.019*fade((.462-abs(y))/.052)*fade((z-.61)/.033)*fade((.836-z)/.026)
        inset+=.019*fade((.483-abs(y))/.042)*fade((z-.302)/.032)*fade((.467-z)/.024)
        inset+=.017*fade((abs(y)-.597)/.032)*fade((.831-abs(y))/.028)*fade((z-.328)/.019)*fade((.46-z)/.025)
    return s*(2.08+(nose(z) if s==1 else tail(z))*sqrt(max(0,1-u**3.6))-inset*fade((.878-abs(y))/.056))
nose=profile([(.243,.228),(.29,.268),(.36,.283),(.5,.307),(.573,.312),
              (.644,.302),(.68,.272),(.705,.263),(.82,.225),(.866,.191)])
tail=profile([(.323,.206),(.372,.258),(.448,.278),(.49,.298),(.65,.306),(.712,.29),
              (.76,.245),(.78,.231),(.918,.221),(1.03,.19),(1.085,.145)])
def deck(x,u,e=0):
    s=1 if x>0 else -1
    h=height(x)
    z=h-crown(abs(u))
    k=fade((abs(x)-1.68)/.4)
    y=u*width(x,h-.122)
    x+=k*(endx(s,u*width(2.08*s,z),z,True)-s*2.08)
    z+=.018*exp(-((abs(u)-.68)/.045)**2)*fade((x-1.047)/.6)*(1-k**4)
    return x,y,z+e

for s in (-1,1):
    xs=seq(-2.08,2.08,210)
    us=seq(-1,-.91,20)[:-1]+seq(-.91,.91,140)+seq(.91,1,20)[1:]
    if s==1:
        grid('Hood, shoulder and deck',[[deck(x,u) for u in us] for x in xs],silver)
    for lo,hi in [(-2.08,axles[0]-A),(axles[0]+A,axles[1]-A),(axles[1]+A,2.08)]:
        grid('Lower body',[[side(s,x,z) for z in seq(floor(x),height(x)-.122,92)]
             for x in seq(lo,hi,int((hi-lo)*67))],silver,False,s>0)
    for a in axles:
        arc=[(a-A,z) for z in seq(floor(a-A),R,10)[:-1]]+[
             (a-A*cos(t),R+A*sin(t)) for t in seq(0,pi,110)]+[(a+A,z) for z in seq(R,floor(a+A),10)[1:]]
        grid('Fender',[[side(s,x,z) for z in seq(bottom,height(x)-.122,45)]
            for x,bottom in arc[10:-10]],silver,False,s>0)
        grid('Folded wheel arch',[[side(s,x,z),side(s,x,z,-.015),(x,.62*s,z)] for x,z in arc],black)
        tube('Arch lip',[side(s,x,z) for x,z in arc],.005,silver)
    # Wrap fascia from one fender to the other.
    rows=[]
    for v in seq(-pi/2,pi/2,150):
        u=sin(v)
        row=[]
        for z in seq(floor(s*2.08),height(s*2.08)-crown(abs(u)),100):
            y=u*width(s*2.08,z)
            row.append((endx(s,y,z),y,z))
        rows.append(row)
    grid('Bumper cover',rows,silver,False,s<0)
    # Return the edge of the bonnet to the inset lamp buckets.
    if s>0:
        grid('Bonnet return',[[deck(2.08,sin(t)),row[-1]] for t,row in zip(seq(-pi/2,pi/2,150),rows)],silver)
    box('Rocker',(.08,s*.824,.274),(1.994,.112,.106),silver,.034)
box('Floor pan',(0,0,.36),(4.32,1.32,.21),black,.08)
box('Inner sill',(.08,0,.55),(1.99,1.71,.53),black,.045)


# Greenhouse. Curving windshield edges run into the painted roof rails.
roof=profile([(-1.88,1.075),(-1.71,1.174),(-1.21,1.433),(-1.015,1.513),
              (-.83,1.552),(-.44,1.572),(-.125,1.575),(.162,1.549),(.344,1.484),
              (.57,1.341),(.92,1.095),(1.075,1.008)])
def cabwidth(x,z):
    dz=z-belt(x)
    return .823-.23*dz-.19*dz**2-.043*fade((-x-1.27)/.55)
def cab(s,x,z,e=0): return x,s*(cabwidth(x,z)+e),z
def top(x,u):
    z=roof(x)-.032*u*u-.026*u**10
    offset=(.125*fade((x-.24)/.72)-.098*fade((-x-.87)/.93))*(1-u*u)
    return x+offset,u*cabwidth(x,roof(x)-.058),z

for lo,hi,mat in [(-1.88,-1.7,silver),(-1.7,-1.658,black),(-1.658,-1.015,glass),
                   (-1.015,-.979,black),(-.979,.297,silver),(.297,.33,black),
                   (.33,.865,glass),(.865,.917,black),(.917,1.075,silver)]:
    for l,h,m in [(-1,-.962,silver),(-.962,-.934,black if mat!=silver else silver),
                  (-.934,.934,mat),(.934,.962,black if mat!=silver else silver),(.962,1,silver)]:
        grid('Roof and glazing',[[top(x,u) for u in seq(l,h,48 if l==-.934 else 5)]
             for x in seq(lo,hi,max(3,int((hi-lo)*80)))],m)

window=profile([(-1.28,1.164),(-1.265,1.244),(-1.045,1.384),(-.831,1.46),
                (-.528,1.488),(-.15,1.493),(.115,1.466),(.32,1.39),(.627,1.21),(.91,1.06)])
for s in [-1,1]:
    def low(x): return belt(x)+.009
    def high(x): return roof(x)-.058
    def patch(lo,hi,lower,upper,mat):
        grid('Window surround',[[cab(s,x,z) for z in seq(lower(x),upper(x),10)]
             for x in seq(lo,hi,max(10,int((hi-lo)*100)))],mat,False,s>0)
    for a,b in [(-1.88,-1.28),(.91,1.075)]:
        patch(a,b,lambda x:height(x)-.105,high,silver)
    patch(-1.28,.91,window,high,silver)
    patch(-1.28,.91,lambda x:height(x)-.105,low,silver)
    for a,b,m in [(-1.28,-1.207,black),(-1.207,-.958,glass),(-.958,-.927,black),
                  (-.927,-.262,glass),(-.262,-.15,black),(-.15,.659,glass),(.659,.91,black)]:
        patch(a,b,low,window,m)
    border=[cab(s,x,window(x)) for x in seq(-1.28,.91,160)]+[cab(s,x,low(x)) for x in seq(.91,-1.28,48)]
    tube('Glazing seal',border,.015,black,True)
    tube('Window brightwork',[(x,y+s*.012,z) for x,y,z in border],.006,chrome,True)
    tube('Roof ditch',[top(x,s*.938) for x in seq(-1.72,.92,110)],.005,black)
    tube('B pillar division',[cab(s,-.21,z,.002) for z in seq(low(-.21),window(-.21)+.031)],.004,gap)
    for x in [-.093,-.983]:
        y=s*.41
        box('Seat cushion',(x+.1,y,.728),(.54,.593,.155),cloth,.063)
        box('Seat back',(x-.125,y,.965),(.171,.575,.464),cloth,.08,-.22)
        for q in (-1,1):
            box('Bolster',(x-.061,y+q*.229,.967),(.172,.127,.415),vinyl,.06,-.22)
            tube('Headrest post',[(x-.15,y+q*.091,z) for z in [1.1,1.257]],.013,chrome)
        box('Headrest',(x-.174,y,1.27),(.18,.308,.205),cloth,.065,-.12)
    box('Door card',(-.363,.764*s,.898),(2.19,.087,.316),vinyl,.032)
    tube('Wiper blade',[top(.816+.021*cos(pi*t),t) for t in seq(-.81 if s<0 else -.087,-.09 if s<0 else .652)],.009,black)
    tube('Wiper arm',[top(blend(.89,.829,t),blend(-.69 if s<0 else .024,-.42 if s<0 else .31,t)) for t in seq()],.009,black)
    tube('Hood shut line',[deck(x,s*.828,.001) for x in seq(1.064,2.08,74)],.0034,gap)
    tube('Deck lid shut line',[deck(x,s*.663,.001) for x in seq(-1.826,-2.08)],.0035,gap)
    for x in [.13,-.931]:
        z=belt(x)-.145
        oval('Finger recess',side(s,x,z,-.013),(.077,.023,.058),steel)
        box('Pull handle',side(s,x,z,.017),(.227,.053,.042),silver,.019)
        tube('Handle glint',[side(s,x+t,z+.007,.042) for t in [-.097,.096]],.002,chrome)
    for x1,x2 in [(-.854,-.224),(-.197,.995)]:
        box('Door molding',((x1+x2)/2,s*.909,.619-.016*(x1+x2)/2),(x2-x1,.032,.044),silver,.014,.016)
    for points in [[(-1.28,low(-1.28)),(-1.25,1.02),(-1.188,.926),(-.926,.57),(-.813,.332),(-.773,.322),
                    (.87,.322),(.991,.325),(1.037,.563),(1.042,.94),(.99,1.017),(.91,low(.91))],
                   [(-.21,low(-.21)),(-.189,.963),(-.189,.64),(-.219,.322)]]:
        def door_line(x,z):
            if z<=height(x)-.122:
                return side(s,x,z,.0015)
            # Invert the shoulder profile so the seam is continuous up to the window seal.
            a,b=0,1
            for step in range(14):
                mid=(a+b)/2
                if height(x)-crown(mid)>z: a=mid
                else: b=mid
            return (x,s*(max(mid*width(x,height(x)-.122),cabwidth(x,z))+.0015),z)
        pts=[door_line(blend(x,u,t),blend(z,v,t))
             for (x,z),(u,v) in zip(points,points[1:]) for t in seq(n=22)]
        tube('Door reveal',pts,.0033,gap)
    tube('Mirror pedestal',[cab(s,.705,1.113),(.676,s*.944,1.112)],.04,black)
    box('Mirror base',(.662,s*.97,1.125),(.168,.257,.084),black,.04)
    box('Mirror cap',(.662,s*.97,1.173),(.179,.261,.141),silver,.06)
    box('Mirror gasket',(.576,s*.97,1.164),(.038,.24,.136),black,.018)
    box('Mirror glass',(.558,s*.97,1.164),(.009,.21,.104),mirror,.004)
    tube('Mirror joint',[(.644+.098*cos(t),s*(.97+.118*sin(t)),1.13) for t in seq(-pi/2,pi/2,36)],.003,black)

tube('Cowl seam',[deck(1.064+.134*(1-u*u),u*.828,.001) for u in seq(-1,1,90)],.003,gap)
tube('Trunk seam',[deck(-1.826-.095*(1-u*u),u*.663,.001) for u in seq(-1,1,90)],.003,gap)
box('Dashboard',(.645,0,1.005),(.5,1.51,.159),vinyl,.073)
oval('Instrument binnacle',(.483,-.4,1.077),(.164,.248,.113),black)
box('Parcel tray',(-1.308,0,1.085),(.492,1.423,.114),vinyl,.048)
box('Center stop lamp',(-1.435,0,1.157),(.096,.348,.03),red,.013)
box('Rear center headrest',(-1.203,0,1.186),(.142,.241,.144),cloth,.043,-.15)
for x in seq(-1.584,-1.105,13):
    tube('Rear defroster',[top(x,u) for u in seq(-.912,.912,48)],.00064,steel)
box('Rearview mirror',(.445,0,1.35),(.058,.253,.087),black,.026)
tube('Mirror stalk',[(.46,0,1.35),(.43,0,1.461)],.014,black)
tube('Steering wheel',[(.256-.066*cos(t),-.4+.186*sin(t),1.053+.175*cos(t)) for t in seq(0,2*pi,72)],.021,black,True)
oval('Steering hub',(.253,-.4,1.05),(.06,.112,.075),vinyl)
tube('Steering spokes',[(.255,y,1.047) for y in [-.58,-.22]],.023,vinyl)


# Fascia trim follows the curved bumpers in a transverse projection.
def fascia(s,y,z,e=.005):
    return endx(s,y,z)+s*e,y,z

def lampface(s,y,z,e):
    # Follow the quarter panel around the corner past the bumper tangent.
    a=abs(y)
    q=1 if y>0 else -1
    offset=e*.76-.028 if s==1 else e*.59
    if a<.799:
        return endx(s,y,z,True)+s*offset,y,z
    arc=.115
    t=(a-.799)/arc
    if t<=1:
        v=.878-.079*(1-t)**2
        return (endx(s,v,z,True)+s*offset*(1-t),q*(v+offset*t+.008*t),z)
    return side(q,s*(2.08-(a-.914)*1.4),z,.008+offset)


def insert(name,s,outline,mat,e=.009,trim=None,r=.004):
    u=sum(x for x,y in outline)/len(outline)
    v=sum(y for x,y in outline)/len(outline)
    loop=[(blend(x,a,t),blend(y,b,t)) for (x,y),(a,b) in zip(outline,outline[1:]+outline[:1])
          for t in seq(n=1+int((abs(a-x)+abs(b-y))/.018))[:-1]]
    fn=lampface if name=='Light cluster' else fascia
    winding=sum(a*d-b*c for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1]))
    grid(name,[[fn(s,blend(u,x,t),blend(v,y,t),e) for x,y in loop]
               for t in seq(n=18)],mat,True,winding*s<0)
    if trim:
        tube(name+' surround',[fn(s,x,y,e+.001) for x,y in loop],r,trim,True)
    if name=='Light cluster' and trim==gap:
        grid('Light housing',[[fn(s,x,y,d) for x,y in loop] for d in ([e,.049] if s==1 else [-.021,e])],black,True)
def bar(s,y1,y2,z,e,r,m):
    tube('Fascia trim',[fascia(s,y,z,e) for y in seq(y1,y2,80)],r,m)
def grille(z0,z1,l0,l1,n,offset=0,scale=1):
    coords=[(-l0,z0),(l0,z0),(l1,z1),(-l1,z1)]
    insert('Recess',1,rounded([(offset+scale*y,z) for y,z in coords],.036),gap,.01,chrome if z0>.5 else steel,.009 if z0>.5 else .004)
    for t in seq(n=n+1)[1:-1]:
        l=blend(l0,l1,t)-.012
        z=blend(z0,z1,t)
        bar(1,offset-scale*l,offset+scale*l,z,.017,.0056,black)
        bar(1,offset-scale*l,offset+scale*l,z+.004,.022,.0016,black)
    if offset==0:
        for y in seq(-l0+.052,l0-.052,7):
            tube('Grille support',[fascia(1,y,z,.013) for z in seq(z0+.009,z1-.008,20)],.0024,gap)
grille(.625,.823,.386,.455,5)
grille(.317,.454,.426,.487,3)
for s in [-1,1]:
    grille(.342,.444,.088,.107,2,s*.714)
    def lamp(points,m,e,trim=None,r=.004,k=1):
        insert('Light cluster',k,rounded([(s*y,z) for y,z in points],.023),m,e,trim,r)
    outline=[(.482,.658),(.55,.834),(.699,.838),(.863,.813),(.94,.795),(.899,.695),(.758,.669)]
    lamp(outline,steel,.011,gap,.007)
    for pos,z,a,b in [(.593,.744,.061,.067),(.734,.752,.077,.072)]:
        def ring(f,e):
            return [lampface(1,s*(pos+a*f*cos(t)),z+b*f*sin(t),e) for t in seq(0,2*pi,48)[:-1]]
        grid('Parabolic reflector',[ring(t,.015+.024*t*t) for t in seq(n=12)],chrome,True,s<0)
        tube('Lamp bezel',ring(1,.041),.006,chrome,True)
        tube('Projector hood',ring(.38,.027),.005,steel,True)
        oval('Bulb',lampface(1,s*pos,z,.03),(.014,.015,.013),chrome)
        for j in range(-5,6):
            t=j/6
            h=b*sqrt(1-t*t)
            tube('Optical flute',[lampface(1,s*(pos+a*t),v,.042) for v in seq(z-h,z+h,12)],.0018,metal)
    lamp([(.812,.689),(.839,.807),(.918,.79),(.884,.697)],amber,.035,chrome)
    for u in seq(.824,.883,13):
        tube('Indicator prism',[lampface(1,s*(u+.022*t),.706+t*.08,.042) for t in seq(n=10)],.00135,clear)
    for z in seq(.715,.779,7):
        tube('Indicator rib',[lampface(1,s*u,z,.043) for u in seq(.846,.887,12)],.00135,amber)
    lamp(outline,clear,.05,chrome,.004)
    # Trunk lamps have a white strip under the red reflector.
    back=[(.389,.762),(.448,.937),(.651,.956),(.816,.948),(.89,.907),(.968,.765)]
    lamp(back,red,.014,gap,.007,-1)
    lamp([(.414,.776),(.433,.82),(.932,.821),(.953,.776)],metal,.021,chrome,.003,-1)
    for z in seq(.837,.922,8):
        tube('Reflector rib',[lampface(-1,s*y,z,.018) for y in seq(.456,.91-(z-.837)*.59)],.0028,red)
    for y in seq(.464,.84,26):
        tube('Reflex prism',[lampface(-1,s*y,z,.022) for z in seq(.777,.922,12)],.0017,clear)
    lamp([(.638,.783),(.637,.809),(.701,.809),(.704,.782)],amber,.026,None,.002,-1)
    tube('Trunk joint',[deck(-2.08,s*.663,.001)]+[fascia(-1,s*y,z,.014 if .76<z<.956 else .002) for y,z in [(.58,1.034),(.578,1.014),(.574,.951),
          (.584,.9),(.595,.82),(.602,.756),(.58,.729),(.537,.715)]],.005,gap)
    for k,z in [(1,.684),(-1,.735)]:
        path=[fascia(k,s*width(k*2.08,z)*sin(t),z,.002) for t in seq(1.39,pi/2)] if k==1 else [side(s,-2.007,.77,.002),side(s,-1.965,.735,.002)]
        path+=[side(s,x,z,.002) for x in seq(2.08 if k>0 else -1.965,(1.51+sqrt(A*A-(z-R)**2)) if k>0 else (-1.35-sqrt(A*A-(z-R)**2)))]
        tube('Bumper joint',path,.003,gap)
bar(-1,-.537,.537,.715,.002,.0036,gap)
insert('Number plate pocket',-1,rounded([(-.338,.754),(.338,.754),(.395,.924),(-.395,.924)],.032),steel,.009,silver,.008)
insert('Plate backing',-1,rounded([(-.326,.764),(.326,.764),(.378,.914),(-.378,.914)],.032),silver,.012)
bar(-1,-.39,.39,.928,.023,.012,silver)
tube('Exhaust trim',[(-2.345,.585,.307),(-2.08,.585,.307)],.044,steel)
tube('Exhaust tip',[(-2.348,.585,.307),(-2.324,.585,.307)],.038,gap)
tube('Fuel door',[side(1,x,z,.002) for x,z in rounded([(-1.88,.808),(-1.677,.808),(-1.677,.979),(-1.88,.979)],.04)],.0035,gap,True)


# Four nine-spoke cast alloy wheels. Each tire is turned from the bead outwards.
for x in axles:
    for s in (-1,1):
        def wheel(r,d,t): return (x+r*cos(t),s*(.801+d),max(0,R+r*sin(t)))
        def lathe(name,section,m,n=96):
            grid(name,[[wheel(r,d,t) for t in seq(0,2*pi,n)[:-1]]
                  for r,d in section],m,True,s<0)
        section=[(.224,-.086),(.247,-.105),(.303,-.112),(.331,-.104),(.345,-.093),(.351,-.078)]
        for d in [-.056,-.02,.02,.056]:
            section.extend([(.352,d-.004),(.345,d-.003),(.345,d+.003),(.352,d+.004)])
        section.extend([(.351,.078),(.345,.093),(.331,.104),(.31,.109),(.28,.113),
                        (.255,.109),(.244,.105),(.238,.101),(.224,.088),(.224,-.086)])
        lathe('Touring radial',section,rubber,160)
        for r,d in [(.31,.109),(.315,.108),(.254,.109),(.267,.111),(.327,.105)]:
            lathe('Sidewall rib',[(r-.001,d),(r,d+.0013),(r+.001,d)],rubber)
        for q in [-1,1]:
            vs=[]
            fs=[]
            for t in seq(0,2*pi,112)[:-1]:
                n=len(vs)
                for r,d,k in [(.3523,.06,0),(.3513,.079,.014),(.3456,.093,.023),(.331,.105,.029)]:
                    vs.extend(wheel(r,q*d,t+k+j) for j in [-.005,.005])
                fs.extend((i,i+1,i+3,i+2) for i in range(n,n+6,2))
            mesh('Tread sipes',vs,fs,gap)
        lathe('Alloy barrel',[(.225,-.083),(.231,-.079),(.239,.095),(.239,.104),(.234,.11),
                              (.224,.11),(.215,.097),(.213,-.079),(.225,-.083)],metal)
        lathe('Machined lip',[(.238,.103),(.237,.11),(.233,.112),(.229,.11)],chrome)
        lathe('Rotor',[(0,.013),(.178,.013),(.178,.032),(0,.032)],steel)
        lathe('Hub',[(0,.032),(.072,.036),(.08,.09),(.072,.108),(.037,.116),(0,.117)],metal)
        lathe('Center cap',[(0,.118),(.03,.118),(.032,.115)],chrome)
        box('Brake caliper',(x-.146,s*.842,R+.044),(.062,.063,.142),steel,.018,-.27)
        for t in seq(0,2*pi,9)[:-1]:
            def spoke(d):
                return [wheel(r,d+k,t+q) for r,q,k in [(.063,-.31,.009),(.125,-.176,.01),(.225,-.114,0),
                        (.225,.114,0),(.125,.176,.01),(.063,.31,.009)]]
            a,b=spoke(.104),spoke(.067)
            extrude('Cast spoke',a if s<0 else b,b if s<0 else a,metal,.006)
        for t in seq(0,2*pi,5)[:-1]:
            oval('Lug seat',wheel(.054,.112,t),(.014,.005,.014),black)
            oval('Wheel nut',wheel(.054,.118,t),(.009,.007,.009),chrome)
        grid('Inner fender',[[wheel(r,-.164,t) for t in seq(-.28,pi+.28,80)] for r in [.001,.414]],gap)
        grid('Wheel well',[[wheel(.409,d,t) for t in seq(-.18,pi+.18,96)] for d in [-.179,.106]],gap)

import sys
from pathlib import Path
