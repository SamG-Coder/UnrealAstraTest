"""Create the silver fastback in BlenderCLI. Run from any directory."""
import bpy,sys,bl_shape
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *
from bl_shape.rails import Spline
bpy.ops.wm.read_factory_settings(use_empty=True)
C=Model('GT')
def fin(c,r=.32,m=.6,g=.012):return surface(c,r,m,g,'Gloss')
paint=fin('64686f',.245,.555)
black=surface('17181b',.38,.42)
gasket=surface('0a0b10',.56,.03)
rubber=surface('18191c',.73,.01)
carbon=fin('303039',.28,.66)
alloy=fin('949996',.19,.88)
steel=surface('8c8c85',.28,.87)
glass=fin('202327',.134,.44)
led=surface('ff0715',.19,.045,9.8)
red=surface('a60009',.25,.18,.79)
white=surface('d9eaff',.18,.1,11)
def curve(t,x,y):
    return Spline(np.asarray(x),np.asarray(y)[:,None])(np.array([t]))[0,0]
def patch(name,arr,mat,flip=False,steps=4):
    # Intersecting longitudinal and lateral guide curves, with matching knots.
    rows=np.array(arr)
    v,f=bl_shape.network(rows,rows.transpose(1,0,2),u=steps,v=steps)
    skin=v.reshape((len(rows)-1)*steps+1,(len(rows[0])-1)*steps+1,3)
    C.grid(skin,mat,flip=flip,tag=name)
def line(points,r,mat,tag='Trim',n=12):C.pipe(points,r,mat,n,tag)
def end(y,z):
    return -2.261+.102*y*y+.243*y**8+.592*(z-.524)**2-.031*math.exp(-((z-.712)/.064)**2)-.042*math.exp(-((z-.449)/.083)**2)+.11*max(0,.36-z)
def back(y,z,out=0):return (end(y,z)-out,y,z)
def xs(x,y,z):
    if x< -1.67:return x+(end(y,z)+2.292)*((-1.67-x)/.622)**2
    if x>1.72:return x-(.224*y*y+.151*y**6+.253*(z-.402)**2+1.01*max(0,z-.442)**1.21)*((x-1.72)/.58)**2
    return x
def flank(x):
    return .912+.097*math.exp(-((x+1.31)/.72)**2)+.073*math.exp(-((x-1.28)/.65)**2)-.052*math.exp(-((x-2.27)/.27)**2)
def ztop(x):
    return .875+.064*math.exp(-((x+1.37)/.71)**2)-.13*math.exp(-((x-1.72)/.70)**2)-.21*max(0,x-1.74)**1.3
def deck(x,t):
    return ztop(x)+.051*math.exp(-((abs(t)-.79)/.16)**2)-.086*t**6+.062*math.exp(-((abs(x)-1.31)/.55)**2)*t*t
X=np.linspace(-2.292,2.30,291)
T=np.linspace(-.995,.995,79)
P=[];sides=[[],[]]
for x in X:
    w=flank(x)
    def point(t):
        z=deck(x,t)
        y=w*t*.944
        return xs(x,y,z),y,z
    P.append([point(t) for t in T])
    for j,k in enumerate([-1,1]):
        a=point(T[-1]*k)
        diff=min(abs(x+1.36),abs(x-1.34))
        low=.157+.01*cos(x*3)
        if diff<.404:low=.354+sqrt(.404**2-diff**2)
        h=a[2]
        row=[a]
        for q,t in [(.975,.04),(.993,.111),(1,.26),(.997,.51),(.973,.77),(.918,1)]:
            z=h*(1-t)+low*t
            y=k*w*q
            row.append((xs(x,y,z),y,z))
        sides[j].append(row)
# Preserve the shoulder pressings, but leave a full-width opening for the cabin.
first,last=np.searchsorted(X,[-1.18,.81])
P=np.array(P)
C.grid(P[:first+1],paint,tag='Rear parcel deck')
C.grid(P[last:],paint,tag='Scuttle and bonnet')
for strip in (P[first:last+1,:11],P[first:last+1,-11:]):
    C.grid(strip,paint,tag='Waist rail')
    edge=strip[:,10 if strip[0,0,1]<0 else 0]
    C.grid([edge,edge*[1,.982,0]+[0,0,.31]],black,tag='Door lining')
