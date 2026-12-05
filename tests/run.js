const fs=require('fs');
const src=fs.readFileSync(process.argv[2],'utf8');
global.fetch=async (u)=>({ok:true,json:async()=>JSON.parse(fs.readFileSync((process.env.SITE||'./')+u,'utf8'))});
const head=src.slice(0,src.indexOf('const log ='));
const mid=src.slice(src.indexOf('const OTHER_PARISH'),src.indexOf('async function ask('));
const ret=src.match(/function retrieve[\s\S]*?\n}\n/)[0];
const look=src.slice(src.indexOf('const SUFFIX='),src.indexOf('function renderParcel'));
const mk=src.slice(src.indexOf('const DISTRICT_CTX='),src.indexOf('renderDistrictTable(null);'));
const dz=src.slice(src.indexOf('const DISTRICT_ZIPS='),src.indexOf('let listingMode'));
eval(head+ret+mid.replace('async function askClaude','async function _x')+look+dz+mk.replace(/function renderDistrictTable[\s\S]*?\n}\n/,'')+`
(async()=>{ const Q=JSON.parse(fs.readFileSync((process.env.Q||'tests/questions.json'),'utf8')); const out=[];
 for(const t of Q){ currentParcel=null;
   if(t.addr){ const m=await matchAddress(t.addr); currentParcel=m.recs[0]; }
   const r=fallbackAnswer(t.q); const ids=retrieve(t.q,3).map(f=>f.id);
   let pass=t.expect.every(e=>{
     if(e==='SPANISH') return /English/i.test(r.answer);
     if(e==='ADVICE') return /can't tell you what to do/i.test(r.answer);
     if(e==='OUTSCOPE') return /I don't know/i.test(r.answer)&&!r.answered;
     if(e.startsWith('P1:')) return r.answer.includes(e.slice(3).split(' ').pop()) && r.srcIds.includes('S36');
     const f=KB.find(k=>k.id===e); return f && r.answer.includes(f.text.slice(0,60));
   });
   const shown=KB.filter(k=>r.answer.includes(k.text.slice(0,60))).map(k=>k.id);
   out.push({id:t.id,pass,shown,srcs:[...new Set(r.srcIds)],answer:r.answer.slice(0,300)});
   console.log((pass?'PASS':'FAIL')+' '+String(t.id).padStart(2)+' | shown '+shown.join(',')+' | '+t.q);
 }
 fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1)); console.log('passed',out.filter(o=>o.pass).length,'/',out.length);
})();`);
