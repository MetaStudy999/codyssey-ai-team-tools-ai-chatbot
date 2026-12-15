// Shared navigation, cookie session lifecycle and browser restoration.
'use strict';
// No password or session credential is stored in browser storage. Cookie is HttpOnly.
let workspaceInfo=null,workspaceUserActivity=0,workspaceRenewing=false,workspaceAccessRefreshing=false,workspaceClockOffset=0,workspaceValidating=false,workspaceValidationFailed=false;
let workspaceRestoring=false,workspaceCurrentRoute='',workspaceRouteGeneration=0,workspacePendingRoute='home';
const workspaceSidebarHomes=new Map(),workspaceMovedProfiles=new Map();
const workspaceRoleNames={customer:'고객',store_owner:'점주',system_admin:'시스템 관리자',super_admin:'최고관리자'};
const workspaceChannel=typeof BroadcastChannel==='function'?new BroadcastChannel('b71-session-events'):null;
byId('app-shell').insertAdjacentHTML('afterbegin',`
 <header id="workspace-header" class="workspace-common-header" hidden><button id="workspace-toggle" type="button" aria-controls="workspace-navigation" aria-expanded="false">메뉴 열기</button><strong>Codyssey AI</strong><span id="workspace-account"></span><button id="workspace-logout" type="button">계정 로그아웃</button></header>
 <div id="workspace-navigation" hidden></div>
 <div id="workspace-menu-parking" hidden><aside id="workspace-pending-sidebar" class="sidebar"><strong>가입 상태 메뉴</strong><nav class="side-nav"><button id="workspace-pending-home" type="button">가입 승인 상태</button></nav></aside></div>
 <section id="workspace-session-warning" role="region" aria-label="로그인 만료 안내" hidden><p id="workspace-session-message"></p><button id="workspace-extend" type="button">로그인 유지</button></section>
 <section id="workspace-error" hidden><h2>화면을 불러오지 못했습니다.</h2><p>로그인 상태는 유지 중입니다. 연결 상태를 확인하고 다시 시도하세요.</p><button id="workspace-retry" type="button">업무 화면 다시 불러오기</button></section>`);
const workspaceSizeObserver=new ResizeObserver(()=>{
  const messages=byId('messages'),follow=messages.scrollHeight-messages.clientHeight-messages.scrollTop<3;
  const height=byId('workspace-header').getBoundingClientRect().height+byId('workspace-session-warning').getBoundingClientRect().height+Math.max(0,byId('status').getBoundingClientRect().height-36);
  document.documentElement.style.setProperty('--workspace-extra-height',height+'px');
  if(follow)messages.scrollTop=messages.scrollHeight;
});
for(const id of ['workspace-header','workspace-session-warning','status'])workspaceSizeObserver.observe(byId(id));