for endrow in (P[first],P[last]):
    edge=endrow[10:-10]
    C.grid([edge,edge*[1,1,0]+[0,0,.24]],black,tag='Cabin bulkhead')
for j,skin in enumerate(sides):C.grid(skin,paint,flip=j==0,tag='Rear quarter '+str(j))
# Continuous quarter-to-quarter rear panel follows both fender ends.
rows=[]
for y in np.linspace(-.896,.896,139):
    h=deck(-2.292,abs(y)/(.944*flank(-2.292)))
    rows.append([back(y,z)for z in np.linspace(.148+.06*(y/.9)**8,h,64)])
C.grid(rows,paint,flip=True,tag='Tail / stamped bumper')
for j,k in enumerate([-1,1]):
    tail=[]
    for x,y,z in sides[j][0]:
        tail.append([(x,y,z),back(k*.896,z),back(k*.882,z)])
    C.grid(tail,paint,flip=k<0,tag='Tail / corner')
C.grid([[(xs(2.30,y,z),y,z)for z in np.linspace(.151,deck(2.30,y/.83),26)]for y in np.linspace(-.844,.844,97)],paint,tag='Front valance')
C.box((0,0,.143),(3.94,1.61,.075),gasket,tag='Floor')
def belt(y):
    t=y/.89
    return .742+.013*t*t+.035*t**8-.013*math.exp(-((abs(y)-.615)/.096)**2)
def sweep(label,low,high,offset,mat,span=.898):
    sections=[]
    for y in np.linspace(-span,span,161):
        t=y/span
        sections.append([back(y,belt(y)+q*(1-.39*t**12),offset+.004*sin((q-low)/(high-low)*pi))for q in np.linspace(low,high,7)])
    C.grid(sections,mat,flip=True,tag=label)
sweep('Full width recess',-.041,.035,.009,gasket)
sweep('Smoked red housing',-.030,.021,.018,red,.883)
sweep('Light guide',-.0068,.0068,.026,led,.874)
sweep('Lid trailing edge',.028,.049,.016,carbon,.861)
for k in [-1,1]:
    for y in np.linspace(.618,.869,36):
        y*=k
        line([back(y,belt(y)-.019,.025),back(y+.002*k,belt(y)+.009,.025)],.00155,red,'Lens optics',6)
    line([back(k*y,belt(k*y)-.023,.021)for y in np.linspace(.6,.864,42)],.0043,red,'Indicator wrap')
    # A flush horizontal return follows the stamped rear quarter.
    line([back(k*y,.447+.03*(y/.87)**4,.012)for y in np.linspace(.47,.878,27)],.0031,black,'Bumper crease')
    line([back(k*y,.406+.03*(y/.87)**4,.017)for y in np.linspace(.659,.834,22)],.0126,black,'Reflector seals')
    line([back(k*y,.406+.03*(y/.87)**4,.027)for y in np.linspace(.659,.834,22)],.006,red,'Reflectors')
# A continuous recessed grille with filleted outer ends, split cooling passages and return lips.
for j,(width,d,finish) in enumerate([(.868,.014,carbon),(.845,.023,gasket)]):
    g=[]
    for t in np.linspace(-1,1,115):
        lo=.14+.056*t**4+.038*t**16+j*.018
        hi=.414-.049*t**10-j*.018
        g.append([back(width*t,z,d)for z in np.linspace(lo,hi,19)])
    C.grid(g,finish,flip=True,tag='Rear apron')
