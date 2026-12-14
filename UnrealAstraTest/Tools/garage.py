"""The slotted garage beside the ramp at the end of the bend."""
def garage():
    m=keep(Model('Garage'))
    a=mineral('a2a89e',.206)
    seagreen=mineral('80bdb8',.24)
    pink=mineral('de8e96',.49)
    marine=surface('152125',.51,.35,.07)
    rng=random.Random(872)
    # Five open decks. Alternating ramps are visible through the fins.
    for row in range(6):
        z=.13+row*3.46
        m.box((10,0,z),(20.45,33,.29),a)
        if row<5:
            m.panel([(11,-13,z+.19),(17,-13,z+.19),(17,12,z+3.59),(11,12,z+3.59)],a)
            for y in [-14,-7,0,7,14]:
                m.box((5.42,y,z+1.82),(.576,.62,3.55),a)
                m.box((5.4,y,z+3.14),(10,.33,.53),a)
                m.box((3.28,y+1.44,z+3.211),(2.36,.198,.108),bright if rng.random()<.74 else metal)
        for b in range(5):
            y=b*6.53-13.06
            m.box((-.18,y,z+.46),(.67,6.47,1.15),pink if row==0 else seagreen)
            m.box((-.46,y,z+1.01),(.357,6.51,.126),metal)
            if row<5:
                for k in range(10):
                    m.box((-.23,y,z+1.12+.186*k),(.273,6.53,.069),marine)
                    if k%3==0:m.box((-.252,y,z+1.18+.186*k),(.201,6.52,.027),metal)
                for u in [-1.43,0,1.43]:m.box((-.43,y+u,z+1.98),(.281,.097,1.94),metal)
        for k in [-1,1]:
            m.box((10,k*16.417,z+.43),(20.35,.37,1.17),a)
            for r in [2,7,12,17]:
                if row<5:m.box((r,k*16.209,z+1.78),(.37,.41,3.23),a)
        for k in [-1,1]:m.box((9.31,k*11.21,z+.186),(2.58,.111,.033),yellow)
    for j in range(6):
        y=j*6.53-16.325
        m.box((-.13,y,9.28),(.938,.713,18.99),seagreen)
        m.box((-.596,y,8.164),(.26,1.02,5.83),pink)
        m.box((-.846,y,9.53),(.47,.756,.194),black)
        m.box((-.94,y,9.408),(.26,.641,.068),bright)
    m.box((1.01,-12.76,10.11),(4.64,6.81,20.24),mineral('778ca6',.23))
    for j in range(5):
        z=1.7+3.31*j
        for y in [-14.9,-13.49,-12.03,-10.56]:
            m.box((-1.382,y,z),(.248,1.32,2.34),navy)
            m.box((-1.545,y,z+.863),(.125,1.342,.085),metal)
            m.box((-1.545,y,z-.642),(.125,1.342,.082),metal)
            if j%3 and y>-13:m.box((-1.531,y,z+.39),(.063,1.22,.76),surface('c4d0df',.35,.16,.44,tex='Frost'))
    m.box((10,15.98,9.68),(20.19,.73,19.3),seagreen)
    for row in range(6):
        for x in np.linspace(1.5,18,16):
            m.box((x,16.43,row*2.81+1.08),(1.018,.189,1.72),navy)
            m.box((x,16.53,row*2.81+1.11),(1.071,.162,.074),metal)
    m.box((.48,0,18.68),(3.16,33.77,.243),zinc())
    m.box((-.17,0,18.81),(.58,33.87,.178),metal)
    s=1367
    angle=yaw(s)+pi/2
    place(m.name,(*xyz(s,21.71)[:2],-.31),angle)
    for d in (1356,1369,1381):
        lamps.append((*xyz(d,19.54)[:2],10.58,0,1))
garage()
