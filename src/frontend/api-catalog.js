// Authorized API catalog view and safe schema rendering.
'use strict';
// Documentation only: the only fetch is the protected catalogue endpoint.
const apiRoles={public:'비회원 가능',customer:'고객',store_owner:'점주',system_admin:'시스템 관리자',super_admin:'최고관리자'};
const apiMethods={GET:'조회',POST:'등록·처리',PUT:'교체',PATCH:'부분 수정',DELETE:'삭제',HEAD:'응답 정보',OPTIONS:'허용 방식'};
const apiStates={documented:'명세 등록됨',unused:'현재 정책에서 미사용',incomplete:'설명 보완 필요'};
const apiOriginalTitle=document.title;
let apiCatalog=null,apiGroupsOpen=new Set(),apiSelected=null,apiReturnFocus=null,apiScroll=0;
const apiMobile=window.matchMedia('(max-width:1180px)');
const apiAllowed=p=>Boolean(p?.is_admin&&['system_admin','super_admin'].includes(p.role)&&(!p.membership_enabled||p.membership_status==='approved'));
const apiNode=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
const apiButton=(label,action,cls)=>{const e=apiNode('button',label,cls);e.type='button';e.addEventListener('click',()=>{if(!busy)action(e);});return e;};

byId('app-shell').insertAdjacentHTML('beforeend',`
<section id="api-catalog-panel" class="api-catalog" hidden aria-labelledby="api-catalog-title">
 <div id="api-catalog-overview">
  <header class="api-heading"><div><p class="api-eyebrow">운영 도구 · 읽기 전용 명세</p><h2 id="api-catalog-title" tabindex="-1">API 목록</h2><p>프로그램 연결 기능(API)의 주소·입력값·권한을 업무별로 확인하세요.</p></div><div class="api-heading-actions"><button id="api-home" type="button">내 업무 화면으로</button><button id="api-reload" type="button">다시 불러오기</button></div></header>
  <div class="api-server"><span>기본 서버 주소</span><code id="api-base-url"></code><button id="api-copy-base" type="button">서버 주소 복사</button></div>
  <dl class="api-metrics"><div><dt>전체 API 기능</dt><dd id="api-count">—</dd></div><div><dt>업무 분류</dt><dd id="api-group-count">—</dd></div><div><dt>응답 모드</dt><dd id="api-mode">—</dd></div><div><dt>명세 기준 버전</dt><dd id="api-version">—</dd></div></dl>
  <p id="api-count-note" class="api-muted">목록을 조회해도 업무 처리나 AI 요청은 실행되지 않습니다.</p>
  <div class="api-links"><a href="/openapi.json" target="_blank" rel="noopener">원본 명세서(OpenAPI) 보기</a><a href="/readyz" target="_blank" rel="noopener">서버 준비 상태 확인</a></div>
  <form id="api-filters" class="api-filters"><div class="api-search"><label for="api-query">기능·주소 검색</label><input id="api-query" type="search" maxlength="100" placeholder="예: 가입 승인, /api/members"><button id="api-search-clear" type="button">검색어 지우기</button></div><div><label for="api-category">업무 분류</label><select id="api-category"><option value="">전체 업무</option></select></div><div><label for="api-method">요청 방식</label><select id="api-method"><option value="">전체 방식</option><option value="GET">조회 GET</option><option value="POST">등록·처리 POST</option><option value="PUT">교체 PUT</option><option value="PATCH">부분 수정 PATCH</option><option value="DELETE">삭제 DELETE</option></select></div><div><label for="api-role">이용 역할</label><select id="api-role"><option value="">전체 역할</option><option value="public">비회원 가능</option><option value="customer">고객</option><option value="store_owner">점주</option><option value="system_admin">시스템 관리자</option><option value="super_admin">최고관리자</option></select></div><div><label for="api-state">문서 상태</label><select id="api-state"><option value="">전체 상태</option><option value="documented">명세 등록됨</option><option value="unused">현재 정책에서 미사용</option><option value="incomplete">설명 보완 필요</option></select></div><button id="api-reset-filters" type="button">필터 초기화</button></form>
  <div class="api-list-tools"><p id="api-results" aria-live="polite"></p><div><button id="api-expand" type="button">전체 펼치기</button><button id="api-collapse" type="button">전체 접기</button></div></div>
  <p id="api-loading" hidden>API 명세를 불러오는 중입니다.</p><section id="api-load-error" class="api-error" hidden><h3>API 목록을 불러오지 못했습니다.</h3><p id="api-error-message"></p><button id="api-retry" type="button">다시 시도</button></section>
  <div id="api-groups"></div><p id="api-empty" hidden>조건에 맞는 API가 없습니다. 검색어나 필터를 초기화하세요.</p>
 </div>
 <aside id="api-detail" class="api-detail" hidden aria-labelledby="api-detail-title"><div class="api-detail-head"><h3 id="api-detail-title" tabindex="-1"></h3><button id="api-detail-close" type="button">목록으로 돌아가기</button></div><p id="api-copy-notice" aria-live="polite"></p><div id="api-detail-content"></div></aside>
</section>`);

