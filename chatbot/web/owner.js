'use strict';
// Shared authenticated request and session lifecycle live in chat.js.
// Authorization is enforced again by the owner API, never by UI visibility alone.
let ownerStore = null;
const ownerNotices = Object.freeze({
  chat: ['고객 대화', '매장별 대화 저장과 조회가 아직 연결되지 않았습니다. 개인 또는 다른 매장 대화는 가져오지 않습니다.'],
  menu: ['메뉴 관리', '메뉴 데이터 관리 기능은 연동 준비 중입니다.'],
  reservation: ['예약 관리', '예약 데이터가 아직 연결되지 않았습니다. 실제 예약을 생성하거나 변경하지 않습니다.'],
  order: ['주문 관리', '주문 데이터가 아직 연결되지 않았습니다. 실제 주문·결제·처리를 수행하지 않습니다.'],
  faq: ['FAQ 관리', '매장별 FAQ 데이터 관리 기능은 연동 준비 중입니다.'],
  ai: ['AI 설정', '매장별 AI 응답 설정은 연동 준비 중입니다. 기존 시스템 AI 호출 한도와 승인 정책을 유지합니다.'],
  stats: ['통계', '매장별 통계 집계 연결 준비 중입니다. 예시 수치를 표시하지 않습니다.'],
});
function setOwnerNavigation(open) {
  byId('owner-sidebar').classList.toggle('mobile-open', open);
  byId('owner-nav-toggle').setAttribute('aria-expanded', String(open));
  byId('owner-nav-toggle').setAttribute('aria-label', open ? '점주 메뉴 닫기' : '점주 메뉴 열기');
}
function selectOwnerPanel(view, focus = true) {
  if (!ownerStore || byId('owner-dashboard').hidden) return;
  setOwnerNavigation(false);
  byId('owner-overview').hidden = view !== 'home';
  byId('owner-profile-panel').hidden = view !== 'store';
  byId('owner-notice').hidden = !Object.hasOwn(ownerNotices, view);
  for (const button of document.querySelectorAll('#owner-dashboard nav [data-owner-view]')) {
    if (button.dataset.ownerView === view) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  }
  if (Object.hasOwn(ownerNotices, view)) {
    const [title, description] = ownerNotices[view];
    byId('owner-notice-title').textContent = title;
    byId('owner-notice-message').textContent = description;
    if (focus) byId('owner-notice-title').focus();
  } else if (focus) {
    byId(view === 'store' ? 'owner-name' : 'owner-title').focus();
  }
}
function renderOwnerStore(shop) {
  ownerStore = shop;
  byId('owner-header-name').textContent = shop.name;
  byId('owner-side-name').textContent = shop.name;
  byId('owner-store-id').textContent = String(shop.store_id);
  byId('owner-name').value = shop.name;
  byId('owner-description').value = shop.description;
}
function clearOwnerView() {
  ownerStore = null;
  byId('owner-dashboard').hidden = true;
  byId('owner-overview').hidden = false;
  byId('owner-profile-panel').hidden = true;
  byId('owner-notice').hidden = true;
  byId('owner-form').reset();
  byId('owner-header-name').textContent = '내 매장';
  byId('owner-side-name').textContent = '내 매장';
  byId('owner-store-id').textContent = '—';
  byId('owner-greeting').textContent = '고객 문의와 매장 정보를 한곳에서 관리하세요.';
  byId('owner-notice-title').textContent = '';
  byId('owner-notice-message').textContent = '';
  setOwnerNavigation(false);
}
async function openOwnerView(profile) {
  if (!token || profile?.role !== 'store_owner') throw new RequestError('OWNER_FORBIDDEN');
  // The server determines the store from the bearer session. No store ID is sent.
  const shop = await request('/api/owner/store', undefined, true);
  if (shop.store_id !== profile.store_id) throw new RequestError('OWNER_FORBIDDEN');
  byId('chat').hidden = true;
  byId('owner-dashboard').hidden = false;
  renderOwnerStore(shop);
  byId('owner-greeting').textContent = profile.name + '님, 고객 문의와 매장 정보를 한곳에서 관리하세요.';
  selectOwnerPanel('home', false);
  byId('owner-title').focus();
}
async function openCustomerView() {
  await loadHistory();
  await loadStores();
  clearOwnerView();
  clearSystemView();
  byId('chat').hidden = false;
  byId('owner-return').hidden = currentProfile?.role !== 'store_owner';
  byId('system-return').hidden = currentProfile?.role !== 'system_admin';
}
for (const button of document.querySelectorAll('[data-owner-view]')) {
  button.addEventListener('click', () => { if (!busy) selectOwnerPanel(button.dataset.ownerView); });
}
byId('owner-nav-toggle').addEventListener('click', () => setOwnerNavigation(!byId('owner-sidebar').classList.contains('mobile-open')));
byId('owner-reload').addEventListener('click', () => perform(async () => {
  const shop = await request('/api/owner/store', undefined, true);
  if (shop.store_id !== currentProfile?.store_id) throw new RequestError('OWNER_FORBIDDEN');
  renderOwnerStore(shop);
  status('매장 정보를 확인했습니다.');
}));
byId('owner-form').addEventListener('submit', event => {
  event.preventDefault();
  if (!ownerStore || !token || byId('owner-dashboard').hidden) return;
  const name = byId('owner-name').value.trim();
  const description = byId('owner-description').value.trim();
  if (!name) { status('매장 이름을 입력하세요.'); byId('owner-name').focus(); return; }
  perform(async () => {
    const shop = await request('/api/owner/store', {name, description}, true, 'PUT');
    if (shop.store_id !== currentProfile?.store_id) throw new RequestError('OWNER_FORBIDDEN');
    renderOwnerStore(shop);
    status('매장 정보를 저장했습니다.');
  });
});
byId('owner-return').addEventListener('click', () => perform(async () => {
  const profile = await loadProfile();
  await openOwnerView(profile);
  status('점주 관리 화면입니다.');
}));
byId('owner-customer').addEventListener('click', () => perform(async () => {
  await openCustomerView();
  status('고객 상담 화면입니다.');
}, 'question'));
byId('owner-logout').addEventListener('click', () => perform(async () => {
  await request('/api/auth/logout', {}, true);
  reset();
  status('로그아웃했습니다.');
}));
