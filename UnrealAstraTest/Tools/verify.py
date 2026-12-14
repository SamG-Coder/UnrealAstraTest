"""Numerical scene and movement checks, no camera output. Run with Python + NumPy."""
from pathlib import Path
import csv, json,struct,hashlib,re
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parents[1]
data=root/'Content'/'Data'
report={}
track=np.loadtxt(data/'Route.csv',delimiter=',')
assert track.shape==(2195,10) and np.isfinite(track).all()
assert np.all(np.diff(track[:,0])==1)
rows=list(csv.reader(open(data/'Blocks.csv')))
files={r[0] for r in rows}|{'Rim','GT','Shade','Sky'}|{f'Traffic{j}' for j in range(9)}
files.update({'GT_Glass', *(f'Traffic{i}_Glass' for i in range(9))})
for i in range(9):
    car=f'Traffic{i}'
    parked=Counter(tuple(r[1:]) for r in rows if r[0]==car)
    glazing=Counter(tuple(r[1:]) for r in rows if r[0]==car+'_Glass')
    assert parked==glazing,car
report['parked_window_sets']=sum(r[0].startswith('Traffic') and r[0].endswith('_Glass') for r in rows)
bounds={}
needs=[]
tri_count=0
nanite=0
# Sight lines at the start. Test against triangles and instance transforms,
# including models whose pivot is far away from the route. A duplicated name
# previously put a storefront in the path of the chase camera.
start=track[track[:,0]==0][0]
origin=start[1:4]
yaw=start[4]
advance=np.array([np.cos(yaw), np.sin(yaw), 0.])
right=np.array([-advance[1], advance[0], 0.])
blocked=set()
transforms={}
for entry in rows:
    ox,oy,oz,angle,sx,sy,sz=map(float,entry[1:])
    c,s=np.cos(angle),np.sin(angle)
    rot=np.array([[sx*c,sx*s,0],[-sy*s,sy*c,0],[0,0,sz]])
    transforms.setdefault(entry[0],[]).append((rot,np.array([ox,oy,oz])-origin))
def test_opening(name,verts,faces):
    if not len(verts):return
    lo=verts.min(axis=0);hi=verts.max(axis=0)
    for rot,offset in transforms.get(name,[]):
        center=(lo+hi)*.5@rot+offset
        half=(hi-lo)*.5@np.abs(rot)
        if np.any(center-half>[18,4,3]) or np.any(center+half<[-9,-4,.5]):continue
        p=verts@rot+offset
        tri=p[faces.reshape(-1,3)]
        keep=((tri.max(1)>[-8,-3,.74]) & (tri.min(1)<[14,3,2.3])).all(axis=1)
        if not keep.any():continue
        a,b,c=tri[keep].transpose(1,0,2)
        e=b-a;f=c-a;h=np.cross(advance,f)
        det=(e*h).sum(1)
        den=np.where(np.abs(det)>1e-9,det,np.inf)
        for y in (-.65,0.,.65):
            for z in (.85,1.48,2.03):
                delta=y*right+[0,0,z]-a
                q=np.cross(delta,e)
                u=(delta*h).sum(1)/den
                v=(q@advance)/den
                x=(f*q).sum(1)/den
                if np.any((u>=0)&(v>=0)&(u+v<=1)&(x>=-7.5)&(x<=12.)&np.isfinite(den)):
                    blocked.add(name)
                    return
for name in sorted(files):
    file=data/(name+'.rmesh')
    low=np.full(3,np.inf)
    high=-low
    tris=0
    opaque=True
    with file.open('rb') as f:
        magic,count=struct.unpack('<4sI',f.read(8))
        assert magic==b'RDG2' and count>0
        for j in range(count):
            key,n,t=struct.unpack('<64sII',f.read(72))
            kind,tex=key.partition(b'\0')[0].decode().split('|')
            opaque&=kind not in ('Glow','Sky','Shadow','Pane')
            for asset in ['M_'+kind,tex]:
                if asset and not (root/'Content'/'Ridge'/(asset+'.uasset')).is_file():
                    needs.append(name+':'+asset)
            v=np.fromfile(f,dtype='<f4',count=n*14).reshape(n,14)
            ix=np.fromfile(f,dtype='<u4',count=t*3)
            test_opening(name,v[:,:3],ix)
            assert np.isfinite(v).all() and len(ix)==t*3 and ix.max()<n and np.linalg.norm(v[:,3:6],axis=1).min()>.36,name
            low=np.minimum(low,v[:,:3].min(axis=0))
            high=np.maximum(high,v[:,:3].max(axis=0))
            tris+=t
        assert not f.read(1)
    bounds[name]=(low,high)
    if opaque:
        ver=data/'Build'/(name+'.key')
        package=root/'Content'/'RidgeGeo'/('SM_'+name+'.uasset')
        if not (ver.is_file() and package.is_file() and ver.read_text().lower().endswith(hashlib.md5(file.read_bytes()).hexdigest())):
            needs.append('bake:'+name)
        else:nanite+=1
    tri_count+=tris