function workspaceNow(){return Date.now()/1000-workspaceClockOffset;}
// Replace client session metadata from the authoritative server response.
function workspaceSession(info){
  workspaceInfo=info;
  workspaceValidationFailed=false;
  if(Number.isFinite(info.server_now))workspaceClockOffset=Date.now()/1000-info.server_now;
  workspaceUserActivity=0;
  workspaceWarning();
}
// CSRF applies to writes; a background read does not imply user activity.
function workspaceRequestHeaders(authenticated,method){
  const headers={};
  if(token==='cookie'&&workspaceInfo){
    if(!['GET','HEAD','OPTIONS'].includes(method))headers['X-B71-CSRF']=workspaceInfo.csrf_token;
    if(authenticated&&workspaceUserActivity){headers['X-B71-Activity']='1';workspaceUserActivity=0;}
  }
  return headers;
}
function workspaceResponse(response,path){
  if(workspaceInfo&&response.ok){
    const server=response.headers.get('X-B71-Server-Time');if(server)workspaceClockOffset=Date.now()/1000-Number(server);
    const idle=response.headers.get('X-B71-Idle-Expires'),absolute=response.headers.get('X-B71-Absolute-Expires');
    const previous=workspaceInfo.idle_expires_at;
    if(idle&&Number(absolute)===workspaceInfo.absolute_expires_at)workspaceInfo.idle_expires_at=Math.max(previous,Number(idle));
    if(workspaceInfo.idle_expires_at!==previous){workspaceValidationFailed=false;workspaceChannel?.postMessage({type:'renewed',idle:workspaceInfo.idle_expires_at,absolute:workspaceInfo.absolute_expires_at});}
    workspaceWarning();
  }
  if(path==='/api/auth/logout'&&response.ok){workspaceInfo=null;history.replaceState(null,'',location.pathname+location.search);workspaceChannel?.postMessage('logout');}
}
function workspaceWarning(){
  if(!workspaceInfo||token!=='cookie'){
    byId('workspace-session-warning').hidden=true;
    return;
  }
  const seconds=Math.min(workspaceInfo.idle_expires_at,workspaceInfo.absolute_expires_at)-workspaceNow();
  if(seconds<=0){
    byId('workspace-session-warning').hidden=false;
    byId('workspace-extend').hidden=true;
    byId('workspace-session-message').textContent='서버에서 로그인 유지 상태를 확인합니다.';
    if(!workspaceValidationFailed)void workspaceValidate();
    return;
  }
  byId('workspace-session-warning').hidden=seconds>300;
  const absolute=workspaceInfo.absolute_expires_at-workspaceNow();
  byId('workspace-session-message').textContent='약 '+Math.max(1,Math.ceil(seconds/60))+'분 후 로그인이 만료됩니다.'+(absolute<=300?' 최대 유지 시간에 도달하면 다시 로그인해야 합니다.':' 계속 사용하려면 로그인 유지를 선택하세요.');
  byId('workspace-extend').hidden=absolute<=300;
}
async function workspaceRenew(){
  if(token!=='cookie'||!workspaceInfo||workspaceRenewing||busy)return;
  workspaceRenewing=true;
  try{workspaceInfo=await request('/api/auth/session',{},true);workspaceWarning();}
  catch(e){if(e.message==='AUTH_REQUIRED')showError(e);else status('로그인 유지 확인에 실패했습니다. 연결 후 다시 시도하세요.');}
  finally{workspaceRenewing=false;}
}
async function workspaceValidate(){
  if(workspaceValidating||busy||token!=='cookie')return;workspaceValidating=true;
  try{const info=await request('/api/auth/session');if(token==='cookie'){if(workspaceInfo?.absolute_expires_at===info.absolute_expires_at)info.idle_expires_at=Math.max(info.idle_expires_at,workspaceInfo.idle_expires_at);workspaceSession(info);}}
  catch(error){if(error.message==='AUTH_REQUIRED'){reset();status('로그인 유지 시간이 만료됐거나 종료됐습니다. 다시 로그인하면 이전 화면으로 돌아갑니다.');}else{workspaceValidationFailed=true;status('연결 상태 때문에 로그인 유지 여부를 확인하지 못했습니다. 연결 후 다시 확인하세요.');}}
  finally{workspaceValidating=false;}
}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&token==='cookie'){workspaceValidationFailed=false;void workspaceValidate();}});
function workspaceActivity(event){
  if(!event.isTrusted||token!=='cookie')return;
  const now=Date.now();workspaceUserActivity=now;
  if(workspaceInfo&&workspaceInfo.idle_expires_at-workspaceNow()<workspaceInfo.idle_seconds-60)void workspaceRenew();
}
for(const name of ['pointerdown','keydown','input','wheel'])document.addEventListener(name,workspaceActivity,{capture:true,passive:true});
setInterval(workspaceWarning,10000);
byId('workspace-extend').addEventListener('click',()=>{workspaceUserActivity=Date.now();void workspaceRenew();});
byId('workspace-logout').addEventListener('click',()=>perform(async()=>{await request('/api/auth/logout',{},true);reset();status('로그아웃했습니다.');}));
workspaceChannel?.addEventListener('message',event=>{
  if(event.data==='logout'&&token==='cookie'){history.replaceState(null,'',location.pathname+location.search);reset();status('다른 탭에서 로그아웃했습니다.');}
  if(event.data==='login'){reset();void workspaceRestore();}
  if(event.data?.type==='renewed'&&workspaceInfo&&token==='cookie'&&event.data.absolute===workspaceInfo.absolute_expires_at&&event.data.idle>workspaceInfo.idle_expires_at){workspaceInfo.idle_expires_at=event.data.idle;workspaceValidationFailed=false;workspaceWarning();}
});
window.addEventListener('pageshow',event=>{if(event.persisted)void workspaceRestore(true);});

