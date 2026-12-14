from mesh import *
def ease(x,a,b):
    q=min(1,max(0,(x-a)/(b-a)))
    return q*q*(3-2*q)
def yaw(s):
    return .071*sin(s/102)-.075*ease(s,255,385)+.08*ease(s,470,720)+.394*ease(s,905,1040)-.205*ease(s,1060,1145)-1.255*ease(s,1190,1304)+.17*ease(s,1310,1450)+.281*ease(s,1500,1640)
def altitude(s):
    return 2.2+20*ease(s,295,632)-17*ease(s,660,966)+10.1*ease(s,1000,1180)-15.56*ease(s,1380,1607)+.42*sin(s/94)*(1-ease(s,1450,1630))
def width(s):return 6.09-3.47*ease(s,869,988)+3.47*ease(s,1545,1645)
def opposite(s):return -13.62-46*ease(s,889,1145)-3.37*ease(s,26,88)*(1-ease(s,262,352))
def split_inner(s):
    return 1.884+3.4*ease(s,888,952)+10.13*ease(s,959,1084)+6.6*ease(s,1084,1188)
def split_outer(s):
    return max(split_inner(s)+4.152,6.09+3.46*ease(s,877,952))+2.24*ease(s,952,1044)
def split_z(s):
    return .001+.021*ease(s,883,909)-ease(s,954,1149)*(altitude(s)+.34)
def branch(s):return 3.73+(0.5*(split_inner(s)+split_outer(s))-3.73)*ease(s,864,919)
def western_z(s):
    return -(altitude(s)+.354)*ease(s,985,1175)
def xyz(s,y=0,z=0):
    pos=np.interp(s,D,X),np.interp(s,D,Y)
    return (pos[0]-y*sin(yaw(s)),pos[1]+y*cos(yaw(s)),altitude(s)+z)
D=np.arange(-144,2051)
X=np.cumsum(np.cos([yaw(s-.5)for s in D]))
Y=np.cumsum(np.sin([yaw(s-.5)for s in D]))
X-=X[144];Y-=Y[144]
def savepath():
    np.savetxt(data/'Route.csv',[[s,*xyz(s),yaw(s),width(s),opposite(s),western_z(s),branch(s),split_z(s)]for s in D],fmt='%.6f',delimiter=',')
