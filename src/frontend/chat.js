// Customer conversation, authentication entry and shared request/response handling.
'use strict';

const byId = (id) => document.getElementById(id);
const status = (message) => { byId('status').textContent = message; };
const dateFormat = new Intl.DateTimeFormat('ko-KR', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Seoul' });
let token = '';
let busy = false;
let pending = null;
let nextMember = null;
let stores = [];
let nextStore = null;
let currentProfile = null;
// Session generation changes on local or cross-tab reset, even when a new cookie is issued.
let sessionGeneration = 0;
let memberAutoTransition = null;

class RequestError extends Error {
  constructor(code, requestId, retryAfter) {
    super(code);
    this.requestId = requestId;
    this.retryAfter = retryAfter;
  }
}

function assertSessionGeneration(generation) {
  if (generation !== sessionGeneration || !token) throw new RequestError('SESSION_CHANGED');
}

async function request(path, body, authenticated = false, method = body === undefined ? 'GET' : 'POST', passive = false) {
  const generation = sessionGeneration;
  const transition = authenticated ? memberAutoTransition : null;
  if (transition) {
    assertSessionGeneration(transition.generation);
    passive = true;
  }
  if (passive && method !== 'GET') throw new Error('PASSIVE_READ_REQUIRED');
  const checkSession = () => { if (authenticated) assertSessionGeneration(generation); };
  checkSession();
  const headers = {};
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (authenticated && token !== 'cookie') headers.Authorization = 'Bearer ' + token;
  if (path === '/api/auth/login') headers['X-B71-Session'] = 'cookie';
  if (!passive && typeof workspaceRequestHeaders === 'function') Object.assign(headers, workspaceRequestHeaders(authenticated, method));
  const response = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: 'no-store',
    credentials: 'same-origin',
    signal: AbortSignal.timeout(60000),
  });
  checkSession();
  if (!passive && typeof workspaceResponse === 'function') workspaceResponse(response, path);
  if (!response.ok) {
    const error = await response.json();
    checkSession();
    throw new RequestError(error.detail, error.request_id, response.headers.get('Retry-After'));
  }
  const result = response.status === 204 ? null : await response.json();
  checkSession();
  if (path === '/api/auth/login' && result?.token_type === 'cookie') {workspaceSession(result);workspaceChannel?.postMessage('login');}
  return result;
}

function setResponseMode(source, label) {
  const mode = byId('mode-label');
  mode.dataset.responseSource = source;
  mode.textContent = label;
}

function reset() {
  sessionGeneration++;
  if (typeof workspaceReset === 'function') workspaceReset();
  if (typeof clearApiCatalog === 'function') clearApiCatalog();
  clearMemberViews();
  token = '';
  pending = null;
  currentProfile = null;
  clearCustomerBusiness();
  clearOwnerView();
  clearSystemView();
  byId('system-return').hidden = true;
  byId('owner-return').hidden = true;
  byId('chat').hidden = true;
  byId('signup').hidden = true;
  byId('admin').hidden = true;
  byId('claim').hidden = true;
  byId('profile').textContent = '';
  byId('members').replaceChildren();
  byId('setup-token').value = '';
  nextMember = null;
  stores = [];
  nextStore = null;
  renderStores();
  document.body.classList.remove('signed-in');
  document.querySelector('.account-card').open = false;
  setNavigation(false);
  byId('service-notice').hidden = true;
  setResponseMode('pending', '연결 확인 중');
  byId('auth').hidden = false;
  byId('history').replaceChildren();
  byId('question').value = '';
  byId('empty').hidden = false;
  byId('name').focus();
}

