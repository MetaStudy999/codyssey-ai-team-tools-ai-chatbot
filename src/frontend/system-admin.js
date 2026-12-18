// System administrator dashboard and limited administrative controls.
'use strict';
// All protected data comes from authenticated server APIs. No secrets or provider calls.
let systemOverview = null;
let nextSystemStore = null;
const systemPanels = {home:'system-overview',users:'system-members-panel',stores:'system-stores-panel',ai:'system-ai-panel',usage:'system-usage-panel',security:'system-security-panel',settings:'system-settings-panel'};
const numberFormat = new Intl.NumberFormat('ko-KR');
const systemDateFormat = new Intl.DateTimeFormat('ko-KR', {dateStyle:'short',timeStyle:'short',timeZone:'Asia/Seoul'});
function systemNumber(n, unit='') { return Number.isFinite(n) ? numberFormat.format(n) + unit : '미측정'; }
function setSystemNavigation(open) {
  byId('system-sidebar').classList.toggle('mobile-open', open);
  byId('system-nav-toggle').setAttribute('aria-expanded', String(open));
  byId('system-nav-toggle').setAttribute('aria-label', open ? '관리 메뉴 닫기' : '관리 메뉴 열기');
}
function chartNode(tag, attrs, value) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (value !== undefined) node.textContent = value;
  return node;
}
function renderDailyChart(chart, rows) {
  chart.replaceChildren();
  const step = Math.max(1, Math.ceil(Math.max(0, ...rows.map(row => row.count)) / 4));
  const max = step * 4;
  const left = 46, right = 618, top = 24, bottom = 187;
  for (let i=0;i<=4;i++) {
    const y = bottom - (bottom-top)*i/4;
    chart.append(chartNode('line',{x1:left,y1:y,x2:right,y2:y,stroke:'#dce5f0'}));
    chart.append(chartNode('text',{x:left-9,y:y+4,'text-anchor':'end',fill:'#52647c','font-size':11},numberFormat.format(step*i)));
  }
  const points = rows.map((row,i)=>[left+(right-left)*i/Math.max(1,rows.length-1),bottom-(bottom-top)*row.count/max]);
  if (points.length) {
    const path = points.map(([x,y])=>x+','+y).join(' ');
    chart.append(chartNode('polygon',{points:left+','+bottom+' '+path+' '+right+','+bottom,fill:'#dcecff'}));
    chart.append(chartNode('polyline',{points:path,fill:'none',stroke:'#0866e7','stroke-width':3,'stroke-linejoin':'round'}));
  }
  points.forEach(([x,y],i)=>{
    chart.append(chartNode('circle',{cx:x,cy:y,r:4,fill:'#fff',stroke:'#0866e7','stroke-width':2}));
    chart.append(chartNode('text',{x,y:Math.max(14,y-10),'text-anchor':'middle',fill:'#154f98','font-size':12},rows[i].count));
    chart.append(chartNode('text',{x,y:210,'text-anchor':'middle',fill:'#52647c','font-size':12},rows[i].date.slice(5).replace('-','/')));
  });
}