def asphalt(s0,s1,key):
    M=Model('Route'+str(key))
    stone=surface('d7d0c2',.91,0,.028,'Surface','Cast')
    curb=surface('7e7d77',.67)
    silver=surface('aba8a0',.36,.56)
    dark=surface('363d45',.52,.34)
    yellow=surface('ffb01a',.55,.03,.31)
    marking=surface('e4dfd3',.56,.03,.083)
    def strip(seq,profiles,finish,repeat=6,scale=1,flip=False):
        # Angle changes bind the carriageway, barrier and paint to the same stations.
        xy=[];uv=[]
        for s in seq:
            pts=profiles(s)
            xy.append([position(s,y,z)for y,z in pts])
            uv.append([[(s-s0)/repeat,u*scale] for u in np.linspace(0,1,len(pts))])
        M.grid(xy,finish,uv,flip)
    def paint(a,b,y,w,finish):
        strip(np.linspace(a,b,1+int(math.ceil(b-a))),lambda s:[(y(s)-w,.012),(y(s)+w,.012)],finish)
    seq=range(s0,s1+1)
    for op in (False,True):
        if op and s0>=1200:continue
        def c(s):return opposite(s) if op else 0
        def w(s):return 6.09 if op else width(s)
        def position(s,y,z):
            return xyz(s,y,z+western_z(s) if op else z)
        # One continuous UV field across all 120 m construction sections.
        # A local station influences the tyre tracks without repeating a dark
        # patch for each lane or sliding the road texture when it narrows.
        longitudinal=np.array(seq)[:,None].astype(float)
        lateral=np.array([np.linspace(-w(s),w(s),67) for s in seq])
        road_xyz=np.array([[position(s,c(s)+y,0) for y in yy] for s,yy in zip(seq,lateral)])
        road_uv=np.stack([np.broadcast_to(longitudinal,lateral.shape),lateral],axis=2)/5.4
        dust=.017*np.sin(.21*longitudinal+2.71*lateral)+.015*np.cos(.083*longitudinal-4.73*lateral)
        wheel=np.zeros_like(lateral)
        for lane in [-3.75,0,3.75]:
            for off in [-.82,.82]:
                track=lane+off+.062*np.sin(longitudinal*.093+lane)+.025*np.sin(longitudinal*.043-off)
                wheel+=np.exp(-((lateral-track)/.29)**2)
        factor=1+dust-wheel*(.097+.027*np.cos(.137*longitudinal+lateral))
        factor+=np.maximum(0,abs(lateral)-np.array([w(s) for s in seq])[:,None]+.68)*.14
        mat=surface(col('dbd7cd')*factor.reshape(-1,1),.756,.016,.025,'Road','Tarmac')
        M.grid(road_xyz,mat,road_uv,tag='Wearing course')
        M.parts[-1][2][:,13]=np.clip(.757-.108*wheel.reshape(-1),.54,.85)
        strip(seq,lambda s:[(c(s)+w(s),-1.24),(c(s)-w(s),-1.24)],curb)
        for k in (-1,1):
            def edge(s):return c(s)+k*w(s)
            def rail(s):
                h=.119+.631*ease(s,309,372)
                if op:return h
                if k>0:h-=.83*ease(s,862,877)*(1-ease(s,946,953))
                h-=.446*ease(s,733,765)*(1-ease(s,836,868))
                h+=.28*ease(s,971,1042)-.898*ease(s,1566,1592)
                if k>0:h-=.69*ease(s,1167,1182)*(1-ease(s,1215,1227))
                return max(.021,h)
            strip(seq,lambda s:[(edge(s)+k*.47,-1.26),(edge(s)+k*.47,rail(s)),(edge(s)+k*.132,rail(s)),(edge(s)+k*.111,min(.34,rail(s)*.85)),(edge(s),min(.12,rail(s)*.49)),(edge(s),-.035)],stone,3.5,1,k>0)
            strip(seq,lambda s:[(edge(s)-k*.12,.002),(edge(s)+k*.007,.002)],dark,3.5,1,k<0)
            if not op and k>0 and s0==840:
                paint(s0,875,lambda s:edge(s)-.338,.067,marking)
                paint(949,s1,lambda s:edge(s)-.338,.067,marking)
            else:paint(s0,s1,lambda s:edge(s)-k*.338,.067,yellow if (k<0)!=op else marking)
            if 450<=s0<710 and op==(k==-1):
                wire=surface('c8bdad',.55,.45,.065,'Leaves','Wire')
                def barrier(s,h):return (edge(s)+(.21-.28*ease(h,2.06,2.65))*k,h)
                strip(seq,lambda d:[barrier(d,z)for z in (.87,2.05,2.57)],wire,1.61,1.12)
                for z in [1.09,2.095,2.57]:
                    M.pipe([xyz(d,*barrier(d,z))for d in seq],.026,silver,10)
                for d in range(s0,s1,4):
                    M.pipe([xyz(d,*barrier(d,z))for z in (.74,2.11,2.626)],.048,silver,12)
                    M.box(xyz(d,*barrier(d,.84)),(.18,.17,.29),dark,yaw(d))
            def rail_profile(h):return [(0,h-.137),(-.069,h-.082),(-.041,h-.015),(-.074,h+.063),(-.006,h+.147),(.024,h+.151)]
            if s0<360 or 720<=s0<=840:
                ss=[d for d in seq if d<=310 or 737<=d<=859]
                if len(ss)>1:
                    strip(ss,lambda d:[(edge(d)+k*(.178+u),z)for u,z in rail_profile(.611 if d<=310 else .819)],surface('c5c5bd',.429,.55,.049,'Leaves'),3.7,1,k==1)
                    for d in range(min(ss),max(ss)+1,3):
                        h=.61 if d<=310 else .816
                        M.box(position(d,edge(d)+k*.246,h*.51),(.112,.133,h*1.164),silver,yaw(d))
                        for dz in [-.08,.051]:M.box(position(d,edge(d)+k*.096,h+dz),(.036,.019,.038),dark,yaw(d))
            if s0<840 and s0>=240:
                ss=[d for d in seq if 308<=d<=741]
                if len(ss)>1:
                    M.pipe([position(d,edge(d)+.25*k,rail(d)+.206)for d in ss],.052,silver,12)
                    for d in range(min(ss),max(ss)+1,5):
                        M.box(position(d,edge(d)+.254*k,rail(d)+.098),(.09,.102,.216),silver,yaw(d))
            if k>0 and not op and s0 in (1080,1200):
                ss=[d for d in seq if 1171<=d<=1223]
                if len(ss)>1:
                    for h in [.581,.913,1.164]:
                        M.pipe([xyz(d,edge(d)+.246,h)for d in ss],.052,silver,12)
                    for d in range(min(ss),max(ss),2):
                        M.box(xyz(d,edge(d)+.246,.763),(.091,.107,.865),silver,yaw(d))
                        M.box(xyz(d,edge(d)+.175,1.138),(.101,.141,.078),surface('f1250e',.28,.05,3.8),yaw(d))
            for s in range(s0,s1,12):
                if s>1582 or (k==1 and not op and 869<s<952):continue
                y=edge(s)+k*.078
                M.box(position(s,y,.495),(.101,.052,.078),surface('ffb249' if k==-1 else 'e6e3ce',.3,.1,.87),yaw(s))
            for s in range(s0,s1,12):
                if w(s+2)>5.12 and not (not op and k<0 and 35<s<97):
                    paint(s,s+4,lambda t:c(t)+k*1.875,.071,marking)
                    M.box(position(s+6,c(s+6)+k*1.875,.02),(.098,.098,.033),surface('dcceaf',.45,.1,.7),yaw(s))
        for s in range(s0,s1,30):
            if altitude(s)>3 and (not op or s<1108):
                M.box(position(s,c(s),-1.68),(2,2*w(s)+.576,1.03),curb,yaw(s))
                for k in [-1,1]:
                    M.pipe([position(s,c(s)+k*w(s)*.59,-altitude(s)-2),position(s,c(s)+k*w(s)*.59,-2.89),position(s,c(s)+k*w(s)*.59,-1.83)],[.823,.87,1.33],stone,20)
        if 300<=s0<=960:
            for s in range(s0,s1,36):
                for d in [-.14,0,.14]:M.box(position(s+d,c(s),.003),(.051,2*w(s)-.24,.011),dark,yaw(s))
    return M
