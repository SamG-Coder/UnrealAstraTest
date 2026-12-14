"""Assemble the city as instanced meshes, an editable Blender collection library and a route."""
import bpy,sys,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from route import *
import bl_shape
bpy.ops.wm.read_factory_settings(use_empty=True)
rand=random.Random(4128)
models={}
objects=[]
lamps=[]
def keep(model):
    if model.name in models:
        raise ValueError('Duplicate mesh name: '+model.name)
    models[model.name]=model
    return model
def place(name,p,r=0,scale=1):
    if isinstance(scale,(float,int)):scale=(scale,)*3
    objects.append((name,*p,r,*scale))
def along(name,d,lateral,up=0,r=0,scale=1):place(name,xyz(d,lateral,up),yaw(d)+r,scale)
def beacon(p,temp,side):
    lamps.append((*p,temp,side))
    place('Star'+str(temp),p,0,1.0)
stone=surface('807c77',.75,.05,.025)
metal=surface('7f8589',.4,.67,.02)
black=surface('262933',.47,.4,.035)
pale=surface('e8e4cc',.47,.02,.3)
yellow=surface('ffb61a',.46,0,.4)
teal=surface('16ff9e',.42,0,9)
red=surface('ff1610',.2,.1,11)
bright=surface('d5ebff',.4,.11,11)
warm=surface('ffa348',.47,0,8)
navy=surface('112030',.6,0,.17)
def face(M,x,y,z,w,h,mat,rev=False):
    dy=w*(-.5 if rev else .5)
    M.panel([(x,y+dy,z-h*.5),(x,y-dy,z-h*.5),(x,y-dy,z+h*.5),(x,y+dy,z+h*.5)],mat)