function apiSetHash(value){history.replaceState(null,'',location.pathname+location.search+value);}
function hideApiCatalog(){
  byId('api-catalog-panel').hidden=true;apiCloseDetail(false);document.title=apiOriginalTitle;
  document.querySelectorAll('[data-api-menu]').forEach(b=>b.removeAttribute('aria-current'));
}
function clearApiCatalog(){
  hideApiCatalog();apiCatalog=null;apiGroupsOpen.clear();apiSelected=null;apiReturnFocus=null;
  byId('api-groups').replaceChildren();byId('api-detail-content').replaceChildren();byId('api-filters').reset();
  byId('api-category').replaceChildren(new Option('전체 업무',''));byId('api-load-error').hidden=true;
  for(const id of ['api-count','api-group-count','api-mode','api-version'])byId(id).textContent='—';
  byId('api-results').textContent='';byId('api-loading').hidden=true;
  byId('api-count-note').textContent='목록을 조회해도 업무 처리나 AI 요청은 실행되지 않습니다.';
}
async function openRequestedApiCatalog(profile){
  if(location.hash!=='#api-catalog')return '';
  if(profile.membership_enabled&&profile.membership_status!=='approved')return '';
  if(!apiAllowed(profile)){apiSetHash('');return 'API 목록은 승인된 시스템 관리자와 최고관리자만 볼 수 있습니다.';}
  await openApiCatalog();return '';
}
async function openApiCatalog(){
  if(!apiAllowed(currentProfile)){status('API 목록을 조회할 관리자 권한이 없습니다.');return;}
  hideMemberWorkspaces();byId('api-catalog-panel').hidden=false;document.title='Codyssey AI · API 목록';
  if(location.hash!=='#api-catalog')location.hash='api-catalog';
  document.querySelectorAll('[data-api-menu]').forEach(b=>b.setAttribute('aria-current','page'));
  byId('api-base-url').textContent=location.origin;byId('api-catalog-title').focus();
  await loadApiCatalog();
}
async function loadApiCatalog(){
  apiCloseDetail(false);byId('api-load-error').hidden=true;byId('api-empty').hidden=true;byId('api-loading').hidden=false;
  byId('api-groups').replaceChildren();byId('api-results').textContent='';apiCatalog=null;
  for(const id of ['api-count','api-group-count','api-mode','api-version'])byId(id).textContent='—';
  try{
    const data=await request('/api/admin/api-catalog',undefined,true);apiCatalog=data;
    apiGroupsOpen=new Set(data.categories.map(c=>c.id));
    byId('api-category').replaceChildren(new Option('전체 업무',''),...data.categories.map(c=>new Option(c.title,c.id)));
    byId('api-count').textContent=data.summary.operations+'개';byId('api-group-count').textContent=data.summary.categories+'개';
    byId('api-mode').textContent=data.ai_mode==='mock'?'모의 응답':'실제 AI 설정';
    byId('api-version').textContent=data.version;byId('api-version').title='문서 개정 '+data.revision;
    byId('api-count-note').textContent='주소 '+data.summary.paths+'개와 요청 방식의 조합 '+data.summary.operations+'개입니다. 목록 조회 기능 자체도 포함합니다. 명세 등록은 실행 성공 상태를 뜻하지 않습니다.';
    renderApiList();
  }catch(error){
    if(['AUTH_REQUIRED','ACCOUNT_NOT_APPROVED','ADMIN_FORBIDDEN'].includes(error.message)){showError(error);return;}
    byId('api-load-error').hidden=false;byId('api-error-message').textContent='연결·저장소 상태를 확인한 후 다시 시도하세요.'+(error.requestId?' 요청 ID '+error.requestId:'');
    for(const id of ['api-count','api-group-count','api-mode','api-version'])byId(id).textContent='—';
  }finally{byId('api-loading').hidden=true;}
}
async function apiGoHome(clearHash=true){
  if(clearHash)apiSetHash('');
  try{
    const profile=await loadProfile();
    if(profile.membership_enabled)await openMemberHome(profile);
    else if(profile.role==='system_admin'){hideApiCatalog();await openSystemView(profile);}
    else{hideApiCatalog();await openCustomerView();}
  }catch(error){
    if(!['AUTH_REQUIRED','ACCOUNT_NOT_APPROVED','ADMIN_FORBIDDEN'].includes(error.message)&&token){
      if(apiAllowed(currentProfile)){byId('api-catalog-panel').hidden=false;apiSetHash('#api-catalog');}
      else reset();
    }
    throw error;
  }
}
function apiFiltered(){
  const words=byId('api-query').value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);
  return apiCatalog.entries.filter(e=>(!byId('api-category').value||e.category===byId('api-category').value)&&
    (!byId('api-method').value||e.method===byId('api-method').value)&&(!byId('api-role').value||e.roles.includes(byId('api-role').value))&&
    (!byId('api-state').value||e.status===byId('api-state').value)&&words.every(w=>(e.title+' '+e.path+' '+e.description+' '+e.scope).toLocaleLowerCase().includes(w)));
}
function renderApiList(){
  if(!apiCatalog)return;
  const entries=apiFiltered(),groups=byId('api-groups');groups.replaceChildren();
  byId('api-results').textContent='검색 결과 '+entries.length+'개 / 전체 '+apiCatalog.entries.length+'개';byId('api-empty').hidden=entries.length!==0;
  for(const c of apiCatalog.categories){
    const rows=entries.filter(e=>e.category===c.id);if(!rows.length)continue;
    const group=apiNode('details',undefined,'api-group');group.open=apiGroupsOpen.has(c.id);group.dataset.category=c.id;
    const summary=apiNode('summary',c.title+' · '+rows.length+'개 / 전체 '+c.count+'개');group.append(summary);
    group.addEventListener('toggle',()=>{if(!group.isConnected)return;if(group.open)apiGroupsOpen.add(c.id);else apiGroupsOpen.delete(c.id);});
    const table=apiNode('table');table.setAttribute('role','table');const caption=apiNode('caption',c.title+' API 목록','api-sr-only');table.append(caption);
    const head=apiNode('thead'),tr=apiNode('tr');for(const title of ['기능','요청 방식','주소','이용 역할','문서 상태','동작']){const th=apiNode('th',title);th.scope='col';tr.append(th);}head.append(tr);table.append(head);
    const body=apiNode('tbody');
    for(const e of rows){
      const row=apiNode('tr');row.dataset.apiId=e.id;
      const cell=(label,child)=>{const td=apiNode('td');td.dataset.label=label;if(typeof child==='string')td.textContent=child;else td.append(child);row.append(td);return td;};
      cell('기능',apiNode('strong',e.title));cell('요청 방식',apiNode('span',apiMethods[e.method]+' '+e.method,'api-method'));
      cell('주소',apiNode('code',e.path));cell('이용 역할',e.roles.length?e.roles.map(r=>apiRoles[r]||r).join(' · '):'설명 보완 필요');
      cell('문서 상태',apiNode('span',apiStates[e.status],'api-state '+e.status));
      const actions=apiNode('div',undefined,'api-row-actions');
      const view=apiButton('상세 보기',b=>apiOpenDetail(e,b));view.setAttribute('aria-label',e.title+' 상세 보기');view.setAttribute('aria-expanded','false');view.setAttribute('aria-controls','api-detail');
      actions.append(view,apiButton('주소 복사',()=>apiCopy(location.origin+e.path)));cell('동작',actions);body.append(row);
    }
    table.append(body);group.append(table);groups.append(group);
  }
}
function apiCopy(text){
  const report=message=>{status(message);byId('api-copy-notice').textContent=message;};
  if(!navigator.clipboard?.writeText){report('자동 복사를 사용할 수 없습니다. 표시된 내용을 선택해 복사하세요.');return;}
  navigator.clipboard.writeText(text).then(()=>report('복사했습니다.')).catch(()=>report('복사 권한을 확인하거나 표시된 내용을 직접 선택해 복사하세요.'));
}
function apiQuote(text){return "'"+text.replaceAll("'","'\"'\"'")+"'";}
function apiCurl(e){
  const required=e.request.parameters.filter(p=>p.location==='query'&&p.required);
  const query=new URLSearchParams(required.map(p=>[p.name,String(p.schema.default??(p.schema.type==='integer'?10:'<'+p.name+'>'))])).toString();
  const lines=['curl --request '+e.method+' '+apiQuote(location.origin+e.path+(query?'?'+query:''))];
  if(e.path==='/api/auth/session'&&e.method==='POST'){
    for(const header of ['Cookie: __Host-b71_session=<브라우저_세션>','Origin: '+location.origin,'X-B71-CSRF: <위조_요청_방어값>','X-B71-Activity: 1'])lines.push('  --header '+apiQuote(header));
  }else if(e.authentication==='session')lines.push('  --header '+apiQuote('Authorization: Bearer <로그인_토큰>'));
  if(e.request.example!==null){lines.push('  --header '+apiQuote('Content-Type: application/json'));lines.push('  --data '+apiQuote(JSON.stringify(e.request.example,null,2)));}
  return lines.join(' \\\n');
}
function apiType(s){
  if(s.anyOf||s.oneOf)return (s.anyOf||s.oneOf).map(apiType).join(' 또는 ');
  const names={string:'문자열',integer:'정수',number:'숫자',boolean:'참·거짓',object:'객체',array:'목록',null:'없음'};
  let text=names[s.type]||'복합 자료';if(s.format)text+=' ('+s.format+')';if(s.enum)text+=' · '+s.enum.join(', ');
  if(s.default!==undefined)text+=' · 기본값 '+JSON.stringify(s.default);
  for(const [key,label] of [['minLength','최소 길이'],['maxLength','최대 길이'],['minimum','최솟값'],['maximum','최댓값'],['exclusiveMinimum','초과'],['maxItems','최대 개수']])if(s[key]!==undefined)text+=' · '+label+' '+s[key];
  return text;
}
function apiOpenDetail(e,button){
  apiCloseDetail(false);apiSelected=e;apiReturnFocus=button;apiScroll=window.scrollY;
  button.setAttribute('aria-expanded','true');byId('api-detail-title').textContent=e.title;
  byId('api-copy-notice').textContent='';
  const content=byId('api-detail-content');content.replaceChildren();
  const section=title=>{const s=apiNode('section',undefined,'api-detail-section');s.append(apiNode('h4',title));content.append(s);return s;};
  const intro=section(apiMethods[e.method]+' '+e.method);intro.append(apiNode('code',location.origin+e.path,'api-full-path'),apiNode('p',e.description),apiNode('p',apiStates[e.status]+' · '+e.status_note),apiButton('주소 복사',()=>apiCopy(location.origin+e.path)));
  const access=section('이용 권한과 범위');access.append(apiNode('p',e.authentication==='public'?'로그인 없이 이용할 수 있습니다.':e.authentication==='session'?'로그인 토큰을 사용하는 인증이 필요합니다.':'인증 조건의 설명 보완이 필요합니다.'),apiNode('p','이용 역할: '+(e.roles.length?e.roles.map(r=>apiRoles[r]||r).join(' · '):'설명 보완 필요')),apiNode('p',e.scope));
  const params=section('주소·조회 입력값');
  if(!e.request.parameters.length)params.append(apiNode('p','별도 주소·조회 입력값이 없습니다.'));
  for(const p of e.request.parameters){params.append(apiNode('h5',p.name+' · '+({path:'주소 값',query:'조회 조건'}[p.location]||p.location)),apiNode('p',(p.required?'필수':'선택')+' · '+apiType(p.schema)+(p.description?' · '+p.description:'')));}
  const body=section('요청 본문');
  if(!Object.keys(e.request.schema).length)body.append(apiNode('p','요청 본문이 없습니다.'));
  else{
    body.append(apiNode('p',(e.request.body_required?'본문 필수':'본문 선택')+' · 구조화된 데이터(JSON)'));
    for(const [name,schema] of Object.entries(e.request.schema.properties||{}))body.append(apiNode('p',name+' · '+((e.request.schema.required||[]).includes(name)?'필수':'선택')+' · '+apiType(schema)));
    const raw=apiNode('details');raw.append(apiNode('summary','전체 입력 자료형 펼치기'),apiNode('pre',JSON.stringify(e.request.schema,null,2),'api-code'));body.append(raw);
    body.append(apiNode('h5','합성 요청 예시'),apiNode('pre',JSON.stringify(e.request.example,null,2),'api-code'));
  }
  const curl=section('요청 명령 예시');curl.append(apiNode('p','경로의 {번호}·조회 필수값·로그인 토큰을 확인하고 자리 표시자를 바꿔야 합니다. 이 화면은 요청을 실행하지 않습니다.'),apiNode('pre',apiCurl(e),'api-code'),apiButton('요청 예시 복사',()=>apiCopy(apiCurl(e))));
  const response=section('응답 예시 · HTTP '+e.response.status);response.append(apiNode('p',e.response.note));
  response.append(apiNode('pre',e.response.status===204?'응답 본문 없음':e.response.example===null?'응답 예시 보완 필요':JSON.stringify(e.response.example,null,2),'api-code'));
  if(Object.keys(e.response.schema).length){const raw=apiNode('details');raw.append(apiNode('summary','반환 자료형 펼치기'),apiNode('pre',JSON.stringify(e.response.schema,null,2),'api-code'));response.append(raw);}else if(e.response.status!==204)response.append(apiNode('p','반환 자료형은 원본 명세에 정의되지 않아 일부 합성 항목으로 안내합니다.','api-muted'));
  const errors=section('오류와 해결 안내');for(const err of e.errors)errors.append(apiNode('p',err.status+' · '+err.code+' — '+err.help));
  byId('api-detail').hidden=false;byId('api-catalog-panel').classList.add('api-detail-open');apiDetailMode();byId('api-detail-title').focus();
}
function apiDetailMode(){
  const open=!byId('api-detail').hidden;
  byId('api-catalog-overview').inert=Boolean(open&&apiMobile.matches);
  if(open&&apiMobile.matches){byId('api-detail').setAttribute('role','dialog');byId('api-detail').setAttribute('aria-modal','true');}
  else{byId('api-detail').removeAttribute('role');byId('api-detail').removeAttribute('aria-modal');}
}
function apiCloseDetail(focus=true){
  byId('api-detail').hidden=true;byId('api-catalog-panel').classList.remove('api-detail-open');apiDetailMode();
  if(apiReturnFocus)apiReturnFocus.setAttribute('aria-expanded','false');
  if(focus){window.scrollTo(0,apiScroll);if(apiReturnFocus?.isConnected)apiReturnFocus.focus();else byId('api-catalog-title').focus();}
  apiSelected=null;
}
apiMobile.addEventListener('change',apiDetailMode);
byId('api-detail').addEventListener('keydown',event=>{
  if(event.key==='Escape'&&!busy){event.preventDefault();apiCloseDetail();}
  if(event.key==='Tab'&&apiMobile.matches){const items=Array.from(byId('api-detail').querySelectorAll('button:not([disabled]),a[href],summary'));if(!items.length)return;const first=items[0],last=items.at(-1);if(event.shiftKey&&(document.activeElement===first||document.activeElement===byId('api-detail-title'))){event.preventDefault();last.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}}
});
byId('api-detail-close').addEventListener('click',()=>{if(!busy)apiCloseDetail();});
byId('api-filters').addEventListener('submit',e=>e.preventDefault());
function apiApplyFilters(){apiCloseDetail(false);renderApiList();}
byId('api-query').addEventListener('input',apiApplyFilters);
for(const id of ['api-category','api-method','api-role','api-state'])byId(id).addEventListener('change',apiApplyFilters);
byId('api-search-clear').addEventListener('click',()=>{byId('api-query').value='';apiApplyFilters();byId('api-query').focus();});
byId('api-reset-filters').addEventListener('click',()=>{byId('api-filters').reset();if(apiCatalog)apiGroupsOpen=new Set(apiCatalog.categories.map(c=>c.id));apiApplyFilters();});
for(const [id,open] of [['api-expand',true],['api-collapse',false]])byId(id).addEventListener('click',()=>{if(!apiCatalog)return;apiGroupsOpen=open?new Set(apiCatalog.categories.map(c=>c.id)):new Set();renderApiList();});
byId('api-copy-base').addEventListener('click',()=>apiCopy(location.origin));
for(const id of ['api-reload','api-retry'])byId(id).addEventListener('click',()=>perform(loadApiCatalog));
byId('api-home').addEventListener('click',()=>perform(()=>apiGoHome()));
for(const selector of ['#system-sidebar .side-nav','#super-dashboard .side-nav']){
  const b=apiButton('API 목록',()=>perform(openApiCatalog));b.dataset.apiMenu='true';document.querySelector(selector).append(b);
}
window.addEventListener('hashchange',()=>{if(!token||busy)return;if(location.hash==='#api-catalog')perform(()=>openRequestedApiCatalog(currentProfile));else if(!byId('api-catalog-panel').hidden)perform(()=>apiGoHome(false));});
