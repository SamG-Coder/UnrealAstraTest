// Run against a clean TreeGen 2.13 checkout with dependencies installed.
import {pathToFileURL,fileURLToPath} from 'node:url'
import {writeFileSync,mkdirSync} from 'node:fs'
import {join,resolve,dirname} from 'node:path'
const src=resolve(process.argv[2]||'D:/TreeGen')
const {createTree}=await import(pathToFileURL(join(src,'src/index.js')))
const {ptt}=await import(pathToFileURL(join(src,'editor/engine-pack.js')))
const out=join(dirname(fileURLToPath(import.meta.url)),'../Art/Trees')
mkdirSync(out,{recursive:true})
const recipes=[['Coconut Palm',827,12.8,.16],['Canary Island Date Palm',527,9.4,.345],['Coconut Palm',7494,15.8,.193],['Bismarck Palm',373,6,.23],['Live Oak',315,7.5,.33]]
for(let i=0;i<recipes.length;i++){
 if(process.argv[3]!==undefined && Number(process.argv[3])!==i)continue
 const [species,seed,height,radius]=recipes[i]
 const recipe={species,seed,height,radius,detail:'closeup',resolution:1024}
 const tree=createTree(recipe)
 const data=ptt(tree,'full')
 const desc=JSON.parse(new TextDecoder().decode(data.subarray(8,8+new DataView(data.buffer).getUint32(4,true))))
 console.log(i,species,desc.recipe.detail,desc.parts.map(p=>[p.name,p.i/3,p.maps[0]]))
 writeFileSync(join(out,'Grove'+i+'.ptt'),data)
 writeFileSync(join(out,'Grove'+i+'.json'),JSON.stringify(recipe,null,2))
 tree.dispose()
}
