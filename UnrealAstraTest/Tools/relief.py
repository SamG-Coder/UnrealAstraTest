"""Tiling building surfaces, relief, perforated aluminum and asphalt wear, authored at real-world scale."""
from textures import *
from scipy.ndimage import gaussian_filter
def relief(name,albedo,h,amount):
    save(name,albedo)
    y,x=np.gradient(gaussian_filter(h,.92,mode='wrap'))
    save(name+'Normal',127.5+127.5*unit(np.stack([-x*amount,-y*amount,np.ones_like(x)],axis=-1)))
def make():
    s=(2048,2048)
    y,x=np.indices(s,dtype='f')
    pores=noise(s,1);sand=noise(s,4)
    mineral=sum(noise(s,k)*v for k,v in [(8,.23),(16,.43),(64,.57),(256,.55),(512,.24)])
    run=abs(noise(s,8,256))*.62+abs(noise(s,16,512))*.44
    run=run**2*np.exp(-y/520)
    pits=np.maximum(0,pores-1.7)**2
    mortar=172+mineral*6.2+sand*5+pores*7-12*run-29*pits
    def seam(u,r):
        return np.maximum(0,1-np.minimum(u%r,r-u%r)/4.31)
    cut=np.maximum(seam(y,1024),seam(x,1024))
    for u in [125,899,1149,1923]:
        for v in [138,885,1161,1908]:
            dist=(x-u)**2+(y-v)**2
            mortar[dist<105]*=.57
            cut[dist<94]=.7
    relief('Aggregate',(mortar*(1-.53*cut))[:,:,None]*[1,.981,.941],pores*.12+sand*.083+mineral*.113-pits*.151-cut,1.83)
    base=137+mineral*4.4+pores*6.8+noise(s,32)*7
    joints=np.maximum(seam(x,512),seam(y,512))
    for i in range(4):
        for j in range(4):base[i*512:i*512+512,j*512:j*512+512]+=rng.uniform(-11,16)
    relief('Paver',(base*(1-.75*joints))[:,:,None]*[1,.985,.955],pores*.12+sand*.142+mineral*.124-joints*1.1,2.69)
    joint=np.maximum(seam(x,256),seam(y,1024))
    corrosion=np.maximum(0,run-1.35)*(.71+.27*mineral)
    oxidised=119+mineral*6+pores*2.9+sand*.6-47*joint+noise(s,2,128)*3.29
    color=oxidised[:,:,None]*[.95,.983,1.03]-corrosion[:,:,None]*[7,24,35]
    relief('Zinc',color,pores*.059+noise(s,2,64)*.018-.616*joint,1.26)
    arr=np.full((1024,1024,4),255,dtype='uint8')
    x=x[:1024,:1024];y=y[:1024,:1024]
    arr[:,:,:3]=np.clip(182+noise((1024,1024),2)[:,:,None]*7,0,255)
    holes=((x-16*((y//32)%2))%32-16)**2+(y%32-16)**2
    arr[:,:,3]=np.where(holes<109,0,255)
    save('Perforation',arr)
if __name__=='__main__':make()
