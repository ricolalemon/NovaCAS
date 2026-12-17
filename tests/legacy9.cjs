// The recognition table contains no pixels from current executions.
const fs=require('node:fs');
const glyphs=[...fs.readFileSync('src/font.inc','utf8').matchAll(/\.dw \$([0-9A-F]{4})/g)].map(r=>parseInt(r[1],16));
const row=(text,inv)=>{
  const bytes=Buffer.alloc(60);
  for(let i=0;i<text.length;i++)for(let y=0;y<5;y++)
    bytes[y*12+(i>>1)]|=((glyphs[text.charCodeAt(i)-32]>>(13-3*y))&7)<<(i%2?1:5);
  return inv?bytes.map(v=>v^255):bytes;
};
const labels=require('./labels9.json').map(([y,inverse,a,b])=>[y*12,row(a,inverse),row(b,inverse)]);
module.exports=data=>{
   if(data.length!==768)throw Error('Unexpected LCD frame length');
   const image=Buffer.from(data);
   for(const [i,a,b] of labels)if(a.equals(image.subarray(i,i+60)))b.copy(image,i);
   return image;
};