function workspaceSetNavigation(open){
  const side=byId('workspace-navigation').querySelector('.sidebar');side?.classList.toggle('mobile-open',open);
  byId('workspace-toggle').setAttribute('aria-expanded',String(open));byId('workspace-toggle').textContent=open?'메뉴 닫기':'메뉴 열기';
  const toggle=byId({sidebar:'nav-toggle','owner-sidebar':'owner-nav-toggle','system-sidebar':'system-nav-toggle'}[side?.id]);
  if(toggle)toggle.setAttribute('aria-expanded',String(open));
}
byId('workspace-toggle').addEventListener('click',()=>workspaceSetNavigation(byId('workspace-toggle').getAttribute('aria-expanded')!=='true'));
byId('workspace-pending-home').addEventListener('click',()=>perform(()=>workspaceNavigate('home')));
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&byId('workspace-toggle').getAttribute('aria-expanded')==='true'){workspaceSetNavigation(false);byId('workspace-toggle').focus();}});

function workspaceReset(){
  workspaceInfo=null;workspaceUserActivity=0;workspaceValidationFailed=false;workspaceCurrentRoute='';workspaceRouteGeneration++;
  for(const [side,home] of workspaceSidebarHomes){if(side.parentNode!==home)home.prepend(side);side.classList.remove('mobile-open');}
  for(const [button,home] of workspaceMovedProfiles){home.append(button);}
  document.querySelectorAll('[data-workspace-extra]').forEach(e=>e.remove());
  document.body.classList.remove('workspace-ready','workspace-no-nav');
  for(const id of ['workspace-header','workspace-navigation','workspace-session-warning','workspace-error'])byId(id).hidden=true;
}
function workspaceMount(profile){
  if(!profile)return;
  const role=profile.role;
  if(profile.membership_enabled)applyRoleTheme(role);
  document.body.classList.add('workspace-ready');byId('workspace-header').hidden=false;byId('workspace-error').hidden=true;
  byId('workspace-account').textContent=(profile.display_name||profile.name)+' · '+(workspaceRoleNames[role]||'회원');
  let side=profile.membership_enabled&&profile.membership_status!=='approved'?byId('workspace-pending-sidebar'):
    role==='super_admin'?document.querySelector('#super-dashboard .sidebar')||[...workspaceSidebarHomes.keys()].find(s=>s.dataset.workspaceRole==='super_admin'):
    byId({customer:'sidebar',store_owner:'owner-sidebar',system_admin:'system-sidebar'}[role]);
  for(const [other,home] of workspaceSidebarHomes)if(other!==side&&other.parentNode!==home)home.prepend(other);
  document.body.classList.toggle('workspace-no-nav',!side);byId('workspace-navigation').hidden=!side;
  if(!side)return;
  if(!workspaceSidebarHomes.has(side))workspaceSidebarHomes.set(side,side.parentNode);
  side.dataset.workspaceRole=role;byId('workspace-navigation').append(side);
  if(profile.membership_enabled){
    let extra=side.querySelector('[data-workspace-extra]');
    if(!extra){extra=document.createElement('nav');extra.className='workspace-extra';extra.dataset.workspaceExtra='true';extra.setAttribute('aria-label','공통 계정 메뉴');
    const home=document.createElement('button');home.type='button';home.textContent='내 업무 홈';home.dataset.workspaceRoute='home';home.addEventListener('click',()=>perform(()=>workspaceNavigate('home')));extra.append(home);
    side.append(extra);}
    const headerSelector={customer:'#chat .workspace-header',store_owner:'.owner-header',system_admin:'.system-header'}[role];
    const profileButton=role==='super_admin'?byId('super-profile'):[...document.querySelectorAll(headerSelector+' button')].find(b=>b.textContent==='내 정보 수정')||[...workspaceMovedProfiles].find(([button,home])=>home.matches(headerSelector))?.[0];
    if(profileButton){if(!workspaceMovedProfiles.has(profileButton))workspaceMovedProfiles.set(profileButton,profileButton.parentNode);extra.append(profileButton);}
  }
}
function workspaceNoteRoute(route){
  if(workspaceRestoring){workspacePendingRoute=route;return;}
  workspaceCurrentRoute=route;
  if(location.hash!=='#'+route)history.pushState(null,'',location.pathname+location.search+'#'+route);
  workspaceSetNavigation(false);
  document.querySelectorAll('#workspace-navigation button').forEach(b=>b.removeAttribute('aria-current'));
  const selector=route==='api-catalog'?'[data-api-menu]':route==='members'?'#super-members':route==='profile'?'#super-profile':route==='system/ai-access'?'[data-workspace-route="system/ai-access"]':
    route.startsWith('owner/')?'[data-owner-view="'+route.slice(6)+'"]':route.startsWith('system/')?'[data-system-view="'+route.slice(7)+'"]':
    route.startsWith('customer/')?'[data-view="'+route.slice(9)+'"]':'[data-workspace-route="home"]';
  const selected=byId('workspace-navigation').querySelector(selector)||[...byId('workspace-navigation').querySelectorAll('button')].find(b=>route==='profile'?b.textContent==='내 정보 수정':route==='members'?(b.textContent==='회원 관리'||b.dataset.systemView==='users'):false);
  selected?.setAttribute('aria-current','page');
}
async function workspaceNavigate(route){
  if(!token||!currentProfile)return;
  const previous=workspaceRestoring;workspaceRestoring=true;workspacePendingRoute='home';
  try{
  const p=currentProfile,role=p.role;
  const allowed=new Set(['home','members','profile','api-catalog','system/ai-access',...Object.keys(ownerNotices).concat(['home','store']).map(x=>'owner/'+x),...Object.keys(systemPanels).map(x=>'system/'+x),...['home','bot','menu','calendar','bag','faq','store','account'].map(x=>'customer/'+x)]);
  if(!allowed.has(route))route='home';
  if(location.hash!=='#'+route)history.pushState(null,'',location.pathname+location.search+'#'+route);
  if(route==='api-catalog'&&apiAllowed(p)){await openApiCatalog();workspaceNoteRoute(route);return;}
  if(route==='members'&&p.membership_enabled&&p.membership_status==='approved'&&role!=='customer'){await openMemberManagement();return;}
  if(route==='profile'&&p.membership_enabled){await openMemberProfile();return;}
  if(route.startsWith('owner/')&&role==='store_owner'&&(!p.membership_enabled||p.membership_status==='approved')){
    if(byId('owner-dashboard').hidden||!ownerStore){hideMemberWorkspaces();await openOwnerView(p);}
    return await selectOwnerPanel(route.slice(6));
  }
  if(route.startsWith('system/')&&role==='system_admin'&&(!p.membership_enabled||p.membership_status==='approved')){
    if(byId('system-dashboard').hidden||!systemOverview){hideMemberWorkspaces();await openSystemView(p);}
    return route==='system/ai-access'?await selectSystemPanel('users',true,true):await selectSystemPanel(route.slice(7));
  }
  if(route.startsWith('customer/')&&['customer','store_owner','system_admin'].includes(role)&&(!p.membership_enabled||p.membership_status==='approved')){
    if(byId('chat').hidden){hideMemberWorkspaces();await openCustomerView();}
    return await showView(route.slice(9));
  }
  if(p.membership_enabled)await openMemberHome(p);
  else if(role==='system_admin')await openSystemView(p);else if(role==='store_owner')await openOwnerView(p);else await openCustomerView();
  if(!p.membership_enabled||p.membership_status==='approved'){
    if(route!=='home')status('이 화면을 이용할 권한이 없어 내 업무 홈으로 이동했습니다.');
  }
  }finally{workspaceRestoring=previous;if(!previous)workspaceNoteRoute(workspacePendingRoute);}
}
async function workspaceOpenRequestedRoute(route){
  if(route==='api-catalog'&&!apiAllowed(currentProfile))return 'API 목록은 승인된 시스템 관리자와 최고관리자만 볼 수 있습니다.';
  if(route!=='home')await workspaceNavigate(route);
  return '';
}
const workspaceOriginalMemberHome=openMemberHome;
openMemberHome=async function(profile){const generation=sessionGeneration;await workspaceOriginalMemberHome(profile);assertSessionGeneration(generation);workspaceMount(profile);workspaceNoteRoute('home');};
for(const [name,route] of [['openMemberManagement','members'],['openMemberProfile','profile']]){
  const original=window[name];window[name]=async function(...args){workspaceNoteRoute(route);await original(...args);workspaceMount(currentProfile);workspaceNoteRoute(route);};
}
for(const [name,role] of [['openCustomerView','customer'],['openOwnerView','store_owner'],['openSystemView','system_admin']]){
  const original=window[name];window[name]=async function(...args){const generation=sessionGeneration;await original(...args);assertSessionGeneration(generation);workspaceMount(currentProfile);workspaceNoteRoute(name==='openCustomerView'&&currentProfile?.role!=='customer'?'customer/bot':'home');};
}
const workspaceOwnerPanel=selectOwnerPanel,workspaceSystemPanel=selectSystemPanel,workspaceCustomerView=showView;
selectOwnerPanel=async function(view,...args){await workspaceOwnerPanel(view,...args);workspaceNoteRoute('owner/'+view);};
selectSystemPanel=async function(view,...args){await workspaceSystemPanel(view,...args);if(view!=='users'||!currentProfile?.membership_enabled||args[1])workspaceNoteRoute(args[1]?'system/ai-access':'system/'+view);};
showView=async function(view){const result=await workspaceCustomerView(view);workspaceNoteRoute('customer/'+view);return result;};
for(const [name,id] of [['setNavigation','sidebar'],['setOwnerNavigation','owner-sidebar'],['setSystemNavigation','system-sidebar']]){
  const original=window[name];window[name]=function(open){original(open);if(byId(id).parentNode===byId('workspace-navigation'))workspaceSetNavigation(open);};
}
// A home-panel button must also work after its original parent content is hidden.
byId('workspace-navigation').addEventListener('click',event=>{
  const button=event.target.closest('button');if(!button||busy)return;
  const route=button.dataset.ownerView?'owner/'+button.dataset.ownerView:button.dataset.systemView?'system/'+button.dataset.systemView:button.dataset.view?'customer/'+button.dataset.view:null;
  if(route){event.stopImmediatePropagation();event.preventDefault();void perform(()=>workspaceNavigate(route));}
},true);
const workspaceOriginalApi=openApiCatalog;
openApiCatalog=async function(){await workspaceOriginalApi();workspaceMount(currentProfile);workspaceNoteRoute('api-catalog');};