for k in [-1,1]:
    for row in range(4):
        z=.235+row*.039
        line([back(k*y,z+.029*y*y,.034) for y in np.linspace(.245,.792,29)],.008,carbon,'Slotted returns')
    for u in range(19):
        y=.257+.028*u
        line([back(k*y,z,.033)for z in [.207,.252,.306,.379]],.0023,black,'Recess mesh',5)
    for y in [.136,.306,.723]:
        C.box((-2.094,k*y,.13),(.306,.012,.068),black,tag='Venturi strakes')
    # Open rolled pipe rim and stepped internal lining. No capped silver cylinders.
    for l,(section,mat) in enumerate([([(-2.088,.084),(-2.345,.09),(-2.355,.087),(-2.356,.079)],alloy),([(-2.356,.079),(-2.344,.075),(-2.093,.064)],black)]):
        C.grid([[(x+.024*sin(t),k*.529+r*1.126*cos(t),.197+r*sin(t)) for x,r in section]for t in np.linspace(0,2*pi,75)],mat,flip=True,tag='Rolled tip' if not l else 'Pipe interior')
    line([(-2.179,.529*k,.197),(-2.286,.529*k,.197)],.074,gasket,'Exhaust recess',64)
    C.grid([[(x,k*(.855+y),.127+z)for y,z in [(0,.078),(.065,.053),(.101,.014),(.098,0),(.038,-.008)]]for x in np.linspace(-.978,.958,44)],carbon,flip=k<0,tag='Sill')
# Registration mount is down in the black section of the valance.
C.box((-2.302,0,.316),(.071,.394,.21),gasket,tag='Plate recess')
C.panel([(-2.341,.175,.235),(-2.341,-.175,.235),(-2.341,-.175,.403),(-2.341,.175,.403)],surface('d4eaff',.38,.12,2.09,tex='Plate'),tag='Registration')
for y in [-.093,.093]:
    C.box((-2.339,y,.419),(.04,.058,.016),black,tag='Number illumination')
    C.box((-2.357,y,.416),(.008,.031,.005),white,tag='Plate LED')
# The badge is machined lettering, spaced on the curvature of the boot.
for j,glyph in enumerate('V E L A R E'.split()):
    font=bpy.data.curves.new('Badge','FONT')
    font.body=glyph;font.align_x='CENTER';font.align_y='CENTER'
    font.size=.046;font.extrude=.002;font.bevel_depth=.00075;font.bevel_resolution=3
    obj=bpy.data.objects.new('Metal letter',font);bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    me=obj.to_mesh();me.calc_loop_triangles()
    points=[back((j-2.5)*.084+v.co.x*1.58,.632+v.co.y,.005+v.co.z) for v in me.vertices]
    C.add(points,[list(t.vertices)[::-1] for t in me.loop_triangles],carbon,label='Inlaid badge')
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
# Independent lower lamp shoulder and panel gap.
line([back(y,.515-.023*math.cos(y*3.5),.002)for y in np.linspace(-.873,.873,99)],.0024,black,'Rear panel crease')
# Twin louvred engine cover.
def lid(x,y,h=0):return (x,y,deck(x,y/.917)+h)
C.grid([[lid(x,y,.013) for y in np.linspace(-.515,.515,13)] for x in np.linspace(-2.098,-1.48,12)],black,tag='Engine lid')
for x in np.linspace(-2.043,-1.525,10):
    for k in (-1,1):
        # Folded graphite vanes with a small rolled trailing edge.
        C.grid([[lid(x+u,k*y,z)for u,z in [(-.019,.019),(-.016,.022),(.007,.042),(.016,.044),(.019,.042)]] for y in np.linspace(.034,.497,33)],surface('282c32',.58,.24,.013,'Leaves'),flip=k>0,tag='Cooling vanes')
for y in [-.52,0,.52]:line([lid(x,y,.036) for x in np.linspace(-2.12,-1.464,17)],.015,paint,'Vent frame')
for x in [-2.116,-1.48]:line([lid(x,y,.035) for y in np.linspace(-.52,.52,29)],.014,paint,'Vent frame')
# Greenhouse and separate inset glazing.
stations=[(-1.592,.915,.687),(-1.31,1.057,.731),(-.974,1.221,.71),(-.55,1.319,.678),(-.19,1.342,.683),(.197,1.31,.695),(.645,1.12,.756),(1.103,.858,.796),(1.233,.808,.742)]
def roofpoint(x,h,w,t,dz=0):
    return [x,t*w,h-(h-.82)*(.10*t*t+.91*t**8)+dz]
