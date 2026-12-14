// Reassemble the exact UE Shipping stage on the Pages runner. No SDK is needed.
import fs from 'node:fs'
import path from 'node:path'
import { createHash } from 'node:crypto'
import { brotliDecompressSync, gunzipSync } from 'node:zlib'
const out = path.resolve(process.argv[2] || '_site')
fs.mkdirSync(out, {recursive:true})
const entries=JSON.parse(fs.readFileSync('export.json','utf8'))
for (const item of entries){
  const dest = path.resolve(out,item.name)
  if(!dest.startsWith(out+path.sep)) throw Error('Unexpected file path')
  const file = Buffer.concat(item.chunks.map(digest=>{
    if (!/^[0-9a-f]{64}$/.test(digest)) throw Error('Invalid chunk')
    const content=fs.readFileSync('export/'+digest)
    if (createHash('sha256').update(content).digest('hex')!==digest) throw Error('Changed chunk')
    return content
  }))
  const data = item.format==='br'?brotliDecompressSync(file):item.format==='gz'?gunzipSync(file):file
  if (createHash('sha256').update(data).digest('hex')!==item.sha256) throw Error(item.name)
  fs.mkdirSync(path.dirname(dest),{recursive:true})
  fs.writeFileSync(dest,data)
}
console.log('Verified '+entries.length+' shipping files')
