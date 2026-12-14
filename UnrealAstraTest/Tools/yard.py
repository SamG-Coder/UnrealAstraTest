"""Temporary works compound visible below the left barrier near 49.6 seconds."""
def yard():
    m=keep(Model('Works'))
    white=mineral('dadad1',.412)
    dull=zinc('acaeb3',.23)
    amber=surface('f38426',.35,.17,.461)
    flags=surface('ffd9ab',.41,.25,.68,'Leaves')
    m.panel([(-28,-19,0),(28,-19,0),(28,19,0),(-28,19,0)],mineral('c8bdb1',.47),[[0,0],[6,0],[6,4],[0,4]])
    # Delivery yard enclosure and diagonal braces. Leave the access gate open.
    for y in (-18.9,18.9):
        for j in range(18):
            x=j*3.02-27.18
            if y>0 and 5<j<10:continue
            m.pipe([(x,y,0),(x,y,2.56)],.068,metal,10)
            m.panel([(x,y,.128),(x+3,y,.128),(x+3,y,2.37),(x,y,2.37)],surface('b4bec4',.53,.55,.21,'Leaves','Wire'),[[0,1.5],[2,1.5],[2,0],[0,0]])
            m.box((x+1.5,y,2.407),(3.03,.052,.066),metal)
            if j%4==1:m.pipe([(x,y,2.37),(x+2.51,y,.05)],.043,metal,9)
    for x in (-27.8,27.8):
        for i in range(19):
            y=-18+i*2
            m.box((x,y,1.161),(.173,1.98,2.26),dull)
            m.box((x+.105,y+1,1.23),(.233,.12,2.46),metal)
            for j in range(9):m.box((x+.109,y-.884+j*.22,1.184),(.064,.083,2.187),metal)
    # Cylindrical site silo with service ladder, safety cage, level bands, delivery pipe.
    X0,Y0=13,-8
    def p(r,a,z):return (X0+r*cos(a),Y0+r*sin(a),z)
    for a in np.arange(0,pi*2,pi*.5):
        m.pipe([p(2.32,a,.06),p(2.32,a,4.33)],.18,metal,14)
        m.pipe([p(2.32,a,.52),p(2.32,a+pi/2,3.88)],.067,metal,12)
    m.pipe([(X0,Y0,1.57),(X0,Y0,4.18),(X0,Y0,14.18),(X0,Y0,14.51)],[.432,2.647,2.647,2.48],white,60)
    for z in [3.97,4.29,8.31,12.4,14.19]:m.pipe([(X0,Y0,z),(X0,Y0,z+.106)],2.686,amber if z<4.335 or z>12.19 else metal,64)
    for a in np.linspace(0,2*pi,21,endpoint=False):
        m.pipe([p(2.42,a,14.44),p(2.42,a,15.589)],.041,metal)
    for z in [15.09,15.55]:m.pipe([p(2.42,a,z) for a in np.linspace(0,2*pi,64)],.034,metal,8)
    for u in (-.34,.34):m.pipe([(X0+u,Y0+2.846,.411),(X0+u,Y0+2.846,15.72)],.039,metal)
    for z in np.arange(.44,15.2,.34):m.pipe([(X0-.34,Y0+2.846,z),(X0+.34,Y0+2.846,z)],.027,metal,8)
    for z in np.arange(3.5,15.2,.751):
        m.pipe([(X0+.524*cos(a),Y0+2.872+.71*sin(a),z)for a in np.linspace(0,pi,19)],.023,metal,8)
    m.pipe([(X0-2.79,Y0,.645),(X0-2.84,Y0,14.51),(X0-2.64,Y0,14.805),(X0-1.311,Y0,14.861),(X0-1.31,Y0,14.41)],.134,metal,16)
    # Ribbed site cabins, utility boxes and traffic cones at the gate.
    for j,(x,y) in enumerate([(-20,-14),(-6,-14),(-21,13)]):
        cladding=zinc(['79898a','a88463','a4936e'][j],.41)
        m.box((x,y,1.486),(11.87,2.641,2.819),cladding)
        for s in [-1,1]:
            for t in np.arange(-5.75,5.95,.244):m.box((x+t,y+1.341*s,1.45),(.117,.106,2.529),cladding)
            for z in [.191,2.79]:m.box((x,y+s*1.343,z),(12,.113,.224),metal)
            for v in [-1,1]:
                m.box((x+5.967*s,y+.651*v,1.495),(.113,1.269,2.56),cladding)
                m.pipe([(x+6.082*s,y+.658*v,.271),(x+6.082*s,y+.658*v,2.61)],.041,metal)
    for x,y in [(3.2,-9.2),(4.83,-9.2),(6.51,-9.2),(20,10.3),(22,10.3)]:
        m.box((x,y,1.14),(1.512,1.36,2.28),dull)
        for j in range(8):m.box((x,y+.717,1.884-.083*j),(1.291,.074,.043),black)
        m.box((x-.433,y+.712,.878),(.062,.066,.441),black)
    for i in range(12):
        x,y=-18+i*3.44,8+.183*i
        m.box((x,y,.042),(.56,.56,.081),black,.137*i)
        m.pipe([(x,y,.061),(x,y,.82)],[.207,.051],amber,22)
        for z in [.34,.58]:m.pipe([(x,y,z),(x,y,z+.072)],[.226-z*.2,.212-z*.2],pale,22)
    for x,y in [(-19,6),(10,16),(20,-13)]:
        m.pipe([(x,y,0),(x,y,11.84)],[.155,.086],metal,16)
        m.box((x,y,11.9),(2.05,.124,.19),metal)
        for k in (-1,1):
            m.box((x+k*.69,y,11.963),(.829,.481,.6),black)
            m.box((x+k*.69,y+.261,11.963),(.73,.125,.5),bright)
            m.box((x+k*.69,y,11.638),(.73,.431,.071),bright)
        lamps.append((x+1275,y-85,11.21,3,1))
        face(m,x,y,11.96,6.9,6.9,surface('daf2ff',.21,.05,2.18,'Glow','Corona'))
    place(m.name,(1275,-85,-.39))
    place('Traffic5',(1271,-83,-.373),1.57)
    place('Traffic3',(1254,-83,-.373),-.08)
yard()
