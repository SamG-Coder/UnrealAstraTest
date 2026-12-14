"""Model tower envelopes in metres. Each strip carries a real cross-section.
The same vertices, face normals and finish channels go to Blender and UE.
Office activity is deterministic and grouped into suites along each floor.
"""
from mesh import Model, surface, unit, col, np, math, cos, sin, pi
import random

# A perimeter consists of window bays. The positive direction is counterclockwise,
# so (dy, -dx) points toward the street. Each terrace gets its own perimeter.
def footprint(rx, ry, style, spacing, center=(0,0)):
    if style=='ellipse':
        count=4*max(10,round(pi*(rx+ry)/spacing/4))
        a=np.arange(count)*2*pi/count
        p=np.c_[rx*np.cos(a),ry*np.sin(a)]
    else:
        corner=min(rx,ry)*dict(square=.025,cut=.22,curve=.38,notch=.11)[style]
        arc=7 if style=='curve' else 1
        vertices=[]
        for j in range(4):
            k=j*pi/2
            x=(rx-corner)*(1 if j in (0,3) else -1)
            y=(ry-corner)*(1 if j in (0,1) else -1)
            for a in np.linspace(k,k+pi/2,arc+1):
                vertices.append(np.array([x+corner*cos(a),y+corner*sin(a)]))
        points=[]
        for a,b in zip(vertices,vertices[1:]+vertices[:1]):
            n=max(1,round(np.linalg.norm(b-a)/spacing))
            points.extend([a+(b-a)*(t/n) for t in range(n)])
        p=np.array(points)
    return p+np.array(center)

