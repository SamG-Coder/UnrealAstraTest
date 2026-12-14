def carpark():
    m=keep(Model('NorthLot'))
    rd=surface('d4cfc9',.81,.03,.111,'Road','Tarmac')
    line=surface('e8e0c1',.62,.07,.244)
    at=1553
    rx,ry=xyz(at,-40.31)[:2]
    a=yaw(at)
    def pos(x,y,z):return (rx+x*cos(a)-y*sin(a),ry+x*sin(a)+y*cos(a),z)
    m.panel([(-39,-21,0),(39,-21,0),(39,21,0),(-39,21,0)],rd,[[0,0],[8,0],[8,5],[0,5]])
    for k in [-1,1]:
        m.box((0,21*k,.086),(78,.24,.172),mineral())
        m.box((38.91*k,0,.086),(.23,42,.172),mineral())
    for j,y in enumerate([-15,-3.42,2.21,14]):
        for i in range(-12,13):
            x=i*2.865
            m.box((x,y,.009),(.107,5.274,.016),line)
            if i==12:break
            k=(-1 if j%2 else 1)
            m.box((x+1.401,y-1.981*k,.06),(1.451,.16,.11),mineral())
            if i in [[-4,-3,6,8,9],[-8,-7,-6,-2,4,5],[-11,3,9,10],[-9,-3,-2,7]][j]:
                index=(i*4+j*5+21)%9
                place('Traffic'+str(index),pos(x+1.37,y+.15*k,-.337),a+k*1.57+.014*i/9)
                place('Shade',pos(x+1.37,y+.15*k,-.314),a+k*1.57)
    for i,(x,y) in enumerate([(-34,19),(-9,19),(17,19),(33,-19),(-26,-19),(18,-19)]):
        m.pipe([(x,y,0),(x,y,10.71)],[.138,.069],metal,14)
        m.pipe([(x,y,0),(x,y,.847)],.306,stone,24)
        for k in [-1,1]:
            m.box((x+k*.42,y,10.637),(.74,.358,.17),black)
            m.box((x+k*.42,y,10.521),(.59,.32,.11),bright)
        face(m,x,y,10.567,6.3,6.3,surface('cfdeff',.4,.04,2.05,'Glow','Corona'))
        lamps.append((*pos(x,y,10.174),3,1))
        plant=pos(x+2,y,-.316)
        place('Grove0' if i%2 else 'Grove1',plant,-a+i,1.21)
        m.pipe([(x+2,y,0),(x+2,y,.347)],1.39,stone,28)
        m.pipe([(x+2,y,.351),(x+2,y,.359)],1.261,surface('403525',.95),28)
    place(m.name,(rx,ry,-.339),a)
carpark()
