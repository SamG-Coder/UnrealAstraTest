"""Bridge maintenance trailer and road furniture in metres."""
def maintenance():
    M=keep(Model('PortableVMS'))
    orange=surface('ee7417',.39,.22,.052)
    alloy=surface('989e9f',.31,.71,.018)
    rubber=surface('151619',.79)
    blackcoat=surface('28282a',.32,.17,.028)
    red_lens=surface('930a08',.22,.14,.38)
    amber=surface('ff7805',.21,.08,1.83)
    diode=surface('ff2505',.18,.015,4.9)
    amber_led=surface('ffb51c',.16,.02,5.6)
    seam=surface('693817',.4,.43)
    # Pressings with rolled edges. Sample each quadrant of the tooling radius.
    def pressed(center,dims,r,mat,tag):
        x,y,z=center
        w,d,h=np.array(dims)*.5
        r=min(w*.92,d*.92,r)
        b=min(.006,h*.66,r*.6)
        rows=[]
        for dz,inset in [(-h,b),(-h+.23*b,.35*b),(-h+b,0),(h-b,0),(h-.23*b,.35*b),(h,b)]:
            row=[]
            for i,(a0,sx,sy) in enumerate([(0,1,1),(pi/2,-1,1),(pi,-1,-1),(3*pi/2,1,-1)]):
                for a in np.linspace(a0,a0+pi/2,6):
                    row.append((x+sx*(w-r)+(r-inset)*cos(a),y+sy*(d-r)+(r-inset)*sin(a),z+dz))
            rows.append(row+[row[0]])
        M.grid(rows,mat,flip=True,tag=tag)
        for j in (0,-1):
            tri=[[0,k,k+1] for k in range(1,len(row)-1)]
            M.add(rows[j][:-1],tri if j==-1 else np.array(tri)[:,::-1],mat,label=tag)
    def bolt(p,axis,rad=.011):
        p=np.array(p);v=np.array(axis)
        M.pipe([p,p+v*rad*.34],rad*1.32,alloy,18,'Washer')
        M.pipe([p+v*rad*.34,p+v*rad*1.14],rad,metal,6,'Hex head')
    def lens(x,y,z,r,case,emitter):
        for dx,scale,depth,ma in [(0,1.22,.044,blackcoat),(-.033,1.04,.019,alloy),(-.046,1.,.023,case)]:
            M.pipe([(x+dx-depth*.5,y,z),(x+dx+depth*.5,y,z)],r*scale,ma,48,'Lamp housing')
        # Recessed individual reflectors behind the concentric Fresnel ribs.
        for a in np.linspace(0,2*pi,13)[:-1]:
            u=y+.67*r*cos(a);v=z+.67*r*sin(a)
            M.pipe([(x-.059,u,v),(x-.065,u,v)],[.16*r,.103*r],emitter,12,'Lens prisms')
        for f in [.39,.49,.88,.94]:
            M.pipe([(x-.059,y+r*f*cos(a),z+r*f*sin(a)) for a in np.linspace(0,2*pi,52)],.0018,case,7,'Lens rings',False)
        M.pipe([(x-.059,y,z),(x-.064,y,z)],.31*r,emitter,22,'Emitter')
    # Formed side channels and diagonal A-frame, safety chains, jack screws.
    for k in [-1,1]:
        y=k*.64
        for h in [.401,.504]:
            pressed((0,y,h),(2.2,.112,.021),.014,orange,'Channel flange')
        pressed((0,y+.027*k,.45),(2.17,.032,.096),.01,orange,'Chassis web')
        M.pipe([(1.026,y,.46),(2.14,0,.44)],.058,orange,28,'Tow brace')
        for x in [-.973,.898]:
            for z,r,h,mat in [(.298,.036,.429,alloy),(.553,.057,.598,orange),(.81,.064,.045,blackcoat),(.237,.061,.056,metal),(.868,.037,.104,alloy)]:
                M.pipe([(x,y,z-h/2),(x,y,z+h/2)],r,mat,32,'Jack leg')
            for z in np.arange(.113,.215,.014):
                M.pipe([(x,y,z),(x,y,z+.006)],.04,metal,22,'Acme thread')
            pressed((x,y,.033),(.221,.195,.032),.022,metal,'Jack foot')
            M.pipe([(x,y,.049),(x,y,.10)],[.079,.043],alloy,24,'Ball foot')
            M.pipe([(x,y,.919),(x+.132,y,.919),(x+.149,y,.94),(x+.149,y,1.017)],.013,metal,18,'Folding crank')
            M.pipe([(x+.149,y,.941),(x+.149,y,1.033)],.021,blackcoat,20,'Crank grip')
            bolt((x,y+.058*k,.517),(0,k,0),.016)
        Y=k*.831
        def wheel(section,ma,tag):
            M.grid([[(r*cos(a),Y+k*t,.338+r*sin(a))for a in np.linspace(0,2*pi,73)]for r,t in section],ma,flip=k<0,tag=tag)
        wheel([(.195,-.092),(.232,-.112),(.291,-.109),(.314,-.098),(.327,-.084),(.332,-.069),(.332,.069),(.328,.085),(.315,.098),(.291,.109),(.247,.114),(.219,.109),(.19,.091),(.195,-.092)],rubber,'Tyre casing')
        for a in np.linspace(0,2*pi,53)[:-1]:
            for side in [-1,1]:
                M.grid([[((.337-.006*abs(v))*cos(t+.034*v),Y+k*side*(.007+.076*v),.338+(.337-.006*abs(v))*sin(t+.034*v))for v in np.linspace(0,1,5)]for t in np.linspace(a,a+.095,4)],blackcoat,flip=side*k<0,tag='Tread blocks')
        wheel([(.002,.069),(.093,.068),(.162,.041),(.179,.052),(.188,.105),(.207,.116),(.216,.11),(.213,.088),(.209,-.091)],alloy,'Rolled steel wheel')
        for a in np.linspace(0,2*pi,11)[:-1]:
            x=.144*sin(a);z=.338+.144*cos(a)
            M.pipe([(x,Y+k*.049,z),(x,Y+k*.068,z)],.024,blackcoat,24,'Wheel recess')
        for a in np.linspace(0,2*pi,6)[:-1]:bolt((.071*sin(a),Y+k*.072,.338+.071*cos(a)),(0,k,0),.015)
        M.pipe([(0,Y,.338),(0,Y+k*.138,.338)],[.061,.046],alloy,36,'Hub')
        arc=np.linspace(.084,pi-.084,74)
        fender=surface('ef7214',.38,.16,.061,'Leaves')
        M.grid([[(r*cos(a),Y+k*u,.338+r*sin(a))for r,u in [(.36,-.135),(.391,-.135),(.398,-.128),(.398,.126),(.394,.135),(.366,.136),(.359,.132),(.36,.124)]] for a in arc],fender,flip=k<0,tag='Rolled fender')
        for u in (-.079,.068):M.pipe([(.399*cos(a),Y+k*u,.338+.399*sin(a)) for a in arc],.0048,orange,10,'Pressing rib')
        pressed((-.404,Y,.255),(.021,.234,.205),.008,rubber,'Mud flap')
        for u in [-.08,.08]:bolt((-.418,Y+u,.333),(-1,0,0))
        # Trailer lamps mounted on the rear crossmember, cable and amber side marker.
        pressed((-1.105,k*.575,.528),(.084,.285,.17),.028,blackcoat,'Light bracket')
        lens(-1.17,k*.638,.526,.057,red_lens,diode)
        lens(-1.17,k*.506,.526,.041,amber,amber_led)
        M.pipe([(-1.06,k*.59,.489),(-.841,k*.529,.36),(-.35,k*.45,.433),(-.207,0,.52)],.011,rubber,14,'Loom')
        for x in [-.695,.683]:
            pressed((x,y,.537),(.174,.109,.037),.015,metal,'Saddle bracket')
            for dx in [-.062,.062]:bolt((x+dx,y,.556),(0,0,1))
    M.pipe([(0,-.871,.337),(0,.871,.337)],.063,blackcoat,32,'Axle')
    for x in [-1.04,-.494,-.09,.337,1.02]:
        pressed((x,0,.463),(.11,1.267,.115),.014,orange,'Cross member')
    pressed((0,0,.551),(2.088,1.182,.057),.036,metal,'Deck lip')
    for y in np.linspace(-.53,.53,16):pressed((0,y,.588),(2.04,.012,.018),.005,blackcoat,'Deck rib')
    M.pipe([(2.08,0,.443),(2.43,0,.443)],[.094,.068],alloy,32,'Coupler')
    pressed((.565,0,.81),(.783,1.14,.427),.056,orange,'Power enclosure')
    pressed((.565,0,1.029),(.793,1.144,.027),.05,rubber,'Lid seal')
    pressed((.565,0,1.064),(.815,1.172,.054),.043,orange,'Lid')
    for y in [-.42,.42]:
        pressed((.159,y,.961),(.038,.082,.193),.014,alloy,'Toggle latch')
        bolt((.136,y,.976),(-1,0,0),.01)
    for y in np.linspace(-.268,.268,13):pressed((.168,y,.789),(.023,.013,.133),.005,blackcoat,'Louvres')
    for z,r,h,ma in [(.593,.124,.841,blackcoat),(1.411,.093,.574,alloy),(1.95,.071,1.144,metal)]:
        M.pipe([(-.21,0,z),(-.21,0,z+h)],r,ma,48,'Sign mast')
        M.pipe([(-.21,0,z+h-.091),(-.21,0,z+h-.032)],r+.019,orange,40,'Mast collar')
    for k in [-1,1]:
        M.pipe([(-.396,k*.46,.59),(-.21,k*.081,1.003)],.027,alloy,18,'Mast gusset')
    M.pipe([(-.068,.11,.612),(.024,.174,.78),(.061,.174,1.226),(-.057,.102,1.62),(-.274,.11,1.944)],.014,rubber,16,'Feed cable')
    M.box((-.38,0,2.431),(.28,2.478,1.6),orange)
    M.box((-.511,0,2.431),(.12,2.411,1.49),black)
    face(M,-.583,0,2.431,2.283,1.342,surface('ffffeb',.3,.1,7.7,tex='Message'))
    for z in (1.69,3.18):
        for y in np.linspace(-1.139,1.139,10):M.pipe([(-.598,y,z),(-.571,y,z)],.015,metal,10)
        M.box((-.051,0,z),(.127,2.16,.067),metal)
    for y in (-1.04,1.04):
        M.pipe([(-.373,y,3.229),(-.373,y,3.412)],.085,amber,48)
        for z in np.linspace(3.262,3.395,9):M.pipe([(-.373,y,z),(-.373,y,z+.005)],.088,amber_led,43,'Beacon optic')
        M.pipe([(-.373,y,3.222),(-.373,y,3.27)],.097,blackcoat,43,'Beacon hood')
        face(M,-.487,y,3.41,1.461,1.461,surface('ffa326',.47,0,2.31,'Glow','Corona'))
    M.box((.128,0,3.338),(1.03,1.66,.067),metal)
    M.box((.128,0,3.38),(.991,1.61,.027),navy)
    for y in np.linspace(-.79,.79,13):M.box((.12,y,3.402),(.972,.009,.013),alloy)
    along(M.name,78,-4.46,0,-.027)
    M=keep(Model('MarkerDrum'))
    def turn(profile,mat,tag,n=80):
        M.grid([[(r*cos(a),r*sin(a),z) for a in np.linspace(0,2*pi,n+1)]for r,z in profile],mat,flip=True,tag=tag)
    # Heavy recycled rubber foot and rolled-in blow-moulded shoulders.
    turn([(.01,.003),(.344,.003),(.358,.011),(.36,.028),(.36,.079),(.354,.093),(.346,.099),(.303,.099),(.286,.094),(.277,.078)],rubber,'Rubber foot',96)
    turn([(.283,.081),(.293,.103),(.298,.11),(.298,.122),(.29,.14),(.287,.151)],orange,'Lock ring')
    tint=surface('eb7422',.47,.037,.083)
    tape=surface('dfdfd3',.35,.08,.119)
    def radius(z):return .301-.081*z
    for j,(a,b) in enumerate(zip([.148,.294,.459,.625,.796],[.294,.459,.625,.796,.934])):
        shift=.0028 if j%2 else 0
        mat=tape if j%2 else tint
        turn([(radius(z)+shift,z)for z in np.linspace(a,b,5)],mat,'Reflective band' if j%2 else 'Barrel')
        r=radius(a)
        turn([(r,a-.014),(r+.005,a-.01),(r+.006,a-.003),(r+.005,a+.003),(r+.003,a+.006)],orange,'Rolled shoulder')
    turn([(.226,.933),(.231,.94),(.232,.95),(.231,.966),(.225,.978),(.202,.987),(.186,.989),(.179,.983),(.158,.98),(.035,.98),(.0002,.98)],tint,'Crown')
    for a in np.linspace(0,2*pi,21)[:-1]:
        M.pipe([(.359*cos(a),.359*sin(a),.023),(.358*cos(a),.358*sin(a),.068)],.004,blackcoat,8,'Grip')
    for k in (-1,1):
        M.pipe([(.018,k*.129,.973),(.018,k*.129,1.046),(.018,k*.106,1.075),(.018,0,1.078)],.017,orange,16,'Handle')
    pressed((0,0,1.044),(.127,.144,.137),.032,orange,'Beacon bracket')
    bolt((.069,0,1.041),(1,0,0),.014)
    lens(-.043,0,1.162,.086,amber,amber_led)
    M.pipe([(-.041,0,1.162),(.054,0,1.162)],[.101,.079],orange,48,'Warning pod')
    for k in (-1,1):
        bolt((-.075,.078*k,1.112),(-1,0,0),.005)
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