class Envelope:
    """Batch disconnected quads by finish, retaining hard edges at reveals."""
    def __init__(self, model, poly):
        self.model=model
        self.a=poly
        self.b=np.roll(poly,-1,axis=0)
        self.t=unit(self.b-self.a)
        n=np.c_[self.t[:,1],-self.t[:,0]]
        # Miter offsets so angled corners stay closed even on a projecting floor.
        prev=np.roll(n,1,axis=0)
        self.m=(n+prev)/(1+(prev*n).sum(1))[:,None]
        self.k=np.linalg.norm(self.b-self.a,axis=1)
        self.groups={}
    def plane(self,u0,u1,d1,d2,z1,z2,mat):
        p=self.a+self.m*d1+self.t*u0
        q=self.b+np.roll(self.m,-1,axis=0)*d1-self.t*u1
        r=self.b+np.roll(self.m,-1,axis=0)*d2-self.t*u1
        s=self.a+self.m*d2+self.t*u0
        geom=np.stack([np.c_[p,np.full(len(p),z1)],np.c_[q,np.full(len(q),z1)],
                       np.c_[r,np.full(len(r),z2)],np.c_[s,np.full(len(s),z2)]],1)
        group=self.groups.setdefault('Tectonic bands',[])
        group.extend(zip(geom,[mat]*len(p)))
    def profile(self,section):
        for (d,z,_),(d2,z2,finish) in zip(section,section[1:]):
            self.plane(0,0,d,d2,z,z2,finish)
    def face(self,j,left,right,z0,z1,depth,material,part):
        # Depth is measured out from the glazing plane. Move along a
        # miter-corrected line so the reveals align on rounded corners.
        a,b=self.a[j],self.b[j]
        k=self.k[j]
        n=(j+1)%len(self.a)
        ax=a[0]+depth*self.m[j,0];ay=a[1]+depth*self.m[j,1]
        bx=b[0]+depth*self.m[n,0];by=b[1]+depth*self.m[n,1]
        dx=(bx-ax)/k;dy=(by-ay)/k
        x=ax+left*dx;y=ay+left*dy;xx=ax+right*dx;yy=ay+right*dy
        self.groups.setdefault(part,[]).append(([(x,y,z0),(xx,yy,z0),(xx,yy,z1),(x,y,z1)],material))
    def fin(self,j,x,width,z0,z1,back,front,plate,edge):
        t=self.t[j]
        n=np.array([t[1],-t[0]])
        c=self.a[j]+t*x
        p=c-t*width*.5
        r=c+t*width*.5
        coords=[p+n*back,p+n*front,r+n*front,r+n*back]
        batch=self.groups.setdefault('Window framing',[])
        for a,b,mat in zip(coords,coords[1:],(edge,plate,edge)):
            batch.append(( [(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat ))
        batch.append(( [(*q,z1) for q in coords],plate ))
        batch.append(( [(*q,z0) for q in coords[::-1]],edge ))
    def lid(self,level,mat):
        n=len(self.a)
        p=np.vstack((self.a,self.a.mean(axis=0)))
        self.model.add(np.c_[p,np.full(n+1,level)],
            [[n,j,(j+1)%n] for j in range(n)],mat,label='Roof and terraces')
    def emit(self):
        for tag,items in self.groups.items():
            if not items:continue
            quad,finishes=zip(*items)
            q=np.asarray(quad,dtype=np.float32)
            ids=np.arange(len(q))[:,None,None]*4+np.array([[[0,1,2],[0,2,3]]])
            self.model.add(q.reshape(-1,3),ids.reshape(-1,3),surface('ffffff'),label=tag)
            channels=np.asarray([[power,metal,*rgb,rough] for _,rgb,rough,metal,power in finishes],dtype=np.float32)
            self.model.parts[-1][2][:,8:14]=np.repeat(channels,4,axis=0)
        self.groups.clear()

def night_finish(rgb,energy,rough=.33,metallic=.26):
    return surface(rgb,rough,metallic,energy)

# Stone, main mullions, glass, lobby highlights and roof lighting.
schemes=[
 ('ada998','626e75','294659','ffdb99','f6d793'),
 ('b78662','485563','1b3d52','ffc78b','eda868'),
 ('d5c9b8','5b6470','334958','f9d7a6','bae4f4'),
 ('9eabb8','3c5565','22425b','fdf2d5','79c8e9'),
 ('9b9185','675545','233d46','ffe198','e7b97e'),
 ('c4c3ba','465660','293849','ffd797','d1e5ed'),
 ('8c9ca1','49616b','163a48','e4eeee','76cacd'),
 ('bd987b','514a44','393849','ffbf8f','eda88a')]
def suites(env,i,first,last,rng,style,base):
    stone,alloy,blue,amber,line=schemes[i%len(schemes)]
    frame=night_finish(alloy,.31,.32,.59)
    pier=night_finish(stone,.215,.47,.23)
    recess=night_finish('1b252e',.18,.52,.21)
    seal=night_finish('151b21',.099,.42,.38)
    led=night_finish(line,.88,.29,.18)
    office=i in {0,1,3,4,6,8,9,10,12,13,15,16,17,19,20,21,25,28,31}
    stride=2+i%3
    spandrel=night_finish(blue,.22,.43,.56)
    colors=['ffdb9f','ffc590','ffe1b9','ffd99b','fff1d9','d5e9fa','a0c3ee','f5e4d1','fff5e6']
    glazing=night_finish(blue,.29,.21,.51)
    h=3.32
    count=len(env.k)
    # Tall, narrow fins divide wider paired bays. Recessed jambs carry the
    # shadows past the tinted exterior. They extend the height of this tier.
    for j,w in enumerate(env.k):
        strong=j%stride==0 and w>1.28
        face= pier if strong and i%3!=1 else frame
        depth=.31+.09*(i%4) if strong else .145
        env.fin(j,.022,.21 if strong else .112,first*h,last*h,-.07,depth,face,recess)
        if w>=1.85:
            env.fin(j,w*.49,.062,first*h,last*h,-.015,.084,frame,seal)
        if strong and i in (1,4,5,9,12,15,21,26):
            env.fin(j,.021,.064,first*h+.42,last*h-.32,depth-.01,depth+.047,
                    night_finish(line,.78 if i in (1,5,15) else .38),recess)
    # A staggered grid of actual recessed bays. Rooms share light in groups,
    # with differing blinds, desk lights and dark parapets breaking the grid.
    for row in range(first,last):
        z=row*h
        lobby=row==0
        amenity=(row==last-1 and last-first>3) or (row%12==7 and i%4 in (1,2))
        setback=row==first and row>0
        busy=(.59 if lobby else .55 if amenity else rng.uniform(.125,.33) if office else rng.uniform(.16,.31))
        if not lobby and not amenity and rng.random()<.155:busy*=.22
        outward=.25 if office else .42
        major=lobby or setback or row%6==i%6 and i%4!=2
        # Continuous raking sill, return, shadow gap, fascia, and ceiling slab.
        env.profile([(.012,z-.015,None),(.022,z+.34 if not lobby else z+.16,spandrel),
                     (-.009,z+.435 if not lobby else z+.20,seal)])
        env.profile([(-.018,z+2.89,None),(.026,z+2.93,recess),
                     (outward+(.29 if major else 0),z+3.01,seal),
                     (outward+(.29 if major else 0),z+3.205,pier if major or not office else frame),
                     (.036,z+3.247,frame),(.016,z+h,recess)])
        if amenity or setback:
            env.plane(0,0,.034,.034,z+2.82,z+2.91,led)
        suite=0
        for j,w in enumerate(env.k):
            if not suite:
                suite=rng.randint(2,5) if office else rng.randint(1,3)
                on=rng.random()<busy
                hue=rng.choice(colors[2:] if office else colors[:6])
                intensity=rng.uniform(.28,1.32) if on else rng.uniform(.19,.43)
            suite-=1
            lower=z+(.15 if lobby else .32)
            upper=z+2.96
            if w<.6:
                env.face(j,0,w,lower,upper,0,frame,'Corner returns')
                continue
            edge_factor=.62+.29*math.sin(2*pi*j/count+.41*i)+.10*math.cos(13*pi*j/count)
            tint=night_finish(blue,max(.155,(.38+min(row/120,.34))*edge_factor),.21,.53)
            # Every bay has a back and a raised inner transom. Subtle highs
            # on dark offices keep reflected sky legible on small displays.
            env.face(j,0,w,lower,upper,0,tint if not on else spandrel,'Insulated glass')
            if not on:
                if w>1.3 and (j+row)%4==1:
                    env.face(j,.07,w-.07,z+2.58,z+2.65,.026,frame,'Transoms')
                continue
            opening=rng.uniform(.55,1.0)
            if w<1.66 or rng.random()<.65: divisions=[(.067,w-.067)]
            else:divisions=[(.065,.465*w),(.515*w,w-.065)]
            for left,right in divisions:
                power=intensity*rng.uniform(.61,1.08)
                head=z+1.24+1.58*opening
                sill=lower+rng.uniform(.022,.48)
                env.face(j,left,right,sill,head,.014,night_finish(hue,power,.44,.12),'Interior light')
                env.face(j,left,right,head,z+2.887,.021,night_finish(hue,power*.29),'Blinds')
                if w>1.0 and rng.random()<.46:
                    env.face(j,left+.035,right-.03,head-.157,head-.074,.032,
                             night_finish('fff0cb' if not office else 'fff6e3',power*2.2),'Ceiling fixtures')
                if right-left>.74 and rng.random()<.63:
                    top=sill+rng.uniform(.37,.84)
                    mid=left+rng.uniform(.22,.69)*(right-left)
                    env.face(j,mid-.112,mid+.21,sill,top,.057,recess,'Furniture')
                    env.face(j,left,right,sill,sill+.19,.034,night_finish(hue,power*.32),'Furniture')
                if rng.random()<.38:
                    for k in range(3):
                        y=head+.051+k*.085
                        if y<z+2.848:env.face(j,left,right,y,y+.027,.039,seal,'Blind slats')
    z=last*h
    env.lid(z-.006,spandrel)
    # Tier parapets wrap around corners; the visible band is below a metal drip edge.
    env.profile([(-.02,z-.24,None),(.41,z-.152,seal),(.41,z+.125,pier),(.415,z+.245,led if i%3!=2 else frame),
                 (.45,z+.29,frame),(.45,z+.38,pier),(-.08,z+.38,frame),(-.08,z,recess)])

def balconies(env,i,first,last):
    """Project real curved balconies and rails from the residential tiers."""
    stone,alloy,blue,amber,line=schemes[i%8]
    edge=night_finish(stone,.274,.46,.16)
    underside=night_finish('302f30',.21,.48,.12)
    rail=night_finish('92a6b3',.26,.24,.5)
    tint=night_finish(blue,.45,.22,.57)
    # Double-height corner suites have individual screened balconies.
    for r in range(first+1,last):
        z=r*3.32
        if i in (3,7,10,13,20,24,25,31):
            depth=1.15+.41*sin(.66*r)
            env.profile([(.05,z-.24,None),(depth,z-.14,underside),(depth,z+.095,edge),(0,z+.1,edge)])
            env.profile([(depth-.115,z+.1,None),(depth-.115,z+.67,tint),(depth-.114,z+.72,rail)])
            env.plane(0,0,depth-.1,depth-.1,z+1.062,z+1.137,rail)
            # Narrow balusters are extruded rather than painted on glass.
            for j in range(0,len(env.k),2):
                env.fin(j,0,.073,z+.08,z+1.11,depth-.18,depth-.07,rail,underside)
        elif i in (2,8,11,14,18,22,23,26,27,29,30):
            for j,b in enumerate(env.k):
                if b<2 or (j+int(r/3))%5 not in (1,2):continue
                a=env.a[j];t=env.t[j];n=np.array([t[1],-t[0]])
                def box(x,d,h,w,dep,ht,mat):
                    pos=a+t*x+n*d
                    env.model.box((*pos,z+h),(w,dep,ht),mat,math.atan2(t[1],t[0]),tag='Balcony rails and slab')
                box(b*.5,.745,.05,b-.073,1.57,.187,edge)
                box(b*.5,1.42,.49,b-.23,.048,.717,tint)
                box(b*.5,1.445,1.139,b-.15,.068,.082,rail)
                for l in (.127,b-.127):
                    box(l,1.426,.658,.073,.073,1.07,rail)
                    box(l,.782,1.139,.071,1.34,.082,rail)
                    box(l,.81,.49,.047,1.29,.72,tint)
                if (r+j)%7==0:box(.26,.787,1.412,.087,1.418,2.86,edge)

def highrise(m,i,w,dep,levels,roundhouse,seed,roof_detail,aerial):
    rng=random.Random(seed)
    h=3.32
    style='ellipse' if roundhouse else ('cut','notch','curve','cut','square','cut','notch','square')[i%8]
    stone,alloy,blue,amber,line=schemes[i%8]
    concrete=night_finish(stone,.212,.48,.21)
    metal=night_finish(alloy,.33,.37,.63)
    shade=night_finish('0d1824',.27,.42,.27)
    sign=night_finish(line,1.57,.31,.14)
    red=night_finish('ff2918',2.57,.29,.32)
    pitch=(2.97,2.46,3.44,2.67,2.28,2.88,2.64)[i%7]
    ox=oy=0.
    for t,(lo,hi) in enumerate(zip(levels,levels[1:])):
        shrink=(.129,.162,.178,.138)[i%4]
        rx=w*.5*(1-t*shrink);ry=dep*.5*(1-t*shrink)
        if t and i%3==1:ox+=w*shrink*.26
        if t and i%3==2:oy-=dep*shrink*.27
        poly=footprint(rx,ry,style,pitch,(ox,oy))
        env=Envelope(m,poly)
        suites(env,i,lo,hi,rng,style,t)
        balconies(env,i,lo,hi)
        if lo==0:
            # Metal porte-cochère with glowing downlight strip.
            env.profile([(.28,3.217,None),(1.83,3.295,shade),(1.83,3.471,metal),(.11,3.534,concrete)])
            env.plane(.008,.008,1.84,1.84,3.33,3.392,sign)
        if t+1<len(levels)-1:
            z=h*hi
            env.profile([(.148,z+.38,None),(.148,z+.795,metal),(.145,z+.833,concrete)])
            env.plane(0,0,.141,.141,z+1.234,z+1.318,concrete)
            for j in range(len(env.k)):
                env.fin(j,0,.091,z+.35,z+1.29,.079,.216,metal,shade)
        env.emit()
    top=h*levels[-1]
    # Mechanical floor has real louvers, a recessed illuminated section
    # and a different sill height and cornice profile on each tower.
    height=[3.72,5.85,2.51,3.08,4.1,6.31,2.88,4.84][i%8] if i<18 else 2.27
    ex=rx*(.62 if i%3==0 else .77);ey=ry*(.74 if i%2 else .62)
    room=Envelope(m,footprint(ex,ey,style if i%3 else 'cut',1.64,(ox,oy)))
    room.profile([(0,top-.035,None),(0,top+height*.69,shade),(0,top+height*.85,night_finish(amber,.53)),
                  (.21,top+height*.88,metal),(.21,top+height,concrete),
                  (.24,top+height+.139,sign if i%4==1 else metal),(-.19,top+height+.143,metal)])
    for f in np.arange(.16,height*.69,.231):
        room.profile([(.02,top+f,None),(.147,top+f+.037,metal),(.16,top+f+.115,concrete)])
    for j,length in enumerate(room.k):
        room.fin(j,0,.14,top,top+height+.25,-.01,.245,concrete,metal)
        if i in (1,5,8,9,12,15) and length>1.22:
            extension=1.25+2.8*(.5+.5*math.cos(4*pi*j/len(room.k)))
            room.fin(j,.32,.211,top,top+height+extension,.26,.66,metal,shade)
            room.fin(j,.323,.102,top+height*.69,top+height+extension-.014,.655,.691,sign,shade)
    room.lid(top+height+.018,shade)
    room.emit()
    roof_detail(m,ox-1.8,oy,top+height+.02,2)
    if i<18:
        x=ox+ex*.43;y=oy-ey*.48
        aerial(m,x,y,top+height+.02,rng.uniform(4.91,13.7))
        if i in (1,6,12,16):aerial(m,ox-ex*.56,oy+ey*.39,top+height,6.43)
        for px,py in poly[::max(1,len(poly)//4)][:4]:
            m.pipe([(px,py,top+.22),(px,py,top+.86)],.112,metal,9)
            m.pipe([(px,py,top+.86),(px,py,top+1.15)],.147,red,12)
