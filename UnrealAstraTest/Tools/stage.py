"""Prepare a disposable project with only runtime assets. Requires Python 3.10+."""
from pathlib import Path
import argparse, csv, hashlib, shutil

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('platform', choices=['Win64','Wasm'])
parser.add_argument('work', type=Path)
parser.add_argument('engine', type=Path)
args = parser.parse_args()
out = args.work.resolve() / args.platform
if out == root or out in root.parents or any(out.is_relative_to(root/p) for p in ['Content','Config','Tools','Source','Art']):
    raise ValueError('Choose an independent build directory')
out.mkdir(parents=True,exist_ok=True)
if any(out.iterdir()) and not (out / '.astra-stage').is_file():
    raise ValueError('Use a new build directory')
(out / '.astra-stage').touch()
def put(rel, src=None):
    source = src or root / rel
    dest = out / rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.is_file() or (dest.stat().st_size, dest.stat().st_mtime_ns) != (source.stat().st_size,source.stat().st_mtime_ns):
        shutil.copy2(source,dest)

put('UnrealAstraTest.uproject')
with (root/'Content/Data/Blocks.csv').open() as table:
    active={row[0] for row in csv.reader(table)} | {'GT','Rim','Shade','Sky'} | {f'Traffic{i}' for i in range(9)}
active.update({'GT_Glass', *(f'Traffic{i}_Glass' for i in range(9))})
if len(active) < 5: raise ValueError('Missing mesh inventory')
for folder in ('Source','Config','Content/Ridge','Content/RidgeGeo','Content/Data'):
    for f in (root/folder).rglob('*'):
        if not f.is_file(): continue
        if f.suffix not in ('.cs','.cpp','.h','.ini','.uasset','.rmesh','.pcm','.csv'):continue
        rel = f.relative_to(root)
        if f.suffix == '.rmesh':
            if f.stem not in active: continue
            stamp = f.parent/'Build'/(f.stem+'.key')
            package = root/'Content/RidgeGeo'/('SM_'+f.stem+'.uasset')
            if package.exists():
                expected = '5.9-01 '+hashlib.md5(f.read_bytes()).hexdigest()
                if not stamp.exists() or stamp.read_text().strip().lower()!=expected:
                    raise SystemExit('Rebuild the static mesh with UnrealAstraTestBake before packaging '+f.name)
                continue
        if f.name=='DefaultEngine.ini' and args.platform=='Wasm':
            put(rel,root/'Tools/Web/DefaultEngine.ini')
        else:
            put(rel)
if args.platform=='Wasm':
    web = root/'Tools/Web'
    page = (args.engine/'Platforms/Wasm/Build/Template/index.html').read_text(encoding='utf-8-sig')
    def insert(anchor, content):
        global page
        if page.count(anchor)!=1:raise RuntimeError('Unexpected Unreal template, check the installed engine version: '+anchor)
        page = page.replace(anchor,content+anchor)
    insert('</style></head>',(web/'site.css').read_text(encoding='utf-8'))
    insert('  <ol id="steps"',(web/'guide.html').read_text(encoding='utf-8'))
    insert('</body>',(web/'controls.html').read_text(encoding='utf-8'))
    page = page.replace('name="ue-browser-advice" content=""','name="ue-browser-advice" content="none"')
    put('Build/Wasm/Template/preview.png',web/'preview.png')
    (out/'Build/Wasm/Template/index.html').write_text(page,encoding='utf-8')
print('Prepared',out)