function showError(error) {
  if (error.message === 'SESSION_CHANGED') return;
  const messages = {
    ADMIN_FORBIDDEN: '관리자 권한 또는 설정 코드를 확인하세요.',
    ACCOUNT_NOT_APPROVED: '가입 승인 또는 이용 상태가 변경됐습니다. 다시 로그인해 상태를 확인하세요.',
    MEMBER_FORBIDDEN: '이 회원 또는 가입 신청을 관리할 권한이 없습니다.',
    MEMBER_CONFLICT: '회원 상태가 변경됐습니다. 목록을 새로고침하세요.',
    SIGNUP_STORE_REQUIRED: '가입할 매장을 선택하세요. 등록된 매장이 없으면 점주 승인을 먼저 완료해야 합니다.',
    SIGNUP_STORE_NAME_REQUIRED: '매장 이름을 입력하세요.',
    SIGNUP_REASON_REQUIRED: '시스템 관리자 가입 신청 사유를 입력하세요.',
    DECISION_REASON_REQUIRED: '반려 사유를 입력하세요.',
    APPLICATION_PENDING: '이미 승인 대기 중인 유형 변경 신청이 있습니다.',
    STORE_REASSIGN_REQUIRED: '매장이 배정된 점주는 유형을 바로 변경할 수 없습니다. 운영자에게 매장 소유권 정리를 요청하세요.',
    ROLE_CHANGE_INVALID: '현재 유형으로는 이 변경 신청을 할 수 없습니다.',
    STORE_MEMBERSHIP_REQUIRED: '가입 승인을 받은 매장에서만 상담·예약·주문을 이용할 수 있습니다.',
    OWNER_FORBIDDEN: '점주 권한을 확인할 수 없습니다. 다시 로그인하세요.',
    STORE_OWNER_ROLE_CONFLICT: '관리자 계정은 점주로 배정할 수 없습니다.',
    STORE_OWNER_ALREADY_ASSIGNED: '이미 매장이 배정된 회원입니다.',
    STORE_NOT_FOUND:'매장을 확인하세요.', STORE_SHARE_REQUIRED:'매장 상담 공유에 동의해야 합니다.', CATALOG_CONFLICT:'다른 변경이 있습니다. 메뉴를 다시 열어 최신 정보를 확인하세요.', REQUEST_CONFLICT:'동일 요청 번호에 다른 정보가 있습니다.', RESERVATION_TIME_INVALID:'현재부터 90일 이내의 미래 시간을 선택하세요.', MENU_UNAVAILABLE:'현재 주문할 수 없는 메뉴입니다.', PRICE_CHANGED:'가격이 변경되었습니다. 주문 화면을 다시 열어 확인하세요.', REQUEST_NOT_FOUND:'신청 내역을 찾을 수 없습니다.', REQUEST_STATE_CONFLICT:'이미 처리된 신청입니다. 목록을 다시 확인하세요.',
    ADMIN_ALREADY_CLAIMED: '최초 관리자가 이미 등록되어 있습니다.',
    ADMIN_CAP_EXCEEDED: '서버에서 승인한 최대 호출 수를 넘을 수 없습니다.',
    USER_NOT_FOUND: '회원이 존재하지 않습니다.',
    AUTH_REQUIRED: '로그인 정보를 확인하거나 다시 로그인하세요.',
    REGISTRATION_CONFLICT: '이미 등록된 사용자 이름입니다.',
    INVALID_INPUT: '입력을 확인하세요. 가입 비밀번호는 12~128자입니다.',
    AI_TIMEOUT: 'AI 응답이 지연됐습니다. 잠시 후 다시 보내세요.',
    AI_UNAVAILABLE: 'AI 서비스에 연결하지 못했습니다. 잠시 후 다시 보내세요.',
    AI_LIVE_NOT_ALLOWED: '실제 AI 사용이 승인된 계정이 아닙니다.',
    AI_BUDGET_EXHAUSTED: '승인된 AI 호출 한도를 모두 사용했습니다. 관리자에게 문의하세요.',
    AI_INPUT_LIMIT: '대화 입력 한도를 초과했습니다. 질문을 줄여 주세요.',
    AI_RATE_LIMIT: 'AI 요청이 많습니다. 잠시 후 다시 보내세요.',
    DB_UNAVAILABLE: '대화 저장소에 연결하지 못했습니다. 잠시 후 기록을 확인하세요.',
    CHAT_IN_PROGRESS: '이 계정에서 이전 질문을 처리 중입니다. 잠시 후 다시 보내세요.',
    SUBMISSION_CONFLICT: '질문을 변경한 후 다시 보내세요.',
  };
  if (error.message === 'AUTH_REQUIRED') reset();
  else if (['ACCOUNT_NOT_APPROVED','OWNER_FORBIDDEN','ADMIN_FORBIDDEN'].includes(error.message) && token && typeof workspaceRefreshAccess === 'function') void workspaceRefreshAccess();
  messages.CSRF_FORBIDDEN = '요청의 보안 확인이 만료됐습니다. 새로고침 후 다시 확인하세요.';
  messages.BROWSER_SESSION_REQUIRED = '브라우저 로그인 상태를 다시 확인하세요.';
  let message = Object.hasOwn(messages, error.message)
    ? messages[error.message]
    : '응답을 확인하지 못했습니다. 연결을 확인한 후 같은 질문을 다시 보내세요.';
  if (error.retryAfter) message += ' 권장 대기 시간 ' + error.retryAfter + '초.';
  if (error.requestId) message += ' 요청 ID ' + error.requestId;
  status(message);
}

