"use strict";
// Offline ledger validator. Not a task runner or permission enforcement service.
function validate(team, ledger) {
  const errors=[];
  const add=(code,detail)=>errors.push(`${code}: ${detail}`);
  const nonempty=x=>typeof x==="string"&&x.trim().length>0;
  const rows=(x,key)=>Array.isArray(x?.[key])?x[key]:[];
  const roles=rows(team,"roles"), engineering=rows(team,"engineering"), tasks=rows(ledger,"tasks");
  const roleMap=new Map(roles.map(x=>[x.id,x])), engMap=new Map(engineering.map(x=>[x.id,x])), taskMap=new Map(tasks.map(x=>[x.id,x]));
  if(team?.version!==1||ledger?.version!==1||team?.mission!=="B7-1"||ledger?.mission!=="B7-1")add("SCHEMA","version/mission");
  if(team?.execution_environment!=="Codex Cloud"||team?.deployment!=="Railway")add("ENVIRONMENT","Cloud/Railway required");
  if(ledger?.scope!=="TEAM_AND_ENGINEERING_PREPARATION"||ledger?.product_base!=="mission/b7-1-dev-20261212-01")add("SCOPE","preparation scope and protected product base required");
  if(!["NOT_DISPATCHED","DISPATCHED"].includes(ledger?.cloud_dispatch)||!["NOT_VERIFIED","VERIFIED"].includes(ledger?.runtime))add("RUNTIME","invalid status");
  const expected=(prefix,start,count)=>Array.from({length:count},(_,i)=>`${prefix}${String(start+i).padStart(2,"0")}`);
  for(const [name,arr,map,ids] of [["roles",roles,roleMap,expected("A",0,11)],["engineering",engineering,engMap,expected("E",1,20)]])if(arr.length!==ids.length||map.size!==ids.length||ids.some(id=>!map.has(id)))add("ROSTER",name);
  if(roleMap.get("A00")?.reports_to!==null||roleMap.get("A00")?.type!=="supervisor"||roleMap.get("A01")?.reports_to!=="A00"||roleMap.get("A01")?.type!=="manager"||roleMap.get("A09")?.reports_to!=="A00"||roleMap.get("A09")?.type!=="reviewer")add("REPORTING","supervisor/manager/independent reviewer");
  for(const r of roles){
    if(!nonempty(r.name)||!nonempty(r.scope)||!Array.isArray(r.engineering)||r.engineering.length===0||r.engineering.some(x=>!engMap.has(x)))add("ROLE",r.id);
    if(!["A00","A01","A09"].includes(r.id)&&(r.reports_to!=="A01"||r.type!=="member"))add("REPORTING",r.id);
    if(r.id==="A00"?r.execution!=="CHATGPT":!["UNASSIGNED","CLOUD_CONFIRMED"].includes(r.execution))add("EXECUTION",r.id);
    if(r.execution==="CLOUD_CONFIRMED"&&!nonempty(r.cloud_task_id))add("CLOUD_ID",r.id);
  }
  for(const e of engineering)if(!roleMap.has(e.owner)||!roleMap.get(e.owner)?.engineering?.includes(e.id)||![e.name,e.artifact,e.method,e.verification].every(nonempty))add("ENGINEERING",e.id);
  if(tasks.length===0||tasks.length!==taskMap.size||tasks.some(x=>!/^B71-[A-Z0-9-]+$/.test(x.id)))add("TASK_ID","missing/duplicate/invalid");
  const states=new Set(["TODO","READY","RUNNING","REVIEW","VERIFIED","DONE","FAILED","BLOCKED"]);
  const started=new Set(["RUNNING","REVIEW","VERIFIED","DONE"]);
  const active=new Set(["RUNNING","REVIEW"]);
  const safe=p=>nonempty(p)&&!p.startsWith("/")&&!p.includes("\\")&&p.split("/").every(x=>x&&x!=="."&&x!=="..")&&/^[A-Za-z0-9_.\/-]+$/.test(p);
  const approved=p=>["GOALS.md","PLANS.md","PROMPTS.md","README.md"].includes(p)||p.startsWith("harness/");
  const claims=[];
  for(const t of tasks){
    if(!nonempty(t.title)||!roleMap.has(t.owner)||t.reviewer!=="A09"||t.owner===t.reviewer)add("ASSIGNMENT",t.id);
    if(!states.has(t.state))add("STATE",t.id);
    if(!Array.isArray(t.depends_on)||new Set(t.depends_on||[]).size!==(t.depends_on||[]).length||(t.depends_on||[]).some(d=>d===t.id||!taskMap.has(d)))add("DEPENDENCY",t.id);
    if((t.state==="READY"||started.has(t.state))&&(t.depends_on||[]).some(d=>taskMap.get(d)?.state!=="DONE"))add("PREREQUISITE",t.id);
    if(!Array.isArray(t.write_paths)||new Set(t.write_paths||[]).size!==(t.write_paths||[]).length||(t.write_paths||[]).some(p=>!safe(p)||!approved(p)))add("PATH_SCOPE",t.id);
    if(active.has(t.state))for(const p of t.write_paths||[])if(safe(p))claims.push([t.id,p]);
    if(started.has(t.state)&&(ledger.cloud_dispatch!=="DISPATCHED"||!nonempty(t.cloud_task_id)||roleMap.get(t.owner)?.execution!=="CLOUD_CONFIRMED"))add("CLOUD_ID",t.id);
    if(!Array.isArray(t.evidence)||((["VERIFIED","DONE","FAILED","BLOCKED"].includes(t.state))&&(!t.evidence.length||!t.evidence.every(nonempty))))add("EVIDENCE",t.id);
    if(["VERIFIED","DONE"].includes(t.state)&&(!t.review||t.review.by!==t.reviewer||t.review.result!=="PASS"||!nonempty(t.review.evidence)||!nonempty(t.review.execution_id)||t.review.execution_id===t.cloud_task_id||roleMap.get("A09")?.execution!=="CLOUD_CONFIRMED"))add("INDEPENDENT_REVIEW",t.id);
  }
  const visiting=new Set(), visited=new Set();
  function visit(id){if(visiting.has(id)){add("CYCLE",id);return;}if(visited.has(id)||!taskMap.has(id))return;visiting.add(id);for(const d of taskMap.get(id).depends_on||[])visit(d);visiting.delete(id);visited.add(id);}
  for(const t of tasks)visit(t.id);
  for(let i=0;i<claims.length;i++)for(let j=i+1;j<claims.length;j++){const [a,p]=claims[i],[b,q]=claims[j];if(a!==b&&(p===q||p.startsWith(q+"/")||q.startsWith(p+"/")))add("PATH_COLLISION",`${a} ${p} / ${b} ${q}`);}
  return errors;
}
module.exports={validate};
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path");
 try{const load=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),"utf8"));const errors=validate(load("team.json"),load("tasks.json"));if(errors.length){console.error(errors.join("\n"));process.exitCode=1;}else console.log("PASS: B7-1 harness ledger (11 roles / 20 engineering areas)");}catch(e){console.error("INVALID_LEDGER:",e.message);process.exitCode=1;}
}
