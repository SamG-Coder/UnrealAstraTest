"""Build the surface, automotive, vegetation and glow materials in Unreal Editor."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
dest='/Game/Ridge'
tools=u.AssetToolsHelpers.get_asset_tools()
el=u.EditorAssetLibrary
me=u.MaterialEditingLibrary
P=u.MaterialProperty
def load(name):
    path=dest+'/'+name
    return el.load_asset(path) if el.does_asset_exist(path) else None

def coarsely_fresh(file):
    asset=root/'Content'/'Ridge'/(file.stem+'.uasset')
    return asset.is_file() and asset.stat().st_mtime>=file.stat().st_mtime
def textures():
    files=sorted((root/'Art'/'Maps').glob('*.png'))
    imports=[]
    for file in files:
        if load(file.stem) and coarsely_fresh(file):continue
        task=u.AssetImportTask()
        for k,v in dict(filename=str(file),destination_path=dest,destination_name=file.stem,automated=True,replace_existing=True,save=True).items():
            task.set_editor_property(k,v)
        imports.append(task)
    if imports:
        tools.import_asset_tasks(imports)
    for path in files:
        tex=load(path.stem)
        assert tex, path.stem
        if path.stem.endswith('Normal'):
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property('srgb',False)
        else:
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property('srgb',True)
        el.save_loaded_asset(tex,False)
    u.log('RIDGE textures '+str(len(files)))
def surface(name):
    m=load(name) or tools.create_asset(name,dest,u.Material,u.MaterialFactoryNew())
    me.delete_all_material_expressions(m)
    def node(cls,x,y,**props):
        e=me.create_material_expression(m,getattr(u,'MaterialExpression'+cls),x,y)
        for k,v in props.items():e.set_editor_property(k,v)
        return e
    def link(e,other,slot='',out=''):
        assert me.connect_material_expressions(e,out,other,slot),(out,slot)
    def put(e,prop,out=''):
        assert me.connect_material_property(e,out,getattr(P,'MP_'+prop)),prop
    def op(cls,x,y,a,b,f='',g=''):
        z=node(cls,x,y)
        link(a,z,'A',f)
        link(b,z,'B',g)
        return z
    m.set_editor_property('two_sided',name in ('M_Leaves','M_Glow','M_Sky','M_Pane'))
    if name=='M_Leaves':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        m.set_editor_property('opacity_mask_clip_value',0.38)
    if name in ('M_Glow','M_Sky','M_Shadow','M_Pane'):
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        if name in ('M_Shadow','M_Pane'):m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        if name=='M_Glow':m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    if name=='M_Pane':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
        m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        m.set_editor_property('screen_space_reflections',True)
    me.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    if name not in ('M_Glow','M_Pane','M_Shadow','M_Sky'):me.set_material_usage(m,u.MaterialUsage.MATUSAGE_NANITE)
    t=node('TextureSampleParameter2D',-1260,-140,parameter_name='Art',texture=el.load_asset('/Engine/EngineResources/WhiteSquareTexture'))
    v=node('VertexColor',-1220,290)
    c=op('Multiply',-890,0,t,v,'RGB','')
    uv=node('TextureCoordinate',-1300,650,coordinate_index=1)
    emit=node('ComponentMask',-1080,660,r=True,g=False)
    metal=node('ComponentMask',-1080,830,r=False,g=True)
    link(uv,emit)
    link(uv,metal)
    lit=op('Multiply',-670,660,c,emit)
    if name not in ('M_Glow','M_Sky','M_Shadow','M_Pane'):
        put(c,'BASE_COLOR')
        put(v,'ROUGHNESS','A')
        put(metal,'METALLIC')
    if name=='M_Shadow':put(t,'OPACITY','A')
    if name=='M_Leaves':put(t,'OPACITY_MASK','A')
    if name in ('M_Road','M_Aggregate','M_Zinc','M_Paver'):
        normal=node('TextureSampleParameter2D',-800,1020,parameter_name='Micro',texture=load(("Road" if name=="M_Road" else name[2:])+"Normal"),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        put(normal,'NORMAL','RGB')
    if name in ('M_Gloss','M_Pane'):
        cap=node('TextureSampleParameterCube',-1140,1230,parameter_name='Live',texture=el.load_asset('/Engine/EngineResources/DefaultTextureCube'))
        link(node('ReflectionVectorWS',-1440,1230),cap,'UVs')
        fresnel=node('Fresnel',-872,1250,exponent=3.5,base_reflect_fraction=0.13)
        reflection=op('Multiply',-605,1160,cap,fresnel,'RGB')
        amount=node('ScalarParameter',-629,1400,parameter_name='Strength',default_value=0.065 if name=='M_Gloss' else .19)
        reflected=op('Multiply',-385,1140,reflection,amount)
        lit=op('Add',-180,810,lit,reflected)
    if name=='M_Pane':
        put(c,'BASE_COLOR')
        put(node('Constant',-435,1530,r=.105),'ROUGHNESS')
        put(v,'OPACITY','A')
    put(lit,'EMISSIVE_COLOR')
    me.recompile_material(m)
    el.save_loaded_asset(m,False)
    u.log('RIDGE built '+name)
textures()
for name in ['M_Surface','M_Leaves','M_Glow','M_Sky','M_Gloss','M_Road','M_Shadow','M_Pane','M_Aggregate','M_Zinc','M_Paver']:
    if name=='M_Road' and not load('RoadNormal'): continue
    surface(name)
u.log('RIDGE ASSETS READY')