panes=Model('GT_Glass')
clear=surface('6f929b',.146,0,.012,'Pane')
sideglass=surface('597787',.172,0,.012,'Pane')
spl=Spline(np.arange(len(stations)),np.array(stations))
def roof(u,t,d=.0):
    x,z,w=spl(np.atleast_1d(u))[0]
    return np.array(roofpoint(x,z,w,t,d))
def main_width(u):
    return np.interp(u,[2.637,5.06],[.655,.732])*(.94+.05*cos(u))
def side_top(u):
    q=max(.08,min(1,(u-1.37)*.73,(7-u)*.73))
    return .983-.226*q
# Adjacent panels sample the same boundary at every station. No metal behind glass.
cuts=[0,1.19,1.48,2.637,5.06,6.94,7.02,8]
for lo,hi in zip(cuts,cuts[1:]):
    U=np.linspace(lo,hi,max(5,round((hi-lo)*29)))
    wind=1.19<=lo<2.637 or 5.06<=lo<7.02
    side=1.48<=lo<6.94
    def panel_rows(a,b,n):
        return [[roof(u,t) for t in np.linspace(a(u),b(u),n)] for u in U]
    crown=panel_rows(lambda u:-main_width(u),main_width,55)
    obj=panes if wind else C
    obj.grid(crown,clear if wind else paint,tag=('Rear glass' if lo<3 else 'Windscreen') if wind else 'Roof pressing')
    if wind:
        for i in [0,-1]:
            line([row[i] for row in crown],.009,gasket,'Screen surround')
        if lo in (1.19,5.06):line(crown[0],.011,gasket,'Lower seal')
        if hi in (2.637,7.02):line(crown[-1],.011,gasket,'Upper seal')
    for k in [-1,1]:
        def ribbon(obj,a,b,n,material,name):
            pts=panel_rows(lambda u:k*a(u),lambda u:k*b(u),n)
            obj.grid(pts,material,flip=k<0,tag=name)
            return pts
        ribbon(C,main_width,side_top,13,paint,'Cantrail')
        pts=ribbon(panes if side else C,side_top,lambda u:.991,23,sideglass if side else paint,'Door glass' if side else 'Pillar')
        ribbon(C,lambda u:.991,lambda u:1.,3,gasket,'Belt moulding')
        if side:
            for t in (0,-1):line([row[t] for row in pts],.011,black,'Window seal')
            if lo==1.48:line(pts[0],.012,gasket,'Quarter seal')
            if hi==6.94:line(pts[-1],.012,gasket,'Quarter seal')
for u in np.linspace(1.31,2.51,10):
    line([roof(u,t,.0016) for t in np.linspace(-main_width(u),main_width(u),37)],.00047,black,'Heater',6)
# High-backed sports seats with stitched bolsters, dark inner trims and dashboard.
hide=surface('704938',.57,.012,.081,'Leaves')
leather=surface('393c40',.49,.036,.063,'Leaves')
welt=surface('aa8668',.64,.02,.09)
def cushion(label,center,radii,rake,material):
    def sp(v):return math.copysign(abs(v)**.56,v)
    def pos(a,b):
        z=radii[2]*sp(sin(b))
        return [center[0]+radii[0]*sp(cos(a))*sp(cos(b))+z*rake,center[1]+radii[1]*sp(sin(a))*sp(cos(b)),center[2]+z]
    C.grid([[pos(a,b) for b in np.linspace(-pi/2,pi/2,21)] for a in np.linspace(-pi,pi,41)],material,tag=label)