function setBusy(value) {
  busy = value;
  for (const button of document.querySelectorAll('button')) button.disabled = value;
  byId('store-select').disabled = value;
  for (const el of document.querySelectorAll('#api-catalog-panel input,#api-catalog-panel select')) el.disabled = value;
  for (const el of document.querySelectorAll('#member-management-panel input,#member-management-panel select,#member-management-panel textarea,#member-profile-panel input,#member-profile-panel select,#member-profile-panel textarea')) el.disabled = value;
  for (const el of document.querySelectorAll('#customer-business-panel input,#customer-business-panel textarea,#customer-business-panel select,#share-store,#owner-notice input,#owner-notice textarea,#owner-notice select,#owner-contact-form input')) el.disabled = value;
  byId('question').readOnly = value;
  byId('owner-name').readOnly = value;
  byId('owner-description').readOnly = value;
  for (const el of document.querySelectorAll('#system-store-form input, #system-store-form textarea, #limit')) el.readOnly = value;
}

async function perform(action, nextFocus) {
  if (busy) return;
  setBusy(true);
  try {
    const focusTarget = await action();
    if (!nextFocus && typeof focusTarget === 'string') nextFocus = focusTarget;
  } catch (error) {
    showError(error);
  } finally {
    setBusy(false);
    if (nextFocus && token && !byId('chat').hidden) byId(nextFocus).focus();
  }
}

function showChat(row) {
  if (document.getElementById('turn-' + row.id)) return;
  const item = document.createElement('li');
  item.id = 'turn-' + row.id;
  const time = document.createElement('time');
  time.dateTime = row.created_at;
  time.textContent = dateFormat.format(new Date(row.created_at)) + ' (한국 시간)';
  const bubble = (text, kind, label) => {
    const wrap = document.createElement('div');
    wrap.className = 'message-row ' + kind;
    const avatar = document.createElement('span');
    avatar.className = 'message-avatar';
    avatar.setAttribute('aria-hidden', 'true');
    avatar.textContent = kind === 'user' ? '나' : 'AI';
    const content = document.createElement('p');
    content.className = 'message-bubble';
    content.setAttribute('aria-label', label);
    content.textContent = text;
    wrap.append(avatar, content);
    return wrap;
  };
  item.append(bubble(row.question, 'user', '질문'), bubble(row.answer, 'assistant', '응답'), time);
  byId('history').append(item);
  byId('empty').hidden = true;
  byId('messages').scrollTop = byId('messages').scrollHeight;
}

