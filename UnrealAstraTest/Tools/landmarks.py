"""Distinct buildings along the deck. Invoked from city.py with the shared mesh library."""
def glass_drum(m,x,y,r,bottom,top,columns,rows,hotel=False):
    # Radiused illuminated lobby with window reveals, mullions, soffit lights and tie rods.
    steel=surface('45515d',.24,.49,.047)
    rim=surface('adaa9d',.45,.4,.094)
    m.pipe([(x,y,bottom),(x,y,top)],r-.12,black,columns*2)
    gen=random.Random(columns)
    for j in range(columns):
        a,b=j*2*pi/columns,(j+1)*2*pi/columns
        def p(a,z,dr=0):return (x+(r+dr)*cos(a),y+(r+dr)*sin(a),z)
        for i in range(rows):
            z=bottom+(top-bottom)*i/rows
            k=z+(top-bottom)/rows
            if hotel:
                on=gen.random()<.29
                mat=surface(gen.choice(['ebe8d2','c5d6dd','abc3d7']) if on else '2d4050',.2,.4,.87 if on else .12,tex='Frost')
            else:
                strength=gen.uniform(1.19,2.16)*(1 if i%4 else .63)
                mat=surface('d8eaff',.25,.22,strength,tex='Frost')
            m.panel([p(a,z),p(b,z),p(b,k),p(a,k)],mat)
            m.panel([p(a,z,.07),p(b,z,.07),p(b,z+(.32 if hotel else .12),.07),p(a,z+(.32 if hotel else .12),.07)],steel)
        m.box(p(a,(top+bottom)*.5,.041),(.19,.105,top-bottom+.11),steel,a)
        if j%2==0:
            m.pipe([p(a,top-.81),p(a,top+.31,1.44)],.072,metal,10)
            m.pipe([p(a,top+.193,1.3),p(a,top+.34,1.3)],.171,bright,16)
    for z,dr,h,mat in [(bottom-.29,.38,.4,rim),(top+.266,2.45,.241,rim),(top+.51,2.54,.16,metal),(top+.63,1.12,.3,stone)]:
        m.pipe([(x,y,z),(x,y,z+h)],r+dr,mat,columns*2)
