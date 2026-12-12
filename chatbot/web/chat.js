'use strict';

const byId = (id) => document.getElementById(id);
const status = (message) => { byId('status').textContent = message; };
const dateFormat = new Intl.DateTimeFormat('ko', { dateStyle: 'medium', timeStyle: 'short' });
let token = '';
let busy = false;
let pending = null;

class RequestError extends Error {
  constructor(code, requestId, retryAfter) {
    super(code);
    this.requestId = requestId;
    this.retryAfter = retryAfter;
  }
}

async function request(path, body, authenticated = false) {
  const headers = {};
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (authenticated) headers.Authorization = 'Bearer ' + token;
  const response = await fetch(path, {
    method: body === undefined ? 'GET' : 'POST',
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: 'no-store',
    credentials: 'same-origin',
    signal: AbortSignal.timeout(60000),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new RequestError(error.detail, error.request_id, response.headers.get('Retry-After'));
  }
  return response.status === 204 ? null : response.json();
}

function reset() {
  token = '';
  pending = null;
  byId('chat').hidden = true;
  byId('auth').hidden = false;
  byId('history').replaceChildren();
  byId('question').value = '';
  byId('empty').hidden = false;
  byId('name').focus();
}

function showError(error) {
  const messages = {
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
  byId('question').readOnly = value;
}

async function perform(action, nextFocus) {
  if (busy) return;
  setBusy(true);
  try {
    await action();
  } catch (error) {
    showError(error);
  } finally {
    setBusy(false);
    if (nextFocus && token) byId(nextFocus).focus();
  }
}

function showChat(row) {
  if (document.getElementById('turn-' + row.id)) return;
  const item = document.createElement('li');
  item.id = 'turn-' + row.id;
  const time = document.createElement('time');
  time.dateTime = row.created_at;
  time.textContent = dateFormat.format(new Date(row.created_at));
  const question = document.createElement('p');
  question.textContent = '질문: ' + row.question;
  const answer = document.createElement('p');
  answer.textContent = '응답: ' + row.answer;
  item.append(time, question, answer);
  byId('history').append(item);
  byId('empty').hidden = true;
}

async function loadHistory() {
  const rows = await request('/api/me/chats', undefined, true);
  byId('history').replaceChildren();
  byId('empty').hidden = rows.length > 0;
  for (const row of rows) showChat(row);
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
      const result = await request('/api/auth/login', data);
      token = result.access_token;
      byId('auth').hidden = true;
      byId('chat').hidden = false;
      await loadHistory();
      status('로그인했습니다.');
    } finally {
      byId('password').value = '';
    }
  }, 'question');
}

byId('auth').addEventListener('submit', (event) => {
  event.preventDefault();
  authenticate(false);
});
byId('register').addEventListener('click', () => authenticate(true));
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
    if (pending?.question !== question) {
      pending = { question, submission_id: crypto.randomUUID() };
    }
    status('답변을 기다리는 중입니다.');
    const result = await request('/api/chat', pending, true);
    showChat(result.chat);
    pending = null;
    byId('question').value = '';
    status('답변을 저장했습니다.');
  }, 'question');
});