def roadside():
    for t,hue in enumerate([bright,warm]):
        M=keep(Model('Pole'+str(t)))
        M.pipe([(0,0,0),(0,0,.405),(0,0,8.4),(0,-.048,8.76),(0,-.21,9.09),(0,-.497,9.321),(0,-1.2,9.64),(0,-3.32,9.98)],[.141,.129,.075,.073,.071,.068,.065,.043],metal,12)
        M.box((0,0,.075),(.45,.42,.16),black)
        M.pipe([(0,0,.12),(0,0,.92)],[.185,.145],metal,9)
        M.box((0,-3.62,9.98),(.425,1.14,.148),metal)
        M.box((0,-3.67,9.89),(.376,.89,.065),hue)
        if t:
            for key,parts in list(M.groups.items()):
                for v,tr in list(parts)[3:]:
                    mirror=v.copy()
                    mirror[:,1]*=-1;mirror[:,4]*=-1
                    # Mirror just the curved top. Single base and shaft.
                    M.add(mirror[:,:3],tr[:,::-1],surface(mirror[:,10:13],mirror[0,13],mirror[0,9],mirror[0,8]),mirror[:,3:6],mirror[:,6:8])
            M.pipe([(0,.035,8.1),(0,.05,8.69),(0,.18,9.04),(0,.43,9.29),(0,1.24,9.64),(0,3.32,9.98)],[.076,.074,.073,.065,.056,.044],metal,16)
        star=keep(Model('Star'+str(t)))
        glow=surface('d3e6ff' if t==0 else 'ffae61',.5,0,2.25,'Glow','Corona')
        face(star,0,0,0,5.8,5.8,glow)
    for i in [0,1,2,3]:
        M=keep(Model('Board'+str(i)))
        M.box((.075,0,0),(.16,5.85,2.984),black)
        face(M,-.011,0,0,5.817,2.927,surface('ffffff',.59,0,1.05,tex='Sign'+str(i)))
        for y in [-2.31,0,2.31]:
            M.box((-.54,y,-1.516),(1.27,.048,.055),metal)
            M.box((-1.14,y,-1.485),(.25,.454,.144),black)
            M.box((-1.14,y,-1.41),(.21,.401,.032),bright)
        for y in [-2,-1,0,1,2]:M.box((.231,y,0),(.093,.063,2.9),metal)
    M=keep(Model('Gantry'))
    for x in (.152,.87):
        for y in (-6.34,6.34):
            M.pipe([(x,y,-.52),(x,y,8.34)],.119,metal)
            M.box((x,y,.44),(.41,.421,.55),metal)
        for z in (7.25,8.19):M.pipe([(x,-6.7,z),(x,6.7,z)],.091,metal)
        for i in range(16):
            y=-6.34+i*.792
            M.pipe([(x,y,7.28 if i%2==0 else 8.19),(x,y+.79,8.19 if i%2==0 else 7.28)],.04,metal,6)
    M=keep(Model('Signal'))
    M.pipe([(0,6.27,0),(0,6.27,7.25)],.11,metal)
    M.pipe([(0,6.27,7.19),(0,-5.56,7.19)],.093,metal)
    for y in [-3.8,0,3.8]:
        M.box((-.1,y,6.556),(.35,.492,1.49),black)
        for i in range(3):
            z=6.081+.454*i
            M.pipe([(-.27,y,z),(-.471,y,z)],.176,black,16)
            M.pipe([(-.474,y,z),(-.501,y,z)],.141,teal if i==0 else navy,18)
        face(M,-.512,y,6.081,2.22,2.22,surface('2dff84',.5,0,1.52,'Glow','Corona'))
    M=keep(Model('Chevron'))
    M.box((0,0,1.28),(.065,.083,2.56),metal)
    M.box((0,0,2.257),(.081,.86,1.07),yellow)
    for s in (-1,1):
        a=np.array([[-.052,-.374,2.25],[-.052,.056,2.25],[-.052,.405,2.25+s*.489],[-.052,-.031,2.25+s*.489]])
        M.panel(a if s<0 else a[::-1],black)
    M=keep(Model('Floor'))
    M.panel([(-1700,-2550,-.742),(3400,-2550,-.742),(3400,2550,-.742),(-1700,2550,-.742)],surface('34383b',.75,.04,.089,'Road','Tarmac'),[[0,0],[511,0],[511,511],[0,511]])
    place('Floor',(0,0,0))
    sky=keep(Model('Sky'))
    sky.grid([[(2970*cos(e)*cos(az),2970*cos(e)*sin(az),2970*sin(e)) for e in np.linspace(-1.567,1.567,48)] for az in np.linspace(0,2*pi,129)],surface('ffffff',.5,0,2.78,'Sky','Midnight'),flip=True)
    shade=keep(Model('Shade'))
    shade.panel([(-3,-1.6,0),(3,-1.6,0),(3,1.6,0),(-3,1.6,0)],surface('030204',1,0,0,'Shadow','Shade'))
    for s in list(range(-108,1110,36))+list(range(1117,1484,24))+list(range(1494,2016,36)):
        t=int(370<=s<=1090 and not 769<=s<=849)
        for k in [-1,1]:
            d=s+(18 if k<0 else 0)
            if (876<d<951 and k>0) or (965<d<1520 and k<0) or (t and k==1 and d<905):continue
            w=width(d)
            along('Pole'+str(t),d,k*(w+.252),0,0 if k==1 else pi)
            beacon(xyz(d,k*(w+.252-3.67),9.77),t,k)
        if t and s<905:
            beacon(xyz(s+18,-width(s+18)-3.922,9.77),1,1)
        if s<324 or 905<=s<992:
            along('Pole'+str(t),s,opposite(s)-6.355,0,pi)
            beacon(xyz(s,opposite(s)-2.67,9.79),t,-1)
    for s,i in [(395,0),(601,2),(846,0),(1640,2)]:
        along('Gantry',s,0)
        for dy in [-1,1]:along('Board'+str(i+(1 if dy==1 else 0)),s-1,dy*3.014,7.39)
    for d in [325,702,1630]:along('Signal',d,0)
    for s in range(1203,1315,26):along('Chevron',s,width(s)+.193,0,-.386)

    for s in range(-106,2040,9):
        if 363<s<785 or s>1174:continue
        for side in [-1,1]:
            if side==-1 and 887<s<1450:continue
            y=side*(rand.uniform(10.5,18) if side>0 or s>=1500 else rand.uniform(24,36))
            if side<0 and s>1498:y-=11
            if 870<s<1175:y=abs(y)+split_outer(s)+3
            j=rand.choices([0,1,2,3,4],weights=[3,3,2,1,1])[0]
            if j==4 and 920<s<1600:j=1
            p=xyz(s+rand.uniform(-2.3,2.3),y)
            place('Grove'+str(j),(*p[:2],-.62),rand.uniform(-pi,pi),rand.uniform(.77,1.21))
            if (s%3==2) and j!=4 and s%5 in (1,2) and (s<349 or 785<s<1050 or 1500<s):
                lamps.append((p[0],p[1],15.8,0,side))
            if side>0 and s%10==0:place('Grove3',(*xyz(s,y+rand.uniform(3,7))[:2],-.6),rand.uniform(0,6),rand.uniform(.55,1.14))
