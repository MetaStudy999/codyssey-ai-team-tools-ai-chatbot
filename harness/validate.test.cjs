"use strict";
const test=require("node:test");const assert=require("node:assert/strict");const {validate}=require("./validate.cjs");const team=require("./team.json"),tasks=require("./tasks.json");
function cases(){
  const assign=(t,l,id="B71-P00")=>{l.cloud_dispatch="DISPATCHED";const r=t.roles.find(r=>r.id==="A01");r.execution="CLOUD_CONFIRMED";r.cloud_task_id="cloud-owner";const x=l.tasks.find(x=>x.id===id);x.state="RUNNING";x.cloud_task_id="cloud-work";};
  return [
    ["valid baseline",null,()=>{}],
    ["missing role","ROSTER",(t)=>{t.roles.pop()}],
    ["invalid engineering owner","ENGINEERING",(t)=>{t.engineering[0].owner="A08"}],
    ["changed environment","ENVIRONMENT",(t)=>{t.execution_environment="local"}],
    ["invalid preparation scope","SCOPE",(t,l)=>{l.scope="PRODUCT"}],
    ["cycle","CYCLE",(t,l)=>{l.tasks[0].depends_on=["B71-P02"]}],
    ["unfinished prerequisite","PREREQUISITE",(t,l)=>{l.tasks[1].state="READY"}],
    ["protected design","PATH_SCOPE",(t,l)=>{l.tasks[0].write_paths=["docs/design/customer-screen-approved.webp"]}],
    ["path traversal","PATH_SCOPE",(t,l)=>{l.tasks[0].write_paths=["harness/../AGENTS.md"]}],
    ["unconfirmed Cloud dispatch","CLOUD_ID",(t,l)=>{l.tasks[0].state="RUNNING"}],
    ["missing evidence","EVIDENCE",(t,l)=>{l.tasks[0].state="BLOCKED"}],
    ["same executor review","INDEPENDENT_REVIEW",(t,l)=>{assign(t,l);const a=t.roles.find(r=>r.id==="A09");a.execution="CLOUD_CONFIRMED";a.cloud_task_id="review-role";Object.assign(l.tasks[0],{state:"DONE",evidence:["record"],review:{by:"A09",result:"PASS",evidence:"record",execution_id:"cloud-work"}})}],
    ["parent-child collision","PATH_COLLISION",(t,l)=>{assign(t,l);l.tasks[0].write_paths=["harness/records"];l.tasks[1].depends_on=[];assign(t,l,"B71-P01");l.tasks[1].cloud_task_id="cloud-other";l.tasks[1].write_paths=["harness/records/a.md"]}],
    ["valid independent paths",null,(t,l)=>{assign(t,l);l.tasks[0].write_paths=["harness/records/a.md"];l.tasks[1].depends_on=[];assign(t,l,"B71-P01");l.tasks[1].cloud_task_id="cloud-other";l.tasks[1].write_paths=["harness/records/b.md"]}]
  ];
}
for(const [name,code,mutate] of cases())test(name,()=>{const t=JSON.parse(JSON.stringify(team)),l=JSON.parse(JSON.stringify(tasks));mutate(t,l);const errors=validate(t,l);if(code)assert.ok(errors.some(x=>x.startsWith(code+":")),errors.join("\n"));else assert.deepEqual(errors,[]);});
