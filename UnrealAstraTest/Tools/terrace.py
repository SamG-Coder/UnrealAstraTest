"""Corner structure on the right side of the split, reference 28.3 to 34 s."""
def terrace():
    m=keep(Model('PalmTerrace'))
    angle=.278
    x=1084.55
    y=82.31
    def world(u,v,z):return (x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z-.348)
    # Exclude street plantings inside the apron before placing the roof trees.
    def clear(item):
        name,px,py,pz,*_=item
        u,v=px-x,py-y
        return not(name.startswith('Grove') and pz<0 and abs(u*cos(angle)+v*sin(angle))<16.22 and abs(v*cos(angle)-u*sin(angle))<16.22)
    objects[:]=[item for item in objects if clear(item)]
    m.box((0,0,-.161),(32.18,32.18,.373),paver())
    cast=mineral('c9b99f',.082)
    sill=mineral('e2ddcd',.16)
    trims=zinc('715845',.089)
    charcoal=zinc('2b313a',.044)
    low=surface('746558',.84,.01,.055,tex='Cast')
    cool=surface('deefff',.49,0,3.85,tex='Frost')
    panel_light=surface('f5e0c8',.53,0,2.1,tex='Frost')
    r=2.1
    b=12.0
    h=19.64
    # Structural slabs, rounded parapet returns, shadow joints and the service core.
    m.box((0,0,h/2),(19,18,h),low)
    for z in (.085,4.26,8.32,12.38,16.44,h):
        m.box((0,0,z),(28.14,24,.268),sill)
        for k in [-1,1]:m.box((0,k*13.035,z),(24,2.07,.268),sill)
        for a in [-1,1]:
            for c in [-1,1]:
                m.pipe([(b*a,b*c,z-.135),(b*a,b*c,z+.135)],r,sill,40)
    for i in range(4):
        a=i*pi/2
        def point(u,v,z):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z)
        def block(u,v,z,d,w,l,ma):m.box(point(u,v,z),(d,w,l),ma,a)
        for z in (4.26,8.32,12.38,16.44,h):
            block(-14.131,0,z,.203,24,.284,sill)
            block(-14.154,0,z-.213,.102,24,.109,trims)
        # Full quarter returns with continuous horizontal cornices.
        for z1,z2,rad,ma in [(0,h,r,cast),(h,h+.733,r,low)]+[(z-.142,z+.142,r+.139,sill) for z in (4.26,8.32,12.38,16.44,h)]:
            m.grid([[point(-b+rad*cos(t),-b+rad*sin(t),z)for z in (z1,z2)]for t in np.linspace(pi,pi*1.5,31)],ma)
        for j in range(6):
            v=-12.+4.8*j
            block(-13.652,v,8.285,.88,.71,16.57,cast)
            block(-13.991,v,2.07,.524,.621,4.14,sill)
            block(-13.984,v,.372,.766,.874,.744,low)
            block(-13.974,v,3.906,.752,.852,.324,sill)
        for j in range(5):
            v=(j-2)*4.8
            # Open entrance colonnade with setback glass, door and reveals.
            block(-11.48,v,2.09,.17,4.8,4.165,low)
            for k in (-1,1):
                block(-11.76,v+k*.99,1.82,.116,1.925,3.42,navy if (j+i)%3 else panel_light)
                block(-11.938,v+k*.14,1.53,.106,.044,.715,metal)
            for z in (.14,2.93,3.57):block(-11.899,v,z,.183,4.11,.127,charcoal)
            block(-12.85,v,3.922,.653,1.033,.067,pale)
            if i in (0,1) and j%2==1:lamps.append((*world(*point(-13.06,v,3.67)),2,1))
            for level in range(3):
                z=4.26+4.06*level
                # The arch is a recess through the wall with its own return,
                # inner frame and a luminous wall behind it.
                top=z+2.42
                rad=1.308
                u=-14.103
                block(u+.379,v,z+.413,.738,4.09,.799,cast)
                block(u-.023,v,z+.836,.403,3.123,.14,sill)
                for k in (-1,1):
                    block(u+.371,v+k*1.674,z+2.315,.736,.732,3.112,cast)
                    block(u-.018,v+k*(rad+.076),z+1.631,.127,.154,1.64,sill)
                arc=np.linspace(-pi*.5,pi*.5,23)
                def ring(t,q,depth):
                    return point(u+depth,v+q*sin(t),top+q*.779*cos(t))
                m.grid([[ring(t,rad,0),point(u,v+rad*sin(t),z+3.93)]for t in arc],cast,flip=True)
                m.grid([[ring(t,rad,0),ring(t,rad,.906)]for t in arc],sill)
                m.grid([[ring(t,rad,-.082),ring(t,rad+.163,-.082)]for t in arc],sill,flip=True)
                for k in (-1,1):
                    block(u+.653,v+k*1.311,top-.805,1.295,.065,1.61,cast)
                block(u+1.023,v,z+2.225,.093,3.87,3.239,
                      cool if i==0 else panel_light if (level+2*j+i)%5<2 else navy)
                for k in (-1,1):block(u+.901,v+k*.946,z+2.091,.155,.042,2.49,trims)
                block(u+.832,v,z+3.567,.535,2.231,.083,pale)
                for dz in [1.009,1.234]:
                    block(u+.205,v,z+dz,.042,2.62,.046,charcoal)
                for off in np.arange(-1.24,1.3,.256):block(u+.206,v+off,z+1.06,.027,.024,.358,charcoal)
            block(-13.754,v,18.013,.594,4.809,3.18,cast)
            block(-14.047,v,18.099,.215,2.999,1.466,charcoal)
            for k in range(9):block(-14.189,v,17.508+.141*k,.119,2.921,.052,trims)
            block(-13.984,v,h+.437,.332,4.8,.697,low)
            block(-14.02,v,h+.812,.515,4.8,.114,sill)
    # Handrail and lined planters on the occupied roof, mechanical plant beyond.
    for j in range(5):
        v=-9.47+4.735*j
        m.box((-10.43,v,h+.473),(3.51,4.39,.69),sill)
        m.box((-10.43,v,h+.837),(3.03,3.977,.073),surface('342416',.93))
        place('Grove'+str([1,0,2,1,0][j]),world(-10.43,v,h+.865),1.306*j,.626+.071*cos(j))
        m.box((-12.054,v,h+.866),(.178,.553,.138),warm)
        if j%2==0:lamps.append((*world(-9.93,v,h+7.81),1,1))
    crown(m,3.5,7.2,h+.15,3)
    m.box((6,-4.32,21.26),(9.87,10.62,3.026),cast)
    m.box((6,-4.32,22.887),(10.28,11,.259),sill)
    aerial(m,8.12,-6.9,23,4.611)
    place(m.name,(x,y,-.348),angle)
terrace()