from highrise import highrise
def tower(i):
    model=keep(Model('Tower'+str(i)))
    floors=rand.randint(18,48) if i<18 else rand.randint(4,13)
    w=rand.uniform(20,42);dep=rand.uniform(21,38)
    roundhouse=i in (3,7,10,13,20,24,25,31)
    levels=[0,floors]
    if i%4==1 or i%5==0:levels=[0,floors//2,floors*4//5,floors]
    # Preserve the street layout's seeded sequence. Tower detailing uses
    # a separate local seed so additional bays never move another building.
    seed=int(rand.uniform(.42,.87)*1e6)+rand.randrange(6)
    for _ in levels[:-1]:
        seed+=rand.randrange(8)*16+rand.randrange(16)
    if i%3!=1:seed+=rand.randrange(5,18)
    highrise(model,i,w,dep,levels,roundhouse,seed,crown,aerial)
    return w,dep
def architecture():
    sizes=[tower(i) for i in range(32)]
    centers=[(np.array(v[:2]),v[2])for v in [(1338,36,55),(1312,-153,39),(1409,-75,24),(1010,-86,24),(1084.55,82.31,20.65)]]
    A=np.stack((X,Y),1)
    def block(i,s,y,r,sc,hs):
        pos=np.array(xyz(s,y)[:2])
        w,d=sizes[i]; rad=math.hypot(w,d)*sc*.493
        if np.min(np.linalg.norm(A-pos,axis=1))<rad+8.93:return
        if any(np.linalg.norm(pos-p)<rad+k-1 for p,k in centers):return
        centers.append((pos,rad))
        place('Tower'+str(i),(*pos,-.82),r,(sc,sc,hs))
    for i,s,y,sc,hs in [(10,1127,87,1.145,.63),(2,765,-121,1,1.08),(7,824,103,1.33,.81),(5,887,-128,1.04,1.12),(9,812,148,1.31,1.27),(4,708,196,1.12,.96),(15,951,137,1.15,.77)]:
        block(i,s,y,yaw(s)-pi/2,sc,hs)
    for s in range(-40,2060,34):
        if 240<s<742 or s>1010:continue
        for k in [1,-1]:
            if k<0 and 885<s<1105:continue
            block(rand.randrange(18,32),s,k*rand.uniform(34 if k>0 else 44,63),yaw(s)-pi/2,rand.uniform(.61,1.32),rand.uniform(.45,1.12))
    for j in range(275):
        s=rand.uniform(535,2045)
        y=rand.choice([1,-1])*rand.uniform(68,625)
        if abs(y)<(205 if s<1020 else 265):continue
        tall=rand.random()<(.68 if s<1016 else .24)
        block(rand.randrange(0,18) if tall else rand.randrange(18,32),s,y,rand.choice([0,.36,.12,-.63]),rand.uniform(.89,1.64),rand.uniform(.49,1.08))
    print('Buildings',len(centers))
def exportedTree(name):
    # Import exact GenTree PTT outputs from the Unreal mesh stream for Blender inspection.
    m=Model(name)
    with (data/(name+'.rmesh')).open('rb') as f:
        magic,count=struct.unpack('<4sI',f.read(8))
        assert magic==b'RDG2'
        for i in range(count):
            label,n,t=struct.unpack('<64sII',f.read(72))
            key=label.split(b'\0')[0].decode('ascii')
            v=np.fromfile(f,dtype='<f4',count=14*n).reshape(n,14)
            faces=np.fromfile(f,dtype='<u4',count=3*t).reshape(t,3)[:,::-1]
            m.parts.append((name,key,v,faces))
    return m
def library():
    # Keep a buildable Blender source library and a machine-readable instance list.
    collections={}
    for j in range(5):keep(exportedTree('Grove'+str(j)))
    for i,name in enumerate(['sedan','suv','taxi','cargo_van','compact','pickup','midsize','minivan','coupe']):
        filepath=art/'Vehicles'/(name+'.blend')
        with bpy.data.libraries.load(str(filepath),link=True) as (source,target):
            target.objects=list(source.objects)
        coll=bpy.data.collections.new('Parked '+name)
        for obj in target.objects:
            if obj and obj.type not in ('CAMERA','LIGHT'):coll.objects.link(obj)
        collections['Traffic'+str(i)]=coll
    for name,m in models.items():
        if name.startswith('Route'):continue
        objects=m.blender(by_part=name.startswith("Tower") or name in ("PortableVMS","MarkerDrum"))
        c=bpy.data.collections.new(name)
        for obj in objects:
            bpy.context.collection.objects.unlink(obj)
            c.objects.link(obj)
        c.use_fake_user=True
        collections[name]=c
    # Keep the editable elevations in their own linked library. This also
    # avoids duplicating their vertex buffers in the layout document.
    towers={n:c for n,c in collections.items() if n.startswith('Tower')}
    file=art/'Buildings.blend'
    bpy.data.libraries.write(str(file),set(towers.values()),path_remap='RELATIVE_ALL',fake_user=True,compress=True)
    for c in towers.values():
        for ob in list(c.objects):bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.collections.remove(c)
    with bpy.data.libraries.load(str(file),link=True) as (source,target):
        target.collections=sorted(towers)
    for c in target.collections:collections[c.name]=c
    for name,x,y,z,r,i,j,k in globals()['objects']:
        if name in collections:
            o=bpy.data.objects.new(name,None)
            o.instance_type='COLLECTION';o.instance_collection=collections[name]
            o.location=(x,y,z);o.rotation_euler.z=r;o.scale=(i,j,k)
            bpy.context.collection.objects.link(o)
    for name,m in models.items():
        if name.startswith('Route'):m.blender()
    print('layout preflight',bl_shape.preflight())
    for asset in bpy.data.images:
        if asset.source=='FILE' and asset.filepath and not asset.packed_file:
            asset.filepath='//Maps/'+Path(asset.filepath).name
    for lib in bpy.data.libraries:
        lib.filepath='//Buildings.blend' if Path(lib.filepath).name=='Buildings.blend' else '//Vehicles/'+Path(lib.filepath).name
    print('Library built',len(collections),'assemblies',len(bpy.context.scene.objects),'instances')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(art/'Causeway.blend'),compress=True,relative_remap=False)
