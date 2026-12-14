"""Surface street grid below the flyover, local storefronts, sidewalks and road lighting."""
def arcade(idx):
    g=random.Random(449+idx)
    w=[27,23,28,32,19,26][idx]
    levels=[2,3,1,4,2,3][idx]
    h=4.9+3.44*levels
    m=keep(Model('Arcade'+str(idx)))
    stone=surface('eae7df',.76,.1,.344,tex=['WallMint','WallSand','WallCoral'][idx%3])
    stucco=surface(['c8b297','97a8af','c88a72','aaa296','b1bdb2','94a7b7'][idx],.67,.12,.24)
    border=surface('f4edd1',.49,.29,.37)
    display=surface('f4ebd3',.36,.29,2.22,tex='Frost')
    shade=surface(['1b765b','cd4659','654a3a','287a95','2c4a6d','9e593c'][idx],.51,.04,.5)
    lit=surface(['fff0d4','f8686d','93d7ff','f6f2e9','8dffeb','f3b263'][idx],.22,.2,4.2,'Leaves','Logo'+str(idx))
    m.box((8,0,h/2),(15.8,w,h),stucco)
    m.box((5.43,.22,h+.33),(11.32,w-.72,.69),black)
    n=round(w/4.16)
    pitch=w/n
    for j in range(n):
        y=-w/2+pitch*(j+.5)
        f=display if (j+idx)%4 else navy
        face(m,.036,y,1.93,pitch-.13,3.79,f)
        for k in [-1,1]:
            m.box((-.22,y+k*pitch/2,2.16),(.55,.236,4.32),stone)
            m.box((-.57,y+k*pitch/2,3.6),(.33,.294,.181),bright)
            if j==n//2:m.box((-.109,y+.15*k,1.52),(.17,.058,.98),metal)
        for z in [.21,2.97,3.78]:m.box((-.084,y,z),(.194,pitch,.111),black)
        m.box((-.11,y,1.87),(.183,.119,3.77),black)
        for k in range(4):
            m.box((-.27,y+.68*k-1.02,.623),(.42,.62,1.01),shade if (k+j)%3 else metal)
        for z in [1.27,1.67]:m.box((-.23,y,z),(.43,pitch-.61,.034),metal)
        for row in range(levels):
            z=5.1+row*3.44
            face(m,.026,y,z+1.62,pitch,3.435,stone)
            width=pitch*(.67 if idx%2 else .78)
            m.box((-.048,y,z+1.58),(.236,width,2.24),black)
            for b in [-1,1]:
                ma=surface('efcb8a',.35,.2,.92,tex='Frost') if g.random()<.26 else navy
                face(m,-.183,y+b*width*.248,z+1.58,width*.461,2.013,ma)
            m.box((-.21,y,z+.485),(.623,width+.37,.148),border)
            if idx in (1,4,5):
                m.box((-.58,y,z+.39),(1.21,pitch-.213,.251),stucco)
                for a in np.linspace(y-pitch*.439,y+pitch*.439,16):
                    m.pipe([(-1.094,a,z+.38),(-1.094,a,z+1.49)],.026,metal,7)
                m.box((-1.094,y,z+1.49),(.096,pitch,.097),metal)
        if idx%2:
            for k in range(8):
                a=y-pitch*.5+pitch*k/8
                m.panel([(0,a,3.781),(-2.01,a,3.21),(-2.01,a+pitch/8,3.21),(0,a+pitch/8,3.781)],surface('faeed8' if k%2 else 'aa3330',.73,.04,.46,'Leaves'))
                m.box((-2.01,a+pitch/16,3.11),(.062,pitch/8,.22),border if k%2 else shade)
        else:
            m.box((-1.097,y,3.91),(2.28,pitch,.23),stucco)
            m.box((-2.24,y,3.86),(.06,pitch,.133),border)
            m.box((-1.24,y,3.73),(.24,pitch*.81,.133),bright)
    for z,d,hg in [(4.44,1.25,.91),(h,.842,.54),(h+.49,.52,.32)]:
        m.box((-.28,0,z),(d,w+.28,hg),shade if z<5 else border)
    m.box((-.97,0,4.53),(.16,w*.57,1.652),black)
    face(m,-1.063,0,4.52,w*.564,1.802,lit)
    for k in [-1,1]:
        for row in range(levels):
            z=6.72+row*3.44
            for j in range(4):
                m.box((2.5+3.6*j,k*(w*.5+.076),z),(2.34,.173,2.21),navy if (j+row)%4 else display)
                m.box((2.5+3.6*j,k*(w*.5+.128),z-1.13),(2.47,.315,.156),border)
        m.box((3.4,k*w*.2,h+1.36),(3.21,2.61,1.22),metal)
        for r in range(6):m.box((1.76,k*w*.2,h+.87+r*.178),(.115,2.49,.083),black)
    # Details wrap around the short ends so the long approach also sees a finished elevation.
    for k in [-1,1]:
        for x in [1,6,11,15.56]:
            m.box((x,k*(w*.5+.262),h*.5),(.352,.48,h),mineral('dcd7d1',.194))
        for z in [3.61,4.26,h+.19]:m.box((7.8,k*(w*.5+.279),z),(16.2,.641,.273),zinc())
        for x in [2.57,6.31,11.94]:
            m.box((x,k*(w*.5+.128),1.55),(2.82,.335,3.11),metal)
            for j in range(23):m.box((x,k*(w*.5+.328),.225+j*.121),(2.712,.134,.075),black)
            m.box((x,k*(w*.5+.52),3.29),(.42,.28,.126),bright)
        for z in np.arange(4.82,h,3.44):
            m.box((8.051,k*(w*.5+.348),z),(15.2,.747,.186),stucco)
    # Rear service elevation, exposed to elevated traffic on the opposite bank.
    wall=mineral('938e84',.087)
    zinc_dark=zinc('595961',.082)
    m.box((15.982,0,h*.5),(.205,w,h),wall)
    for z in (.58,4.37,h-.093,h+.216):m.box((16.114,0,z),(.298,w+.143,.282),zinc_dark)
    for j in range(n):
        v=-w/2+pitch*(j+.5)
        m.box((16.114,v+pitch*.472,h*.503),(.343,.312,h+.13),wall)
        if j%3==1:
            m.box((16.179,v,1.674),(.243,2.785,3.352),zinc_dark)
            for t in range(19):m.box((16.30,v,.266+t*.151),(.142,2.681,.061),metal)
            m.box((16.593,v,3.552),(1.22,3.051,.191),zinc_dark)
            m.box((16.86,v,3.456),(.084,1.373,.063),pale)
        else:
            m.box((16.157,v,1.262),(.188,1.316,2.532),zinc_dark)
            m.box((16.246,v,1.68),(.087,.619,.559),navy)
        for r in range(levels):
            z=6.542+3.44*r
            m.box((16.126,v,z),(.242,2.264,2.159),black)
            for k in (-1,1):
                m.box((16.265,v+k*.518,z),(.07,.976,1.944),display if (r*3+j+idx)%7==0 else navy)
            m.box((16.337,v,z-.985),(.395,2.576,.131),border)
            m.box((16.315,v,z+.542),(.113,2.212,.084),metal)
    for k in (-1,1):
        m.pipe([(16.715,k*(w*.5-.61),z)for z in (.18,h-.21,h+.52)],.087,metal,12)
    return m
