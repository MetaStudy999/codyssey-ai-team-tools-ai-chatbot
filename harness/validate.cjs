"use strict";
// Static contract validator; not a permission, lock or runtime enforcement service.
function validate(team, ledger) {
 const errors=[];
 const err=(code,d)=>errors.push(`${code}: ${d}`);
 const str=x=>typeof x==="string"&&x.trim().length>0;
 const arr=x=>Array.isArray(x)?x:[];
 const records=(x,k)=>arr(x?.[k]).filter(v=>v&&typeof v==="object"&&!Array.isArray(v));
 const roles=records(team,"roles"),eng=records(team,"engineering"),tasks=records(ledger,"tasks");
 const rm=new Map(roles.map(x=>[x.id,x])),em=new Map(eng.map(x=>[x.id,x])),tm=new Map(tasks.map(x=>[x.id,x]));
 const ids=(p,n,start=0)=>Array.from({length:n},(_,i)=>p+String(i+start).padStart(2,"0"));
 if(team?.version!==2||ledger?.version!==2||team?.mission!=="B7-1"||ledger?.mission!=="B7-1")err("SCHEMA","version/mission");
 if(team?.execution_environment!=="ChatGPT + Codex Cloud"||team?.development_executor!=="CHATGPT"||team?.independent_verification_executor!=="CODEX_CLOUD"||team?.deployment!=="Railway")err("ENVIRONMENT","ChatGPT development / Codex Cloud verification / Railway required");
 if(ledger?.scope!=="CHATGPT_DIRECT_DEVELOPMENT"||ledger?.product_base!=="mission/b7-1-dev-20261212-01")err("SCOPE","direct development / protected product base required");
 if(!["NOT_DISPATCHED","DISPATCHED"].includes(ledger?.cloud_dispatch)||!["NOT_VERIFIED","VERIFIED"].includes(ledger?.runtime))err("RUNTIME","invalid status");
 for(const [name,rows,map,required] of [["roles",roles,rm,ids("A",11)],["engineering",eng,em,ids("E",20,1)]])if(rows.length!==required.length||map.size!==required.length||required.some(x=>!map.has(x)))err("ROSTER",name);
 for(const r of roles){
   const type=r.id==="A00"?"supervisor":r.id==="A01"?"manager":r.id==="A09"?"reviewer":"member";
   const parent=r.id==="A00"?null:["A01","A09"].includes(r.id)?"A00":"A01";
   if(r.type!==type||r.reports_to!==parent)err("REPORTING",r.id);
   if(!str(r.name)||!str(r.scope)||!arr(r.engineering).length||arr(r.engineering).some(x=>!em.has(x)))err("ROLE",r.id);
   if(r.id==="A09"? !["UNASSIGNED","CLOUD_CONFIRMED"].includes(r.execution):r.execution!=="CHATGPT")err("EXECUTION",r.id);
   if(r.execution==="CLOUD_CONFIRMED"&&!str(r.cloud_task_id))err("CLOUD_ID",r.id);
 }
 for(const e of eng)if(!rm.has(e.owner)||!arr(rm.get(e.owner)?.engineering).includes(e.id)||![e.name,e.artifact,e.method,e.verification].every(str))err("ENGINEERING",e.id);
 if(!tasks.length||tasks.length!==tm.size||tasks.some(t=>!/^B71-[A-Z0-9-]+$/.test(t.id)))err("TASK_ID","missing/duplicate/invalid");
 const safe=p=>str(p)&&!p.startsWith("/")&&!p.includes("\\")&&p.split("/").every(s=>s&&s!=="."&&s!=="..")&&/^[A-Za-z0-9_.\/-]+$/.test(p);
 // Exact release-specific additions approved by the user; never allow arbitrary src/docs writes.
 const ev22Paths=new Set(["src/backend/chatbot/app.py","src/backend/chatbot/admin_overview.py","src/backend/chatbot/business.py","src/backend/chatbot/shops.py","src/backend/chatbot/membership.py","src/backend/chatbot/repositories.py","docs/evaluation/b71-22-item-readiness-20261217.md","docs/evaluation/EVALUATION_GUIDE.md","docs/evaluation/external-verification.md","docs/progress.md"]);
 const fallbackPaths=new Set(["src/backend/chatbot/provider.py","src/backend/chatbot/settings.py","src/frontend/chat.js","src/frontend/chat.css","src/frontend/chat.html",".env.example"]);
 // Exact Python quality scope; preserve deny-by-default for other source paths.
 const qualityPaths=new Set(["src/backend/chatbot/api_catalog.py","src/backend/chatbot/auth.py","src/backend/chatbot/browser_sessions.py","src/backend/chatbot/membership_admin.py","src/backend/chatbot/release_backup.py","src/backend/chatbot/store.py"]);
 // Exact approved module-split additions, without broadening source paths.
 const appSplitPaths=new Set(["src/backend/chatbot/schemas.py","src/backend/chatbot/http_support.py","src/backend/chatbot/app_lifespan.py","src/backend/chatbot/http_middleware.py","src/backend/chatbot/web_routes.py","src/backend/chatbot/auth_routes.py","src/backend/chatbot/admin_routes.py","src/backend/chatbot/chat_routes.py","docs/backend-module-map.md"]);
 const adminSearchPaths=new Set(["src/backend/chatbot/admin_search.py","src/backend/chatbot/admin_sql.py"]);
 const allowed=p=>safe(p)&&(adminSearchPaths.has(p)||appSplitPaths.has(p)||qualityPaths.has(p)||ev22Paths.has(p)||fallbackPaths.has(p)||/^(chatbot|tests|scripts|harness)\//.test(p)||/^\.github\/workflows\/b71-[A-Za-z0-9_-]+\.yml$/.test(p)||["GOALS.md","PLANS.md","PROMPTS.md","README.md","AGENTS.md","Dockerfile","requirements.txt","docs/store-access-foundation.md","docs/customer-screen-implementation.md","docs/owner-screen-implementation.md","docs/admin-screen-implementation.md","docs/business-integration.md"].includes(p));
 const approved=arr(ledger?.approved_write_paths);
 if(!Array.isArray(ledger?.approved_write_paths)||approved.some(p=>!allowed(p))||new Set(approved).size!==approved.length)err("PATH_SCOPE","invalid approved paths");
 const claims=[],states=new Set(["TODO","READY","RUNNING","REVIEW","VERIFIED","DONE","FAILED","BLOCKED"]),started=new Set(["RUNNING","REVIEW","VERIFIED","DONE"]);
 const hasEvidence=t=>Array.isArray(t?.evidence)&&t.evidence.length>0&&t.evidence.every(str);
 for(const t of tasks){
   const verification=t.kind==="verification";
   if(!["development","verification"].includes(t.kind)||!rm.has(t.owner)||!str(t.title)||(verification?(t.owner!=="A09"||t.reviewer!=="A00"||t.executor!=="CODEX_CLOUD"):(t.owner==="A09"||t.reviewer!=="A09"||t.executor!=="CHATGPT")))err("ASSIGNMENT",t.id);
   if(!states.has(t.state)||typeof t.handoff_ready!=="boolean")err("STATE",t.id);
   const deps=arr(t.depends_on);
   if(!Array.isArray(t.depends_on)||new Set(deps).size!==deps.length||deps.some(d=>d===t.id||!tm.has(d)))err("DEPENDENCY",t.id);
   if((t.state==="READY"||started.has(t.state))&&deps.some(d=>{
      const p=tm.get(d);return !p||!(["VERIFIED","DONE"].includes(p.state)||(p.state==="REVIEW"&&hasEvidence(p)&&(verification||p.handoff_ready)));
   }))err("PREREQUISITE",t.id);
   const wp=arr(t.write_paths);
   if(!Array.isArray(t.write_paths)||new Set(wp).size!==wp.length||wp.some(p=>!allowed(p)||!approved.includes(p))||(verification&&wp.length))err("PATH_SCOPE",t.id);
   if(t.state==="RUNNING")for(const p of wp)if(safe(p))claims.push([t.id,p]);
   if((verification||t.target_commit!==undefined)&&!/^[a-f0-9]{40}$/.test(t.target_commit||""))err("TARGET_COMMIT",t.id);
   if(t.self_check&&(t.self_check.result!=="PASS"||t.self_check.head_commit!==t.target_commit||!str(t.self_check.evidence)||!Number.isInteger(t.self_check.tests_total)||t.self_check.tests_total<=0||t.self_check.tests_passed!==t.self_check.tests_total))err("SELF_CHECK",t.id);
   if(started.has(t.state)&&(!str(t.execution_id)||(verification?(ledger.cloud_dispatch!=="DISPATCHED"||!str(t.cloud_task_id)||rm.get(t.owner)?.execution!=="CLOUD_CONFIRMED"):t.cloud_task_id!==null)))err("EXECUTION_ID",t.id);
   if(!Array.isArray(t.evidence)||(["REVIEW","VERIFIED","DONE","FAILED","BLOCKED"].includes(t.state)&&!hasEvidence(t)))err("EVIDENCE",t.id);
   if(t.handoff_ready&&(!["REVIEW","VERIFIED","DONE"].includes(t.state)||!hasEvidence(t)))err("HANDOFF",t.id);
   if(["VERIFIED","DONE"].includes(t.state)){
     const r=t.review;
     if(!r||r.by!==t.reviewer||r.result!=="PASS"||!str(r.evidence)||!str(r.execution_id)||r.execution_id===t.execution_id||(verification?r.executor!=="CHATGPT":r.executor!=="CODEX_CLOUD"||ledger.cloud_dispatch!=="DISPATCHED"||rm.get("A09")?.execution!=="CLOUD_CONFIRMED"||!str(r.cloud_task_id)||! /^[a-f0-9]{40}$/.test(r.target_commit||"")||(t.target_commit!==undefined&&r.target_commit!==t.target_commit)))err("INDEPENDENT_REVIEW",t.id);
   }
 }
 const visiting=new Set(),seen=new Set();
 function visit(id){if(visiting.has(id)){err("CYCLE",id);return;}if(seen.has(id)||!tm.has(id))return;visiting.add(id);for(const dep of arr(tm.get(id).depends_on))visit(dep);visiting.delete(id);seen.add(id);}
 for(const t of tasks)visit(t.id);
 for(let i=0;i<claims.length;i++)for(let j=i+1;j<claims.length;j++){const [a,p]=claims[i],[b,q]=claims[j];if(a!==b&&(p===q||p.startsWith(q+"/")||q.startsWith(p+"/")))err("PATH_COLLISION",`${a} ${p} / ${b} ${q}`);}
 return errors;
}
module.exports={validate};
if(require.main===module){const fs=require("node:fs"),path=require("node:path");try{const load=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),"utf8"));const errors=validate(load("team.json"),load("tasks.json"));if(errors.length){console.error(errors.join("\n"));process.exitCode=1;}else console.log("PASS: B7-1 ChatGPT direct development / Codex Cloud independent verification ledger");}catch(e){console.error("INVALID_LEDGER:",e.message);process.exitCode=1;}}
