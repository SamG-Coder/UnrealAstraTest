"""Blue fastback. Dimensions in metres, X forward, Z up."""
import bpy
import bmesh
from math import pi, sin, cos, sqrt, exp, atan2
from mathutils import Vector

C = bpy.context.scene.collection
def group(name):
    global col
    col = bpy.data.collections.new(name)
    C.children.link(col)

def finish(name, rgb, metal=0., rough=.27, coat=0., glow=0., glass=0.):
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    n=m.node_tree.nodes.get('Principled BSDF')
    for key,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),
                  ('Coat Weight',coat),('Coat Roughness',.11),('Transmission Weight',glass),
                  ('IOR',1.485),('Emission Color',(*rgb,1)),('Emission Strength',glow)]:
        n.inputs[key].default_value=v
    return m

blue=finish('Atlantic blue • two stage metallic',(.006,.044,.218),.64,.24,.5)
carbon=finish('Gloss black composite',(.008,.011,.017),.36,.245,.27)
gap=finish('Panel gap',(.002,.002,.003),0,.8)
black=finish('Moulded ABS',(.01,.013,.017),.05,.39)
rubber=finish('Tyre rubber',(.013,.014,.016),0,.55)
leather=finish('Midnight leather',(.023,.028,.033),0,.45)
gun=finish('Smoked alloy',(.098,.11,.127),.83,.32)
silver=finish('Diamond cut',(.58,.60,.63),.94,.215,.17)
chrome=finish('Polished',(.76,.79,.83),1,.105)
steel=finish('Brake steel',(.28,.275,.27),.84,.41)
red=finish('Crimson caliper',(.48,.015,.007),.48,.24,.33)
glass=finish('Solar glass',(.018,.036,.061),.38,.104,.32)
def tint(material,color,weight):
    tree=material.node_tree
    mix=tree.nodes.new('ShaderNodeMixShader')
    tr=tree.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value=(*color,1)
    mix.inputs[0].default_value=weight
    tree.links.new(tree.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    tree.links.new(tr.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
tint(glass,(.8,.88,.96),.62)
lamp=finish('Lens',(.82,.9,.98),.04,.078,.52,glass=.96)
tint(lamp,(.99,.99,1),.86)
optic=finish('Projector cobalt glass',(.025,.043,.067),.52,.1,.68)
white=finish('Ice white DRL',(.82,.92,1),.12,.2,.25,glow=3.25)
ruby=finish('Garnet lens',(.146,.001,.002),.36,.306,.15)
lit=finish('Stop lamp',(1,.017,.009),.1,.21,.48,glow=1.6)
amber=finish('Amber lens',(.8,.16,.012),.18,.19,.5,glow=.35)

def mesh(name,V,F,m,smooth=True,bev=0,closed=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(V,[],F)
    if closed:
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    data.update()
    data.materials.append(m)
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    if smooth:
        data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if bev:
        mod=ob.modifiers.new('Edge fillet','BEVEL')
        mod.width=bev
        mod.segments=3
        mod.harden_normals=True
        ob.modifiers.new('Face weighting','WEIGHTED_NORMAL')
    return ob

def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def grid(name,m,us,vs,fn,flip=False,wrap=False):
    V=[fn(u,v) for u in us for v in vs]
    w=len(vs)
    F=[(i*w+j,(i+1)*w+j,(i+1)*w+(j+1)%w,i*w+(j+1)%w)
       for i in range(len(us)-1) for j in range(w-1+int(wrap))]
    return mesh(name,V,[f[::-1] for f in F] if flip else F,m)
def tube(name,m,P,r,loop=False,sides=8):
    V=[]; F=[]; N=len(P); prev=None
    P=list(map(Vector,P))
    for i,p in enumerate(P):
        d=(P[(i+1)%N if loop else min(i+1,N-1)]-P[i-1 if i or loop else 0]).normalized()
        a=d.orthogonal().normalized() if prev is None else (prev-d*prev.dot(d)).normalized()
        b=d.cross(a)
        prev=a
        for j in range(sides):
            t=j*2*pi/sides
            V.append(p+r*(a*cos(t)+b*sin(t)))
            if loop or i<N-1:
                ni=(i+1)%N; k=(j+1)%sides
                F.append((i*sides+j,i*sides+k,ni*sides+k,ni*sides+j))
    if not loop:
        F.extend([tuple(reversed(range(sides))),tuple(range(len(V)-sides,len(V)))])
    return mesh(name,V,F,m)
def ring(name,m,loops,bev=0,smooth=False,caps=True):
    n=len(loops[0]); N=n*(len(loops)-1)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
       for i in range(len(loops)-1) for j in range(n)]
    if caps: F.extend([tuple(reversed(range(n))),tuple(range(N,N+n))])
    return mesh(name,sum(loops,[]),F,m,smooth,bev,caps)
def box(name,m,p,d,bev=.004,tilt=0):
    x,y,z=p; a,b,c=[k/2 for k in d]
    return ring(name,m,[[(x+u*cos(tilt)+w*sin(tilt),y+v,z+w*cos(tilt)-u*sin(tilt))
                          for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]] for w in [-c,c]],bev)
angles=seq(0,2*pi,96)[:-1]
def ball(name,m,p,d):
    x,y,z=p; a,b,c=d
    return grid(name,m,seq(-1.567,1.567,20),angles[::3],
        lambda t,r:(x+a*cos(t)*cos(r),y+b*cos(t)*sin(r),z+c*sin(t)),True,True)
def blend(a,b,t):return a+(b-a)*t
def clip(t):return min(1,max(0,t))
def ease(t):return clip(t)**2*(3-2*clip(t))
def curve(x,P):
    # Piecewise cubic interpolation in the longitudinal direction
    for i in range(len(P)-1):
        if x<=P[i+1][0]:break
    x0,y0=P[i]; x1,y1=P[i+1]
    xa,ya=P[max(0,i-1)]; xb,yb=P[min(len(P)-1,i+2)]
    t=clip((x-x0)/(x1-x0))
    return blend(y0,y1,ease(t))+t*(1-t)*(x1-x0)*((1-t)*(y1-ya)/(x1-xa)-t*(yb-y0)/(xb-x0))
def bell(x,w):return exp(-(x/w)**2)
def path(P,n=10):
    return [tuple(blend(x,y,t) for x,y in zip(a,b)) for a,b in zip(P,P[1:]) for t in seq(0,1,n)[:-1]]+[P[-1]]

group('01 • Body pressings')
end=2.15; wb=1.43; rad=.37; ar=.404
rear=-1.77; front=.875
def belt(x):
    return curve(x,[(-end,.922),(-1.79,.968),(-1.39,.991),(-.68,.943),
                    (.15,.921),(.85,.927),(1.35,.922),(1.76,.887),(end,.796)])
def fwidth(x):
    return curve(x,[(-end,.884),(-1.97,.932),(-1.49,.975),(-1.1,.956),(-.57,.924),
        (.07,.921),(.76,.924),(1.4,.97),(1.94,.92),(end,.864)])
def edge(x):return fwidth(x)-.104
def arch(x):
    d=abs(abs(x)-wb)
    if d<ar:return rad+sqrt(ar*ar-d*d)
    return max(.144,rad-(d-ar)*6)
def sy(x,z):
    t=clip((z-.144)/(belt(x)-.144))
    waist=curve(t,[(0,-.071),(.045,-.026),(.092,-.018),(.109,-.017),(.13,-.028),
                   (.25,-.039),(.42,-.027),(.65,-.011),(.776,-.002),(.801,-.006),(.818,-.003),(.849,0)])
    if t>.849:waist=-.104*(1-sqrt(max(0,1-((t-.849)/.151)**2)))
    haunch=abs(abs(x)-wb)
    dist=sqrt(haunch**2+max(z-rad,0)**2)-ar
    bulge=.016*ease((.096-dist)/.09)+.004*bell(dist-.022,.017)
    scoop=.035*bell(x+.26,.78)*bell(t-(.34-.08*x),.123)
    return fwidth(x)+waist+bulge-scoop
def crown(x,t):
    p=curve(x,[(-end,.025),(-1.95,.018),(-1.77,.014),(-1.39,-.012),(-.9,.04),
               (.6,.045),(.9,.038),(1.32,.014),(1.76,.003),(end,.023)])
    power=ease((x-.8)/.44)*ease((end-x)/.36)
    return belt(x)+p*(1-t*t)**2+power*(.024*bell(t,.44)-.017*bell(t-.61,.16)+.008*bell(t-.89,.1))
def side(x,t):
    return blend(arch(x),belt(x),1-(1-t)**1.7)
def xmap(x,y):
    return x+(1-(y/edge(x))**2)*(.204*ease((x-.03)/.86)*ease((end-x)/1.275)
            -.157*ease((-x-.77)/.99)*ease((x+end)/.38))
def capx(s,y,z):
    t=abs(y)/sy(s*end,z)
    return s*(end+(.213 if s>0 else .196)*(1-.62*t*t-.38*t**7)
        +(1-t**4)*curve(z,[(.14,.011),(.204,.009),(.268,-.044),(.423,-.025),(.504,.006),
                           (.55,.012),(.62,.007),(.694,-.002),(.788,-.04),(.95,-.076)]))
def hpoint(x,t,s):
    y=t*edge(x)
    z=crown(x,t)
    return (xmap(x,y),s*y,z)
# Coordinates on the bumper skin, in the transverse and vertical axes.
U=[(-.463,.586),(.463,.586),(.485,.601),(.428,.724),(-.428,.724),(-.485,.601)]
L=[(-.531,.201),(.531,.201),(.56,.23),(.506,.381),(.454,.433),(-.454,.433),(-.506,.381),(-.56,.23)]
duct=[(.558,.454),(.774,.468),(.803,.438),(.815,.238),(.792,.213),(.689,.226),(.559,.404)]
eye=[(.42,.718),(.824,.762),(.796,.654),(.762,.612),(.520,.592),(.456,.643)]
back=[(-.789,.666),(.789,.666),(.821,.835),(-.821,.835)]
def inside(P,y,z,margin=0):
    sign=1 if sum(a*d-b*c for (a,b),(c,d) in zip(P,P[1:]+P[:1]))>0 else -1
    return all(sign*((c-a)*(z-b)-(d-b)*(y-a)) > margin*sqrt((c-a)**2+(d-b)**2)
               for (a,b),(c,d) in zip(P,P[1:]+P[:1]))
def skin(s):
    # Open the fascia behind each grille, then leave a flange for the surround.
    V=[]; F=[]
    for i,u in enumerate(seq(-1,1,272)):
        for j,t in enumerate(seq(0,1,122)):
            z=side(s*end,t)
            y=u*sy(s*end,z)
            k=len(V)
            V.append((capx(s,y,z),y,z))
            if i and j:
                _,ay,az=V[k-124]
                yy=abs((ay+y)*.5); zz=(az+z)*.5
                if s>0 and any(inside(p,yy,zz,.0035) for p in (U,L,duct,eye)):continue
                if s<0 and inside(back,yy,zz,.0035):continue
                F.append((k-124,k-1,k,k-123)[::s])
    mesh('Bumper skin',V,F,blue)
# Dense arch sampling at the vertical tangents
xs=sorted(set(round(v,7) for v in seq(-end,end,244)+[s*(wb+j*ar) for s in [-1,1] for j in [-1,1]]
         +[s*(wb+j*(ar*cos(a))) for s in [-1,1] for j in [-1,1] for a in seq(0,pi/2,46)]
         +[s*(wb+j*(ar+d)) for s in [-1,1] for j in [-1,1] for d in seq(0,.035,10)]))
for s in [-1,1]:
    grid('Flank • upper shoulder and sill',blue,xs,seq(0,1,72),
         lambda x,t:(x,s*sy(x,side(x,t)),side(x,t)),s>0)
    grid('Folded hem',blue,xs,[0,.004,.012,.029],lambda x,t:(x,s*(sy(x,arch(x))-t),arch(x)+.002*(t/.029)**2),s<0)
    for k in [-1,1]:
        xx=[x for x in xs if abs(x-k*wb)<ar+.045]
        grid('Felt arch liner',black,xx,seq(.022,.405,7),lambda x,t:(x,s*(sy(x,arch(x))-t),arch(x)+.006),s<0)
        tube('Wheel lip',blue,[(x,s*sy(x,arch(x)),arch(x)) for x in xx],.0036)
    for a,b in [(-end,rear),(front,end)]:
        grid('Deck skin',blue,seq(a,b,96),seq(0,1,52),lambda x,t:hpoint(x,t,s),s<0)
    # End panel blends into deck along constant-X boundary
    skin(s)
    def nose(t,u,s=s):
        y=t*edge(s*end); z=crown(s*end,abs(t))
        return blend(s*end,capx(s,y,belt(s*end)),u),y,blend(z,belt(s*end),ease(u))+.006*sin(pi*u)
    grid('Rolled leading edge',blue,seq(-1,1,132),seq(0,1,20),nose,s>0)
    box('Rocker extension',carbon,(0,s*.863,.15),(1.925,.14,.049),.018)
    box('Rocker blade',blue,(0,s*.925,.171),(1.88,.033,.023),.011)
box('Belly pan',black,(0,0,.173),(4.42,1.27,.075),.037)
box('Cabin pan',black,(0,0,.217),(1.94,1.775,.117),.045)


group('02 • Fastback and glazing')
def roof(x):
    return curve(x,[(rear,.968),(-1.48,1.046),(-1.16,1.173),(-.78,1.292),(-.47,1.336),
                    (-.22,1.345),(-.02,1.333),(.16,1.291),(.46,1.148),(.75,.998),(front,.927)])
def flank(x,u,s):
    h=max(.00001,roof(x)-belt(x))
    return (x,s*(edge(x)-h*(.355*u+.099*u*u)),belt(x)+u*h)
def top(x,t,s):
    _,w,h=flank(x,1,1)
    z=blend(crown(x,t)-belt(x),.05*(1-t*t)**.91,
            ease((x-rear)/.57)*ease((front-x)/.40))
    return xmap(x,edge(x)*t),s*w*t,h+z
def laminate(ob):
    mod=ob.modifiers.new('Laminated glass','SOLIDIFY')
    mod.thickness=.0037
    mod.offset=-1
# Glass and metal share boundary vertices analytically
for s in [-1,1]:
    for a,b,m in [(rear,-1.67,blue),(-1.67,-.775,glass),(-.775,.058,blue),(.058,.84,glass),(.84,front,blue)]:
        us=seq(a,b,max(8,int(110*(b-a))))
        ts=seq(0,.942,44)
        obj=grid('Roof panel' if m==blue else 'Bonded screen',m,us,ts,lambda x,t:top(x,t,s),s<0)
        grid('Roof cant rail',blue,us,seq(.942,1,8),lambda x,t:top(x,t,s),s<0)
        if m==glass:
            for x in [a,b]:
                tube('Ceramic border',black,[top(x,t,s) for t in ts],.012)
            tube('Screen seal',carbon,[top(x,.94,s) for x in us],.011)
    def bounds(x):
        h=max(.001,roof(x)-belt(x))
        lo=min(.44,(.013+.061*ease((-x-.754)/.446))/h)
        hi=1-min(.47,(.027+.063*ease((-x-.88)/.308))/h)
        taper=ease((x+1.197)/.146)*ease((.771-x)/.073)
        return lo,lo+(hi-lo)*(.02+.98*sqrt(taper))
    def window(x,v):
        return flank(x,blend(*bounds(x),v),s)
    for a,b,m in [(rear,-1.197,blue),(-1.197,-.65,glass),(-.65,-.602,carbon),(-.602,.771,glass),(.771,front,blue)]:
        us=seq(a,b,max(8,int(120*(b-a))))
        if m==blue:
            grid('Sail' if a<0 else 'A pillar',blue,us,seq(0,1,24),lambda x,t:flank(x,t,s),s>0)
            continue
        panel=grid('Quarterlight' if b<0 else 'Door glass',m,us,seq(0,1,24),window,s>0)
        if m==glass:laminate(panel)
        for j in range(2):
            grid('Window rail',blue,us,seq(0,1,6),lambda x,t:flank(x,blend(j,bounds(x)[j],t),s),s>0 if j==0 else s<0)
            tube('Window weatherstrip',carbon,[window(x,j) for x in us],.009)
            if not j:tube('Beltline brightwork',gun,[Vector(window(x,j))+Vector((0,.007*s,-.002)) for x in us],.004)
    tube('Quarter divider',black,[window(-.602,t) for t in seq(0,1,16)],.008)
    tube('Painted roof gutter',blue,[flank(x,1,s) for x in seq(rear,front,178)],.009)
    # panel seams and fluted hood
    tube('Hood shutline',gap,[Vector(hpoint(x,.822-.093*ease((x-front)/1.3),s))+Vector((0,0,.001)) for x in seq(front,end,92)],.00265)
    tube('Bonnet shutline',gap,[Vector(nose(s*t,.4))+Vector((0,0,.001)) for t in seq(0,.729,48)],.0034)
    tube('Bonnet return',gap,[Vector(nose(s*.729,t))+Vector((0,0,.001)) for t in seq(0,.4,16)],.0034)
    tube('Cowl seam',black,[hpoint(front,t,s) for t in seq(0,1,64)],.003)
    def seam(x,z):return x,s*(sy(x,z)+.0008),z
    contour=[(-.63,belt(-.63)),(-.635,.842),(-.672,.708),(-.706,.562),(-.725,.437),
             (-.715,.331),(-.692,.28),(-.652,.251),(-.587,.24),(.678,.236),(.734,.246),
             (.774,.275),(.806,.369),(.824,.575),(.815,.714),(.787,.854),(.766,belt(.766))]
    tube('Door reveal',gap,[(x,s*(sy(x,z)+.001+sin(clip((z-.246-.065*(1-(x+.964)/1.895))/(.009+.095*sin(pi*(x+.964)/1.895)**.49))*pi)*.028),z) for x,z in path(contour,54)],.00305)
    ball('Handle pocket',carbon,seam(-.493,.812),(.109,.006,.027))
    ball('Door pull',blue,(-.492,s*(sy(-.492,.812)+.017),.815),(.102,.022,.016))
    ball('Unlock pad',gun,(-.425,s*(sy(-.425,.812)+.032),.815),(.016,.006,.007))
    # aerodynamic mirrors on angled stays
    ring('Mirror mount',carbon,[[(.685+a,s*(.80+b),.942) for a,b in [(-.095,0),(.044,0),(.043,.045),(-.073,.07)]],
           [(.643+a,s*(.964+b),1.00) for a,b in [(-.066,0),(.023,0),(.023,.04),(-.066,.04)]]],.009)
    def mirror_section(z,a,b,move=0):
        return [(.652+move+a*cos(t),s*(1.001+b*sin(t)),z) for t in angles[::3]]
    ring('Mirror lower',carbon,[mirror_section(.965,.037,.055),mirror_section(.994,.085,.111),mirror_section(1.014,.091,.123)],smooth=True)
    ring('Mirror cover',blue,[mirror_section(1.014,.091,.123),mirror_section(1.043,.085,.119),
         mirror_section(1.064,.068,.098),mirror_section(1.077,.039,.061),mirror_section(1.081,.015,.025)],smooth=True)
    ball('Mirror gasket',black,(.583,s*1.009,1.026),(.03,.108,.047))
    ball('Mirror silver',chrome,(.568,s*1.009,1.026),(.02,.098,.039))
    tube('Signal strip',silver,[(.652+.091*cos(t),s*(1.001+.123*sin(t)),1.015) for t in seq(-.03,1.58,28)],.0045)
    # sweeping rocker scallop
    def sculpt(x,t):
        u=(x+.964)/1.895
        z=.246+.065*(1-u)+(.009+.095*max(0,sin(pi*u))**.49)*t
        return x,s*(sy(x,z)+sin(t*pi)*.028+.0005),z
    grid('Swept sill emboss',blue,seq(-.964,.931,120),seq(0,1,18),sculpt,s>0)
    # bonnet extractors
    def vent(x,v):
        x0=1.166; x1=1.635
        t=(x-x0)/(x1-x0)
        return Vector(hpoint(x,.342+.219*v*(1-.29*t),s))+Vector((0,0,.003+.011*sin(pi*t)))
    grid('Heat extractor',gap,seq(1.166,1.635,42),seq(0,1,12),vent,s<0)
    for x in seq(1.18,1.60,9):
        tube('Extractor fin',gap,[vent(x,t) for t in seq(.04,.96,10)],.004)
    for j in [0,1]:
        tube('Extractor surround',blue,[vent(x,j) for x in seq(1.166,1.635,32)],.007)
    tube('Side marker',amber,[seam(1.894-.032*t,.327+.168*t) for t in seq(0,1,30)],.009)

group('03 • Sport interior')
box('Instrument panel',leather,(.577,0,.795),(.47,1.554,.237),.09)
box('Transmission tunnel',black,(-.05,0,.428),(1.43,.292,.39),.095)
box('Centre armrest',leather,(-.357,0,.618),(.488,.248,.118),.044)
box('Screen bezel',gun,(.367,0,.837),(.05,.339,.193),.021,.12)
box('Infotainment',optic,(.339,0,.837),(.01,.311,.165),.004,.12)
ball('Shift knob',gun,(.081,0,.716),(.046,.045,.055))
tube('Gear selector',silver,[(.08,0,.594),(.081,0,.716)],.016)
box('Parcel shelf',leather,(-1.249,0,.853),(1.034,1.59,.144),.049)
box('Rear view mirror',carbon,(.252,0,1.225),(.062,.246,.074),.024)
tube('Mirror stay',black,[(.252,0,1.225),(.315,0,1.257)],.014)
for s in [-1,1]:
    y=s*.411
    box('Sport cushion',leather,(-.108,y,.422),(.58,.473,.176),.075)
    box('Seat back',leather,(-.395,y,.763),(.172,.474,.684),.075,-.217)
    box('Headrest',leather,(-.475,y,1.118),(.165,.324,.218),.071,-.117)
    for j in [-1,1]:
        box('Bolster',black,(-.331,y+.194*j,.796),(.208,.123,.481),.06,-.22)
        tube('Piping',blue,[(-.229-.096*t,y+.137*j,.56+.447*t) for t in seq(0,1,9)],.0034)
    box('Door card',black,(-.025,s*.792,.619),(1.58,.083,.525),.043)
    box('Inner pull',gun,(-.027,s*.756,.705),(.282,.047,.042),.019)
    tube('Wiper blade',black,[Vector(top(.793+.022*t,t*.79,s))+Vector((0,0,.008)) for t in seq(.013,1,38)],.008)
    tube('Wiper arm',gun,[Vector(top(.814,t,s))+Vector((0,0,.017)) for t in seq(.048,.51,28)],.005)
ball('Gauge hood',black,(.465,.41,.887),(.18,.239,.092))
tube('Leather steering rim',black,[(.224+.045*sin(t),.41+.174*cos(t),.852+.168*sin(t)) for t in angles],.017,True)
ball('Airbag',leather,(.218,.41,.852),(.053,.082,.065))
for t in [0,pi,1.5*pi]:
    tube('Steering spokes',gun,[(.225,.41,.852),(.224+.045*sin(t),.41+.174*cos(t),.852+.168*sin(t))],.021)


def wheel(x,s,track,w):
    group(('04' if x>0 else '05')+' • '+('Front' if x>0 else 'Rear')+(' left' if s>0 else ' right'))
    def W(r,a,d):
        r*=rad/.352
        return (x+r*cos(a),s*(track+d),rad+r*sin(a))
    def lathe(name,m,profile,smooth=True):
        return ring(name,m,[[W(r,a,d) for a in angles] for r,d in profile],smooth=smooth,caps=False)
    # Section of tyre carcass, with four recessed circumferential tread channels
    bead=[(.248,.084),(.252,.111),(.262,.121),(.276,.125),(.292,.128),(.305,.127),(.318,.123),
        (.329,.119),(.337,.111),(.344,.101),(.346,.091),(.347,.078)]
    bead=[(r,d*w) for r,d in bead]
    grooves=[(.3475,.073),(.338,.071),(.338,.063),(.348,.061),(.349,.032),
          (.34,.03),(.34,.022),(.349,.02),(.349,0)]
    half=bead+grooves
    lathe('Performance radial',rubber,half+[(r,-d) for r,d in reversed(half[:-1])]+[half[0]])
    for radius,depth in [(.264,.123*w),(.276,.125*w),(.311,.126*w)]:
        tube('Raised sidewall bead',rubber,[W(radius,a,depth) for a in angles],.0014,True,6)
    V=[]; F=[]
    for i,a in enumerate(seq(0,2*pi,88)[:-1]):
        for j in [-1,1]:
            for band in [[(.072,.3475),(.093*w,.346),(.108*w,.34),(.118*w,.33)],
                         [(.031,.3489),(.05,.3485),(.061,.348)],
                         [(.0001,.349),(.012,.349),(.02,.349)]]:
                base=len(V); n=len(band)
                for k,(d,r) in enumerate(band):
                    u=a+.029*(d/.12)**1.2 + (0 if j>0 else .014)
                    for rr,dt in [(r-.002,0),(r+.003,.003),(r+.003,.058),(r-.002,.061)]:
                        V.append(W(rr,u+dt,j*d))
                    if k:
                        q=base+4*k
                        for p in range(3):
                            F.append((q+p-4,q+p-3,q+p+1,q+p))
                F.extend([(base,base+1,base+2,base+3),tuple(reversed(range(base+4*n-4,base+4*n)))])
    mesh('Directional tread blocks',V,F,rubber,False,closed=True)
    lathe('Barrel',gun,[(.232,.12),(.228,.095),(.229,-.094),(.24,-.11),(.253,-.112),
        (.257,-.092),(.255,.109),(.25,.121),(.232,.12)])
    lathe('Machined lip',silver,[(.235,.119),(.239,.123),(.25,.124),(.254,.121),(.255,.113)])
    lathe('Ventilated disc',steel,[(.074,.03),(.184,.03),(.186,.028),(.186,.013),(.074,.013)],False)
    lathe('Disc hat',gun,[(.002,.046),(.084,.046),(.094,.031),(.094,.024)],False)
    for r in [.114,.143,.171,.181]:
        tube('Turning marks',gun,[W(r,a,.0302) for a in angles],.00064,True,5)
    V=[]; F=[]
    for a in angles[::4]:
        for j in range(4):
            r=.122+.015*j
            F.append(tuple(range(len(V),len(V)+8)))
            V.extend([W(r+.0038*cos(t),a+.034*j+.0038/r*sin(t),.0305) for t in angles[::12]])
    mesh('Cross-drilling',V,F,gap,False)
    box('Monoblock caliper',red,(x-.152,s*(track+.033),rad),(.066,.071,.192),.025)
    for dz in [-.048,.048]:
        box('Piston cover',red,(x-.139,s*(track+.068),rad+dz),(.035,.014,.049),.006)
    box('Caliper script',silver,(x-.161,s*(track+.0685),rad),(.007,.003,.052),.001)
    # Forged directional five spoke star with machined bevels and split crowns
    def spoke(a,contour):
        return [W(sqrt(r*r+t*t),a+atan2(1.42*t,r),d) for r,t,d in contour]
    for i in range(5):
        a=2*pi*i/5+.24
        face=[(.043,-.03,.095),(.072,-.031,.105),(.171,-.004,.122),(.236,-.013,.126),
              (.243,.055,.123),(.205,.047,.125),(.145,.026,.122),(.063,.029,.108),(.042,.022,.097)]
        ring('Forged spoke',gun,[spoke(a,[(r,t,d-.033) for r,t,d in face]),spoke(a,face)],.0038)
        for seg in [[(.05,-.021,.101),(.072,-.027,.109),(.17,-.001,.126),(.24,-.01,.128),
                     (.24,.014,.129),(.17,.013,.127),(.075,.001,.114),(.046,.003,.102)],
                    [(.064,.009,.115),(.145,.016,.125),(.203,.02,.129),(.24,.018,.128),
                     (.24,.048,.126),(.205,.043,.13),(.145,.026,.126),(.063,.025,.112)]]:
            ring('Brushed spoke facet',silver,[spoke(a,[(r,t,d-.008) for r,t,d in seg]),spoke(a,seg)],.0017)
        for size,mat,d in [(.014,black,.108),(.0095,chrome,.115)]:
            u,y,v=W(.045,a+.52,d)
            ring('Lug',mat,[[(u+size*cos(t),y+s*e,v+size*sin(t)) for t in angles[::16]] for e in [-.02,.003]],.0015)
    lathe('Hub',gun,[(.002,.074),(.067,.074),(.069,.091),(.061,.106),(.033,.111),(.002,.111)])
    lathe('Centre cap',silver,[(.001,.115),(.027,.115),(.031,.112),(.032,.107)])
    ball('Cap inlay',carbon,W(0,0,.115),(.021,.004,.021))
    ball('Cap badge',chrome,W(0,0,.119),(.015,.0015,.004))
for s in [-1,1]:
    wheel(wb,s,.815,1)
    wheel(-wb,s,.824,1.065)




group('06 • Grille, cooling ducts and lighting')
def face(y,z,d,s=1):
    return capx(s,y,z)+s*d,y,z
def contour(P,inset):
    # Intersect parallel translated edge lines to make a constant-width rim
    sign=1 if sum(a*d-b*c for (a,b),(c,d) in zip(P,P[1:]+P[:1]))>0 else -1
    Q=[]
    for i,(y,z) in enumerate(P):
        a,b=P[i-1]; c,d=P[(i+1)%len(P)]
        n1=Vector((b-z,y-a)).normalized()
        n2=Vector((z-d,c-y)).normalized()
        no=(n1+n2)*sign*inset/(1+n1.dot(n2))
        Q.append((y+no[0],z+no[1]))
    return Q
def outline(P,inset,n=12):
    Q=contour(P,inset)
    return path(Q+Q[:1],n)[:-1]
def frame(name,m,P,profile,s=1):
    return ring(name,m,[[face(y,z,d,s) for y,z in outline(P,inset,20)] for inset,d in profile],smooth=True,caps=False)
def fill(name,P,m,inset,d,s=1):
    Q=outline(P,inset,22)
    y0=sum(y for y,z in Q)/len(Q)
    z0=sum(z for y,z in Q)/len(Q)
    return grid(name,m,seq(.0001,1,27),Q,lambda t,p:face(blend(y0,p[0],t),blend(z0,p[1],t),d,s),
        s*(1 if sum(a*d-b*c for (a,b),(c,d) in zip(P,P[1:]+P[:1]))>0 else -1)<0,True)
def line(name,m,P,d,r,s=1):
    tube(name,m,[face(y,z,d,s) for y,z in path(P,18)],r)
def honeycomb(P,d,r):
    # Clip individual cells against the inlet, including partials at the edges.
    Q=contour(P,.008)
    if sum(a*d1-b*c for (a,b),(c,d1) in zip(Q,Q[1:]+Q[:1]))<0:Q.reverse()
    V=[];F=[]
    def cut(poly):
        for (a,b),(c,h) in zip(Q,Q[1:]+Q[:1]):
            clipped=[]
            for p,q in zip(poly,poly[1:]+poly[:1]):
                f=(c-a)*(p[1]-b)-(h-b)*(p[0]-a)
                g=(c-a)*(q[1]-b)-(h-b)*(q[0]-a)
                if f>=0:clipped.append(p)
                if (f>=0)!=(g>=0):
                    t=f/(f-g)
                    clipped.append((blend(p[0],q[0],t),blend(p[1],q[1],t)))
            poly=clipped
            if not poly:return []
        return poly
    for j in range(20):
        z=min(z for y,z in Q)+j*r*sqrt(3)*.335
        for i in range(-15,16):
            y=(3*i+1.5*(j%2))*r
            if y<min(y for y,z in Q)-r or y>max(y for y,z in Q)+r:continue
            poly=cut([(y+r*cos(a),z+r*.67*sin(a)) for a in seq(0,pi*2,6)[:-1]])
            if len(poly)<3:continue
            y0=sum(y for y,z in poly)/len(poly); z0=sum(z for y,z in poly)/len(poly)
            n=len(poly); k=len(V)
            for scale,depth in [(1,d),(.89,d+.0008),(.845,d-.001),(.846,d-.025)]:
                V.extend([face(blend(y0,y,scale),blend(z0,z,scale),depth) for y,z in poly])
            for b in range(3):
                for a in range(n):
                    ix=k+b*n; ax=(a+1)%n
                    F.append((ix+a,ix+ax,ix+ax+n,ix+a+n))
    mesh('Hexagonal cells',V,F,black,False)
for P in [U,L]:
    frame('Rolled grille surround',blue,P,[(-.021,-.001),(-.012,.005),(-.006,.011),(-.003,.011),(.003,.004),(.009,-.006)])
    frame('Intake throat',carbon,P,[(.001,.007),(.005,.008),(.011,.003),(.02,-.034),(.033,-.089)])
    fill('Radiator shadow',P,gap,.026,-.081)
    honeycomb(P,-.021,.027 if P==U else .029)
    for z in seq(min(z for y,z in P)+.025,max(z for y,z in P)-.025,9):
        line('Radiator fin',black,[(-.423,z),(.423,z)],-.066,.003)
for s in [-1,1]:
    def hand(P):return [(s*y,z) for y,z in P]
    P=hand(duct)
    frame('Side intake shoulder',blue,P,[(-.034,-.003),(-.023,.013),(-.011,.024),(-.005,.023),(.003,.013),(.012,-.004)])
    frame('Air curtain',carbon,P,[(0,.015),(.005,.021),(.011,.019),(.018,.004),(.027,-.046),(.028,-.071)])
    fill('Brake duct',P,gap,.021,-.067)
    honeycomb(P,-.03,.025)
    for a,b,z in [(.623,.786,.363),(.599,.78,.398)]:
        grid('Air guide',gun,seq(a,b,24),[(-.045,-.012),(-.006,-.005),(-.002,.001),(-.004,.003),(-.035,.006)],
              lambda y,p:face(s*y,z+p[1],p[0]),s<0)
    line('Intake blade',carbon,hand([(.796,.224),(.799,.259),(.787,.422),(.78,.45)]),.024,.012)
    line('Lower brace',gun,hand([(.327,.218),(.394,.407)]),-.008,.016)
    # Triple projectors, optic seats and a swept light guide beneath a flush lens
    P=hand(eye)
    frame('Headlamp reveal',black,P,[(-.006,-.002),(-.003,.008),(.002,.009),(.007,.003),(.009,-.006),(.012,-.067)])
    fill('Headlamp bucket',P,carbon,.009,-.062)
    for y,z,r in [(.555,.666,.031),(.638,.674,.035),(.723,.681,.037)]:
        def projector(name,m,profile):
            ring(name,m,[[face(s*(y+rr*cos(t)),z+rr*sin(t),d) for t in angles[::2]] for rr,d in profile],smooth=True,caps=False)
        projector('Projector recess',gun,[(r+.009,-.055),(r+.007,-.02),(r+.003,-.013)])
        projector('Reflector',chrome,[(r+.004,-.015),(r+.001,-.01),(r-.004,-.011),(r-.007,-.027)])
        projector('Optic',optic,[(r-.005,-.021),(.69*r,-.014),(.44*r,-.01),(.15*r,-.008),(.0001,-.008)])
        tube('Halo',white,[face(s*(y+r*cos(t)),z+r*sin(t),-.009) for t in seq(-2.8,1.8,36)],.0016)
    line('Inner eyebrow',silver,hand([(.475,.705),(.686,.727),(.799,.741)]),-.008,.0037)
    signature=hand([(.468,.684),(.517,.627),(.538,.621),(.741,.634),(.76,.644),(.79,.726)])
    line('Light guide casing',chrome,signature,-.009,.012)
    line('Daylight signature',white,signature,-.003,.0071)
    line('Indicator',amber,hand([(.779,.653),(.802,.723)]),-.002,.004)
    fill('Headlamp lens',P,lamp,.002,.008)
    # Raised corner of the lower painted bumper
    grid('Chin surface',blue,seq(.536,.84,34),seq(0,1,8),lambda y,t:face(s*y,.151+t*(.044+.026*ease((y-.59)/.21)),.045*(1-t)*ease((y-.536)/.069)*ease((.84-y)/.036)),s<0)
# aero splitter wraps from fender to fender
def splitter(s):
    P=[(s*1.827,.856),(s*2.05,.896),(s*2.148,.893)]
    P+=[(capx(s,y,.155)+s*(.058+.014*(y/.81)**2),y) for y in seq(.81,0,64)]
    P+= [(x,-y) for x,y in reversed(P[:-1])]
    return P
def blade(name,s,m,z,thick,scale):
    P=splitter(s)
    ring(name,m,[[(x*scale,y*scale,z+dz+.015*(abs(y)/.89)**3) for x,y in P] for dz in [0,thick]],.006)
blade('Chin splitter',1,carbon,.103,.033,1)
blade('Splitter upper',1,blue,.135,.022,.995)
fill('Badge',[(.066,.674),(.035,.643),(0,.636),(-.035,.643),(-.066,.674),(0,.65)],gun,0,.005)
line('Wing crest',silver,[(-.064,.672),(0,.647),(.064,.672)],.009,.0043)





# Close wheel wells at the inboard face.
for k in [-1,1]:
    for s in [-1,1]:
        xx=[x for x in xs if abs(x-k*wb)<ar+.045]
        grid('Inboard splash guard',black,xx,[0,1],lambda x,t:(x,s*.628,blend(.177,arch(x)+.015,t)),s>0)

group('07 • Rear light bar, trunk, exhaust and diffuser')
frame('Boot reveal',blue,back,[(-.015,-.001),(-.006,.007),(.004,.006),(.011,-.007),(.02,-.039)],-1)
fill('Backlight panel',back,carbon,.008,-.027,-1)
boot=[(-.299,.719),(.299,.719),(.358,.674),(.335,.649),(-.335,.649),(-.358,.674)]
fill('Trunk inset',boot,blue,.004,.007,-1)
frame('Trunk moulding',blue,boot,[(.007,.007),(0,.005),(-.01,-.034)],-1)
line('Rear crest',gun,[(-.064,.791),(0,.773),(.064,.791)],.002,.005,-1)
# Integrated deck lip
def lip(t,j):
    y=t*.775
    x=capx(-1,y,.922)
    return (x+j[0],y,.917+(1-.57*t*t)*j[1])
ring('Integrated ducktail',blue,[[lip(t,j) for j in [(.115,-.027),(.1,.001),(.067,.019),(.02,.039),
    (-.014,.051),(-.023,.048),(-.024,.038),(-.006,-.003),(.015,-.03)]] for t in seq(-1,1,108)],smooth=True)
# Shark-fin aerial, mounted to center roof line
ring('Aerial',blue,[[(x+.052*cos(t)*scale,.024*sin(t)*scale,z) for t in angles[::4]] for x,z,scale in
     [(-.652,1.351,1.1),(-.652,1.37,1),(-.672,1.401,.56),(-.701,1.415,.225)]],smooth=True)
# Wraparound valance
def rearbase(y,v):
    u=abs(y)
    zmin=.129+.022*ease((u-.6)/.23)
    zmax=.426-.154*ease((u-.68)/.157)
    z=blend(zmin,zmax,v)
    x=capx(-1,y,z)-.018-.02*sin(pi*v)
    x=blend(x,-2.347+.011*(y/.83)**2,ease((.417-z)/.13)*ease((.838-u)/.16))
    x-=.038*ease((.362-u)/.245)*ease((.32-z)/.115)
    return x,y,z
grid('Diffuser pan',black,seq(-.835,.835,142),seq(0,1,20),rearbase,True)
for t,m,r in [(1,carbon,.016),(.973,gun,.005),(.67,carbon,.008),(.05,carbon,.013)]:
    tube('Valance rail',m,[rearbase(y,t) for y in seq(-.835,.835,114)],r)
for y in [-.275,-.121,.121,.275]:
    ring('Diffuser strake',carbon,[[(-2.409,y+k,.135),(-2.367,y+k,.297),(-2.291,y+k,.298),(-2.183,y+k,.119)]
          for k in [-.011,.011]],.005)
for s in [-1,1]:
    def hand(P):return [(s*y,z) for y,z in P]
    lamp_outline=hand([(.286,.773),(.332,.704),(.745,.697),(.791,.72),(.805,.807),(.368,.808)])
    frame('Tail light bezel',carbon,lamp_outline,[(-.007,-.025),(-.005,.008),(.003,.012),(.012,.004)],-1)
    fill('Smoked ruby lens',lamp_outline,ruby,.007,.005,-1)
    line('Taillight',lit,hand([(.351,.731),(.548,.731),(.721,.738),(.753,.783)]),.012,.01,-1)
    line('Reversing LED',silver,hand([(.377,.716),(.536,.717)]),.012,.005,-1)
    for y in [.364,.489,.614]:
        line('Upper stop lamp',lit,hand([(y,.779),(y+.104,.779)]),.011,.006,-1)
    line('Boot gap',gap,hand([(.565,.922),(.563,.817),(.547,.707),(.505,.635),(.44,.618),(0,.618)]),.015,.003,-1)
    P=hand([(.368,.357),(.678,.35),(.629,.386),(.344,.397)])
    def reflex(y,z,d):
        return (rearbase(y,(z-.129)/.297)[0]-d,y,z)
    ring('Reflector rim',carbon,[[reflex(y,z,d) for y,z in outline(P,w)] for w,d in
        [(-.009,-.03),(-.005,.007),(.001,.009),(.003,.005)]],smooth=True,caps=False)
    grid('Reflector',ruby,seq(0,1,25),seq(0,1,6),lambda u,v:reflex(s*blend(.368-.024*v,.678-.049*v,u),blend(.357-.007*u,.397-.011*u,v),.006))
    tube('Reflector stripe',red,[reflex(y,z,.009) for y,z in path(hand([(.383,.376),(.637,.369)]),24)],.005)
    P=hand([(.367,.292),(.636,.292),(.65,.144),(.342,.144)])
    ring('Exhaust outlet',gap,[[(x,y,z) for y,z in P] for x in [-2.356,-2.221]],.009)
    ring('Exhaust surround',carbon,[[(x,y,z) for y,z in contour(P,w)] for x,w in [(-2.312,-.024),(-2.362,-.005),(-2.364,.002),(-2.352,.01)]],smooth=True,caps=False)
    for y in [.425,.566]:
        def tip(name,m,profile):
            ring(name,m,[[(-2.294-d,s*y+r*cos(t),.217+r*sin(t)) for t in angles[::2]] for r,d in profile],smooth=True,caps=False)
        tip('Tailpipe',chrome,[(.058,-.096),(.058,.091),(.056,.094),(.051,.094),(.048,.088),(.048,.081)])
        tip('Inner sleeve',gap,[(.049,.088),(.047,.077),(.001,.073)])
    # rear brake extractors
    P=hand([(.746,.461),(.797,.635),(.842,.639),(.802,.458)])
    fill('Rear duct',P,gap,.003,.009,-1)
    frame('Vertical duct return',blue,P,[(-.025,-.002),(-.008,.024),(.003,.022),(.008,.009)],-1)
    for j in range(6):
        z=.487+j*.024
        line('Rear duct vane',carbon,hand([(.762+j*.006,z),(.799+j*.006,z)]),.014,.004,-1)

    tube('Rear side reflector',ruby,[(x,s*sy(x,z),z) for x,z in path([(-1.896,.289),(-1.877,.428)],18)],.009)
    tube('Skirt end cap',carbon,[(-1.837-.278*t,s*(.858+.026*sin(pi*t)),.148+.039*t) for t in seq(0,1,24)],.017)

tube('Filler door seam',gap,[(x,sy(x,z)+.001,z) for a in angles
      for x,z in [(-1.788+.092*cos(a)+.024*sin(a),.797+.078*sin(a))]],.0022,True)

# Sweep the outer corners around the fenders, carrying the trims along with the skin.
import numpy as np
def fade(v):
    a=np.clip(v,0,1)
    return a*a*(3-2*a)
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    verts=ob.data.vertices
    v=np.empty(3*len(verts),dtype=np.float32)
    verts.foreach_get('co',v)
    x,y,z=v.reshape((-1,3)).T
    x-=.087*fade((x-1.86)/.34)*fade((np.abs(y)-.52)/.325)*fade((z-.42)/.256)
    x+=.058*fade((-x-1.92)/.25)*fade((np.abs(y)-.51)/.34)*fade((z-.41)/.24)
    verts.foreach_set('co',v)
    ob.data.update()

import sys
from pathlib import Path
