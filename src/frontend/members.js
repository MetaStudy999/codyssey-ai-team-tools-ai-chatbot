// Membership application and role-based approval/administration screens.
'use strict';
let memberOptions=null, memberPageAfter=null;
let memberApprovalTimer=null, memberApprovalGeneration=0;
const memberApprovalInterval=10000;
const memberRoles={customer:'고객',store_owner:'점주',system_admin:'시스템 관리자',super_admin:'최고관리자'};
const memberStates={pending:'승인 대기',approved:'승인 완료',rejected:'가입 반려',suspended:'이용 정지'};
const memberApprovers={customer:'선택한 매장의 점주',store_owner:'시스템 관리자',system_admin:'최고관리자'};
const memberTime=new Intl.DateTimeFormat('ko-KR',{dateStyle:'short',timeStyle:'short',timeZone:'Asia/Seoul'});
const memberMode=()=>Boolean(memberOptions?.enabled||currentProfile?.membership_enabled);
function applyRoleTheme(role){if(memberMode())document.body.dataset.role=role;}
function memberElement(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function memberAction(label,action){const b=memberElement('button',label);b.type='button';b.addEventListener('click',()=>perform(action));return b;}
function memberField(form,label,id,tag='input'){
  const l=memberElement('label',label);l.htmlFor=id;const e=memberElement(tag);e.id=id;form.append(l,e);return e;
}
document.querySelector('#app-shell').insertAdjacentHTML('beforeend',`
<section id="membership-pending" class="member-card" hidden aria-labelledby="member-pending-title"><h2 id="member-pending-title" tabindex="-1">가입 승인 상태</h2><p id="member-pending-status"></p><p id="member-pending-approver"></p><p id="member-approval-watch" aria-live="polite" hidden></p><ul id="member-pending-history"></ul><button id="member-status-refresh" type="button">승인 상태 새로고침</button><button id="member-pending-logout" type="button">로그아웃</button></section>
<section id="super-dashboard" class="membership-layout" hidden aria-labelledby="super-title"><aside class="sidebar"><div class="side-brand"><strong>Codyssey AI</strong></div><p>최고관리자 운영센터</p><nav class="side-nav" aria-label="최고관리자 메뉴"><button type="button" id="super-members">회원 관리 및 가입 승인</button><button type="button" id="super-profile">내 정보 수정</button><button type="button" id="super-logout">로그아웃</button></nav></aside><div class="member-main"><h2 id="super-title" tabindex="-1">최고관리자 운영센터</h2><section class="member-card"><h3>시스템 관리자 가입을 승인하세요</h3><p>고객은 점주, 점주는 시스템 관리자, 시스템 관리자는 최고관리자가 승인합니다. 가입 승인과 실제 AI 사용 승인은 별도입니다.</p><button id="super-review" type="button">가입 신청 확인</button></section><section class="member-card"><h3>현재 계정</h3><p id="super-account"></p><p>기존 AI 모드와 호출 한도를 유지합니다.</p></section></div></section>
<section id="member-management-panel" class="member-main" hidden aria-labelledby="member-manager-title"><h2 id="member-manager-title" tabindex="-1">회원 관리 및 가입 승인</h2><p id="member-manager-scope"></p><p>이 화면의 가입 승인과 실제 AI 사용 승인은 서로 다릅니다.</p><form id="member-search" class="member-filters"><label for="member-query">아이디·표시 이름 검색</label><input id="member-query" maxlength="64"><label for="member-role-filter">회원 유형</label><select id="member-role-filter"><option value="">전체 유형</option><option value="customer">고객</option><option value="store_owner">점주</option><option value="system_admin">시스템 관리자</option><option value="super_admin">최고관리자</option></select><label for="member-status-filter">가입 상태</label><select id="member-status-filter"><option value="">전체 상태</option><option value="pending">승인 대기</option><option value="approved">승인 완료</option><option value="rejected">가입 반려</option><option value="suspended">이용 정지</option></select><button type="submit">회원 목록 새로고침</button></form><ul id="membership-list" class="member-list"></ul><button id="member-more" type="button" hidden>회원 더 보기</button><button id="member-back" type="button">내 업무 화면으로</button></section>
<section id="member-profile-panel" class="member-main" hidden aria-labelledby="member-profile-title"><h2 id="member-profile-title" tabindex="-1">내 회원정보 수정</h2><div id="member-profile-forms"></div><button id="member-profile-back" type="button">내 업무 화면으로</button></section>`);

function memberStopApprovalWatch(){
  memberApprovalGeneration++;
  clearTimeout(memberApprovalTimer);memberApprovalTimer=null;
  byId('member-approval-watch').hidden=true;
}
function memberStartApprovalWatch(profile){
  if(profile.membership_status!=='pending')return;
  const generation=memberApprovalGeneration,uid=profile.user_id;
  const notice=byId('member-approval-watch');
  const active=()=>generation===memberApprovalGeneration&&Boolean(token)&&currentProfile?.user_id===uid&&currentProfile?.membership_status==='pending'&&!byId('membership-pending').hidden;
  const message='이 화면에서 10초마다 승인 상태를 자동 확인합니다.';
  notice.textContent=message;notice.hidden=false;
  const schedule=()=>{if(active())memberApprovalTimer=setTimeout(check,memberApprovalInterval);};
  async function check(){
    memberApprovalTimer=null;
    if(!active())return;
    if(busy||document.visibilityState!=='visible'){schedule();return;}
    try{
      // Passive read: no activity header or session clock mutation. One request at a time.
      const info=await request('/api/me/membership',undefined,true,'GET',true);
      if(!active()||busy)return;
      if(info.user_id!==uid)throw new Error('MEMBERSHIP_ID_MISMATCH');
      if(info.status==='pending'){if(notice.textContent!==message)notice.textContent=message;return;}
      // The server remains authoritative. Re-read the profile via the existing manual path.
      await perform(async()=>{
        if(!active())return;
        const transition={generation:sessionGeneration};
        memberAutoTransition=transition;
        try{
          await memberGoHome();
          assertSessionGeneration(transition.generation);
          status('가입 상태가 변경되었습니다: '+(memberStates[currentProfile?.membership_status]||'확인 완료'));
        }catch(error){
          // A reset in another tab cancels every subsequent response and screen update.
          if(transition.generation!==sessionGeneration||!token||error.message==='SESSION_CHANGED')return;
          if(error.message==='AUTH_REQUIRED')showError(error);
          else workspaceFailure(error);
        }finally{
          if(memberAutoTransition===transition)memberAutoTransition=null;
        }
      });
    }catch(error){
      if(!active()||busy)return;
      if(error.message==='AUTH_REQUIRED')await perform(async()=>{throw error;});
      else notice.textContent='승인 상태를 확인하지 못했습니다. 다시 자동 확인하거나 새로고침할 수 있습니다.';
    }finally{schedule();}
  }
  schedule();
}
function hideMemberWorkspaces(){
  memberStopApprovalWatch();
  if(typeof hideApiCatalog==='function')hideApiCatalog();
  for(const id of ['chat','owner-dashboard','system-dashboard','super-dashboard','membership-pending','member-management-panel','member-profile-panel'])byId(id).hidden=true;
}
function clearMemberViews(){
  memberStopApprovalWatch();
  for(const id of ['membership-pending','super-dashboard','member-management-panel','member-profile-panel'])byId(id).hidden=true;
  for(const id of ['membership-list','member-pending-history','member-profile-forms'])byId(id).replaceChildren();
  byId('member-search').reset();memberPageAfter=null;
  delete document.body.dataset.role;
}
async function openMemberHome(profile){
  const generation=sessionGeneration;
  assertSessionGeneration(generation);
  hideMemberWorkspaces();applyRoleTheme(profile.role);
  if(profile.membership_status!=='approved'){
    const info=await request('/api/me/membership',undefined,true);
    assertSessionGeneration(generation);
    byId('member-pending-status').textContent=memberRoles[info.role]+' · '+memberStates[info.status];
    byId('member-pending-approver').textContent='승인 담당: '+(memberApprovers[info.role]||'운영자');
    byId('member-pending-history').replaceChildren();
    for(const r of info.requests){const li=memberElement('li',memberRoles[r.requested_role]+' · '+memberStates[r.state]+(r.decision_reason?' · 사유: '+r.decision_reason:''));byId('member-pending-history').append(li);}
    byId('membership-pending').hidden=false;byId('member-pending-title').focus();memberStartApprovalWatch(profile);return;
  }
  if(profile.role==='super_admin'){
    byId('super-account').textContent=(profile.display_name||profile.name)+' · 최고관리자';
    byId('super-dashboard').hidden=false;byId('super-title').focus();
  }else if(profile.role==='system_admin')await openSystemView(profile);
  else if(profile.role==='store_owner')await openOwnerView(profile);
  else await openCustomerView();
}
async function memberGoHome(){const generation=sessionGeneration;const p=await loadProfile();assertSessionGeneration(generation);await openMemberHome(p);assertSessionGeneration(generation);if(typeof openRequestedApiCatalog==='function')await openRequestedApiCatalog(p);assertSessionGeneration(generation);}
async function memberLogout(){await request('/api/auth/logout',{},true);reset();status('로그아웃했습니다.');}
for(const id of ['member-pending-logout','super-logout'])byId(id).addEventListener('click',()=>perform(memberLogout));
for(const id of ['member-back','member-profile-back'])byId(id).addEventListener('click',()=>perform(memberGoHome));
byId('member-status-refresh').addEventListener('click',()=>perform(async()=>{byId('member-pending-history').replaceChildren();await memberGoHome();status('가입 상태를 확인했습니다.');}));
for(const id of ['super-members','super-review'])byId(id).addEventListener('click',()=>perform(openMemberManagement));
byId('super-profile').addEventListener('click',()=>perform(openMemberProfile));

function signupRoleChanged(){
  if(!memberOptions?.enabled)return;
  const role=byId('signup-role').value;applyRoleTheme(role);
  byId('signup-title').textContent=memberRoles[role]+' 회원가입 신청';
  byId('signup-approver').textContent='승인 담당: '+memberApprovers[role]+'. 승인 전에는 업무 화면을 이용할 수 없습니다.';
  for(const [key,id] of [['customer','signup-store-fields'],['store_owner','signup-owner-fields'],['system_admin','signup-system-fields']]){
    byId(id).hidden=role!==key;for(const input of byId(id).querySelectorAll('input,select,textarea'))input.disabled=role!==key;
  }
  byId('signup-store').required=role==='customer';byId('signup-store-name').required=role==='store_owner';byId('signup-reason').required=role==='system_admin';
}
function configureMembershipSignup(){
  if(memberOptions===null){status('가입 정보를 확인하는 중입니다. 잠시 후 다시 시도하세요.');return false;}
  byId('signup-types').hidden=!memberOptions.enabled;signupRoleChanged();return true;
}
function membershipSignupPayload(){
  if(!memberOptions?.enabled)return {};
  const role=byId('signup-role').value;
  return {role,...(role==='customer'?{store_id:Number(byId('signup-store').value)}:role==='store_owner'?{store_name:byId('signup-store-name').value,description:byId('signup-store-description').value}:{reason:byId('signup-reason').value})};
}
byId('signup-role').addEventListener('change',signupRoleChanged);
let signupNext=null;
async function loadSignupOptions(after=0){
  const data=await request('/api/auth/registration-options?after='+after);
  memberOptions=data;if(!data.enabled)return;
  document.body.dataset.membership='enabled';
  if(!after)byId('signup-store').replaceChildren(new Option('매장을 선택하세요',''));
  for(const s of data.stores)byId('signup-store').append(new Option(s.name,String(s.store_id)));
  signupNext=data.next_after;byId('signup-stores-more').hidden=signupNext===null;
}
byId('signup-stores-more').addEventListener('click',()=>perform(()=>loadSignupOptions(signupNext)));

async function openMemberManagement(){
  if(!currentProfile?.membership_enabled)return;
  hideMemberWorkspaces();applyRoleTheme(currentProfile.role);
  byId('member-management-panel').hidden=false;
  byId('member-manager-scope').textContent={store_owner:'자기 매장의 고객만 승인·관리합니다.',system_admin:'점주의 가입 및 유형 변경 신청을 승인·관리합니다.',super_admin:'시스템 관리자 가입을 승인하고 전체 회원 현황을 확인합니다.'}[currentProfile.role];
  await loadMemberList();byId('member-manager-title').focus();
}
async function loadMemberList(after=0){
  const query=new URLSearchParams({after:String(after),q:byId('member-query').value,role:byId('member-role-filter').value,status:byId('member-status-filter').value});
  const data=await request('/api/members?'+query,undefined,true);
  const list=byId('membership-list');if(!after)list.replaceChildren();
  for(const m of data.members){
    const li=memberElement('li',undefined,'member-card');li.dataset.memberId=String(m.user_id);
    li.append(memberElement('h3',m.name+' (#'+m.user_id+')'),memberElement('p',memberRoles[m.role]+' · '+memberStates[m.status]+(m.store_id?' · 매장 #'+m.store_id:'')),memberElement('p','표시 이름: '+m.display_name),memberElement('small','실제 AI 사용: '+(m.live_allowed?'별도 승인됨':'미승인')));
    for(const r of m.requests){
      li.append(memberElement('p',memberRoles[r.requested_role]+' 신청 · '+memberStates[r.state]+' · '+memberTime.format(new Date(r.created_at))+(r.reason?' · '+r.reason:'')+(r.decision_reason?' · 처리 사유: '+r.decision_reason:'')));
    }
    const pendingRequest=m.requests.find(r=>r.state==='pending');
    const reason=memberField(li,'처리 사유 (#'+m.user_id+')','member-reason-'+m.user_id,'textarea');reason.maxLength=500;
    if(pendingRequest&&m.can_decide){
      const decide=async action=>{await request('/api/member-requests/'+pendingRequest.id+'/decision',{action,reason:reason.value},true);await loadMemberList();status('가입 신청을 처리했습니다.');};
      li.append(memberAction('가입 승인',()=>decide('approve')),memberAction('가입 반려',()=>decide('reject')));
    }
    if(m.can_manage&&['approved','suspended'].includes(m.status)){
      const form=memberElement('form',undefined,'member-edit');
      const name=memberField(form,'표시 이름 (#'+m.user_id+')','member-name-'+m.user_id);name.value=m.display_name;name.required=true;name.maxLength=64;
      const state=memberField(form,'이용 상태 (#'+m.user_id+')','member-state-'+m.user_id,'select');state.append(new Option('승인 완료','approved'),new Option('이용 정지','suspended'));state.value=m.status;
      const save=memberElement('button','회원 정보 저장');save.type='submit';form.append(save);
      form.addEventListener('submit',e=>{e.preventDefault();perform(async()=>{status('회원 정보를 저장하는 중입니다.');await request('/api/members/'+m.user_id,{display_name:name.value,status:state.value,revision:m.revision,reason:reason.value},true,'PATCH');await loadMemberList();status('회원 정보를 수정했습니다.');});});li.append(form);
    }
    if(m.can_manage||m.user_id===currentProfile.user_id)li.append(memberAction('변경 이력',async()=>{
      const data=await request('/api/members/'+m.user_id+'/audit',undefined,true);const events=memberElement('ul');
      for(const e of data.events){const before=JSON.parse(e.previous),afterState=JSON.parse(e.current);events.append(memberElement('li',memberTime.format(new Date(e.created_at))+' · '+memberRoles[before.role]+'/'+memberStates[before.status]+' → '+memberRoles[afterState.role]+'/'+memberStates[afterState.status]+' · '+(e.reason||'정보 수정')));}
      if(!data.events.length)events.append(memberElement('li','기록된 변경 이력이 없습니다.'));li.querySelector('.member-audit')?.remove();events.className='member-audit';li.append(events);
    }));
    list.append(li);
  }
  if(!list.children.length)list.append(memberElement('li','표시할 회원이 없습니다.','member-card'));
  memberPageAfter=data.next_after;byId('member-more').hidden=memberPageAfter===null;
}
byId('member-search').addEventListener('submit',e=>{e.preventDefault();perform(()=>loadMemberList());});
byId('member-more').addEventListener('click',()=>perform(()=>loadMemberList(memberPageAfter)));

async function openMemberProfile(){
  hideMemberWorkspaces();applyRoleTheme(currentProfile.role);byId('member-profile-panel').hidden=false;
  const info=await request('/api/me/membership',undefined,true),container=byId('member-profile-forms');container.replaceChildren();
  const form=memberElement('form',undefined,'member-card');
  const name=memberField(form,'내 표시 이름','member-self-name');name.value=info.display_name;name.required=true;name.maxLength=64;
  const save=memberElement('button','내 정보 저장');save.type='submit';form.append(save);
  form.addEventListener('submit',e=>{e.preventDefault();perform(async()=>{await request('/api/me/member-profile',{display_name:name.value},true,'PUT');await loadProfile();status('내 정보를 저장했습니다.');});});container.append(form);
  if(info.role!=='super_admin'){
    const change=memberElement('form',undefined,'member-card');change.append(memberElement('h3','회원 유형 변경 신청'),memberElement('p','상위 승인자가 승인하기 전까지 현재 유형을 유지합니다. 매장이 배정된 점주는 소유권 정리가 먼저 필요합니다.'));
    const role=memberField(change,'신청 유형','member-new-role','select');for(const key of ['customer','store_owner','system_admin'])if(key!==info.role||key==='customer')role.append(new Option(key===info.role?'고객 · 가입 매장 변경':memberRoles[key],key));
    const sid=memberField(change,'고객으로 변경할 경우 가입 매장 ID','member-new-store');sid.type='number';sid.min='1';sid.max='9223372036854775807';
    const storeName=memberField(change,'점주로 변경할 경우 새 매장 이름','member-new-store-name');storeName.maxLength=100;
    const reason=memberField(change,'유형 변경 신청 사유','member-new-reason','textarea');reason.maxLength=500;reason.required=true;
    const submit=memberElement('button','유형 변경 신청');submit.type='submit';change.append(submit);
    change.addEventListener('submit',e=>{e.preventDefault();perform(async()=>{const body={role:role.value,reason:reason.value,...(role.value==='customer'?{store_id:Number(sid.value)}:role.value==='store_owner'?{store_name:storeName.value}:{})};await request('/api/me/role-request',body,true);status('회원 유형 변경을 신청했습니다. 상위 승인자의 승인을 기다리세요.');});});container.append(change);
  }
  for(const r of info.requests)container.append(memberElement('p',memberRoles[r.requested_role]+' 신청 · '+memberStates[r.state]+(r.decision_reason?' · '+r.decision_reason:'')));
  byId('member-profile-title').focus();
}

async function initializeMembershipUI(){
  // Keep the existing keyboard tab order while options load; the click handler
  // already prevents opening an incomplete form until memberOptions is ready.
  await loadSignupOptions();
  if(!memberOptions.enabled)return;
  const entries=memberElement('div',undefined,'signup-entries');
  // Entry buttons open a form synchronously; do not hold the global busy lock.
  for(const role of ['customer','store_owner','system_admin']){const b=memberElement('button',memberRoles[role]+' 회원가입');b.type='button';b.addEventListener('click',()=>{byId('signup-role').value=role;byId('register').click();});entries.append(b);}
  byId('register').hidden=true;byId('auth').append(entries);
  for(const selector of ['#owner-sidebar .side-nav','.owner-bottom-nav']){const nav=document.querySelector(selector);nav.append(memberAction('회원 관리',openMemberManagement));}
  for(const selector of ['#chat .workspace-header','.owner-header','.system-header'])document.querySelector(selector).append(memberAction('내 정보 수정',openMemberProfile));
  const ai=memberAction('실제 AI 사용 승인',()=>selectSystemPanel('users',true,true));ai.dataset.workspaceRoute='system/ai-access';document.querySelector('#system-sidebar .side-nav').append(ai);
  document.querySelector('#admin h3').textContent='실제 AI 사용 승인';
  if(currentProfile&&typeof workspaceMount==='function')workspaceMount(currentProfile);
}
initializeMembershipUI().catch(()=>{const retry=memberAction('가입 정보 다시 불러오기',async()=>{await initializeMembershipUI();retry.remove();});byId('auth').append(retry);status('가입 정보를 불러오지 못했습니다. 로그인은 계속 이용할 수 있습니다.');});
