"""Construction details shared by the buildings. Distances in metres, RGB in sRGB."""
def mineral(c='e0dad3',power=.14):return surface(c,.77,.015,power,'Aggregate','Aggregate')
def zinc(c='c8c8c6',power=.14):return surface(c,.43,.56,power,'Zinc','Zinc')
def paver(c='dad4d1',power=.18):return surface(c,.78,.05,power,'Paver','Paver')
def pane(alpha=.34):return surface('1e3347',alpha,0,.229,'Pane')
def polar(r,a,z):return (r*cos(a),r*sin(a),z)
def sector(m,alpha,beta,lo,hi,r,mat):
    m.panel([polar(r,alpha,lo),polar(r,beta,lo),polar(r,beta,hi),polar(r,alpha,hi)],mat)
def vent_box(m,x,y,z,w=2.9,h=1.47):
    # Commercial rooftop package unit with recessed fans and two banks of louvres.
    m.box((x,y,z+h/2),(w,1.74,h),zinc('c4c9cc',.32))
    for k in (-1,1):
        m.box((x,y+k*.69,z+.075),(w+.27,.164,.153),black)
        m.box((x,y+.88*k,z+h*.55),(w-.212,.067,h*.65),black)
        for j in range(11):m.box((x,y+.94*k,z+h*(.24+j*.055)),(w-.261,.095,.018),metal)
        p=x+k*w*.248
        m.pipe([(p,y,z+h),(p,y,z+h+.066)],.525,black,24)
        for a in np.linspace(0,pi,7,endpoint=False):
            m.box((p,y,z+h+.08),(1.03,.021,.016),metal,a)
    m.pipe([(x+w/2,y-.49,z+.61),(x+w/2+.31,y-.49,z+.61),(x+w/2+.31,y-.49,z)],.084,metal)
def aerial(m,x,y,z,length):
    m.pipe([(x,y,z),(x,y,z+length)],[.104,.037],metal,12)
    for j in [-1,1]:
        m.pipe([(x,y+2.18*j,z),(x,y,z+length*.77)],.018,metal,6)
        m.box((x,y+j*.178,z+length*.78),(.094,.124,1.53),pale)
    m.pipe([(x,y,z+length),(x,y,z+length+.355)],.11,red,14)
    face(m,x-.169,y,z+length+.188,3.24,3.24,surface('ff1604',.4,.05,.98,'Glow','Corona'))
def letterline(m,word,center,w,h,material,angle=0,extrusion=.023):
    # Individual, editable outlined shapes made with Blender font outlines.
    font=bpy.data.curves.new('Environmental lettering','FONT')
    font.body=word;font.align_x='CENTER';font.align_y='CENTER';font.size=1
    font.extrude=extrusion;font.bevel_depth=.005;font.bevel_resolution=2
    ob=bpy.data.objects.new(word,font);bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me=ob.to_mesh();me.calc_loop_triangles()
    q=np.asarray([v.co[:]for v in me.vertices])
    u,v=q[:,0]*w/np.ptp(q[:,0]),q[:,1]*h/np.ptp(q[:,1])
    xyz=np.stack([-q[:,2]*cos(angle)-u*sin(angle),-q[:,2]*sin(angle)+u*cos(angle),v],axis=1)+center
    m.add(xyz,[t.vertices[::-1]for t in me.loop_triangles],material,label=word)
    ob.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(font)
def crown(m,x,y,h,n):
    for j in range(n):
        u=x+j*3.6
        vent_box(m,u,y,h,2.73,1.23)
        m.pipe([(u,y+1.23,h+.11),(u,y+1.23,h+.51),(u,y+.8,h+.51)],.087,metal)
    m.pipe([(x,y+1.23,h+.28),(x+n*3.6,y+1.23,h+.28)],.126,metal,12)