function setNavigation(open) {
  byId('sidebar').classList.toggle('mobile-open', open);
  byId('nav-toggle').setAttribute('aria-expanded', String(open));
  byId('nav-toggle').setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
}
function updateStore() {
  const selected = stores.find(s => String(s.store_id) === byId('store-select').value);
  byId('store-name').textContent = selected?.name || '등록 매장을 선택하세요';
  byId('side-store-name').textContent = selected?.name || '매장 선택';
  byId('header-store-name').textContent = selected?.name || 'Codyssey AI';
  byId('store-description').textContent = selected ? (selected.description || '등록된 매장 설명이 없습니다.') : '매장 정보가 등록되면 여기에서 확인할 수 있습니다.';
}
function renderStores(selected = '') {
  byId('store-select').replaceChildren(new Option('매장을 선택하세요', ''));
  for (const shop of stores) byId('store-select').append(new Option(shop.name, String(shop.store_id)));
  byId('store-select').value = selected;
  byId('store-more').hidden = nextStore === null;
  updateStore();
}
async function loadStores(after = 0) {
  const previous = byId('store-select').value;
  const result = await request('/api/stores?after=' + after, undefined, true);
  stores = after ? [...stores, ...result.stores] : result.stores;
  nextStore = result.next_after;
  renderStores(stores.some(s => String(s.store_id) === previous) ? previous : String(stores[0]?.store_id || ''));
  await syncCustomerCatalog();
}
async function showView(view) {
  if (!token) return;
  setNavigation(false);
  for (const btn of document.querySelectorAll('nav [data-view]')) {
    if (btn.dataset.view === view) btn.setAttribute('aria-current', 'page');
    else btn.removeAttribute('aria-current');
  }
  byId('service-notice').hidden = true;
  byId('customer-business-panel').hidden = true;
  const notices = {
    menu: ['메뉴 안내', '매장을 선택하면 등록된 메뉴와 가격을 확인할 수 있습니다.'],
    calendar: ['예약 안내', '매장을 선택하지 않으면 실제 예약이 생성되지 않습니다.'],
    bag: ['주문 안내', '매장을 선택하지 않으면 실제 주문이 생성되지 않습니다.'],
    faq: ['자주 묻는 질문', '매장을 선택하면 등록된 FAQ를 확인할 수 있습니다.'],
  };
  if (notices[view]) {
    byId('service-title').textContent = notices[view][0];
    byId('service-message').textContent = notices[view][1];
    byId('service-notice').hidden = false;
    if (selectedStoreId()) await showCustomerBusiness(view);
    return 'notice-close';
  } else if (view === 'store') {
    byId('store-info').scrollIntoView({block: 'nearest'});
    return 'store-select';
  } else return 'question';
}
byId('nav-toggle').addEventListener('click', () => setNavigation(!byId('sidebar').classList.contains('mobile-open')));
byId('store-select').addEventListener('change', () => perform(async () => { updateStore(); await syncCustomerCatalog(); await loadHistory(); }));
byId('store-more').addEventListener('click', () => perform(() => loadStores(nextStore)));
byId('notice-close').addEventListener('click', () => perform(() => showView('bot'), 'question'));
for (const btn of document.querySelectorAll('[data-view]')) btn.addEventListener('click', () => perform(() => showView(btn.dataset.view)));
for (const btn of document.querySelectorAll('[data-question]')) btn.addEventListener('click', () => {
  if (!token || busy) return;
  byId('question').value = btn.dataset.question;
  byId('question').focus();
});
byId('question').addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && event.keyCode !== 229) {
    event.preventDefault();
    if (!busy) byId('ask').requestSubmit();
  }
});

async function loadHistory() {
  const scope = chatScope();
  const rows = await request('/api/me/chats' + (scope ? '?store_id='+scope : ''), undefined, true);
  byId('history').replaceChildren();
  byId('empty').hidden = rows.length > 0;
  for (const row of rows) showChat(row);
}