savepath()
for j,d in enumerate(range(-120,2040,120)):
    m=keep(asphalt(d,d+120,j));place(m.name,(0,0,0))
roadside()
for module in ['detail','skyline']:
    path=root/'Tools'/(module+'.py')
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'))
architecture()
skyline()
for module in ['landmarks','arena','hotel','garage','frontage','yard','lot','furniture','fork','streets','terrace','signs']:
    path=root/'Tools'/(module+'.py')
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'))
print(len(objects),'placements',len(lamps),'luminaires')
# Keep glass and halo layers separate. A single translucent slot disqualifies the
# whole static mesh from Nanite. The Blender library keeps the design grouped.
def export_layers():
    transparent={'Glow','Pane','Shadow','Sky'}
    layers=set()
    triangles=0
    for m in models.values():
        opaque=Model(m.name)
        overlay=Model(m.name+'_Glass')
        for key,parts in m.groups.items():
            target=overlay if key.partition('|')[0] in transparent else opaque
            target.groups[key]=parts
        if opaque.groups and overlay.groups:
            triangles+=opaque.export()+overlay.export()
            layers.add(m.name)
        else:
            triangles+=m.export()
    print(triangles, 'source triangles', len(layers), 'separate transparent layers')
    # Parked traffic models are linked Blender libraries, not members of models.
    # Their windscreens must use the same instance transforms as their bodies.
    layers.update('Traffic'+str(i) for i in range(9))
    return objects+[(n+'_Glass',*tr) for n,*tr in objects if n in layers]
engine_objects=export_layers()
with (data/'Blocks.csv').open('w') as f:
    for item in engine_objects:f.write('%s,%.4f,%.4f,%.4f,%.6f,%.5f,%.5f,%.5f\n'%item)
np.savetxt(data/'Lamps.csv',lamps,fmt='%.5f',delimiter=',')
if '--noblend' not in sys.argv:library()
