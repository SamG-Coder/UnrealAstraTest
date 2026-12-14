"""Original stereo engine, pavement, bridge expansion joints and passing traffic, no recorded samples."""
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
from mesh import data,art
rng=np.random.default_rng(8345)
sr=48000
t=np.arange(sr*60,dtype=np.float64)/sr
def ease(a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def area(a,b):
    return np.where(t<=a,0,np.where(t<b,.5*(t-a)**2/(b-a),t-(a+b)/2))
def noise(lo,hi):
    y=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=sr,output='sos'),rng.normal(size=len(t)))
    return y/np.std(y)
distance=32*t-15.2*area(28,35)+7.2*area(45,51)
speed=32-15.2*np.clip((t-28)/7,0,1)+7.2*np.clip((t-45)/6,0,1)
# Transmission changes going onto the deck, down the approach, and accelerating out of the bend.
gear=114-22*ease(2.61,2.81)+24*ease(29.5,29.79)+36*ease(32.94,33.18)-31*ease(50.48,50.71)
load=.67+.09*np.sin(.97*t)+.04*np.sin(2.7*t)+.25*ease(9.5,12)-.37*ease(21,25)-.29*ease(27,28)+.28*ease(34,35)+.44*ease(44,46)-.38*ease(52,56)
for st in (2.71,29.6,33.02,50.56):
    load*=1-.69*np.exp(-((t-st)/.18)**2)
rpm=gear*speed*(1+.047*np.sin(t*.83)+.012*np.sin(t*2.14)+.004*noise(.55,2.8))
phase=2*np.pi*np.cumsum(rpm)/(sr*60)
envelope=(.5+load*.62)*(1+.042*noise(3,12))
engine=np.zeros_like(t)
for k,strength in [(.5,.033),(1,.183),(1.5,.149),(2,.16),(2.5,.069),(3,.46),(4,.041),(4.5,.043),(5,.047),(6,.227),(7.5,.037),(9,.116),(12,.074),(15,.038),(18,.016),(21,.013),(24,.009)]:
    engine+=strength*np.sin(phase*k+float(rng.uniform(-3.14,3.14))+.032*noise(6,27)*k**.57)
engine=.293*np.tanh(envelope*(engine+.193*noise(59,202)+.051*noise(225,586)))
engine+=.028*np.sin(phase*11.18)*load+.019*np.sin(phase*15.84+.24)*load
# Wind and tyre contact follow vehicle speed. Expansion joints use the road's actual station list.
bridge=ease(10,12)-ease(26,28)
noiselevel=(speed/32)**1.21*(1+.028*noise(.84,4))
rolling=noiselevel*(.044*noise(45,110)+.032*noise(190,480))
stereo=np.empty((len(t),2))
for c in range(2):
    wash=noiselevel*(.016*noise(104,272)+.013*noise(580,1410)+.0065*noise(1660,5400)+bridge*.013*noise(302,940))
    stereo[:,c]=np.roll(engine,c*7)+rolling+wash+.0009*noise(200,8000)
for d in [x+i for x in range(360,961,120)for i in (0,36,72,108)]:
    if d>=1080:continue
    for axle in [-1.35,1.35]:
        q=int(np.searchsorted(distance,d+axle))
        n=np.arange(4608)/sr
        wave=np.exp(-42*n)*(.097*np.sin(n*2*np.pi*(104-260*n))+.023*rng.normal(size=len(n)))
        stereo[q:q+len(wave)]+=wave[:,None]
def passby(at,power,left,length):
    q=max(0,int((at-length)*sr));e=min(len(t),int((at+length)*sr))
    if q>=e:return
    u=(t[q:e]-at)/length; gain=power*np.cos(u*np.pi*.5)**3
    wash=sosfilt(butter(2,[165,1480],btype='bandpass',fs=sr,output='sos'),rng.normal(size=len(u)))
    wave=gain*(wash*4+np.sin(np.cumsum(2*np.pi*(151-30*np.tanh(4*u))/sr))*.36)
    stereo[q:e]+=wave[:,None]*np.array([1,.34] if left else [.318,1])
for i in range(44):
    at=(46+i*57)/(32+19+(i%3)*4)
    if at<28:passby(at,.013 if i%3!=2 else .021,True,.78)
for u,left in [(3.21,0),(7.27,0),(8.38,0),(9.8,0),(13.95,0),(15.24,0),(23.47,1),(25.68,1)]:
    passby(u,.042,left,1.18)
stereo*=.93*ease(0,.118)[:,None]*(1-ease(59.41,60))[:,None]
audio=np.int16(np.clip(np.tanh(stereo*1.59),-1,1)*32767)
write(art/'Drive.wav',sr,audio)
audio.tofile(data/'Drive.pcm')
# Crossfaded 4 s loop for manual driving. Unreal varies pitch and gain with speed.
a=audio[sr*5:sr*9].astype(float);b=audio[sr*9:sr*10].astype(float)
f=np.linspace(0,1,sr)[:,None]
a[:sr]=f*a[:sr]+(1-f)*b
np.int16(a).tofile(data/'Cruise.pcm')
print('peak',np.abs(audio).max(),'rms',np.sqrt(np.mean((audio/32768)**2)),'frames',len(audio))