async function loadProfile() {
  const p = await request('/api/me', undefined, true);
  currentProfile = p;
  byId('owner-return').hidden = p.role !== 'store_owner';
  byId('system-return').hidden = p.role !== 'system_admin';
  byId('profile').textContent = p.name + ' | 사용자 ID: ' + p.user_id + ' | ' +
    (p.is_admin ? '관리자' : p.role === 'store_owner' ? '점주' : '일반 회원') + ' | ' +
    (p.ai_mode === 'live' ? '실제 AI 모드' : '모의 AI 모드') + ' | ' + (p.live_allowed ? '실제 AI 승인됨' : '실제 AI 미승인');
  if (p.ai_fallback_enabled) {
    if (p.ai_mode === 'mock') setResponseMode('automatic', '자동 응답 모드');
    else setResponseMode('pending', p.live_allowed ? '인공지능 응답 대기' : '인공지능 미승인');
  } else {
    setResponseMode('pending', p.ai_mode === 'live' ? (p.live_allowed ? '실제 AI 승인' : '실제 AI 미승인') : '모의 AI');
  }
  if (p.is_admin || p.setup_available) document.querySelector('.account-card').open = true;
  byId('claim').hidden = !p.setup_available;
  if (!p.is_admin) { byId('admin').hidden = true; byId('members').replaceChildren(); }
  return p;
}
async function loadMembers(after = 0) {
  const data = await request('/api/admin/users?after=' + after, undefined, true);
  byId('quota').textContent = '누적 호출: ' + data.used + ' / ' + data.cap + ' (서버 상한 ' + data.hard_cap + ')';
  byId('limit').max = data.hard_cap;
  byId('limit').value = data.cap;
  if (!after) byId('members').replaceChildren();
  for (const u of data.users) {
    const li = document.createElement('li');
    const label = document.createElement('span');
    const roles = {customer:'고객', store_owner:'점주', system_admin:'시스템 관리자',super_admin:'최고관리자'};
    label.textContent = u.name + ' (#' + u.user_id + ') · ' + (roles[u.role] || '역할 미확인') + ' — ' + (u.live_allowed ? '승인' : '미승인');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = u.live_allowed ? '승인 해제' : '실제 AI 승인';
    btn.addEventListener('click', () => perform(async () => {
      await request('/api/admin/users/' + u.user_id + '/approval', {allowed: !u.live_allowed}, true);
      await loadProfile();
      await loadMembers();
      await refreshSystemOverview();
      status('권한을 변경했습니다.');
    }));
    li.append(label, btn);
    byId('members').append(li);
  }
  nextMember = data.next_after;
  byId('admin-more').hidden = nextMember === null;
}
function authenticate(register) {
  if (!byId('auth').reportValidity()) return;
  perform(async () => {
    const data = { name: byId('name').value, password: byId('password').value };
    try {
      if (register) {
        await request('/api/auth/register', data);
        status('가입했습니다. 로그인하세요.');
        byId('password').focus();
        return;
      }
      const destination = location.hash.slice(1) || 'home';
      const result = await request('/api/auth/login', data);
      token = result.token_type === 'cookie' ? 'cookie' : result.access_token;
      byId('auth').hidden = true;
      document.body.classList.add('signed-in');
      const profile = await loadProfile();
      if (profile.membership_enabled) await openMemberHome(profile);
      else if (profile.role === 'system_admin') await openSystemView(profile);
      else if (profile.role === 'store_owner') await openOwnerView(profile);
      else await openCustomerView();
      const destinationMessage = await workspaceOpenRequestedRoute(destination);
      status('로그인했습니다.' + (destinationMessage ? ' '+destinationMessage : ''));
    } catch (error) {
      // Loading a role view can fail after authentication succeeded. Keep a
      // usable sign-in form instead of leaving an empty or partial workspace.
      if (token && error.message !== 'AUTH_REQUIRED') workspaceFailure(error);
      else reset();
      throw error;
    } finally {
      byId('password').value = '';
    }
  }, 'question');
}

