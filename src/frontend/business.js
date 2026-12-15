// Store catalog, consent-scoped chat, reservation/order and owner workflows.
'use strict';
// Customer public catalog, explicitly shared chat scope, internal requests and owner operations.
let customerCatalog=null, ownerCatalog=null, ownerActivity=null, editingMenu=null, editingFaq=null;
let ownerBusinessView='home';
const requestDrafts=new Map();
const krNumber=new Intl.NumberFormat('ko-KR');
const businessTime=new Intl.DateTimeFormat('ko-KR',{dateStyle:'short',timeStyle:'short',timeZone:'Asia/Seoul'});
const stateNames={pending:'접수 대기',accepted:'점주 승인',rejected:'거절',completed:'처리 완료',cancelled:'취소'};
function selectedStoreId(){const value=Number(byId('store-select').value);return Number.isSafeInteger(value)&&value>0?value:null;}
function chatScope(){return byId('share-store').checked && customerCatalog?.store_id===selectedStoreId()?selectedStoreId():null;}
function listText(list, lines){
  list.replaceChildren();
  for(const line of lines){const li=document.createElement('li');li.textContent=line;list.append(li);}
}
function lineButton(label,handler){const b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',()=>perform(handler));return b;}
function clearChatScope(){
  byId('history').replaceChildren();byId('empty').hidden=false;byId('question').value='';pending=null;
}
function clearCustomerBusiness(){
  customerCatalog=null;requestDrafts.clear();
  byId('share-store').checked=false;byId('share-store-label').hidden=true;
  byId('customer-business-panel').hidden=true;byId('customer-request-panel').hidden=true;
  for(const id of ['public-menu','customer-catalog-list','customer-request-list','order-menu'])byId(id).replaceChildren();
  for(const id of ['public-hours','public-address','public-phone'])byId(id).textContent='미등록';
  byId('public-menu-empty').hidden=false;
  byId('customer-reservation-form').reset();byId('customer-order-form').reset();
}
function renderPublicCatalog(data){
  customerCatalog=data;
  for(const k of ['hours','address','phone'])byId('public-'+k).textContent=data?.[k]||'미등록';
  const menu=data?.menu||[];
  const list=byId('public-menu');
  list.replaceChildren();
  for(const item of menu.slice(0,3)){
    const li=document.createElement('li'),art=document.createElement('span'),name=document.createElement('strong'),price=document.createElement('small');
    art.className='menu-tile-art';art.setAttribute('aria-hidden','true');art.textContent='☕';
    name.textContent=item.name;price.textContent=krNumber.format(item.price)+'원';
    li.append(art,name,price);list.append(li);
  }
  byId('public-menu-empty').hidden=menu.length>0;
  byId('share-store-label').hidden=!data;
}
// A failed same-store refresh must not silently change the chat scope.
function invalidateCustomerCatalog(){
  byId('share-store').checked=false;
  clearChatScope();
  byId('service-notice').hidden=true;
  byId('customer-business-panel').hidden=true;
  renderPublicCatalog(null);
}
async function syncCustomerCatalog(){
  const sid=selectedStoreId();
  const same=Boolean(sid && customerCatalog?.store_id===sid);
  if(!same)invalidateCustomerCatalog();
  if(!sid)return;
  try{
    const data=await request('/api/stores/'+sid+'/catalog',undefined,true);
    if(data.store_id!==sid)throw new RequestError('STORE_NOT_FOUND');
    renderPublicCatalog(data);
  }catch(error){
    // Keep the last confirmed catalog/consent/history for transient errors
    // on the same store; never keep a deleted store or a different scope.
    if(error.message==='STORE_NOT_FOUND' || error.message==='AUTH_REQUIRED')invalidateCustomerCatalog();
    throw error;
  }
}
byId('share-store').addEventListener('change',()=>perform(async()=>{
  if(!customerCatalog)byId('share-store').checked=false;
  clearChatScope();await loadHistory();
  status(chatScope()?'매장 상담으로 전환했습니다. 해당 매장과 문답을 공유합니다.':'일반 상담으로 전환했습니다.');
}));
function requestLabel(r){
  const d=r.details;
  const item=r.kind==='reservation'?'예약 '+businessTime.format(new Date(d.requested_at))+' · '+d.guests+'명':'주문 '+d.name+' × '+d.quantity+' · '+krNumber.format(d.total)+'원';
  return '#'+r.id+' · '+item+' · '+(stateNames[r.state]||r.state)+(d.note?' · '+d.note:'');
}
async function renderCustomerRequests(){
  const sid=selectedStoreId();
  const data=await request('/api/me/store-requests?sid='+sid,undefined,true);
  const list=byId('customer-request-list');list.replaceChildren();
  const kind=byId('customer-reservation-form').hidden?'order':'reservation';
  for(const r of data.requests.filter(x=>x.kind===kind)){
    const li=document.createElement('li');const span=document.createElement('span');span.textContent=requestLabel(r);li.append(span);
    if(r.state==='pending')li.append(lineButton('신청 취소',async()=>{await request('/api/me/store-requests/'+r.id+'/cancel',{},true);await renderCustomerRequests();status('신청을 취소했습니다.');}));
    list.append(li);
  }
  if(!list.children.length)listText(list,['등록된 신청이 없습니다.']);
  if(data.truncated){const li=document.createElement('li');li.textContent='최근 100건만 표시합니다.';list.append(li);}
}
async function showCustomerBusiness(view){
  const sid=selectedStoreId();
  const data=await request('/api/stores/'+sid+'/catalog',undefined,true);renderPublicCatalog(data);
  byId('customer-business-panel').hidden=false;
  byId('customer-reservation-form').hidden=view!=='calendar';
  byId('customer-order-form').hidden=view!=='bag';
  byId('customer-request-panel').hidden=!['calendar','bag'].includes(view);
  byId('customer-catalog-list').replaceChildren();
  if(view==='menu'){
    byId('service-message').textContent='현재 등록된 판매 가능 메뉴입니다.';
    listText(byId('customer-catalog-list'),data.menu.length?data.menu.map(m=>m.name+' · '+krNumber.format(m.price)+'원'):['판매 가능 메뉴가 없습니다.']);
  }else if(view==='faq'){
    byId('service-message').textContent='점주가 등록한 공개 질문과 답변입니다.';
    listText(byId('customer-catalog-list'),data.faq.length?data.faq.map(f=>f.question+' — '+f.answer):['등록된 FAQ가 없습니다.']);
  }else if(view==='calendar'){
    byId('service-message').textContent='매장에 내부 예약 신청을 보냅니다. 점주 승인 전까지 확정되지 않으며 외부 예약 연동은 없습니다.';
    await renderCustomerRequests();
  }else if(view==='bag'){
    byId('service-message').textContent='매장에 내부 주문 요청을 보냅니다. 결제·배송은 연결되지 않습니다.';
    byId('order-menu').replaceChildren(new Option('메뉴 선택',''));
    for(const item of data.menu)byId('order-menu').append(new Option(item.name+' · '+krNumber.format(item.price)+'원',item.id));
    await renderCustomerRequests();
  }
}
async function submitBusinessRequest(body){
  const sid=selectedStoreId();
  if(!sid)throw new RequestError('STORE_NOT_FOUND');
  const fingerprint=JSON.stringify({sid,...body});
  if(!requestDrafts.has(fingerprint)){
    if(requestDrafts.size>=30)requestDrafts.delete(requestDrafts.keys().next().value);
    requestDrafts.set(fingerprint,crypto.randomUUID());
  }
  const r=await request('/api/stores/'+sid+'/requests',{...body,request_key:requestDrafts.get(fingerprint)},true);
  requestDrafts.delete(fingerprint);
  const form = byId(body.kind==='reservation'?'customer-reservation-form':'customer-order-form');
  form.reset();
  status('신청 #'+r.id+' · '+stateNames[r.state]+' (외부 결제·확정 아님)');
  try { await renderCustomerRequests(); } catch (err) { if(err.message==='AUTH_REQUIRED')throw err; status('신청 #'+r.id+' 접수 확인 · 목록 조회 실패. 다시 신청하지 말고 목록을 새로 여세요.'); }
}
byId('customer-reservation-form').addEventListener('submit',e=>{
  e.preventDefault();
  perform(()=>submitBusinessRequest({kind:'reservation',requested_at:byId('reservation-when').value+':00+09:00',guests:Number(byId('reservation-guests').value),note:byId('reservation-note').value}));
});
byId('customer-order-form').addEventListener('submit',e=>{
  e.preventDefault();
  const item=customerCatalog?.menu.find(m=>m.id===byId('order-menu').value);
  if(!item){status('판매 가능 메뉴를 선택하세요.');return;}
  perform(()=>submitBusinessRequest({kind:'order',menu_id:item.id,quantity:Number(byId('order-quantity').value),expected_price:item.price,note:byId('order-note').value}));
});
function resetMenuForm(){editingMenu=null;byId('owner-menu-form').reset();}
function resetFaqForm(){editingFaq=null;byId('owner-faq-form').reset();}
function clearOwnerBusiness(){
  ownerCatalog=null;ownerActivity=null;ownerBusinessView='home';resetMenuForm();resetFaqForm();
  byId('owner-contact-form').reset();byId('owner-ai-form').reset();
  for(const id of ['owner-menu-list','owner-faq-list','owner-activity-list','owner-request-list','owner-recent','owner-trend'])byId(id).replaceChildren();
  for(const id of ['owner-chats-today','owner-reservations-today','owner-orders-today'])byId(id).textContent='—';
  byId('owner-recent-empty').hidden=false;
  for(const id of ['owner-menu-panel','owner-faq-panel','owner-ai-panel','owner-activity-panel','owner-requests-panel'])byId(id).hidden=true;
}
function renderOwnerActivity(data){
  ownerActivity=data;
  byId('owner-chats-today').textContent=data.saved_chats_today+'건';
  byId('owner-reservations-today').textContent=data.reservations_today+'건';
  byId('owner-orders-today').textContent=data.orders_today+'건';
  const trend=byId('owner-trend');
  const chart=chartNode('svg',{viewBox:'0 0 640 230',role:'img','aria-label':'최근 7일 매장 공유 문답 건수'});
  renderDailyChart(chart,data.daily_saved_chats);
  trend.replaceChildren(chart);
  const summary=document.createElement('p');
  summary.className='owner-trend-summary';
  summary.textContent=data.daily_saved_chats.map(d=>d.date.slice(5)+' '+d.count+'건').join(' · ');
  trend.append(summary);
  const fmt=r=>businessTime.format(new Date(r.created_at))+' · '+r.question+' / '+r.answer;
  const recent=byId('owner-recent');recent.replaceChildren();
  for(const row of data.recent.slice(0,3)){
    const li=document.createElement('li'),badge=document.createElement('span'),question=document.createElement('strong'),time=document.createElement('time');
    badge.className='recent-avatar';badge.setAttribute('aria-hidden','true');badge.textContent='Q';
    question.textContent=row.question;time.dateTime=row.created_at;time.textContent=businessTime.format(new Date(row.created_at));
    li.append(badge,question,time);recent.append(li);
  }
  byId('owner-recent-empty').hidden=data.recent.length>0;
  recent.closest('.owner-empty').classList.toggle('has-inquiries',data.recent.length>0);
  listText(byId('owner-activity-list'),data.recent.length?data.recent.map(fmt):['공유된 고객 문의가 없습니다.']);
}
async function refreshOwnerActivity(){
  const data=await request('/api/owner/activity',undefined,true);
  if(data.store_id!==ownerStore?.store_id)throw new RequestError('OWNER_FORBIDDEN');
  renderOwnerActivity(data);
}
function renderOwnerCatalog(data){
  ownerCatalog=data;
  for(const key of ['hours','address','phone'])byId('owner-'+key).value=data[key];
  byId('owner-tone').value=data.tone;
  const menu=byId('owner-menu-list');menu.replaceChildren();
  for(const m of data.menu){
    const li=document.createElement('li'),span=document.createElement('span');span.textContent=m.name+' · '+krNumber.format(m.price)+'원 · '+(m.available?'판매 가능':'판매 중지');
    li.append(span,lineButton('수정',async()=>{editingMenu=m.id;byId('owner-item-name').value=m.name;byId('owner-item-price').value=m.price;byId('owner-item-available').checked=m.available;}),lineButton('메뉴 삭제',async()=>{if(confirm('이 메뉴를 삭제하시겠습니까?'))await saveOwnerCatalog({menu:ownerCatalog.menu.filter(x=>x.id!==m.id)});}));
    menu.append(li);
  }
  if(!data.menu.length)listText(menu,['등록된 메뉴가 없습니다.']);
  const faq=byId('owner-faq-list');faq.replaceChildren();
  data.faq.forEach((f,i)=>{
    const li=document.createElement('li'),span=document.createElement('span');span.textContent=f.question+' — '+f.answer;
    li.append(span,lineButton('수정',async()=>{editingFaq=i;byId('owner-faq-question').value=f.question;byId('owner-faq-answer').value=f.answer;}),lineButton('FAQ 삭제',async()=>{if(confirm('이 FAQ를 삭제하시겠습니까?'))await saveOwnerCatalog({faq:ownerCatalog.faq.filter((_,j)=>j!==i)});}));
    faq.append(li);
  });
  if(!data.faq.length)listText(faq,['등록된 FAQ가 없습니다.']);
}
async function loadOwnerCatalog(){
  const data=await request('/api/owner/catalog',undefined,true);
  if(data.store_id!==ownerStore?.store_id)throw new RequestError('OWNER_FORBIDDEN');
  resetMenuForm();resetFaqForm();renderOwnerCatalog(data);
}
async function saveOwnerCatalog(changes){
  if(!ownerCatalog||!ownerStore)throw new RequestError('OWNER_FORBIDDEN');
  const {store_id,...body}=ownerCatalog;
  const data=await request('/api/owner/catalog',{...body,...changes},true,'PUT');
  if(data.store_id!==ownerStore.store_id)throw new RequestError('OWNER_FORBIDDEN');
  resetMenuForm();resetFaqForm();renderOwnerCatalog(data);status('매장 설정을 저장했습니다.');
}
byId('owner-menu-cancel').addEventListener('click',resetMenuForm);
byId('owner-faq-cancel').addEventListener('click',resetFaqForm);
byId('owner-menu-form').addEventListener('submit',e=>{
  e.preventDefault();perform(async()=>{
    const id=editingMenu||crypto.randomUUID(),item={id,name:byId('owner-item-name').value.trim(),price:Number(byId('owner-item-price').value),available:byId('owner-item-available').checked};
    const menu=editingMenu?ownerCatalog.menu.map(m=>m.id===id?item:m):[...ownerCatalog.menu,item];
    await saveOwnerCatalog({menu});
  });
});
byId('owner-faq-form').addEventListener('submit',e=>{
  e.preventDefault();perform(async()=>{
    const item={question:byId('owner-faq-question').value.trim(),answer:byId('owner-faq-answer').value.trim()};
    const faq=editingFaq===null?[...ownerCatalog.faq,item]:ownerCatalog.faq.map((f,i)=>i===editingFaq?item:f);
    await saveOwnerCatalog({faq});
  });
});
byId('owner-contact-form').addEventListener('submit',e=>{e.preventDefault();perform(()=>saveOwnerCatalog({hours:byId('owner-hours').value,address:byId('owner-address').value,phone:byId('owner-phone').value}));});
byId('owner-ai-form').addEventListener('submit',e=>{e.preventDefault();perform(()=>saveOwnerCatalog({tone:byId('owner-tone').value}));});
async function loadOwnerRequests(){
  const data=await request('/api/owner/requests',undefined,true);
  const list=byId('owner-request-list');list.replaceChildren();
  for(const r of data.requests.filter(r=>r.kind===ownerBusinessView)){
    const li=document.createElement('li'),span=document.createElement('span');span.textContent=requestLabel(r);li.append(span);
    const next=r.state==='pending'?['accepted','rejected']:r.state==='accepted'?['completed','cancelled']:[];
    for(const state of next)li.append(lineButton(stateNames[state],async()=>{
      await request('/api/owner/requests/'+r.id,{state},true,'PUT');
      await loadOwnerRequests();await refreshOwnerActivity();status('신청 상태를 변경했습니다.');
    }));
    list.append(li);
  }
  if(!list.children.length)listText(list,['등록된 신청이 없습니다.']);
  if(data.truncated){const li=document.createElement('li');li.textContent='최근 100건만 표시합니다.';list.append(li);}
}
async function loadOwnerBusiness(view){
  ownerBusinessView=view;
  for(const id of ['owner-menu-panel','owner-faq-panel','owner-ai-panel','owner-activity-panel','owner-requests-panel'])byId(id).hidden=true;
  if(['store','menu','faq','ai'].includes(view))await loadOwnerCatalog();
  if(['home','chat','stats'].includes(view))await refreshOwnerActivity();
  if(['reservation','order'].includes(view)){await loadOwnerRequests();byId('owner-requests-panel').hidden=false;}
  if(['menu','faq','ai'].includes(view))byId('owner-'+view+'-panel').hidden=false;
  if(['chat','stats'].includes(view))byId('owner-activity-panel').hidden=false;
  if(view==='stats'&&ownerActivity){listText(byId('owner-activity-list'),['오늘 공유 문답 '+ownerActivity.saved_chats_today+'건 · 예약 접수 '+ownerActivity.reservations_today+'건 · 주문 접수 '+ownerActivity.orders_today+'건',...ownerActivity.daily_saved_chats.map(d=>d.date+' · '+d.count+'건'),'AI 응답률 미측정']);}
}