function renderSystemChart(rows) {
  renderDailyChart(byId('system-chart'),rows);
  byId('system-chart-summary').textContent = rows.map(row=>row.date.slice(5)+' '+row.count+'건').join(' · ');
}
function renderSystemOverview(data) {
  systemOverview = data;
  const m=data.metrics,s=data.system,u=data.usage;
  byId('system-user-count').textContent=systemNumber(m.users,'명');
  byId('system-store-count').textContent=systemNumber(m.stores,'개');
  byId('system-chat-count').textContent=systemNumber(m.saved_chats_today,'건');
  byId('system-response-rate').textContent=m.ai_response_rate===null?'미측정':systemNumber(m.ai_response_rate,'%');
  byId('system-health-badge').textContent='웹·DB 조회 확인';
  byId('system-web').textContent=s.web==='RESPONDING'?'응답 확인':'미확인';
  byId('system-db').textContent=s.database==='READ_OK'?'조회 확인':'미확인';
  const ai=s.ai_connection==='MOCK_MODE'?'모의 AI 모드':'외부 연결 미확인';
  byId('system-ai').textContent=ai;
  byId('system-ai-status').textContent=ai;
  byId('system-ai-mode').textContent=s.ai_mode==='mock'?'모의 AI':'실제 AI 설정';
  byId('system-timeout').textContent=systemNumber(s.ai_timeout_seconds,'초');
  byId('system-session-seconds').textContent=s.browser_idle_seconds?'브라우저 미사용 '+systemNumber(s.browser_idle_seconds/60,'분')+' / 최대 '+systemNumber(s.browser_absolute_seconds/3600,'시간')+' · 기존 API '+systemNumber(s.session_seconds,'초'):systemNumber(s.session_seconds,'초');
  byId('system-attempts').textContent=systemNumber(u.attempts,'회')+' / '+systemNumber(u.cap,'회');
  byId('system-approved-count').textContent='AI 사용 승인 회원 '+systemNumber(u.approved_users,'명');
  byId('system-business-count').textContent='오늘 내부 접수 · 예약 '+systemNumber(data.business.reservations_today,'건')+' / 주문 '+systemNumber(data.business.orders_today,'건')+' (KST)';
  byId('quota').textContent='누적 호출: '+u.attempts+' / '+u.cap+' (서버 상한 '+u.hard_cap+')';
  byId('limit').max=u.hard_cap;byId('limit').value=u.cap;
  byId('system-updated').textContent='확인: '+systemDateFormat.format(new Date(data.generated_at));
  renderSystemChart(data.daily_saved_chats);
}
async function refreshSystemOverview() {
  const data=await request('/api/admin/overview',undefined,true);
  renderSystemOverview(data);
}
function clearSystemView() {
  systemOverview=null;nextSystemStore=null;nextMember=null;
  byId('system-dashboard').hidden=true;
  for(const [key,id] of Object.entries(systemPanels)) byId(id).hidden=key!=='home';
  byId('admin').hidden=true;
  byId('members').replaceChildren();byId('admin-more').hidden=true;
  byId('system-store-list').replaceChildren();byId('system-store-form').reset();
  byId('system-store-empty').hidden=false;byId('system-stores-more').hidden=true;
  byId('limit-form').reset();byId('limit').max=100;
  byId('quota').textContent='';
  for(const id of ['system-user-count','system-store-count','system-chat-count','system-response-rate','system-ai-mode','system-timeout','system-session-seconds','system-attempts']) byId(id).textContent='—';
  for(const id of ['system-web','system-db','system-ai','system-ai-status']) byId(id).textContent='미확인';
  byId('system-health-badge').textContent='확인 전';
  for(const id of ['system-updated','system-approved-count','system-chart-summary','system-business-count']) byId(id).textContent='';
  byId('system-account').textContent='시스템 관리자';byId('system-chart').replaceChildren();
  setSystemNavigation(false);
}
async function loadSystemStores(after=0) {
  const data=await request('/api/admin/stores?after='+after,undefined,true);
  if(!after) byId('system-store-list').replaceChildren();
  for(const store of data.stores) {
    const li=document.createElement('li'), name=document.createElement('strong'),desc=document.createElement('p');
    name.textContent=store.name+' (#'+store.store_id+') · 점주 회원 #'+store.owner_user_id;
    desc.textContent=store.description || '등록된 소개 없음';
    li.append(name,desc);byId('system-store-list').append(li);
  }
  nextSystemStore=data.next_after;
  byId('system-stores-more').hidden=nextSystemStore===null;
  byId('system-store-empty').hidden=byId('system-store-list').children.length>0;
}
async function selectSystemPanel(view,focus=true,aiApproval=false) {
  if(view==='users' && currentProfile?.membership_enabled && !aiApproval){await openMemberManagement();return;}
  if(!systemOverview||byId('system-dashboard').hidden||!Object.hasOwn(systemPanels,view))return;
  if(view==='users')await loadMembers();
  if(view==='stores')await loadSystemStores();
  if(view==='usage'||view==='ai'||view==='settings')await refreshSystemOverview();
  setSystemNavigation(false);
  for(const [key,id] of Object.entries(systemPanels))byId(id).hidden=key!==view;
  byId('admin').hidden=view!=='users';
  for(const b of document.querySelectorAll('nav [data-system-view]')){
    if(b.dataset.systemView===view)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
  }
  if(focus){
    const panel=byId(systemPanels[view]);
    const heading=view==='home'?byId('system-title'):panel.querySelector('h3');
    heading?.setAttribute('tabindex','-1');heading?.focus();
  }
}
async function openSystemView(profile) {
  applyRoleTheme('system_admin');
  if(!token||profile?.role!=='system_admin'||!profile.is_admin)throw new RequestError('ADMIN_FORBIDDEN');
  await refreshSystemOverview();
  clearOwnerView();byId('chat').hidden=true;byId('system-dashboard').hidden=false;
  byId('system-account').textContent=profile.name+' · 시스템 관리자';
  await selectSystemPanel('home',false);byId('system-title').focus();
}
for(const b of document.querySelectorAll('[data-system-view]'))b.addEventListener('click',()=>perform(()=>selectSystemPanel(b.dataset.systemView)));
byId('system-nav-toggle').addEventListener('click',()=>setSystemNavigation(!byId('system-sidebar').classList.contains('mobile-open')));
byId('system-refresh').addEventListener('click',()=>perform(async()=>{await refreshSystemOverview();status('시스템 현황을 확인했습니다.');}));
byId('system-stores-refresh').addEventListener('click',()=>perform(()=>loadSystemStores()));
byId('system-stores-more').addEventListener('click',()=>perform(()=>loadSystemStores(nextSystemStore)));
byId('system-store-form').addEventListener('submit',event=>{
  event.preventDefault();
  if(!systemOverview||byId('system-dashboard').hidden||!token)return;
  const owner_user_id=Number(byId('system-store-owner').value),name=byId('system-store-name').value.trim(),description=byId('system-store-description').value.trim();
  if(!name||!Number.isSafeInteger(owner_user_id)||owner_user_id<=0){status('회원 ID와 매장 이름을 확인하세요.');return;}
  perform(async()=>{await request('/api/admin/stores',{owner_user_id,name,description},true);byId('system-store-form').reset();await loadSystemStores();await refreshSystemOverview();status('매장을 등록하고 점주를 배정했습니다.');});
});
byId('system-return').addEventListener('click',()=>perform(async()=>{const p=await loadProfile();await openSystemView(p);status('시스템 관리 화면입니다.');}));
byId('system-customer').addEventListener('click',()=>perform(async()=>{await openCustomerView();status('고객 상담 화면입니다.');},'question'));
byId('system-logout').addEventListener('click',()=>perform(async()=>{await request('/api/auth/logout',{},true);reset();status('로그아웃했습니다.');}));