def ocean_crossing():
    m=keep(Model('OceanCrossing'))
    lit=surface('ffddb0',.4,.16,1.9,tex='Frost')
    mint=surface('ffffff',.86,.025,.31,tex='WallMint')
    coral=surface('ffffff',.88,.01,.54,tex='WallCoral')
    sand=surface('ffffff',.88,.05,.33,tex='WallSand')
    ivory=surface('e4dcd1',.78,.04,.21)
    edge=surface('303136',.35,.56,.03)
    def box(p,d,mx):m.box(p,d,mx)
    # Main roof, podium skirt, independently built coral wing and side service core.
    box((21,0,10.8),(37,90,22),sand)
    box((7,-36,13.07),(14,18,26.6),coral)
    box((10,1,15.45),(20,31,20.7),mint)
    box((10,37,8.8),(16,16,17.7),sand)
    for lo,hi,count,z0,z1,surf in [(-45,-27,4,.24,26.38,coral),(-14.5,16.5,6,5.11,25.8,mint)]:
        for y in np.linspace(lo,hi,count,endpoint=False)+(hi-lo)/(count*2):
            face(m,-.041,y,(z0+z1)/2,(hi-lo)/count,z1-z0,surf)
            box((-1.326,y,z1+.075),(2.72,.16,.26),metal)
            m.pipe([(-.1,y,z1-1.16),(-2.31,y,z1+.19)],.078,edge)
            m.pipe([(-1.9,y,z1+.121),(-1.9,y,z1+.226)],.177,bright,14)
            box((-.17,y,z0+.12),(.28,.52,.32),metal)
            box((-.17,y,z0+.297),(.241,.46,.049),warm)
        box((.324,(lo+hi)*.5,z1+.411),(6.55,hi-lo+1.15,.381),ivory)
        box((-2.96,(lo+hi)*.5,z1+.523),(.192,hi-lo+1.16,.31),metal)
    for j in range(5):
        box((-.099,-28.7,4.82+j*3.81),(.22,1.19,1.22),edge)
        face(m,-.221,-28.7,4.82+j*3.81,.97,.98,lit)
    for i,y in enumerate([-41.85,-37.39,-32.93]):
        for z in [5.3,21.16]:m.pipe([(-.291,y-1.99,z),(-.291,y+1.99,z)],.076,metal)
        m.grid([[(-.291-.051*sin(j*.64)-.023*sin(j*1.93+v),y+1.79-j*3.58/36,5.3+15.86*v)for v in np.linspace(0,1,9)]for j in range(37)],surface('fbf0de',.68,.01,.62,tex='LogoArt'+str(i)))
    # Through-glazed shopfronts with doors, lighting strips and raised entry brows.
    for left,right,levels in [(-27,-19,5),(-15,16,1),(34,44,1)]:
        for level in range(levels):
            height=5.21 if levels==1 else 4.12
            z=level*height
            bays=int((right-left)/1.78)
            for y in np.linspace(left,right,bays,endpoint=False):
                w=(right-left)/bays
                face(m,.43,y+w*.5,z+height*.5,w,height,lit if level==0 or int(y+z)%3 else navy)
                box((.34,y,z+height*.5),(.29,.106,height),edge)
                box((.317,y+.3,z+2.12),(.077,.061,1.04),metal)
                for ht in (.22,2.98,height-.284):box((.35,y+w*.5,z+ht),(.22,w,.12),edge)
                box((-.991,y,z+height-.14),(.41,.29,.09),bright)
            box((.1,(left+right)*.5,z+height),(3.82,right-left,.251),ivory)
        for y in np.linspace(left,right,4):m.pipe([(-.332,y,0),(-.332,y,5.1)],.41,ivory,24)
    glass_drum(m,1,-17.52,3.8,.15,25.31,18,11)
    glass_drum(m,3.65,26.3,11.38,.16,26.39,38,12)
    face(m,-.071,.84,21.56,28.1,3.11,surface('ddfff4',.51,.17,4.26,'Leaves','LogoCrossing'))
    # Sculptural folded ribbon with a closed, continuously rolled perimeter.
    def ribbon(t,a):
        yy=2.01+2.87*math.sin(t*4.7*pi-.44)+2.21*t
        zz=6.21+12.24*t
        rr=(.06+.94*sin(pi*t)**.52)
        return (-1.27+.869*rr*sin(a),yy+rr*2.09*cos(a),zz+rr*.792*cos(a))
    m.grid([[ribbon(t,a) for a in np.linspace(0,2*pi,41)]for t in np.linspace(0,1,141)],surface('bc1756',.26,.3,.56,'Leaves'))
    for j in range(3):
        m.pipe([(-1.34,2.45+j,8+j*4),(.11,2.45+j,8+j*4)],.09,edge)
    for j in range(6):
        x=16+j*4.1
        box((x,-45.022,10.68),(4.093,.1,21.32),sand)
        box((x,-45.316,21.65),(4.13,.53,.48),metal)
        box((x,-45.126,4.9),(.42,.254,.94),metal)
        for zz in [4.42,5.381]:box((x,-45.162,zz),(.42,.33,.053),lit)
        if j<4:box((x,-45.184,16),(1.23,.21,1.22),lit)
        if j in (1,3,5):
            box((x,-45.13,1.69),(2.32,.21,3.38),edge)
            for k in [-1,1]:
                box((x+.57*k,-45.23,1.65),(1.12,.18,3.241),metal)
                box((x+.11*k,-45.35,1.54),(.054,.127,.53),pale)
        if j in (0,1,3,4):
            box((x,-44,23),(3.92,2.08,2.37),edge)
            for z in np.linspace(21.9,24.11,18):box((x,-45.104,z),(3.88,.24,.062),metal)
    for i in range(7):
        z=i*3.36
        box((55,0,z),(31,90,.67),stone)
        for j in range(4):
            box((40+j*8,-44.53,z+1.72),(.78,.89,3.42),ivory)
            box((44+j*8,-41,z+2.97),(2.6,.53,.094),lit)
            for dz in [.67,.97,1.17]:box((44+j*8,-44.64,z+dz),(8,.09,.078),metal)
    for x in range(6,68,7):
        for y in range(-39,40,13):
            box((x,y,22.69),(3.39,5.63,1.54),metal)
            for z in [23.55,23.72]:box((x,y,z),(3.23,5.5,.076),black)
    place(m.name,(1301,36,-.54))
    place('Grove1',(1283.3,39.1,-.57),.23,2.64)
    place('Grove0',(1289,68.7,-.57),3.31,1.2)
    for x,y in [(1283,39),(1290,69),(1294,9),(1297,25)]:lamps.append((x,y,25.8,0,1))
