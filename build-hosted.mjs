import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
const out=resolve(process.argv[2]||'site-build');
const siteId=process.argv[3];if(!siteId)throw Error('Pass output directory and Site ID');
const files=['index.html','dashboard.css','dashboard.js','companies.json','market-metadata.json','historical-replay.json','historical-events.json','market-v3.json','update-status.json','live-data.json'];
const assets={};for(const file of files)assets['/'+file]=await readFile(new URL(file,import.meta.url),'utf8');
const runtime=await readFile(new URL('hosted-live.mjs',import.meta.url),'utf8');
const entry=runtime+'\nconst assets='+JSON.stringify(assets)+';\n'+`
const seed=JSON.parse(assets['/live-data.json']),catalog=JSON.parse(assets['/companies.json']),definitions=JSON.parse(assets['/market-metadata.json']);
export default {async fetch(request,env){
 const url=new URL(request.url);if(request.method!=='GET'&&request.method!=='HEAD')return new Response('Method not allowed',{status:405});
 const path=url.pathname==='/'?'/index.html':url.pathname;
 if(['/live-data.json','/market-v3.json','/update-status.json'].includes(path)){
  try{const data=await liveSnapshot(env,seed,catalog,definitions);const result=path==='/market-v3.json'?data.state:path==='/update-status.json'?data.status:data;return Response.json(result,{headers:{'Cache-Control':'no-store'}});}
  catch{return Response.json({...seed,status:{...seed.status,status:'error',message:'Hosted refresh failed; bundled snapshot retained'}},{headers:{'Cache-Control':'no-store'}});}
 }
 if(!(path in assets))return new Response('Not found',{status:404});
 const type=path.endsWith('.html')?'text/html; charset=utf-8':path.endsWith('.css')?'text/css; charset=utf-8':path.endsWith('.js')?'text/javascript; charset=utf-8':'application/json; charset=utf-8';
 return new Response(request.method==='HEAD'?null:assets[path],{headers:{'Content-Type':type,'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'}});
}};
`;
await mkdir(resolve(out,'dist/server'),{recursive:true});await mkdir(resolve(out,'dist/.openai'),{recursive:true});
const manifest={project_id:siteId,d1:null,r2:'BUCKET'};
await mkdir(resolve(out,'.openai'),{recursive:true});await writeFile(resolve(out,'.openai/hosting.json'),JSON.stringify(manifest,null,2)+'\n');
await writeFile(resolve(out,'dist/.openai/hosting.json'),JSON.stringify(manifest,null,2)+'\n');await writeFile(resolve(out,'dist/server/index.js'),entry);
await writeFile(resolve(out,'worker.mjs'),entry);
await writeFile(resolve(out,'.gitignore'),'dist/\n');
console.log('Built hosted Worker with',files.length,'assets and R2 snapshot storage.');