byId('auth').addEventListener('submit', (event) => {
  event.preventDefault();
  authenticate(false);
});
byId('register').addEventListener('click', () => {
  if (!configureMembershipSignup()) return;
  byId('signup-name').value = byId('name').value;
  byId('password').value = '';
  byId('auth').hidden = true;
  byId('signup').hidden = false;
  byId('signup-name').focus();
});
byId('signup-cancel').addEventListener('click', () => {
  byId('signup').reset();
  byId('signup').hidden = true;
  byId('auth').hidden = false;
  byId('name').focus();
});
byId('signup').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = byId('signup-name').value;
  const password = byId('signup-password').value;
  if (password !== byId('signup-confirm').value) { status('비밀번호가 일치하지 않습니다.'); return; }
  perform(async () => {
    try {
      const r = await request('/api/auth/register', {name, password, ...membershipSignupPayload()});
      byId('signup').reset();
      byId('signup').hidden = true;
      byId('auth').hidden = false;
      byId('name').value = name;
      byId('password').focus();
      status(r.membership_status ? '가입 신청 완료! 사용자 ID: '+r.user_id+' — 로그인하여 승인 상태를 확인하세요.' : '가입 완료! 사용자 ID: ' + r.user_id + ' — 로그인하세요.');
    } finally {
      byId('signup-password').value = '';
      byId('signup-confirm').value = '';
    }
  });
});
byId('profile-refresh').addEventListener('click', () => perform(loadProfile));
byId('claim').addEventListener('submit', e => {
  e.preventDefault();
  perform(async () => {
    try {
      await request('/api/admin/claim', {setup_token:byId('setup-token').value}, true);
      const profile = await loadProfile();
      await openSystemView(profile);
      status('최초 관리자로 등록되었습니다.');
    } finally { byId('setup-token').value = ''; }
  });
});
byId('admin-refresh').addEventListener('click', () => perform(() => loadMembers()));
byId('admin-more').addEventListener('click', () => perform(() => loadMembers(nextMember)));
byId('limit-form').addEventListener('submit', e => {
  e.preventDefault();
  perform(async () => {
    await request('/api/admin/limit', {cap:Number(byId('limit').value)}, true);
    await loadMembers();
    await refreshSystemOverview();
    status('호출 한도를 변경했습니다.');
  });
});
byId('logout').addEventListener('click', () => perform(async () => {
  await request('/api/auth/logout', {}, true);
  reset();
  status('로그아웃했습니다.');
}));
byId('refresh').addEventListener('click', () => perform(async () => {
  await loadHistory();
  status('기록을 확인했습니다.');
}));
byId('ask').addEventListener('submit', (event) => {
  event.preventDefault();
  if (!token) return;
  const question = byId('question').value.trim();
  if (!question) {
    status('질문을 입력하세요.');
    return;
  }
  perform(async () => {
    const scope = chatScope();
    if (pending?.question !== question || (pending?.store_id || null) !== scope) {
      pending = { question, submission_id: crypto.randomUUID(), ...(scope ? {store_id:scope, share_with_store:true} : {}) };
    }
    status('답변을 기다리는 중입니다.');
    const showSource = currentProfile?.ai_fallback_enabled;
    if (showSource) setResponseMode('pending', '응답 확인 중');
    let result;
    try {
      result = await request('/api/chat', pending, true);
    } catch (error) {
      if (showSource && token && error.message !== 'SESSION_CHANGED') setResponseMode('failed', '응답 실패');
      throw error;
    }
    showChat(result.chat);
    pending = null;
    byId('question').value = '';
    if (result.response_source === 'ai') {
      setResponseMode('ai', '인공지능 응답');
      status('인공지능 응답을 저장했습니다.');
    } else if (result.response_source === 'automatic') {
      setResponseMode('automatic', '자동 응답');
      status('자동 응답을 저장했습니다. 인공지능 모델은 사용하지 않았습니다.');
    } else if (result.response_source === 'saved') {
      setResponseMode('pending', '저장된 응답');
      status('저장된 응답을 확인했습니다.');
    } else {
      status('답변을 저장했습니다.');
    }
  }, 'question');
});
