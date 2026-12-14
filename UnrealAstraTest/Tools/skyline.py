"""Place the waterfront and distant skyline."""
def skyline():
    # Long sightline beyond the last exit in the video. Towers rise in clusters above the riverfront.
    g=random.Random(1763)
    occupied=[np.array([x,y])for name,x,y,*_ in objects if name.startswith('Tower')]
    for x,y,lo,hi,count in [(1810,-879,.59,1.09,10),(2053,-787,.521,.906,18),(2400,-723,.32,.655,9),(1966,-570,.281,.75,13),(1760,-644,.21,.451,8),(1677,-459,.226,.379,5),(1613,-807,.38,.62,6),(1630,-305,.3,.58,6),(990,-312,.33,.646,7),(1667,65,.23,.473,8)]:
        for j in range(count):
            for trial in range(20):
                pos=np.array([x+g.uniform(-134,136),y+g.uniform(-133,141)])
                if np.min(np.hypot(X-pos[0],Y-pos[1]))<132:continue
                if np.min(np.linalg.norm(np.asarray(occupied)-pos,axis=1))<53:continue
                occupied.append(pos)
                i=g.randrange(18)
                extent=g.uniform(.84,1.29)
                place('Tower'+str(i),(*pos,-.36),g.choice([-.661,-.21,.09,.04]),(extent,extent,g.uniform(lo,hi)*(.56 if x<1800 else .764)))
                break
    # Abutting wharves, railings and marker lamps follow the shoreline.
    m=keep(Model('Wharves'))
    for bank in [-1,1]:
        y=bank*248
        m.box((609,y,.5),(574,12,2.34),mineral('555c5e',.28))
        for j in range(62):
            p=324+9.28*j
            for h in [2.08,2.48]:m.box((p,y-bank*5.84,h),(9.29,.078,.065),metal)
            m.box((p,y-bank*5.84,2.06),(.091,.087,.948),metal)
            if j%2==0:
                m.pipe([(p,y,1.5),(p,y,6.39)],.083,metal,10)
                m.pipe([(p,y,6.39),(p,y,6.83)],.251,bright if j%6 else warm,12)
                face(m,p,y,6.56,4.94,4.94,surface('ffe2c3',.4,.2,1.384,'Glow','Corona'))
    place(m.name,(0,0,0))