ocean_crossing()

def wharf_crane():
    m=keep(Model('WharfCrane'))
    yellow=surface('ecac2c',.43,.43,.485)
    cable=surface('787876',.48,.56,.43)
    zinc=surface('d6cba1',.61,.15,.33)
    def rod(a,b,r=.053,material=yellow):m.pipe([a,b],r,material,9)
    for i in [-1,1]:
        for j in [-1,1]:
            rod((i,j,.1),(i,j,42),.146)
            m.box((i,j,.42),(.9,.92,1.08),stone)
            for k in range(16):
                z=2.58*k+.5
                rod((i,j,z),(-i,j,z+2.57),.062)
                rod((i,j,z),(i,-j,z+2.57),.069)
                if i>0:rod((i,j,z),(-i,j,z),.092)
                if j>0:rod((i,j,z),(i,-j,z),.092)
            rod((i,j,43),(.19*i,.19*j,51.5),.113)
    for z in range(2,41,4):
        m.box((0,0,z),(1.35,1.88,.106),metal)
        rod((-.88,-.235,z),(-.88,-.235,z+4),.026,cable)
        for zz in np.arange(z,z+4,.294):rod((-.88,-.21,zz),(-.88,.22,zz),.02,cable)
    m.pipe([(0,0,41.55),(0,0,42.58)],1.636,black,32)
    m.box((0,0,42.64),(5.3,4.48,.32),yellow)
    m.box((.35,-1.66,43.84),(2.49,1.44,2.23),zinc)
    for x in [-.39,.29,.978]:m.box((x,-2.394,44.08),(.593,.062,1.31),navy)
    m.box((-11,0,42.38),(4,2.1,3.04),stone)
    for j in [-1,1]:
        rod((-13,j*.96,43.45),(54,j*.96,43.45),.093)
        rod((0,j*.19,51.44),(-12,j*.92,43.48),.059,cable)
        for x in [17,43]:rod((0,j*.19,51.44),(x,j*.91,43.48),.047,cable)
        for i in range(-6,27):
            x=i*2
            for a in (x,x+2):rod((a,.96*j,43.44),(x+1,0,45.01))
            if j==1:rod((x,-.96,43.43),(x,.96,43.43))
        rod((32+.24*j,0,43.41),(32+.24*j,0,26.11),.034,cable)
    rod((-12,0,45.01),(54,0,45.01),.097)
    m.box((32,0,26.07),(.86,.61,.81),yellow)
    for x,z in [(-12,45.1),(0,51.62),(53.9,45.1)]:
        m.pipe([(x,0,z),(x,0,z+.45)],.19,red,16)
        face(m,x-.23,0,z+.29,4.4,4.4,surface('ff1214',.37,.08,1.82,'Glow','Corona'))
    for i in [-1,1]:
        for j in [-1,1]:
            m.box((i*2,j*2,42),(.51,.39,.21),bright)
            m.box((i*1.22,j*1.22,17),(.28,.24,.19),warm)
    place(m.name,(1110,5,-.29),1.061)
    lamps.append((1110,5,19.7,1,1))
    # A second work site belongs to a distant part of the harbour.
    place(m.name,(1236,-275,-.4),.24,.686)
wharf_crane()
