"""Mixed commercial blocks and shuttered service bays on the right hand descent."""
def strip_building(n,s,count,stories,mask,side=1,station=None):
    name=['Pavilion','PalmsOffice','MarketHall'][n]
    m=keep(Model(station or name))
    rng=random.Random(n*84+26)
    w,spacing=count*4.11,4.11
    h=stories*3.52+4.72
    shell=mineral(['bfb9b3','d5cebe','af9e87'][n],.24)
    shade=zinc('939faa',.183)
    trim=surface(['283b43','384043','282321'][n],.36,.39,.142)
    light=surface('f8eee0',.44,.13,2.73)
    # Projection, floor edges, parapets and rebates, anchored to the same structural bays.
    m.box((10,0,h/2),(15.92,w,h),shell)
    m.box((7.48,0,h+.09),(15.92,w+.68,.34),shade)
    for side in [-1,1]:
        m.box((7.33,side*w*.497,h*.5),(16.263,.47,h),shell)
        for x in (1.13,6.43,11.66,14.92):
            m.box((x,side*(w*.5+.14),h*.5),(.38,.462,h),shell)
        for row in range(stories):
            z=row*3.52+6.39
            for x in np.arange(2.38,14.34,1.54):
                m.box((x,side*(w*.5+.192),z),(1.391,.172,2.15),trim)
                m.box((x,side*(w*.5+.268),z),(1.3,.09,2.01),navy if rng.random()<.82 else surface('9dabb5',.24,.35,.42,tex='Frost'))
                m.box((x,side*(w*.5+.38),z-1.072),(1.47,.31,.089),shade)
    for j in range(count):
        y=(j-(count-1)*.5)*spacing
        setback=0 if j%3 else .43
        m.box((.72,y-spacing/2,h/2),(3.056,.492 if j%3==0 else .287,h+.61),shell)
        m.box((.71,y,h-.588),(2.332,spacing,1.24),shell)
        for row in range(stories):
            z=row*3.52+4.802
            m.box((.88,y,z),(2.79,spacing,.223),shell)
            m.box((.821,y,z+3.042),(2.361,spacing,.951),shell)
            m.box((-.339,y,z+.262),(.45,spacing,.352),shade if n==0 else trim)
            for col in [-1,0,1]:
                v=y+col*1.231
                m.box((-.241+setback,v+.602,z+1.55),(.162,.098,2.297),metal)
                face(m,-.328+setback,v,z+1.492,1.193,2.214,pane(.36 if n else .52))
                if col==0 or rng.random()<.23:
                    m.box((-.28+setback,v,z+2.118),(.052,1.204,.061),trim)
            lit=rng.random()<(.171 if n else .354)
            gain=rng.uniform(.363,1.12) if lit else .018
            back=surface('d4d7d1' if j%2 else 'ffe8bd',.65,.07,gain,tex='WallSand')
            face(m,1.964,y,z+1.536,3.92,2.981,back)
            if lit:
                m.box((1.06,y,z+2.511),(.123,2.44,.064),light)
                m.box((1.31,y,z+.721),(.882,2.874,1.36),shade)
                for u in [-.631,.721]:m.box((1.23,y+u,z+1.52),(.174,.772,.452),black)
            if rng.random()<.533:
                for zoff in np.arange(2.58,rng.uniform(.72,2.314),-.071):
                    m.box((.014+setback,y,z+zoff),(.075,3.746,.044),surface('cdcbc0',.61,.09,gain*.71))
            if n==0 and row==stories-1 and j%3==1:
                m.box((-.46,y,z+2.464),(.681,3.67,.163),metal)
                m.box((-.438,y,z+2.348),(.371,2.21,.047),light)
        is_closed=j in mask
        m.box((1.088,y,4.107),(2.45,spacing,1.48),shell)
        if is_closed:
            m.box((.054,y,1.716),(.28,3.818,3.411),shade)
            for z in np.arange(.116,3.272,.11):
                m.box((-.128,y,z),(.172,3.763,.049),metal)
            m.box((-.182,y,.162),(.186,3.71,.189),trim)
        else:
            face(m,-.126,y,1.78,3.811,3.343,pane(.32))
            face(m,2.016,y,1.78,3.817,3.344,surface('dfc692',.64,.09,.646,tex='Frost'))
            for u in [-1.796,-.854,.071,1.023,1.83]:
                m.box((-.177,y+u,1.711),(.207,.073,3.41),trim)
            for side in [-1,1]:
                m.box((-.308,y+.086*side,1.463),(.098,.042,.771),metal)
            m.box((-.19,y,2.72),(.18,3.77,.083),trim)
            for z in [.722,1.24,1.78]:m.box((1.28,y,z),(.39,3.65,.088),shade)
        if n>0 or j%2==0:
            m.box((-1.049,y,3.661),(2.563,4.086,.283),shell)
            m.box((-2.299,y,3.755),(.178,4.09,.446),shade)
            for u in [-1.543,1.543]:
                m.pipe([(-.36,y+u,4.51),(-1.942,y+u,3.769)],.026,metal,8)
                m.pipe([(-1.48,y+u,3.477),(-1.48,y+u,3.534)],.118,bright,16)
        if (j==2 and n>0) or j==count-2:
            m.box((-.59,y,4.393),(.482,5.36,.872),black)
            brand=['N O R T H','PALMS','MARKET'][n] if j==2 else ['P A R K','STUDIO','C O A S T'][n]
            if station:brand=station.upper() if j==2 else 'COLLECTION'
            letterline(m,brand,(-.878,y,4.391),4.67,.502,surface('ff544b' if n>0 else 'c3e3f9',.31,.21,4.18,'Leaves'))
        if j%2==1:
            m.box((-.824,y-1.919,4.466),(.256,.174,.464),trim)
            m.box((-.883,y-1.919,4.25),(.198,.148,.063),bright)
    crown(m,4,-w*.25,h+.38,3)
    for u in [-w*.5+.54,w*.5-.54]:
        m.pipe([(1.81,u,h+.42),(1.81,u,h+1.32)],.091,black,8)
        m.pipe([(1.81,u,h+1.32),(1.81,u,h+1.49)],.13,warm if n==1 else pale,12)
    place(m.name,(*xyz(s,side*21.38)[:2],-.189),yaw(s)+side*pi/2)
    for d in np.arange(s-w/2+4,s+w/2,9.64):lamps.append((*xyz(d,side*18.3)[:2],5.369,2,1))
strip_building(0,1415,11,5,{0,1,4,7})
strip_building(1,1521,8,5,{2,4,5,6})
strip_building(2,1558,8,3,{0,3,6})
strip_building(0,1622,12,2,{0,3,6,7,9},-1,'Avenue')
strip_building(1,1672,8,4,{0,1,2,4},-1,'Beach')
strip_building(2,1610,11,2,{0,1,4,5,6,8},1,'Quay')
strip_building(0,1662,8,3,{1,2,7},1,'North')
