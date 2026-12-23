// 이 파일은 앱 빌드에만 포함한다. 세션과 인증 헤더는 기기에서 관리한다.
const nativeRequests = new Map();
let sequence = 0;
window.receivePlannerResponse = (id, response) => {
  nativeRequests.get(id)?.(response);
  nativeRequests.delete(id);
};
async function sendNative(command, options = {}) {
  const request = { command, ...options };
  let response;
  if (window.AndroidPlanner) {
    const id = ++sequence;
    response = await new Promise(resolve => {
      nativeRequests.set(id, resolve);
      window.AndroidPlanner.postMessage(JSON.stringify({ id, ...request }));
    });
  } else {
    response = await window.webkit.messageHandlers.planner.postMessage(request);
  }
  if (response.expired) throw new SessionExpired();
  if (response.error) throw new RequestError(response.error, response.status, response.code);
  return response.value;
}

window.nativePlanner = {
  async connect() {
    const info = await sendNative('account');
    const client = Object.create(Cloud.prototype);
    Object.defineProperties(client, {
      signedIn: { value: true }, accountID: { value: info.id }, accountLabel: { value: info.label },
    });
    client.logout = () => sendNative('logout');
    client.signupRequests = () => client.rpc('todo_signup_requests_for_admin');
    client.approveSignup = requestID => client.rpc('todo_approve_signup', { request_id: requestID });
    client.rest = (target, { method = 'GET', body } = {}) => {
      const [path, query] = target.split('?');
      return sendNative('request', { path, method, filters: Object.fromEntries(new URLSearchParams(query)),
        ...(body === undefined ? {} : { body }) });
    };
    const theme = themePicker.querySelector('input[value="' + info.theme + '"]');
    if (theme) { theme.checked = true; updateTheme(); }
    return client;
  },
  holidays: () => sendNative('holidays'),
  theme: value => sendNative('theme', { value }),
  fallback: () => sendNative('fallback'),
  ready: () => sendNative('ready'),
};

const nativeSettings = document.createElement('button');
nativeSettings.textContent = window.AndroidPlanner ? '앱 업데이트 확인' : '기기 설정 및 가져오기';
nativeSettings.onclick = () => {
  document.getElementById('settings-dialog').close();
  void sendNative('settings');
};
document.getElementById('refresh').after(nativeSettings);
window.addEventListener('pagehide', () => void memo.flush());
document.addEventListener('visibilitychange', () => { if (document.hidden) void memo.flush(); });
