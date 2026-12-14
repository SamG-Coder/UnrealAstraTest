"""Generate road aggregate, sign faces, skies, night elevation maps, vegetation and lightboxes."""
from mesh import *
import zlib,sys
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import gaussian_filter,zoom
rng=np.random.default_rng(9721)
def save(n,pix):
    Image.fromarray(np.clip(pix,0,255).astype('uint8')).save(maps/(n+'.png'))
def noise(size,cell,cy=None):
    h,w=size
    cy=cy or cell
    x=rng.normal(size=(h//cy,w//cell)).astype('f')
    return zoom(x,(cy,cell),order=3,mode='grid-wrap',grid_mode=True)
def txt(d,xy,t,size,c='white',face='bahnschrift'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
    d.text(xy,t,font=f,fill=c,anchor='mm')
def signs():
    im=Image.new('RGB',(512,256),'#e2e4da')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,507,251),17,outline='#333739',width=8)
    d.rectangle((12,12,500,52),fill='#62a3aa')
    txt(d,(256,36),'C O A S T A L   •   S T A T E',25)
    txt(d,(256,142),'HNR  742',109,'#102133','arialbd')
    txt(d,(256,223),'MIDNIGHT  CAUSEWAY',26,'#c55829')
    for x in (70,440):d.ellipse((x,56,x+12,68),fill='#363637')
    im.save(maps/'Plate.png')
    for i,(exit,main,sub,banner) in enumerate([('17', 'Port Crescent','Marine District','THRU TRAFFIC'),('18A','Harbour Key','West Shore','EXIT ONLY'),('19','Causeway East','Ocean Terminal','KEEP LEFT'),('19B','South Beach','Lantern Quay','EXIT ONLY')]):
        im=Image.new('RGB',(1024,512),'#075449');d=ImageDraw.Draw(im)
        d.rounded_rectangle((5,5,1018,507),26,outline='#f2eee0',width=9)
        d.rounded_rectangle((38,46,175,159),23,fill='#283f79',outline='#dddddf',width=5)
        d.rectangle((45,52,169,82),fill='#b53227')
        txt(d,(108,67),'COAST',21)
        txt(d,(108,123),'67',67)
        txt(d,(370,99),'SOUTH' if i%2==0 else 'EAST',80)
        txt(d,(821,90),'EXIT '+exit,63)
        txt(d,(512,226),main,104)
        txt(d,(512,335),sub,83)
        bright= i%2==1
        col='#231e16' if bright else '#eeeede'
        if bright:d.rectangle((12,399,1012,493),fill='#ffc322')
        txt(d,(512,453),banner,68,col)
        for x in (118,900):
            d.line((x,418,x,477),fill=col,width=13)
            d.polygon([(x-36,446),(x,487),(x+36,446)],fill=col)
        im.save(maps/f'Sign{i}.png')
    for i,t in enumerate(['L U M E N','RIVIERA','TERMINAL   6','S O L I S','M A R I N A','OCEAN  CLUB']):
        im=Image.new('RGB',(1024,128),'#000104');d=ImageDraw.Draw(im)
        txt(d,(512,69),t,105)
        im.save(maps/f'Logo{i}.png')
    for n,line in [('Crossing','O C E A N   C R O S S I N G'),('Canal','C A N A L     H O T E L'),('Tide','H A R B O U R    A R E N A')]:
        a=Image.new('RGBA',(2048,192),(0,0,0,0))
        txt(ImageDraw.Draw(a),(1024,100),line,124,'white','arialbd')
        a.save(maps/('Logo'+n+'.png'))
    # Illuminance on a painted stucco bay between two facade joints.
    y,x=np.indices((1024,512),dtype='f')
    d=(x-256)/256;v=y/1024
    for which,color in [('Coral',[188,95,80]),('Mint',[81,135,112]),('Sand',[147,139,125])]:
        c=np.asarray(color)*(.84+.078*rng.normal(size=(1024,512,1)))
        for u in (.06,.946):
            dist=(abs(v-u)*9)**2 + (d*2.8)**2
            c+=np.array([154,143,124])/(1+dist[:,:,None])
        c[y%196<3]*=.786
        c[x<4]*=.734
        save('Wall'+which,c)
    # A single pane of backlit glass. Bars and perimeter frames are geometry.
    y,x=np.indices((512,512),dtype='f')/512
    frost=np.exp(-((x-.55)**2+(y-.46)**2)*4.8)
    save('Frost',np.array([101,145,181])+frost[:,:,None]*[122,102,68]+rng.normal(size=(512,512,1))*3.5)
    # Backlit art banners and the graduated haze in the lower store windows.
    for j in range(3):
        im=Image.new('RGB',(256,1024),'#efece0');draw=ImageDraw.Draw(im)
        for k in range(38):
            h=int(10*sin(k/4))
            draw.arc((-326+j*127+2*k,104+6*k,332+k*6,942-k*10),35+35*j,312,fill=('#987a71','#207368','#56889d')[j],width=4)
        txt(draw,(128,914),('SALT','TIDAL','SURF')[j],52,'#4a3f39')
        im.save(maps/('LogoArt'+str(j)+'.png'))
    im=Image.new('RGB',(1024,512),'#080807')
    d=ImageDraw.Draw(im)
    for y,line in [(139,'BRIDGE'),(373,'AHEAD')]:
        txt(d,(512,y),line,212,'#ff8816','arialbd')
    for y in range(0,512,13):d.line((0,y,1024,y),width=4,fill='black')
    for x in range(0,1024,13):d.line((x,0,x,512),width=4,fill='black')
    im.save(maps/'Message.png')
    arr=np.zeros((512,512,4),dtype='uint8')
    y,x=np.indices((512,512))
    a=np.minimum(abs((x+y)%64-32),abs((x-y)%64-32))
    arr[:,:,:3]=np.where(a[:,:,None]<1.24,195,113)
    arr[:,:,3]=np.where(a<2.3,255,0)
    save('Wire',arr)
def paving():
    s=(2048,2048)
    y,x=np.indices(s,dtype='f')/2048
    gravel=noise(s,1)
    stones=noise(s,2)
    road=96+gravel*11+stones*13+noise(s,4)*7+noise(s,16)*4+noise(s,128)*6+noise(s,256,64)*5+noise(s,1024,64)*4
    edge=(np.sin(4*pi*y+.3*noise(s,128,64))**2)**7
    road-=edge*6
    road-=np.maximum(0,1.2-stones**2)*4
    road+=5*noise(s,128,4)
    # Sealed hairline cracks and worn repairs.
    overlay=Image.new('L',s,0);d=ImageDraw.Draw(overlay)
    for _ in range(20):
        x0,y0=rng.uniform(0,2048,2)
        a=rng.uniform(-pi,pi)
        pts=[]
        for j in range(int(rng.integers(9,48))):
            pts.append((x0,y0));a+=rng.normal()*.29;x0+=13*cos(a);y0+=13*sin(a)+rng.normal()*5
        d.line(pts,fill=int(rng.integers(15,38)),width=int(rng.integers(1,5)))
    road-=np.array(overlay)
    save('Tarmac',road[:,:,None]*np.array([.92,.975,1.02]))
    h=gaussian_filter(gravel*.3+stones*.36+road*.014,.82)
    dy,dx=np.gradient(h)
    save('RoadNormal',127.5+127.5*unit(np.stack([-dx*.76,-dy*.76,np.ones_like(dx)],-1)))
    s=(1024,1024)
    con=171+noise(s,1)*8+noise(s,3+1)*5+noise(s,32)*6+noise(s,64,256)*9+noise(s,64,8)*6
    for y in [16,1008]:con[y-2:y+2]*=.62
    for x in [128,895]:
        for y in [215,812]:
            j,k=np.ogrid[:1024,:1024];con[(j-y)**2+(k-x)**2<64]*=.45
    save('Cast',con[:,:,None]*np.array([1.03,1,.95]))
    y,x=np.indices((256,256),dtype='f')/127.5-1
    rr=np.sqrt(x*x+y*y)
    bloom=.42*np.exp(-rr*8)+.62*np.exp(-rr*24)+.1*np.exp(-rr*3)*(1-rr).clip(0,1)
    for ang in [.2,1.24,2.2]:
        bloom+=.11*np.exp(-abs(x*sin(ang)+y*cos(ang))*165)*np.exp(-rr*4)
    save('Corona',255*bloom[:,:,None]*np.ones(3))
    blob=np.exp(-(x**4+y**4)*3.7)
    save('Shade',np.stack([x*0+1]*3+[blob*255],axis=2))
def sky():
    s=(1024,4096)
    y,x=np.indices(s,dtype='f');e=(.5-y/s[0])*pi;az=x/s[1]*2*pi
    field=sum(noise(s,k,k//2)*v for k,v in [(256,1),(128,.86),(64,.6),(32,.38),(16,.29),(8,.2),(4,.11)])
    clouds=np.clip((field+.28)*.23,0,1)
    hor=np.exp(-abs(e)*4)
    haze=hor*(.63+.22*np.cos(az*3)+.17*np.sin(az*7))
    base=np.array([9,17,33])+hor[:,:,None]*[14,22,26]+haze[:,:,None]*[38,13,5]
    base+=clouds[:,:,None]*(.61+hor[:,:,None])*[31,33,34]
    base+=rng.uniform(-1,1,s)[:,:,None]
    for i in range(1050):
        j,k=rng.integers(125,488),rng.integers(4096)
        base[j,k]+=rng.exponential(26)
    save('Midnight',base)
def windows():
    for idx,frac in enumerate([.094,.064,.185,.133,.196]):
        w,h=1024,2048
        a=Image.new('RGB',(w,h),(3,6,10));d=ImageDraw.Draw(a)
        for row in range(32):
            for col in range(16):
                u=col*64;v=row*64
                on=rng.random()<frac
                hue=rng.choice([[251,185,115],[245,217,163],[148,197,249],[254,234,212],[84,125,174]],p=[.24,.22,.13,.29,.12]) if on else np.array([16,25,34])
                value=rng.uniform(.36,1.0) if on else rng.uniform(.3,1.14)
                rgb=lambda m:tuple(np.minimum(255,hue*value*m).astype(int))
                d.rectangle((u+1,v+2,u+62,v+57),fill=rgb(.62))
                for k in range(2):
                    p=u+4+28*k
                    mult=rng.uniform(.68,1.33)
                    d.rectangle((p,v+7,p+26,v+52),fill=rgb(mult))
                    if on:
                        d.rectangle((p,v+6,p+26,v+int(rng.integers(6,27))),fill=rgb(.48))
                        if rng.random()<.6:
                            d.rectangle((p,v+int(rng.integers(31,46)),p+int(rng.integers(6,26)),v+54),fill=rgb(.14))
                        if rng.random()<.45:d.rectangle((p+2,v+9,p+20,v+11),fill=rgb(2.3))
                        if rng.random()<.3:
                            for yy in range(9,48,4):d.line((p,v+yy,p+26,v+yy),fill=rgb(.63),width=2)
                if idx in [0,3,4]:d.rectangle((u,v+49,u+63,v+63),fill=(8,13,19))
                if idx==2:d.rectangle((u+47,v,u+62,v+63),fill=(4,7,11))
        a.save(maps/f'Lights{idx}.png')
def stream(path):
    b=path.read_bytes();n=struct.unpack_from('<I',b,4)[0]
    raw=zlib.decompress(b[8+n:]);i=0
    def read(dtype,count):
        nonlocal i
        a=np.frombuffer(raw,dtype,count,i);i+=a.nbytes;return a
    return json.loads(b[8:8+n]),read
def grove(index=None):
    for path in sorted((art/'Trees').glob('*.ptt')):
        if index is not None and path.stem!="Grove"+str(index): continue
        h,read=stream(path)
        tree=Model(path.stem)
        for part in h['parts']:
            n=part['n'];pos,normal,tint,uv=[read('<f4',n*k).reshape(n,k) for k in [3,3,3,2]]
            tri=read('<u4',part['i']).reshape(-1,3)
            tex=path.stem+part['name']
            for j,(w,hg) in enumerate(part['maps']):
                rgba=read('u1',w*hg*4).reshape(hg,w,4)
                if j==0:save(tex,rgba)
            def rot(v):return v[:,[0,2,1]]*[1,-1,1]
            mode='Leaves' if part['name']=='leaf' else 'Surface'
            tree.add(rot(pos),tri,surface(np.clip(tint,0,1),.72,0,.111,mode,tex),rot(normal),uv)
        print(tree.name,tree.export())
if __name__=='__main__':
    for task in [signs,paving,windows,sky]:
        print(task.__name__,flush=True)
        task()
