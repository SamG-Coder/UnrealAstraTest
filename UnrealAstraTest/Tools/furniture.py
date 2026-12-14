"""Bridge maintenance trailer and road furniture in metres."""
def maintenance():
    M=keep(Model('PortableVMS'))
    orange=surface('f68924',.41,.14,.19)
    led=surface('fff69c',.3,.04,9)
    alloy=surface('858685',.31,.62,.04)
    rubber=surface('16181c',.77)
    # Welded carriage, drawbar, telescopic strut and screw-foot outriggers.
    for y in [-.64,.64]:
        M.box((0,y,.46),(2.16,.128,.13),orange)
        M.pipe([(1.026,y,.46),(2.14,0,.44)],.068,orange,12)
        for x in [-.88,.87]:
            M.pipe([(x,y,.41),(x,y,.92)],.058,orange,14)
            M.pipe([(x,y,.11),(x,y,.43)],.042,alloy,12)
            M.box((x,y,.084),(.14,.19,.048),metal)
            M.pipe([(x,y,.94),(x+.128,y,.94),(x+.128,y,1.02)],.018,metal)
        Y=y*1.31
        for radius,d,ma in [(.333,.097,rubber),(.196,.105,metal),(.158,.112,black),(.121,.116,alloy),(.055,.135,orange)]:
            M.pipe([(0,Y-d,.34),(0,Y+d,.34)],radius,ma,36)
        for a in np.linspace(0,2*pi,7)[:-1]:
            x=.088*sin(a);z=.34+.088*cos(a)
            M.pipe([(x,Y-.132,z),(x,Y+.132,z)],.015,black,10)
        for j in range(11):
            a,b=np.arange(j,j+2)/11*pi
            M.panel([(.386*cos(t),Y+u,.34+.386*sin(t))for t,u in [(a,-.138),(a,.138),(b,.138),(b,-.138)]],surface('ed7418',.37,.25,.14,'Leaves'))
        M.box((-.93,y,.601),(.27,.14,.141),red)
    M.box((0,0,.596),(1.93,1.2,.126),black)
    M.box((.52,0,.858),(.7,1.14,.393),orange)
    for z,r in [(.61,.119),(1.49,.092),(2.04,.069)]:
        M.pipe([(-.21,0,z),(-.21,0,z+1.14)],r,alloy,20)
    M.box((-.38,0,2.431),(.28,2.478,1.6),orange)
    M.box((-.511,0,2.431),(.12,2.411,1.49),black)
    face(M,-.583,0,2.431,2.283,1.342,surface('ffffeb',.3,.1,7.7,tex='Message'))
    for z in (1.69,3.18):
        for y in np.linspace(-1.139,1.139,10):M.pipe([(-.598,y,z),(-.571,y,z)],.015,metal,10)
        M.box((-.051,0,z),(.127,2.16,.067),metal)
    for y in (-1.04,1.04):
        M.pipe([(-.373,y,3.229),(-.373,y,3.412)],.085,led,18)
        face(M,-.487,y,3.41,1.461,1.461,surface('ffa326',.47,0,2.31,'Glow','Corona'))
    M.box((.128,0,3.338),(1.03,1.66,.067),metal)
    M.box((.128,0,3.38),(.991,1.61,.027),navy)
    for y in np.linspace(-.79,.79,13):M.box((.12,y,3.402),(.972,.009,.013),alloy)
    along(M.name,78,-4.46,0,-.027)
    M=keep(Model('MarkerDrum'))
    M.pipe([(0,0,.02),(0,0,.124)],[.356,.346],rubber,12)
    for j,(a,b) in enumerate(zip((.12,.293,.49,.643,.811,.95),(.293,.49,.643,.811,.95,.993))):
        M.pipe([(0,0,a),(0,0,b)],[.298-.077*a,.298-.077*b],orange if j%2==0 else pale,28)
        M.pipe([(0,0,a),(0,0,a+.027)],.306-.077*a,orange,28)
    M.box((0,0,1.09),(.113,.159,.233),orange)
    M.pipe([(-.078,0,1.158),(.084,0,1.158)],.091,led,20)
    for d,y in [(59,-5.66),(64,-4.91),(69,-4.12),(73.5,-3.21),(79,-2.76),(84,-3.37),(89,-4.74)]:along(M.name,d,y,.006)
    M=keep(Model('DividerNose'))
    for i in range(7):
        x=.79*i
        M.pipe([(x,0,.073),(x,0,.786)],.434,orange,32)
        for z in [.161,.677]:M.pipe([(x,0,z),(x,0,z+.094)],.449,black,32)
        M.pipe([(x,0,.783),(x,0,.857)],.452,yellow,32)
    M.box((-.51,0,.53),(.143,.972,.916),black)
    for k in [-1,1]:
        for z in [.26,.61,.954]:
            pts=[(-.587,y*k,z-v-.313*y/.472)for y,v in [(0,0),(.472,0),(.472,.16),(0,.16)]]
            M.panel(pts if k==1 else pts[::-1],surface('ffbd19',.56,.14,.64,'Leaves'))
    along(M.name,949,width(949)-.118)
    M=keep(Model('ApproachPaint'))
    white=surface('edeadd',.65,.06,.117,'Leaves')
    def decal(seq):
        M.panel([xyz(d,y,.026)for d,y in seq],white)
    def line(a,b,c,d,r=.072):
        slope=(d-b)/(c-a)
        for x in np.arange(a,c,1.):
            a1=min(x+1,c)
            y=b+(x-a)*slope
            dy=b+(a1-a)*slope
            decal([(x,y-r),(a1,dy-r),(a1,dy+r),(x,y+r)])
    for a,b,c,d in [(44,-5.6,72,-2.31),(72,-2.31,79,-2.31),(79,-2.31,99,-5.47),(894,2,947,2.08)]:line(a,b,c,d)
    for d in range(52,95,4):
        w=min(3.16,(d-44)*.109,(99-d)*.15)
        line(d,-5.61,d+1.8,w-5.61,.124)
    for d,yv in [(181,0),(227,3.73),(254,-3.72),(719,3.73),(756,3.73),(810,0),(867,0),(877,-3.71),(1598,0)]:
        line(d,yv,d+4.82,yv,.179)
        for k in [-1,1]:line(d+2.38,yv+k*.876,d+5,yv,.184)
    for d in (324,701,1628):
        w=width(d)-.49
        decal([(d,-w),(d+.36,-w),(d+.36,w),(d,w)])
    place(M.name,(0,0,0))
maintenance()