function workspaceFailure(error){
  hideMemberWorkspaces();byId('workspace-error').hidden=false;
  document.body.classList.add('signed-in','workspace-ready');byId('auth').hidden=true;
  if(currentProfile)workspaceMount(currentProfile);else{byId('workspace-header').hidden=false;document.body.classList.add('workspace-no-nav');byId('workspace-account').textContent='로그인 연결 복구 중';}
  byId('workspace-error').hidden=false;showError(error);
}
byId('workspace-retry').addEventListener('click',()=>perform(async()=>{const generation=sessionGeneration;try{const p=await loadProfile();assertSessionGeneration(generation);workspaceMount(p);await workspaceNavigate(location.hash.slice(1)||'home');assertSessionGeneration(generation);}catch(error){if(generation!==sessionGeneration||!token||error.message==='SESSION_CHANGED')return;if(error.message==='AUTH_REQUIRED')showError(error);else workspaceFailure(error);}}));
async function workspaceRefreshAccess(){
  if(workspaceAccessRefreshing)return;workspaceAccessRefreshing=true;
  clearApiCatalog();hideMemberWorkspaces();clearOwnerView();clearSystemView();clearMemberViews();clearCustomerBusiness();byId('history').replaceChildren();
  try{const p=await loadProfile();workspaceMount(p);await workspaceNavigate('home');status('현재 회원 상태와 권한에 맞는 화면으로 이동했습니다.');}
  catch(e){if(e.message==='AUTH_REQUIRED')showError(e);else workspaceFailure(e);}
  finally{workspaceAccessRefreshing=false;}
}
async function workspaceRestore(force=false){
  if(workspaceRestoring||busy||token&&!force)return;
  const generation=workspaceRouteGeneration,route=location.hash.slice(1)||'home';
  try{
    const info=await request('/api/auth/session');
    if(generation!==workspaceRouteGeneration||busy||token&&!force||info.token_type!=='cookie')return;
    workspaceSession(info);token='cookie';byId('auth').hidden=true;document.body.classList.add('signed-in');
    await loadProfile();await workspaceNavigate(route);workspaceWarning();status('로그인 상태를 복원했습니다.');
  }catch(error){if(token){if(error.message==='AUTH_REQUIRED')showError(error);else workspaceFailure(error);}}
}
window.addEventListener('hashchange',()=>{const route=location.hash.slice(1)||'home';if(token&&!busy&&route!==workspaceCurrentRoute&&route!=='api-catalog')void perform(()=>workspaceNavigate(route));});
document.addEventListener('DOMContentLoaded',()=>void workspaceRestore());
