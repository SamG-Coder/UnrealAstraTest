"""Rounded eastern end and long windowed service wing on the left of the downhill approach."""
def arena():
    m=keep(Model('Arena'))
    rng=random.Random(115)
    frost=surface('fcf6dc',.51,.1,.986,tex='Frost')
    frame=surface('454f56',.31,.49,.183)
    amber=surface('ffce8f',.49,.12,2.88)
    cobalt=surface('0e47ff',.39,.29,3.18)
    cyan=surface('236cff',.28,.37,2.16)
    core=mineral('dddad0',.22)
    dull=zinc('a6acae',.19)
    m.pipe([(0,0,.02),(0,0,19.8)],24,core,124)
    # Floor decks with recessed hospitality spaces, dark glazing bars and suspended fittings.
    for k,z in enumerate([0,4.92,9.84,14.76]):
        m.pipe([(0,0,z),(0,0,z+.32)],29.49,dull,144)
        for j in range(108):
            a=j*2*pi/108;b=(j+1)*2*pi/108;f=(a+b)/2
            on=rng.random() < (.31 if k>1 else .76)
            warmwall=surface(rng.choice(['ffe3b7','ca9d72','d0e1df','e9e4d0']),.61,.04,rng.uniform(.37,1.06) if on else .061,tex='WallSand')
            sector(m,a,b,z+.32,z+4.9,24.19,warmwall)
            sector(m,a,b,z+.32,z+4.92,29.02,pane(.41 if k else .28))
            m.box(polar(29.08,a,z+2.48),(.176,.113,4.89),frame,a)
            for dz in [.38,3.27,4.52]:m.box(polar(29.08,f,z+dz),(.152,1.71,.087),frame,f)
            if j%3==1:
                m.box(polar(26,a,z+2.58),(.585,.517,4.91),core,a)
                for u in [-.43,.43]:
                    m.box(polar(27.03,f+u*.037,z+1.071),(.48,.59,1.14),black,f)
                m.box(polar(26.6,f,z+1.323),(.74,1.28,.13),metal,f)
            if on:
                m.pipe([polar(26.37,f,z+4.89),polar(26.37,f,z+4.18)],.016,black,6)
                m.pipe([polar(26.37,f,z+4.11),polar(26.37,f,z+4.21)],.164,amber,12)
                m.box(polar(26,f,z+4.83),(4.25,1.57,.08),surface('eabc86',.77,.01,.42),f)
            if k==0 and j%3:
                for da in (-.009,.009):
                    m.box(polar(29.138,f+da,z+1.81),(.107,.064,2.89),metal,f)
                    m.box(polar(29.267,f+da,z+1.54),(.101,.047,.746),pale,f)
    for j in range(27):
        a=j*2*pi/27
        m.box(polar(30.13,a,9.92),(1.87,.946,19.84),core,a)
        for z in np.arange(.37,19.71,1.47):m.box(polar(31.071,a,z),(.022,.956,.033),metal,a)
        for z in [4.08,19.28]:
            m.box(polar(31.149,a,z),(.215,.41,.134),frame,a)
            m.box(polar(31.149,a,z-.069),(.199,.332,.05),amber,a)
    # Perforated screens arc around the corner. Blue highlights are confined to the entry fins.
    def zline(a):return 11.55+1.17*sin(6*a)+1.91*cos(3*a)
    for j in range(324):
        a,b=j*2*pi/324,(j+1)*2*pi/324
        is_entry=0.14<a<1.11
        if is_entry:
            low,high=5.28,zline(a)+2
            for u in [a,a+.0097]:
                r=31.314+.12*cos(11*u)
                m.box(polar(r,u,(high+low)*.5),(.57,.081,high-low),zinc('1f4eff',1.29+.46*sin(u*16)),u+.33)
                m.box(polar(r+.303,u,(high+low)*.5),(.048,.033,high-low),cobalt,u)
                for h in [low,high]:m.box(polar(r+.17,u,h),(.27,.124,.099),cyan,u)
            if j%3==0:
                m.pipe([polar(31.11,a,4.83),polar(36.59,a,4.83)],.06,metal,10)
                m.pipe([polar(31.11,a,6.19),polar(35.52,a,4.83)],.037,metal,9)
                m.box(polar(34.57,a,4.74),(.36,.21,.098),bright,a)
            m.panel([polar(r,u,4.87)for r,u in [(31,a),(36.62,a),(36.62,b),(31,b)]],pane(.64))
        for layer in ([1] if is_entry else [0,1]):
            def v(u):return zline(u)+(-2.69 if not layer else 2.07)
            m.panel([polar(30.68,u,v(u)+dz)for u,dz in [(a,0),(b,0),(b,1.651),(a,1.651)]],surface('beb6aa',.46,.55,.31,'Leaves','Perforation'))
            for z in [0,1.65]:m.pipe([polar(30.68,u,v(u)+z) for u in (a,b)],.038,metal,7)
    for z,h,r,mat in [(19.64,.44,32.4,core),(20.08,.079,32.51,red),(20.19,2.13,32.39,zinc('adb0b9',.25)),(22.32,.161,32.06,metal),(22.49,.17,30.23,black)]:
        m.pipe([(0,0,z),(0,0,z+h)],r,mat,156)
    for j in range(135):
        a,b=j*2*pi/135,(j+1)*2*pi/135
        sector(m,a,b,20.204,22.32,32.432,zinc('c3c6c9' if j%8 else 'adb2ba',.26))
        m.box(polar(32.452,a,21.16),(.05,.052,2.074),metal,a)
        m.pipe([polar(29.6,a,22.38),polar(29.6,a,23.62)],.03,metal,8)
        m.pipe([polar(29.6,a,23.57),polar(29.6,b,23.57)],.042,metal,8)
        if j%9==0:
            m.pipe([polar(29.64,a,23.63),polar(29.64,a,23.91)],.126,red,12)
            face(m,*polar(29.64,a,23.8),2.61,2.61,surface('ff0a07',.37,.04,1.28,'Glow','Corona'))
    # Plain administration block as seen between the worksite and the blue-lit corner.
    m.box((-23,9,10.61),(43,34,21.43),core)
    m.box((-32,8,20.99),(24,32,1.42),dull)
    for i in range(12):
        x=-42.1+i*3.34
        m.box((x,26.11,3.3),(3.312,.51,6.76),mineral('e3e2d5',.18 if i<7 else 1.27))
        for row in range(3):
            z=8+4.41*row
            m.box((x,26.123,z+1.19),(3.312,.46,4.39),core)
            for k in range(3):
                px=x+1.013*(k-1)
                m.box((px,26.362,z+1.1),(.972,.115,2.43),frame)
                m.box((px,26.425,z+1.103),(.877,.06,2.249),navy if rng.random()<.918 else surface('b1d0dc',.22,.4,.45,tex='Frost'))
                m.box((px,26.48,z+1.37),(.957,.082,.091),frame)
        if i%2==0:
            m.box((x,26.82,6.68),(.788,.478,.256),metal)
            m.box((x,26.91,6.556),(.637,.367,.056),bright)
    m.box((-23,26.3,21.28),(43.36,1.89,.44),metal)
    for z in [22.11,22.67]:
        m.box((-23,25.99,z),(43,.05,.049),metal)
    for x in np.arange(-43,0,2.54):
        m.box((x,25.99,21.94),(.054,.063,1.62),metal)
        m.box((x,25.99,22.82),(.115,.125,.22),red)
    crown(m,-38,18,21.86,5);crown(m,0,-4,22.74,4)
    for x,z in [(-32,26.41),(-12,14.59)]:aerial(m,x,6,22.71,z)
    for x in np.arange(-42,-8,6.21):
        m.box((x,-8.15,2.02),(5,.22,4.04),black)
        for j in range(33):m.box((x,-8.29,2.073+.113*(j-16)),(4.86,.132,.092),metal)
        for s in [-1,1]:m.pipe([(x+s*2.52,-9,.1),(x+s*2.52,-9,1.21)],.096,yellow,16)
    for j in range(-7,8):
        for k in range(7):m.box((j*5.98,29+k*4.61,-.14),(5.97,4.6,.216),paver())
    place(m.name,(1323,-194,-.277))
    for i in range(7):
        x,y=1297+i*9.51,-156.22+.5*sin(i*2)
        place('Grove0' if i in (2,5) else 'Grove1',(x,y,-.353),i*1.7,.99 if i%2 else 1.25)
        if i%2==0:lamps.append((x,y,18.91,0,1))
        m.pipe([(x-1323,y+194,-.122),(x-1323,y+194,.48)],1.52,mineral(),40)
        m.pipe([(x-1323,y+194,.48),(x-1323,y+194,.498)],1.397,surface('3c332b',.89),40)
        for a in np.linspace(0,2*pi,32,endpoint=False):
            m.pipe([(x-1323+1.52*cos(a),y+194+1.52*sin(a),.48),(x-1323+1.52*cos(a+.19635),y+194+1.52*sin(a+.19635),.48)],.062,pale,8)
arena()
