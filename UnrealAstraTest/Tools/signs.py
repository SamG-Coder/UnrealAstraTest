"""Roadside navigation cues at the maintenance taper, causeway and fork."""
def navigation():
    post=zinc('b2af9c',.062)
    ink=surface('17191e',.52,.05,.07)
    retro=surface('f4f1e5',.43,.11,.493)
    caution=surface('ffbf1a',.46,.08,.514)
    def stand(m):
        m.pipe([(.074,0,0),(.074,0,3.51)],.053,post,12)
        m.pipe([(.074,0,0),(.074,0,.196)],.089,metal,16)
        for z in (2.43,3.31):
            m.box((.096,0,z),(.13,.072,.164),ink)
            m.box((.062,0,z),(.135,.656,.061),metal)
        for z in (2.41,3.37):
            m.pipe([(-.054,0,z),(-.037,0,z)],.0145,metal,10)
    for value in (40,50):
        m=keep(Model('Advisory'+str(value)))
        ma=retro if value==50 else caution
        stand(m)
        m.box((0,0,2.904),(.042,.894,1.158),ma)
        face(m,-.024,0,2.904,.844,1.11,ink)
        face(m,-.027,0,2.904,.792,1.052,ma)
        text=[('SPEED',3.273,.568,.119),('LIMIT',3.087,.525,.12),('50',2.691,.62,.413)] if value==50 else [('EXIT',3.26,.61,.164),('40',2.913,.626,.385),('MPH',2.547,.541,.117)]
        for word,z,w,h in text:letterline(m,word,(-.044,0,z),w,h,ink,extrusion=.003)
        d=239 if value==50 else 915
        along(m.name,d,(width(d)+.217)*(1 if value==50 else -1),0,.11 if value==50 else -.067)
    m=keep(Model('LanesConverge'))
    stand(m)
    def diamond(depth,r,ma):
        m.panel([(depth,v,2.904+h)for v,h in [(0,r),(r,0),(0,-r),(-r,0)]],ma)
    diamond(-.023,.779,caution)
    diamond(-.026,.726,ink)
    diamond(-.029,.684,caution)
    m.box((-.042,-.112,2.899),(.021,.098,.825),ink)
    m.box((-.042,.187,2.652),(.021,.095,.263),ink)
    m.panel([(-.054,v,2.904+h)for v,h in [(.141,-.119),(-.125,.114),(-.059,.191),(.234,-.081)]],ink)
    for d,k in [(89,-1),(170,-1),(315,1),(859,1),(978,1)]:
        along(m.name,d,(width(d)+.238)*k,0,k*.144)
navigation()