report.update(start_sightline_obstructions=sorted(blocked),geometry_files=len(files),original_triangles=tri_count,placements=len(rows),baked=nanite,missing=needs)
trees=[]
poles=[]
for r in rows:
    if not r[0].startswith(('Grove','Pole')):continue
    p=np.asarray(r[1:4],float)
    i=np.argmin(np.sum((track[:,1:3]-p[:2])**2,axis=1))
    s,x,y,z,a,w,opp,dz,exit,drop=track[i]
    u=(p[1]-y)*np.cos(a)-(p[0]-x)*np.sin(a)
    height=bounds[r[0]][1][2]*float(r[7])
    def inside(lat,half,grade):
        return abs(u-lat)<half+.17 and p[2]<=grade+2.55 and p[2]+height>grade
    if r[0].startswith('Pole'):
        if p[2]<z-1.25 and inside(0,w,z) or (s<1175 and p[2]<z+dz-1.25 and inside(opp,6.09,z+dz)) or (925<s<1171 and p[2]<z+drop-1.25 and inside(exit,3.19,z+drop)):
            poles.append([int(s),float(p[0]),float(p[1]),float(p[2])])
        continue
    if inside(0,w,z) or (s<1176 and inside(opp,6.09,z+dz)) or (924<s<1171 and inside(exit,3.19,z+drop)):
        trees.append((r[0],int(s),round(float(u),2),p[2]))
report['planting_conflicts']=trees
report['pole_conflicts']=poles
# Sample the analytical reference route and traffic starting envelopes at 60 Hz.
# These estimates do not evaluate live lane changes, manual inputs or braking.
t=np.arange(3600)/60
def sm(a,b):
    q=np.clip((t-a)/(b-a),0,1)
    return q*q*(3-2*q)
def acc(a,b):return np.where(t>b,t-(a+b)/2,np.maximum(t-a,0)**2/(2*(b-a)))
def col(x,c):return np.interp(x,track[:,0],track[:,c])
s=32*t-15.2*acc(28,35)+7.2*acc(45,51)
y=-3.57*sm(3.4,6.9)+3.56*sm(16.6,20.1)+.084*np.sin(1.22*t)
states=[('GT',s,y,col(s,3),np.ones_like(t,dtype=bool))]
src=(root/'Source/UnrealAstraTest/UnrealAstraTestMode.cpp').read_text()
specs=re.findall(r'^ +AddTraffic\((\d),([^,]+),([^,]+),([^,)]+)(,false,true)?\);',src,flags=re.M)
assert len(specs)>=16
specs+=[((j*7+1)%9,46+j*57,19+(j%3)*4,((j*5)%3-1)*3.65,'opp') for j in range(44)]
for i,(n,pos,v,lane,kind) in enumerate(specs):
    d=float(pos)+float(v)*t*(-1 if kind=='opp' else 1)
    height=col(d,3)
    if i==0:
        d=s+19+.23*np.maximum(0,35-t)**2+.035*np.maximum(0,t-47)**2
        height=col(d,3)
        u=3.64*(1-sm(23,28))+.06*np.cos(t)
    elif kind=='opp':
        u=float(lane)+col(d,6)
        height+=col(d,7)
    elif kind:
        u=col(d,8)
        height+=col(d,9)
    else:u=float(lane)+.115*np.sin(.44*t+i*4)
    vis=(d>-96)&(d<1960)&(d-s>-68)&(d-s<488)
    if kind:vis&=d<(1196 if kind=='opp' else 1170)
    else:vis&=np.abs(u)<col(d,5)-1.04
    states.append((f'Traffic{n}',d,u,height,vis))
conflicts=[]
def extent(name,axis):return max(abs(v[axis]) for v in bounds[name])
for i,(m,d,u,z,vis)in enumerate(states):
    for j,(other,dd,du,dz,vv)in enumerate(states[:i]):
        bad=vis&vv&(np.abs(d-dd)<extent(m,0)+extent(other,0))&(np.abs(u-du)<extent(m,1)+extent(other,1))&(np.abs(z-dz)<1.9)
        if bad.any():conflicts.append([j,i,round(t[bad][0],2),round(t[bad][-1],2)])
report.update(lead_centre_clearance_m=round(float((states[1][1]-s).min()),3),sample_count=len(t),
              end_station_m=round(s[-1],2),minimum_player_edge_clearance_m=round(float((col(s,5)-np.abs(y)-extent('GT',1)).min()),3),
              potential_vehicle_contacts=conflicts)
print(json.dumps(report,indent=2))
(root/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
if blocked or needs or trees or poles or conflicts or report['minimum_player_edge_clearance_m']<=0:raise SystemExit(1)
