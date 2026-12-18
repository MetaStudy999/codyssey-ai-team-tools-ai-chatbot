"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),{validate}=require("./validate.cjs");
const team=require("./team.json"),ledger=require("./tasks.json");
function cases(){
 const p0=l=>l.tasks.find(x=>x.id==="B71-P00"),p1=l=>l.tasks.find(x=>x.id==="B71-P01"),v=l=>l.tasks.find(x=>x.id==="B71-V01"),p2=l=>l.tasks.find(x=>x.id==="B71-P02");
 const cloud=t=>{const r=t.roles.find(x=>x.id==="A09");r.execution="CLOUD_CONFIRMED";r.cloud_task_id="cloud-fixture-role";};
 return [
 ["baseline",null,()=>{}],
 ["missing role","ROSTER",t=>t.roles.pop()],
 ["invalid engineering","ENGINEERING",t=>t.engineering[0].owner="A08"],
 ["wrong environment","ENVIRONMENT",t=>t.execution_environment="local"],
 ["wrong scope","SCOPE",(t,l)=>l.scope="anything"],
 ["direct execution without Cloud",null,(t,l)=>{p1(l).state="RUNNING";p1(l).handoff_ready=false;v(l).state="TODO";p2(l).state="TODO";p1(l).evidence=[];}],
 ["direct role not Cloud","EXECUTION",t=>t.roles[1].execution="CLOUD_CONFIRMED"],
 ["direct missing execution ID","EXECUTION_ID",(t,l)=>p1(l).execution_id=null],
 ["unconfirmed Cloud dispatch","EXECUTION_ID",(t,l)=>{v(l).state="RUNNING";v(l).execution_id="cloud-fixture";v(l).cloud_task_id="cloud-fixture";}],
 ["confirmed Cloud dispatch",null,(t,l)=>{cloud(t);l.cloud_dispatch="DISPATCHED";v(l).state="RUNNING";v(l).execution_id="cloud-fixture";v(l).cloud_task_id="cloud-fixture";}],
 ["pending independent check",null,(t,l)=>{p1(l).handoff_ready=true;p2(l).state="READY";}],
 ["unverified dependent work","PREREQUISITE",(t,l)=>{p1(l).handoff_ready=false;p2(l).state="READY";}],
 ["cycle","CYCLE",(t,l)=>p0(l).depends_on=["B71-P02"]],
 ["EV22 arbitrary frontend path denied","PATH_SCOPE",(t,l)=>l.approved_write_paths.push("src/frontend/chat.js")],
 ["EV22 official criteria immutable","PATH_SCOPE",(t,l)=>l.approved_write_paths.push("docs/evaluation/criteria.md")],
 ["protected original","PATH_SCOPE",(t,l)=>l.approved_write_paths.push("docs/design/customer-screen-approved.webp")],
 ["path traversal","PATH_SCOPE",(t,l)=>p1(l).write_paths.push("chatbot/../AGENTS.md")],
 ["unapproved path","PATH_SCOPE",(t,l)=>p1(l).write_paths.push("chatbot/extra.py")],
 ["verification write forbidden","PATH_SCOPE",(t,l)=>v(l).write_paths=["chatbot/app.py"]],
 ["missing evidence","EVIDENCE",(t,l)=>p1(l).evidence=[]],
 ["fake independent completion","INDEPENDENT_REVIEW",(t,l)=>p1(l).state="DONE"],
 ["same executor review","INDEPENDENT_REVIEW",(t,l)=>{cloud(t);l.cloud_dispatch="DISPATCHED";Object.assign(p1(l),{state:"DONE",review:{by:"A09",executor:"CODEX_CLOUD",result:"PASS",evidence:"fixture",execution_id:p1(l).execution_id,cloud_task_id:"cloud-fixture",target_commit:"a".repeat(40)}});}],
 ["actual separation contract",null,(t,l)=>{cloud(t);l.cloud_dispatch="DISPATCHED";Object.assign(p1(l),{state:"DONE",review:{by:"A09",executor:"CODEX_CLOUD",result:"PASS",evidence:"fixture",execution_id:"independent-fixture",cloud_task_id:"cloud-fixture",target_commit:p1(l).target_commit}});}],
 ["target commit required","TARGET_COMMIT",(t,l)=>v(l).target_commit=null],
 ["wrong independent review commit","INDEPENDENT_REVIEW",(t,l)=>{cloud(t);l.cloud_dispatch="DISPATCHED";Object.assign(p1(l),{state:"DONE",review:{by:"A09",executor:"CODEX_CLOUD",result:"PASS",evidence:"fixture",execution_id:"independent-fixture",cloud_task_id:"cloud-fixture",target_commit:"a".repeat(40)}});}],
 ["self-test mismatch","SELF_CHECK",(t,l)=>p1(l).self_check.head_commit="a".repeat(40)],
 ["active collision","PATH_COLLISION",(t,l)=>{p1(l).state="RUNNING";p1(l).handoff_ready=false;v(l).state="TODO";Object.assign(p2(l),{state:"RUNNING",depends_on:[],write_paths:["chatbot/app.py"],execution_id:"direct-fixture"});}]
 ];
}
function fixture(name){
 const t=JSON.parse(JSON.stringify(team)),l=JSON.parse(JSON.stringify(ledger));
 if(name!=="baseline"&&!name.startsWith("business checkpoint")){
   const p=l.tasks.find(x=>x.id==="B71-P05");
   Object.assign(p,{state:"READY",handoff_ready:false,evidence:[],write_paths:[],execution_id:null,cloud_task_id:null,review:null});
   delete p.target_commit;delete p.self_check;
   l.tasks.find(x=>x.id==="B71-V05").state="TODO";
 }
 if(name!=="baseline"&&!name.startsWith("admin checkpoint")&&!name.startsWith("business checkpoint")){
   const p=l.tasks.find(x=>x.id==="B71-P04");
   Object.assign(p,{state:"READY",handoff_ready:false,evidence:[],write_paths:[],execution_id:null,cloud_task_id:null,review:null});
   delete p.target_commit;delete p.self_check;
   for(const id of ["B71-V04","B71-P05"])l.tasks.find(x=>x.id===id).state="TODO";
 }
 if(name!=="baseline"&&!name.startsWith("owner checkpoint")&&!name.startsWith("admin checkpoint")&&!name.startsWith("business checkpoint")){
   const p=l.tasks.find(x=>x.id==="B71-P03");
   Object.assign(p,{state:"READY",handoff_ready:false,evidence:[],write_paths:[],execution_id:null,cloud_task_id:null,review:null});
   delete p.target_commit;delete p.self_check;
   for(const id of ["B71-V03","B71-P04"])l.tasks.find(x=>x.id===id).state="TODO";
 }
 if(name!=="baseline"&&!name.startsWith("customer checkpoint")&&!name.startsWith("owner checkpoint")&&!name.startsWith("admin checkpoint")&&!name.startsWith("business checkpoint")){
   const p=l.tasks.find(x=>x.id==="B71-P02");
   Object.assign(p,{state:"READY",handoff_ready:false,evidence:[],write_paths:[],execution_id:null,cloud_task_id:null,review:null});
   delete p.target_commit;delete p.self_check;
   for(const id of ["B71-V02","B71-P03"])l.tasks.find(x=>x.id===id).state="TODO";
 }
 return [t,l];
}
function allCases(){return [...cases(),
 ["customer checkpoint wrong commit","SELF_CHECK",(t,l)=>l.tasks.find(x=>x.id==="B71-P02").self_check.head_commit="a".repeat(40)],
 ["customer checkpoint cannot fake independent completion","INDEPENDENT_REVIEW",(t,l)=>l.tasks.find(x=>x.id==="B71-P02").state="DONE"],
 ["customer checkpoint protected original","PATH_SCOPE",(t,l)=>l.tasks.find(x=>x.id==="B71-P02").write_paths.push("docs/design/customer-screen-approved.webp")],
 ["owner checkpoint wrong commit","SELF_CHECK",(t,l)=>l.tasks.find(x=>x.id==="B71-P03").self_check.head_commit="a".repeat(40)],
 ["owner checkpoint cannot fake independent completion","INDEPENDENT_REVIEW",(t,l)=>l.tasks.find(x=>x.id==="B71-P03").state="DONE"],
 ["owner checkpoint protected original","PATH_SCOPE",(t,l)=>l.tasks.find(x=>x.id==="B71-P03").write_paths.push("docs/design/owner-screen-approved.webp")],
 ["admin checkpoint wrong commit","SELF_CHECK",(t,l)=>l.tasks.find(x=>x.id==="B71-P04").self_check.head_commit="a".repeat(40)],
 ["admin checkpoint cannot fake independent completion","INDEPENDENT_REVIEW",(t,l)=>l.tasks.find(x=>x.id==="B71-P04").state="DONE"],
 ["admin checkpoint protected original","PATH_SCOPE",(t,l)=>l.tasks.find(x=>x.id==="B71-P04").write_paths.push("docs/design/admin-screen-approved.webp")],
 ["business checkpoint wrong commit","SELF_CHECK",(t,l)=>l.tasks.find(x=>x.id==="B71-P05").self_check.head_commit="a".repeat(40)],
 ["business checkpoint cannot fake independent completion","INDEPENDENT_REVIEW",(t,l)=>l.tasks.find(x=>x.id==="B71-P05").state="DONE"],
 ["business checkpoint protected original","PATH_SCOPE",(t,l)=>l.tasks.find(x=>x.id==="B71-P05").write_paths.push("docs/design/customer-screen-approved.webp")]];}
for(const [name,code,mutate] of allCases())test(name,()=>{const [t,l]=fixture(name);mutate(t,l);const errors=validate(t,l);if(code)assert.ok(errors.some(x=>x.startsWith(code+":")),errors.join("\n"));else assert.deepEqual(errors,[]);});