for k in [-1,1]:
    y=.352*k
    cushion('Seat base',(-.048,y,.391),(.275,.241,.073),0,hide)
    cushion('Seat shell',(-.327,y,.72),(.081,.247,.303),-.31,leather)
    cushion('Sport backrest',(-.262,y,.72),(.068,.187,.284),-.31,hide)
    cushion('Head restraint',(-.424,y,1.093),(.081,.156,.113),-.17,hide)
    for side in [-1,1]:
        cushion('Shoulder bolster',(-.218,y+side*.193,.731),(.091,.052,.27),-.306,hide)
        line([(-.129-z*.309,y+side*.192,.73+z) for z in np.linspace(-.18,.18,16)],.002,welt,'Piping',7)
    for z in np.linspace(.58,.85,6):
        line([(-.197-(z-.72)*.31,y+t,z-.16*abs(t)) for t in np.linspace(-.125,.125,17)],.0022,leather,'Quilting',6)
cushion('Dashboard',(.58,0,.738),(.24,.653,.123),0,leather)
cushion('Console',(.016,0,.425),(.54,.102,.111),0,leather)
cushion('Instrument cowl',(.445,-.352,.842),(.137,.227,.083),0,black)
line([(.285+.034*sin(t),-.352+.173*cos(t),.785+.16*sin(t)) for t in np.linspace(0,2*pi,65)],.018,leather,'Wheel grip',16)
line([(.446,-.352,.695),(.285,-.352,.785)],.046,black,'Steering column')
for a in [0,pi,1.5*pi]:
    line([(.285,-.352,.785),(.285+.034*sin(a),-.352+.165*cos(a),.785+.15*sin(a))],.022,carbon,'Wheel spoke')
for k in (-1,1):
    line([roof(3.61,k*t) for t in np.linspace(side_top(3.61),.991,21)],.019,gasket,'Pillar')
    line([(.625,k*.753,.928),(.57,k*.95,1.014)],.023,black,'Mirror arms')
    C.grid([[ (.575+.083*cos(a)*cos(b),k*(1.018+.116*sin(b)),1.04+.062*sin(a)*cos(b)) for a in np.linspace(0,2*pi,32)]for b in np.linspace(-1.55,1.55,25)],paint,flip=k<0,tag='Mirrors')
    C.grid([[(.512-.013*q,k*(1.019+.088*q*cos(a)),1.04+.049*q*sin(a)) for a in np.linspace(0,2*pi,40)]for q in np.linspace(.01,1,9)],glass,flip=k>0,tag='Mirror inserts')
    line([(-.61,k*.914,.765),(-.421,k*.923,.765)],.018,black,'Flush pull')
    for x in [-.796,.826]:
        line([(x,k*flank(x)*q,z)for q,z in [(.971,.25),(.996,.476),(1,.66),(.991,.775),(.955,.84)]],.004,gasket,'Panel gap',6)
    for x in [-1.36,1.34]:
        line([(x+.398*cos(a),k*(flank(x+.398*cos(a))*.978),.354+.398*sin(a))for a in np.linspace(-.42,pi+.42,58)],.012,black,'Wheel arch liner')
# Curved carbon aerofoil with separate saddles and end plates.
for k in [-1,1]:
    line([(-1.914,k*.568,.921),(-1.96,k*.561,1.087),(-2.09,k*.555,1.15)],.031,black,'Wing uprights',10)
    C.box((-1.956,k*.567,.957),(.218,.06,.043),carbon,tag='Wing stay')
    C.box((-2.042,k*.976,1.151),(.262,.03,.118),carbon,rot=k*.096,tag='Wing fence')
for side in [0,1]:
    patch('Aerofoil',[[[-2.174+.264*t+.056*y*y,y,1.177-.043*t+.027*y*y-.025*side+.012*sin(pi*t)]for y in np.linspace(-.978,.978,7)]for t in np.linspace(0,1,4)],carbon,flip=side==1)
for t in [0,1]:
    line([(-2.174+.264*t+.056*y*y,y,1.165-.043*t+.027*y*y)for y in np.linspace(-.978,.978,37)],.015,black,'Aerofoil')
def nose(y,z,out=.012):
    return xs(2.30,y,z)+out,y,z
