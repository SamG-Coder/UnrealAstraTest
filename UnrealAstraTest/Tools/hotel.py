"""Dark rounded tower with alternating occupied rooms and a separate east wing."""
def canal_hotel():
    m=keep(Model('CanalHotel'))
    g=random.Random(9304)
    dull=zinc();core=mineral()
    lintel=mineral('c4c6c2',.204)
    frame=surface('686763',.31,.61,.29)
    rail=zinc('e6e2d6',.27)
    bronze=zinc('dab686',.23)
    r=14.97
    n=52
    # Four layers across the elevation: inner core, full depth rooms, curtain wall, cover caps.
    m.pipe([(0,0,0),(0,0,33.65)],10.33,black,104)
    def cell(a,b,z,t,r,mat):sector(m,a,b,z,t,r,mat)
    for k in range(10):
        z=4.28+2.881*k
        m.pipe([(0,0,z-.19),(0,0,z+.12)],r+.21,lintel,104)
        for j in range(n//2):
            a=j*4*pi/n;b=a+4*pi/n;f=(a+b)*.5
            on=g.random()<.272
            tone=g.choice(['cae0ee','f4ede0','e1e1da','e2ebed'])
            gain=g.uniform(.89,1.71) if on else .021
            glow=surface(tone,.67,.01,gain,tex='WallSand')
            cell(a,b,z+.115,z+2.74,10.48,glow)
            m.box(polar(12.63,a,z+1.455),(4.55,.117,2.721),glow,a)
            m.box(polar(12.48,f,z+2.662),(4.31,2.946,.065),surface(tone,.48,.06,.782*gain),f)
            m.box(polar(12.53,f,z+.122),(4.56,2.934,.07),surface('876d59',.8,.08,.16*gain),f)
            # Furniture silhouettes visible through oblique windows, including downlights.
            if on:
                m.pipe([polar(12.19,f,z+2.652),polar(12.19,f,z+2.59)],.21,surface(tone,.42,.09,3.39),16)
                lamp=polar(12.71,f+.051,z+.867)
                m.box(lamp,(.541,.67,.802),surface('73604c',.53,.03,.18),f)
                m.pipe([(*lamp[:2],z+1.237),(*lamp[:2],z+1.52)],.041,bronze)
                m.pipe([(*lamp[:2],z+1.51),(*lamp[:2],z+1.896)],[.276,.212],surface(tone,.46,.07,1.82),14)
                m.box(polar(11.81,f-.035,z+.46),(2.25,1.53,.553),black,f)
                m.box(polar(11.97,f-.035,z+.791),(2.16,1.49,.226),surface('e4e0d8',.96,0,.421),f)
                m.box(polar(11.11,f-.035,z+.972),(.436,1.16,.169),surface(tone,.82,0,.463),f)
                m.box(polar(13.61,f-.047,z+.52),(.69,.744,.85),surface('3c4146',.89,0,.164),f)
            # Drawn drapes leave irregular openings. Keep the dark suites dark.
            mat=surface(tone,.82,.02,gain*.743,'Leaves')
            for side in [-1,1]:
                sidegap=g.uniform(.024,.49) if on else g.uniform(.14,.55)
                begin=a if side<0 else b
                t=np.linspace(0,sidegap,24)
                m.grid([[polar(14.488+.066*cos(i*1.72)+.04*sin(v*1.67),begin-side*(b-a)*u,z+.186+v*2.406)for v in (0,.29,.66,1)]for i,u in enumerate(t)],mat,flip=side>0)
            for l in (a,f):
                cell(l,l+2*pi/n,z+.076,z+2.708,r,pane(.248 if on else .51))
                m.box(polar(r+.016,l,z+1.42),(.224,.076,2.86),frame,l)
                m.box(polar(r+.136,l,z+1.42),(.029,.049,2.86),metal,l)
                for v in [.349,2.532]:
                    m.box(polar(r+.02,l+pi/n,z+v),(.127,1.82,.086),frame,l+pi/n)
            m.box(polar(r+.091,a,z+1.33),(.288,.163,2.883),lintel,a)
            if g.random()<.36:
                for v in np.arange(2.56,g.uniform(1.55,2.4),-.073):
                    m.box(polar(14.833,f+pi/n,z+v),(.092,1.706,.052),surface(tone,.81,.04,gain*.392),f+pi/n)
    for z,rr,h,ma in [(33.01,15.31,.44,frame),(33.46,14.86,1.53,dull),(34.99,16.18,.232,bronze),(35.242,16.46,.245,rail),(35.493,16.58,.098,metal),(35.598,15.88,.172,frame),(35.765,14.87,.084,metal)]:
        m.pipe([(0,0,z),(0,0,z+h)],rr,ma,156)
    for j in range(n):
        a=j*2*pi/n
        m.box(polar(14.87,a,34.1),(.134,.115,1.54),metal,a)
        if j%4==0:m.box(polar(15.69,a,34.95),(.179,.331,.063),surface('ecc980',.48,.24,1.29),a)
        m.box(polar(14.7,a,2.03),(.316,.155,4.15),bronze,a)
        cell(a,a+2*pi/n,.136,4.01,14.53,pane(.36))
        cell(a,a+2*pi/n,.13,4.018,11.69,surface('d3b690',.52,.1,.632,tex='Frost') if j%8 else black)
    # Elliptical porte-cochere, double metal brow, suspended rods, vestibule.
    for z,rr,h,ma in [(3.87,17.55,.21,bronze),(4.08,17.63,.098,metal),(4.18,17.33,.229,frame)]:
        m.pipe([(0,0,z),(0,0,z+h)],rr,ma,128)
    for a in np.arange(.1,6.28,.2618):
        m.pipe([polar(15.24,a,5.69),polar(16.89,a,4.316)],.033,metal,10)
        m.pipe([polar(15.71,a,3.817),polar(15.71,a,3.88)],.171,bright,16)
    m.box((-15.271,0,5.55),(.411,10,1.774),bronze)
    letterline(m,'C A N A L',(-15.57,0,5.51),8.81,.984,surface('ffcc6e',.33,.5,4.92,'Leaves'))
    # The adjacent square wing shares the vertical rhythm, with set back tinted strips.
    m.box((17.41,-9,13.35),(11.37,27,26.74),lintel)
    for j in range(8):
        z=4.4+j*2.78
        m.box((11.72,-8.6,z),(1.12,28,.52),core)
        for b in range(17):
            y=-21.65+b*1.573
            m.box((11.68,y,z+1.26),(.511,.149,2.56),metal)
            face(m,11.55,y+.75,z+1.331,1.46,2.086,pane(.51))
            face(m,11.691,y+.75,z+1.331,1.46,2.086,surface('bcbdad',.43,.12,g.uniform(.31,.74) if g.random()<.29 else .023,tex='Frost'))
        for y in (-22.29,-14.81,-7.03,4.28):m.box((11.34,y,z+1.12),(.734,.58,3.22),core)
    crown(m,-7,3,35.861,4);crown(m,15,-13,26.94,2)
    place(m.name,(1419,-116,-.318),-.38,(1,1,.898))
    for x,y in [(1401,-110),(1403,-102),(1407,-132)]:
        lamps.append((x,y,12.6,2,1))
canal_hotel()
