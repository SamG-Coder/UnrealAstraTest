"""Separate continuation beside the flyover and the median guardrail seen in the opening shots."""
def outside_lane():
    m=keep(Model('EastExit'))
    white=surface('e1dfd6',.78,.08,.153)
    road=surface('d2cfc7',.83,.04,.029,'Road','Tarmac')
    def left(d):
        return width(d)-.161 if d<949 else width(d)-.161+(split_inner(d)-width(d)+.161)*ease(d,949,975)
    def right(d):return split_outer(d)
    def loc(d,y,z):return xyz(d,y,z+split_z(d))
    def band(lo,hi,profile,ma,uv=(4,1),flip=False):
        m.grid([[loc(d,y,z)for y,z in profile(d)]for d in range(lo,hi+1)],ma,[[[(d-lo)/uv[0],v]for v in np.linspace(0,uv[1],len(profile(d)))]for d in range(lo,hi+1)],flip=flip)
    band(874,1173,lambda d:[(left(d),0),((left(d)+right(d))/2,0),(right(d),0)],road,(11,1.41))
    band(874,1173,lambda d:[(right(d)-.44,.014),(right(d)-.289,.014)],white)
    band(888,947,lambda d:[(split_inner(d)-.091,.037),(split_inner(d)+.086,.037)],white)
    band(948,1173,lambda d:[(left(d)+.438,.019),(left(d)+.599,.019)],yellow)
    for side in [-1,1]:
        edge=right if side>0 else left
        start=876 if side>0 else 952
        band(start,1173,lambda d:[(edge(d),0),(edge(d)+side*.11,.48),(edge(d)+side*.18,.75),(edge(d)+side*.51,.75),(edge(d)+side*.51,-1.26)],mineral(),flip=side<0)
        for d in range(start,1173,7):
            m.box(loc(d,edge(d)+.119*side,.682),(.132,.047,.076),white,yaw(d))
        for d in range(start+3,1118,33):
            y=edge(d)-side*.881
            z=altitude(d)+split_z(d)
            if z>2.51:m.pipe([loc(d,y,-z-.62),loc(d,y,-1.54),loc(d,y,-.52)],[.59,.691,1.14],stone,18)
    for d in range(903,947,4):
        y=min(split_inner(d)-.15,2.19+3.01*ease(d,891,945))
        # The stripes cross both deck pieces with a slight offset over the pavement seam.
        m.panel([xyz(t,v,.064)for t,v in [(d,2.14),(d+.377,2.14),(d+2.131,y),(d+1.77,y)]],surface('e2e0d3',.66,.07,.138,'Leaves'))
    for d in range(934,1173,38):
        y=right(d)+.23
        place('Pole0',loc(d,y,0),yaw(d))
        beacon(loc(d,y-3.68,9.78),0,1)
    place(m.name,(0,0,0))
def median():
    m=keep(Model('PalmMedian'))
    seq=range(56,337)
    earth=surface('384832',.95,.012,.168,tex='Cast')
    def edge(d):return opposite(d)+6.63
    m.grid([[xyz(d,y,.044)for y in (edge(d),-6.637)]for d in seq],earth)
    for d in range(101,284,19):
        place('Grove2' if d%3 else 'Grove0',xyz(d,-8.481,.037),-.92+.64*sin(d),.926+.14*cos(d))
        m.pipe([xyz(d,-8.481,.034),xyz(d,-8.481,.146)],.84,stone,31)
        m.pipe([xyz(d,-8.481,.138),xyz(d,-8.481,.149)],.75,surface('382619',.89),32)
    place(m.name,(0,0,0))
outside_lane()
median()