for k in [-1,1]:
    # Connect skin to front corners at the actual terminal shoulder cross-section.
    last=np.array(sides[int(k==1)][-1])
    q=[]
    for x,y,z in last:
        inn=k*.807
        zi=min(z,deck(2.3,inn/.83))
        q.append([(x,y,z),nose((y+inn)*.5,z,.006),nose(inn,zi,0)])
    C.grid(q,paint,flip=k>0,tag='Front corner')
    # Oval projector buckets follow the swept fenders.
    def lamp(a,b,d):
        y=k*(.628+.176*a)
        z=.546+.073*b+.013*a
        x=xs(2.3,y,z)+d-.031
        return x,y,z
    ring=np.linspace(0,2*pi,45)
    r=np.linspace(.004,1,10)
    group=[[lamp(q*cos(a),q*sin(a),.057-.02*q*q) for a in ring] for q in r]
    C.grid(group,glass,flip=k<0,tag='Oval lamp lenses')
    line(group[-1],.008,gasket,'Headlight seals')
    for z in (-.29,.19):
        line([lamp(t,z,.066-.02*t*t)for t in np.linspace(-.731,.725,23)],.0076,white,'Ice LED',9)
    line([(xs(x,k*y,z),k*y,z+.003) for x,y in zip(np.linspace(1.12,2.224,24),np.linspace(.574,.429,24))for z in [deck(x,y/(flank(x)*.944))]],.0034,black,'Hood shutline',5)
    line([(xs(2.224,k*y,z),k*y,z+.003)for y in np.linspace(0,.429,20) for z in [deck(2.224,y/(flank(2.224)*.944))]],.0034,black,'Hood shutline',5)
    def vent(t,h,d=.018):
        y=k*(.531+.304*t+.08*h*(1-t))
        return nose(y,.162+h*.229+.034*t,d)
    C.grid([[vent(t,h) for h in np.linspace(0,1,6)]for t in np.linspace(0,1,17)],gasket,flip=k==-1,tag='Side intake')
    for h in (.16,.435,.736):
        line([vent(t,h,.036) for t in np.linspace(.061,.946,13)],.012,carbon,'Louvres',7)
        line([vent(t,h,.047) for t in np.linspace(.071,.926,13)],.003,steel,'Louvre edge',5)
    for u in (0,1):line([vent(t,u,.023) for t in np.linspace(0,1,15)],.012,black,'Intake frame')
def grill(t,v):
    return nose(t*(.51+.067*v),.167+v*.219,.018)
C.grid([[grill(t,v)for v in np.linspace(0,1,8)]for t in np.linspace(-1,1,24)],gasket,tag='Center intake')
for v in np.linspace(.03,.992,17):line([(x+.006,y,z)for t in np.linspace(-1,1,24)for x,y,z in [grill(t,v)]],.0033,black,'Grille fins',5)
for t in np.arange(-.995,1,.06):line([grill(t,0),grill(t,1)],.0033,black,'Grille ribs',4)
for h in [0,1]:line([grill(t,h)for t in np.linspace(-1,1,36)],.011,carbon,'Mouth surround')
C.grid([[nose(y,.133+.035*y*y,d)for y in np.linspace(-.887,.887,60)]for d in np.linspace(-.23,.112,8)],carbon,tag='Splitter')
line([nose(y,.133+.035*y*y,.112)for y in np.linspace(-.887,.887,60)],.015,black,'Splitter edge')

# Tapered side inlets, machined edge and rounded turn-under on the rear door.
for k in (-1,1):
    def sideintake(u,t,h=0):
        x=-.846+.114*u+.189*t-.029*sin(pi*t)
        return x,k*(flank(x)*(.981+.026*sin(t*2.327))+h),.284+.393*t-.024*cos(pi*u)
    C.grid([[sideintake(u,t,.014)for t in np.linspace(0,1,21)]for u in np.linspace(0,1,14)],gasket,flip=k>0,tag='Ram air intake')
    for u in (0,1):line([sideintake(u,t,.02)for t in np.linspace(0,1,19)],.008,paint,'Intake rim')
    for t in np.linspace(.105,.925,10):line([sideintake(u,t,.019)for u in np.linspace(.045,.947,10)],.0055,black,'Intake louvres')
    for x in [-1.36,1.34]:
        for rad,zoff,mat in [(.404,0,paint),(.381,-.002,gasket)]:
            arc=np.linspace(-.12,pi+.12,93)
            C.grid([[(x+rad*cos(a),k*(flank(x+rad*cos(a))*.977+b),.354+rad*sin(a)+zoff) for b in np.linspace(-.103,.015,5)]for a in arc],mat,flip=k<0,tag='Rolled arch')