def districts():
    for i in range(6):arcade(i)
    m=keep(Model('LowStreets'))
    rd=surface('c9c9c9',.8,.07,.042,'Road','Tarmac')
    cast=paver()
    white=surface('ebe8d9',.55,.05,.168)
    tar=surface('63636a',.79,.02,.131)
    # Under the deck, shared material coordinates carry across lot boundaries.
    def paved(x,y,w,d,z,surf):
        m.panel([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],surf,[[0,0],[w/6,0],[w/6,d/6],[0,d/6]])
    paved(976,-361,756,600,-.542,rd)
    paved(1260,-234,116,98,-.482,paver('a9a8a9'))
    paved(1371,-192,132,153,-.465,paver('b5b5ae'))
    paved(1289,-26,105,122,-.504,paver())
    paved(1034,77,258,65,-.505,paver())
    def avenue(x,y,a,start,end,n):
        def p(d,u,h):return (x+d*cos(a)-u*sin(a),y+d*sin(a)+u*cos(a),h)
        def block(d,u,h,l,w,z,material):
            m.box(p(d,u,h),(l,w,z),material,a)
        # Curb, crossing approaches and paved building aprons.
        stations=np.arange(start,end+1,3)
        m.grid([[p(d,v,-.418+.006*n)for v in [-6.12,6.12]]for d in stations],rd,[[[d/9,v]for v in [0,2.8]]for d in stations])
        for k in (-1,1):
            for d in range(start+3,end,6):
                if n<=2 and abs(d)<24:continue
                block(d,k*6.18,-.386,6,.196,.285,stone)
                block(d,k*8.29,-.395,5.986,4.12,.24,cast)
                block(d,k*11.69,-.492,6,2.97,.27,tar)
                block(d,k*.081,-.374,6,.105,.023,yellow)
                block(d,k*3.13,-.367,2,.107,.022,white)
                if d%36==((start+3)%36):
                    place('Pole0',p(d,6.71*k,-.29),a+(pi if k==-1 else 0),.814)
                    beacon(p(d,3.72*k,7.723),0,k)
                if k==1 and (d-start)%24==3:
                    place('Grove1' if d%5 else 'Grove2',p(d+6,9.19,-.378),.158*d,1.32 if n<3 else .97)
                if -75<d<92 and abs(d)>11 and (d-start)%24==15:
                    place('Traffic'+str((d+3*k+n)%9),p(d,k*4.656,-.382),a+(pi if k==-1 else 0))
                    place('Shade',p(d,k*4.656,-.36),a)
            if n<2:
                for u in range(-5,6):block(k*8,u,-.355,2.94,.49,.022,white)
    avenue(1231,84,0,-110,210,0)
    avenue(1231,84,pi/2,-315,216,1)
    avenue(1554,-282,.887,-146,243,2)
    avenue(971,43,.063,-198,42,3)
    # Curve clear of the descending exit and carry the side road up to the arcade.
    radius=19.24
    def side_access(s,v,h):
        arc=min(s,radius*(pi/2-.063))
        a=.063+arc/radius
        x=971+42*cos(.063)+radius*(sin(a)-sin(.063))
        y=43+42*sin(.063)+radius*(cos(.063)-cos(a))+s-arc
        return (x-v*sin(a),y+v*cos(a),h)
    seq=np.linspace(0,62,78)
    for lo,hi,z,ma in [(-6.12,6.12,-.4,rd),(-.093,.093,-.374,yellow),(-8.34,-6.12,-.269,cast),(6.12,8.34,-.269,cast)]:
        m.grid([[side_access(d,v,z)for v in (lo,hi)]for d in seq],ma,[[[d/8,v/3]for v in (lo,hi)]for d in seq])
    for k in [-1,1]:
        m.grid([[side_access(d,6.12*k,h)for h in (-.46,-.26)]for d in seq],stone,flip=k>0)
        for d in range(2,53,8):
            m.grid([[side_access(f,v,-.368)for v in (k*3-.063,k*3+.063)]for f in (d,d+1,d+2.3)],white)
        place('Pole0',side_access(45,6.67*k,-.267),pi*.5*k,.81)
        beacon(side_access(45,3.729*k,7.701),0,k)
    # The crown can extend over the street. Keep the actual trunks off the road.
    bend=np.array([side_access(s,0,0)[:2]for s in seq])
    objects[:]=[r for r in objects if not(r[0].startswith('Grove') and r[3]<0 and np.min(np.linalg.norm(bend-r[1:3],axis=1))<8.65)]
    # Kerbside local roads flank the final descent.
    for k in [-1,1]:
        for d in range(1378,1798,6):
            for y,r,ma,h in [(11.2,8.72,rd,-.413),(6.764,.149,stone,-.324),(15.56,.21,stone,-.352),(18.38,5.67,cast,-.306)]:
                p=xyz(d,y*k)
                m.box((*p[:2],h),(6.51,r,.242),ma,yaw(d))
            for y,l,colr in [(7.19,6.09,white),(11.16,2.77,white),(15.11,6.09,white)]:
                m.box((*xyz(d,y*k)[:2],-.271),(l,.13,.017),colr,yaw(d))
            if (d-1378)%30==0:
                pos=xyz(d,16.69*k)
                place('Pole0',(*pos[:2],-.166),yaw(d)+(pi if k<0 else 0),.92)
                beacon((*xyz(d,13.48*k)[:2],8.91),0,k)
            if (d-1378)%36==6 and (k>0 or d>1544):
                place('Traffic'+str(((d-1378)//6+k+(d-1378)//36)%9),(*xyz(d,13.71*k)[:2],-.26),yaw(d))
            if (d-1378)%24==0 and d<1550 and k>0:
                place('Grove1',(*xyz(d,18.23*k)[:2],-.17),.116*d,1.682)
    for i,x in enumerate([1031,1141,1173,1203,1262,1298,1332,1363]):
        place('Arcade'+str(i%6),(x,98.5,-.347),pi*.5)
        lamps.append((x,95.4,8.16,2,1))
    for i,y in enumerate([-40,-72,-108,-146,-178,-213]):
        place('Arcade'+str((i+3)%6),(1215.7,y,-.32),pi)
        lamps.append((1219.3,y,8.88,2,1))
    for i,(s,k) in enumerate([(1404,1),(1441,1),(1517,1),(1548,1),(1580,-1),(1613,-1),(1646,-1),(1668,1),(1701,1),(1734,1)]):
        if s in (1404,1441,1517,1548,1580,1613,1646,1668):continue
        pos=xyz(s,k*21.54)
        place('Arcade'+str((i+1)%6),(*pos[:2],-.21),yaw(s)+k*pi/2)
        lamps.append((*xyz(s,k*18.6)[:2],8.4,2,k))
    place(m.name,(0,0,0))
districts()
