"""The construction coordinates are metres with X forward and Z up.
Triangle winding flips on export to Unreal's left-handed world.
UV1 carries the emission multiplier and metallic fraction, colour alpha the roughness.
"""
from pathlib import Path
import numpy as np
import struct,math,json
from math import sin,cos,pi,sqrt
root=Path(__file__).resolve().parents[1]
art=root/'Art'
data=root/'Content/Data'
maps=art/'Maps'
for d in (data,maps):d.mkdir(exist_ok=True,parents=True)

def unit(x):
    n=np.linalg.norm(x,axis=-1,keepdims=True)
    return x/np.maximum(n,1e-9)
def col(c):
    if type(c)==str:
        return np.array([int(c[k:k+2],16)/255 for k in (0,2,4)])**2.2
    return np.asarray(c)
def surface(rgb,rough=.52,metal=0,emit=0,kind='Surface',tex=''):
    return (kind+'|'+tex,col(rgb),rough,metal,emit)

class Model:
    def __init__(self,name):
        self.name=name
        self.groups={}
        self.parts=[]
    def add(self,points,tris,mat,normals=None,uv=None,label=''):
        points=np.asarray(points,dtype='f').reshape(-1,3)
        if len(points)<3:return
        tris=np.asarray(tris,dtype='i').reshape(-1,3)
        if not len(tris):return
        if normals is None:
            normals=np.zeros_like(points)
            a,b,c=points[tris].transpose(1,0,2)
            face=np.cross(b-a,c-a)
            for idx in tris.T:np.add.at(normals,idx,face)
            normals=unit(normals)
        n=len(points)
        verts=np.empty((n,14),dtype='<f4')
        key,color,rough,metal,emit=mat
        verts[:,:3]=points
        verts[:,3:6]=normals
        bad=np.sum(verts[:,3:6]**2,axis=1)<0.4
        verts[bad,3:6]=[0,0,1]
        verts[:,6:8]=0 if uv is None else uv
        verts[:,8]=emit
        verts[:,9]=metal
        verts[:,10:13]=color
        verts[:,13]=rough
        self.groups.setdefault(key,[]).append((verts,tris))
        self.parts.append((label,key,verts,tris))
    def panel(self,pts,mat,uv=None,tag=''):
        self.add(pts,[[0,1,2],[0,2,3]],mat,uv=uv if uv is not None else [[0,1],[1,1],[1,0],[0,0]],label=tag)
    def grid(self,pts,mat,uv=None,flip=False,tag=''):
        p=np.array(pts)
        a,b=p.shape[:2]
        j=np.arange(a*b).reshape(a,b)[:-1,:-1].ravel()
        t=np.concatenate([np.stack([j,j+b,j+b+1],1),np.stack([j,j+b+1,j+1],1)])
        if flip:t=t[:,::-1]
        if uv is None:uv=np.stack(np.meshgrid(np.linspace(0,1,a),np.linspace(1,0,b),indexing='ij'),2)
        self.add(p,t,mat,uv=np.array(uv).reshape(-1,2),label=tag)
    def box(self,center,dims,mat,rot=0,tag=''):
        points=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],dtype='f')*np.asarray(dims)*.5
        if rot:
            c,s=cos(rot),sin(rot)
            points[:,:2]=points[:,:2]@np.array([[c,s],[-s,c]])
        points+=center
        p=points[np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])].reshape(-1,3)
        faces=(np.array([0,1,2,0,2,3])[None,:]+4*np.arange(6)[:,None]).reshape(-1,3)
        self.add(p,faces,mat,uv=np.tile([[0,1],[1,1],[1,0],[0,0]],(6,1)),label=tag)
    def pipe(self,points,r,mat,n=10,tag='',caps=True):
        p=np.array(points,dtype=float)
        t=unit(np.gradient(p,axis=0))
        ref=np.eye(3)[np.argmin(np.max(abs(t),axis=0))]
        a=unit(np.cross(t,ref))
        b=np.cross(t,a)
        angles=np.arange(n)*2*pi/n
        normals=a[:,None,:]*np.cos(angles)[None,:,None]+b[:,None,:]*np.sin(angles)[None,:,None]
        v=p[:,None,:]+normals*np.asarray(r).reshape(-1,1,1)
        j=np.arange(n*(len(p)-1))
        k=j-j%n+(j+1)%n
        tri=np.concatenate((np.stack((j,k,j+n),1),np.stack((j+n,k,k+n),1)))
        if caps:
            ends=np.array([[0,i,i+1] for i in range(1,n-1)])
            tri=np.concatenate((tri,ends[:,::-1],ends+n*(len(p)-1)))
        self.add(v,tri,mat,normals=normals.reshape(-1,3),label=tag)
    def merged(self,parts):
        vs=[];ts=[];i=0
        for v,t in parts:
            vs.append(v);ts.append(t+i);i+=len(v)
        return np.concatenate(vs),np.concatenate(ts)
    def export(self):
        total=0
        with (data/(self.name+'.rmesh')).open('wb') as f:
            f.write(struct.pack('<4sI',b'RDG2',len(self.groups)))
            for key,parts in self.groups.items():
                v,t=self.merged(parts)
                assert np.isfinite(v).all() and t.max()<len(v) and t.min()>=0
                assert len(key)<63
                f.write(struct.pack('<64sII',key.encode(),len(v),len(t)))
                if key.split('|')[1].startswith(('Sign','Logo','Plate','Message','Board','Guide','Hotel','Channel','Cafe','Badge')):
                    v[:,6]=1-v[:,6]
                f.write(v.tobytes());f.write(t[:,::-1].astype('<u4').tobytes())
                total+=len(t)
        return total
    def blender(self,by_part=False):
        import bpy
        by={}
        for label,key,v,t in self.parts:by.setdefault(((label if by_part else '') or self.name,key),[]).append((v,t))
        objects=[]
        for (tag,key),parts in by.items():
            v,t=self.merged(parts)
            if tag=='Inlaid badge':
                v[:,1]*=-1;v[:,4]*=-1
                t=t[:,::-1]
            me=bpy.data.meshes.new(tag)
            me.from_pydata(v[:,:3].tolist(),[],t.tolist())
            me.update()
            me.polygons.foreach_set("use_smooth",np.ones(len(t),dtype=bool))
            me.normals_split_custom_set_from_vertices(v[:,3:6].tolist())
            attr=me.color_attributes.new(name='Finish',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set("color",v[:,10:14].copy().ravel())
            for name,vals in [('UVMap',v[:,6:8].copy()),('Surface',v[:,8:10].copy())]:
                if name=='UVMap':vals[:,1]=1-vals[:,1]
                layer=me.uv_layers.new(name=name)
                layer.data.foreach_set("uv",vals[t].ravel())
            obj=bpy.data.objects.new(tag,me)
            bpy.context.collection.objects.link(obj)
            mat=bpy.data.materials.get(key)
            if not mat:
                mat=bpy.data.materials.new(key)
                mat.diffuse_color=(*v[0,10:13],1)
                nodes=mat.node_tree.nodes; links=mat.node_tree.links
                shader=nodes.get('Principled BSDF')
                c=nodes.new('ShaderNodeVertexColor'); c.layer_name='Finish'
                links.new(c.outputs['Alpha'],shader.inputs['Roughness'])
                color=c.outputs['Color']
                tex=key.split('|')[1]
                if tex and (maps/(tex+'.png')).is_file():
                    samp=nodes.new('ShaderNodeTexImage')
                    samp.image=bpy.data.images.load(str(maps/(tex+'.png')),check_existing=True)
                    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
                    links.new(color,mix.inputs[1]);links.new(samp.outputs['Color'],mix.inputs[2])
                    color=mix.outputs[0]
                    if key.startswith(('Leaves|','Shadow|')):links.new(samp.outputs['Alpha'],shader.inputs['Alpha'])
                if key.startswith('Pane|'):
                    links.new(c.outputs['Alpha'],shader.inputs['Alpha'])
                    shader.inputs['Transmission Weight'].default_value=.46
                links.new(color,shader.inputs['Base Color'])
                links.new(color,shader.inputs['Emission Color'])
                source=nodes.new('ShaderNodeUVMap');source.uv_map="Surface"
                split=nodes.new('ShaderNodeSeparateXYZ')
                links.new(source.outputs[0],split.inputs[0])
                links.new(split.outputs[0],shader.inputs['Emission Strength'])
                links.new(split.outputs[1],shader.inputs['Metallic'])
            me.materials.append(mat)
            objects.append(obj)
        return objects