C.export()
panes.export()
objects=C.blender(True)+panes.blender(True)
# One rotational asset, instanced at the four suspension hardpoints.
W=Model('Rim')
def lathe(section,mat,name):
    W.grid([[(r*cos(t),y,r*sin(t)) for y,r in section]for t in np.linspace(0,2*pi,129)],mat,flip=True,tag=name)
lathe([(-.139,.241),(-.144,.313),(-.118,.347),(-.088,.354),(.086,.354),(.124,.344),(.14,.312),(.137,.242)],rubber,'Tyre')
for y in [-.066,-.034,.034,.066]:lathe([(y-.004,.355),(y+.004,.355)],gasket,'Treads')
lathe([(-.134,.247),(.14,.247),(.145,.266),(.141,.275),(.127,.276),(.113,.251)],alloy,'Turned lip')
W.pipe([(0,-.11,0),(0,.079,0)],.221,steel,52,'Brake disc')
W.pipe([(0,.066,0),(0,.15,0)],.069,carbon,32,'Hub')
for a in np.arange(10)*pi/5:
    for side in (-1,1):
        W.pipe([(.055*cos(a),.135,.055*sin(a)),(.146*cos(a+.045),.122,.146*sin(a+.045)),(.25*cos(a+.103*side),.142,.25*sin(a+.103*side))],[.017,.014,.008],alloy,6,'Split spokes')
    W.pipe([(.042*cos(a),.132,.042*sin(a)),(.042*cos(a),.158,.042*sin(a))],.007,steel,8,'Lugs')
for j in range(68):
    theta=j*2*pi/68
    for s in [-1,1]:
        W.pipe([(.3547*cos(theta+k*.021),s*d,.3547*sin(theta+k*.021))for k,d in [(0,.018),(1,.06),(1.67,.095)]],.00185,gasket,6,'Chevron grooves')
    for r in [.179,.203]:
        x,z=r*cos(theta+r*.2),r*sin(theta+r*.2)
        W.pipe([(x,.078,z),(x,.081,z)],.0042,gasket,8,'Disc drillings')
# Machined brake discs, tyre shoulder rings and inner wheel barrels.
for r in [.245,.281,.305,.322]:
    W.pipe([(r*cos(t),.1397 if r<.313 else .136,r*sin(t)) for t in np.linspace(0,2*pi,160)],.0015,black if r>.27 else steel,6,'Sidewall ribs')
for theta in np.linspace(0,2*pi,95,endpoint=False):
    W.pipe([(.348*cos(theta+.017),.11,.348*sin(theta+.017)),(.324*cos(theta),.136,.324*sin(theta))],.0014,gasket,5,'Sidewall bevel')
lathe([(-.136,.229),(.118,.229)],carbon,'Inner rim')
W.export()
wheels=W.blender(True)
for j,(x,y) in enumerate([(-1.36,.859),(-1.36,-.859),(1.34,.847),(1.34,-.847)]):
    for obj in wheels:
        instance=obj.copy() if j!=3 else obj
        if j!=3:bpy.context.collection.objects.link(instance)
        instance.location=(x,y,.355)
        instance.rotation_euler.z=pi if y<0 else 0
print('preflight',bl_shape.preflight())
print('GT',len(objects), 'body pieces')
for asset in bpy.data.images:
    if asset.source=='FILE' and asset.filepath:
        filename=Path(bpy.path.abspath(asset.filepath))
        blob=filename.read_bytes()
        asset.filepath='//Maps/'+filename.name
        asset.pack(data=blob,data_len=len(blob))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Fastback.blend'),compress=True,relative_remap=False)
