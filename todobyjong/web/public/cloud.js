export class SessionExpired extends Error {
  constructor() { super('로그인이 만료됐어요. 다시 로그인해 주세요.'); }
}

class RequestError extends Error {
  constructor(message, status, code) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

async function jsonRequest(url, { method = 'GET', headers = {}, body } = {}) {
  let response;
  try {
    response = await fetch(url, {
      method,
      headers: body === undefined ? headers : { ...headers, 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: 'no-store',
      signal: AbortSignal.timeout(20000),
    });
  } catch {
    throw new Error('서버에 연결할 수 없어요. 인터넷 연결을 확인해 주세요.');
  }
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    throw new RequestError(result?.message ?? result?.msg, response.status, result?.code ?? result?.error_code);
  }
  return result;
}

export async function connectCloud() {
  const config = await jsonRequest('/api/config');
  if (!/^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(config?.url ?? '') || !config?.key?.startsWith('sb_publishable_')) {
    throw new Error('동기화 주소를 확인할 수 없어요.');
  }
  return new Cloud(config);
}

class Cloud {
  constructor({ url, key }) {
    this.url = url;
    this.headers = { apikey: key };
    this.storageKey = `todobyjong-session:${url}`;
    try { this.session = JSON.parse(sessionStorage.getItem(this.storageKey)); } catch { this.session = null; }
  }

  get accountLabel() { return this.session?.login_id ?? this.session?.user?.email ?? ''; }
  get accountID() { return this.session?.user?.id; }
  get signedIn() { return Boolean(this.session?.refresh_token); }

  setSession(session) {
    this.session = session;
    if (session) sessionStorage.setItem(this.storageKey, JSON.stringify(session));
    else sessionStorage.removeItem(this.storageKey);
  }

  async login(identifier, password) {
    try {
      const session = identifier.includes('@')
        ? await this.token('password', { email: identifier, password })
        : await jsonRequest('/api/login', { method: 'POST', body: { identifier, password } });
      this.setSession(session);
    } catch (error) {
      if (error.status === 400 || error.status === 401) throw new Error('아이디와 비밀번호를 확인해 주세요.');
      if (error.status === 429) throw new Error('로그인 시도가 많아요. 잠시 후 다시 시도해 주세요.');
      throw error;
    }
  }

  async signUp(identifier, password) {
    try {
      await jsonRequest('/api/signup', { method: 'POST', body: { identifier, password } });
    } catch (error) {
      if (error.code === 'invalid_signup') throw new Error('다른 아이디를 사용하거나 비밀번호 길이를 확인해 주세요.');
      if (error.code === 'weak_password') throw new Error('더 강한 비밀번호를 사용해 주세요.');
      if (error.status === 429) throw new Error('가입 요청이 많아요. 잠시 후 다시 시도해 주세요.');
      if (error.status === 503) throw new Error('지금은 가입을 신청할 수 없어요. 잠시 후 다시 시도해 주세요.');
      throw error;
    }
  }

  token(grant, body) {
    return jsonRequest(`${this.url}/auth/v1/token?grant_type=${grant}`, { method: 'POST', headers: this.headers, body });
  }

  async refresh() {
    if (!this.signedIn) throw new SessionExpired();
    this.refreshing ??= (async () => {
      try {
        const { refresh_token, login_id } = this.session;
        const refreshed = await this.token('refresh_token', { refresh_token });
        this.setSession({ ...refreshed, login_id });
      }
      catch (error) {
        if ([400, 401, 403].includes(error.status)) {
          this.setSession(null);
          throw new SessionExpired();
        }
        throw error;
      } finally { this.refreshing = null; }
    })();
    await this.refreshing;
  }

  async logout() {
    if (this.refreshing) await this.refreshing.catch(() => {});
    try {
      if (this.signedIn) {
        await jsonRequest(`${this.url}/auth/v1/logout?scope=local`, {
          method: 'POST', headers: { ...this.headers, Authorization: `Bearer ${this.session.access_token}` },
        });
      }
    } finally { this.setSession(null); }
  }

  async rpc(name, body = {}) {
    try { return await this.rest(`rpc/${name}`, { method: 'POST', body }); }
    catch (error) {
      if (error.code === '23505') throw new Error('같은 이름의 카테고리가 있어요.');
      throw error;
    }
  }

  table(name, query = {}, options = {}) {
    return this.rest(`${name}?${new URLSearchParams(query)}`, options);
  }

  rest(path, options = {}) {
    return this.authenticatedRequest(`${this.url}/rest/v1/${path}`, {
      ...options, headers: { ...options.headers, ...this.headers },
    });
  }

  signupRequests() {
    return this.authenticatedRequest('/api/admin/signup-requests');
  }

  approveSignup(requestID) {
    return this.authenticatedRequest('/api/admin/approve-signup', {
      method: 'POST', body: { request_id: requestID },
    });
  }

  async authenticatedRequest(url, options = {}) {
    if (!this.signedIn) throw new SessionExpired();
    if (this.session.expires_at <= Date.now() / 1000 + 45) await this.refresh();
    const call = () => jsonRequest(url, {
      ...options, headers: { ...options.headers, Authorization: `Bearer ${this.session.access_token}` },
    });
    try { return await call(); }
    catch (error) {
      if (error.status !== 401) throw error;
      await this.refresh();
      return await call();
    }
  }

  async snapshot() {
    try { return await this.rpc('todo_snapshot_v2'); }
    catch (error) {
      if (error.code !== 'PGRST202') throw error;
      return this.rpc('todo_snapshot');
    }
  }
  async moveTaskCategory(task, category, anchor, placement) {
    if (anchor) {
      try {
        await this.rpc('todo_drop_task_category', { payload: {
          id: task.id, source_category: task.category_id, target_category: category,
          source_day: task.due_date, anchor_id: anchor, placement,
        } });
        return;
      } catch (error) {
        if (error.code !== 'PGRST202') throw error;
      }
    }
    const changed = await this.table('todo_tasks', {
      select: 'id', id: `eq.${task.id}`, due_date: `eq.${task.due_date}`, category_id: `eq.${task.category_id}`,
    }, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: { category_id: category } });
    if (changed?.length !== 1) throw new Error('할 일의 위치가 바뀌었어요. 새로고침한 뒤 다시 옮겨 주세요.');
    if (anchor) {
      try { await this.layoutChange('reorder_task', { id: task.id, source_day: task.due_date, anchor_id: anchor, placement }); }
      catch (error) {
        if (error instanceof SessionExpired) throw error;
        return '카테고리는 옮겼지만 지정한 순서를 저장하지 못했어요.';
      }
    }
  }
  async saveRoutine(kind, payload) {
    try { return await this.rpc('todo_save_routine', { kind, payload }); }
    catch (error) {
      if (error.code !== 'PGRST202') throw error;
      if (payload.manual_add) throw new Error('직접 추가를 사용하려면 동기화 서버 업데이트가 필요해요.');
      return this.plannerChange(kind, payload);
    }
  }
  plannerChange(kind, payload) { return this.rpc('todo_planner_change', { kind, payload }); }
  pinnedMemo(payload = {}) { return this.rpc('todo_pinned_memo', { payload }); }
  listAction(kind, payload) { return this.rpc('todo_list_action', { kind, payload }); }
  layoutChange(kind, payload) { return this.rpc('todo_task_layout_change', { kind, payload }); }
  change(kind, payload = {}) { return this.rpc('todo_change', { kind, payload }); }
}
