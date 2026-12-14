"""Create a Pages-only package from a validated Shipping stage."""
from pathlib import Path
import sys, json, hashlib, gzip
home=Path(__file__).resolve().parent
stage=Path(sys.argv[1]).resolve()
dest=home
dest.mkdir(exist_ok=True)
chunks=dest/'export'
chunks.mkdir(exist_ok=True)
index=[]
size=0
def sha(data):return hashlib.sha256(data).hexdigest()
for file in sorted(stage.rglob('*')):
    if not file.is_file():continue
    rel=file.relative_to(stage).as_posix()
    assert not file.is_symlink() and not rel.startswith('.'),rel
    # Unreal mounts an empty BOM-only file that must match its manifest.
    if rel == 'Engine/Config/StagedBuild_UnrealAstraTest.ini':
        assert file.read_bytes()==b'\xef\xbb\xbf'
    else:
        assert not any(q in rel.lower() for q in ('symbol','credential','token','crashreport','development.','/config/','/source/','/art/','/intermediate/')),rel
        assert 'debug' not in rel.lower() or rel in ('wasm-debug.js','wasm-debug.js.br'),rel
        assert file.suffix.lower() not in ('.pdb','.tmp','.py','.env','.uasset','.uproject','.cpp','.blend','.mp4','.uplugin','.ini','.ps1','.h','.rmesh','.log','.csv'),rel
    raw=file.read_bytes()
    size+=len(raw)
    packed=Path(str(file)+'.br')
    if packed.exists():
        b=packed.read_bytes()
        fmt='br'
    elif len(raw)>2**20 and file.suffix not in ('.br','.png'):
        b=gzip.compress(raw,compresslevel=4,mtime=0)
        fmt='gz'
    else:b=raw;fmt='raw'
    keys=[]
    step=40*1024*1024
    for offset in range(0,len(b),step):
        part=b[offset:offset+step]
        digest=sha(part)
        target=chunks/digest
        if not target.exists():target.write_bytes(part)
        keys.append(digest)
    index.append(dict(name=rel,chunks=keys,format=fmt,sha256=sha(raw)))
assert size<1_000_000_000, size
assert any(x['name']=='index.html' for x in index)
assert any(x['name'].endswith('Shipping.wasm') for x in index)
(dest/'export.json').write_text(json.dumps(index,indent=2)+'\n')
print('Ready for local reassembly test. Files',len(index),'stage MiB',round(size/2**20,2),'repo MiB',round(sum(x.stat().st_size for x in chunks.iterdir())/2**20,2))
