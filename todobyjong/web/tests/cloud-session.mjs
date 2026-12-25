import assert from 'node:assert/strict';
import { test } from 'node:test';
import { connectCloud, SessionExpired } from '../public/cloud.js';

function createStorage({ failOnSet = false } = {}) {
  const store = new Map();
  return {
    getItem(key) { return store.has(key) ? store.get(key) : null; },
    setItem(key, value) {
      if (failOnSet) throw new Error('QuotaExceededError');
      store.set(key, String(value));
    },
    removeItem(key) { store.delete(key); },
    clear() { store.clear(); },
  };
}

async function withMockBrowser({ local = createStorage(), session = createStorage(), fetchImpl, locks } = {}, run) {
  const previous = {
    localStorage: globalThis.localStorage,
    sessionStorage: globalThis.sessionStorage,
    fetch: globalThis.fetch,
    navigator: Object.getOwnPropertyDescriptor(globalThis, 'navigator'),
  };
  globalThis.localStorage = local;
  globalThis.sessionStorage = session;
  globalThis.fetch = fetchImpl;
  if (locks !== undefined) {
    Object.defineProperty(globalThis, 'navigator', {
      configurable: true,
      value: locks ? { locks } : {},
    });
  }
  try {
    return await run({ local, session });
  } finally {
    globalThis.localStorage = previous.localStorage;
    globalThis.sessionStorage = previous.sessionStorage;
    globalThis.fetch = previous.fetch;
    if (locks !== undefined) {
      if (previous.navigator) Object.defineProperty(globalThis, 'navigator', previous.navigator);
      else delete globalThis.navigator;
    }
  }
}

function jsonResponse(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

const config = { url: 'https://test.supabase.co', key: 'sb_publishable_test' };
const storageKey = `todobyjong-session:${config.url}`;

test('자동 로그인으로 로그인하면 새 탭에서도 localStorage 세션으로 자동 복원된다', async () => {
  const local = createStorage();
  const firstSession = createStorage();
  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === '/api/login') {
      return jsonResponse({
        access_token: 'access-1',
        refresh_token: 'refresh-1',
        expires_at: Math.floor(Date.now() / 1000) + 3600,
        login_id: 'jong',
        user: { id: 'user-1' },
      });
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session: firstSession, fetchImpl }, async () => {
    const cloud = await connectCloud();
    await cloud.login('jong', 'secret-pass', { remember: true });
    assert.equal(cloud.signedIn, true);
    assert.equal(cloud.persistent, true);
    assert.ok(local.getItem(storageKey));
    assert.equal(firstSession.getItem(storageKey), null);
  });

  // 브라우저를 다시 열거나 새 탭으로 진입한 경우 (sessionStorage 비어 있음)
  await withMockBrowser({ local, session: createStorage(), fetchImpl }, async () => {
    const reopened = await connectCloud();
    assert.equal(reopened.signedIn, true);
    assert.equal(reopened.persistent, true);
    assert.equal(reopened.accountLabel, 'jong');
    assert.equal(reopened.accountID, 'user-1');
  });
});

test('자동 로그인을 해제하면 sessionStorage에만 저장되고 새 탭에서는 로그인되지 않는다', async () => {
  const local = createStorage();
  const firstSession = createStorage();
  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === '/api/login') {
      return jsonResponse({
        access_token: 'access-temp',
        refresh_token: 'refresh-temp',
        expires_at: Math.floor(Date.now() / 1000) + 3600,
        login_id: 'jong',
        user: { id: 'user-1' },
      });
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session: firstSession, fetchImpl }, async () => {
    const cloud = await connectCloud();
    await cloud.login('jong', 'secret-pass', { remember: false });
    assert.equal(cloud.signedIn, true);
    assert.equal(cloud.persistent, false);
    assert.equal(local.getItem(storageKey), null);
    assert.ok(firstSession.getItem(storageKey));
  });

  await withMockBrowser({ local, session: createStorage(), fetchImpl }, async () => {
    const reopened = await connectCloud();
    assert.equal(reopened.signedIn, false);
  });
});

test('만료된 access_token으로 재방문하면 refresh_token으로 갱신 후 localStorage를 업데이트한다', async () => {
  const local = createStorage();
  local.setItem(storageKey, JSON.stringify({
    access_token: 'expired-access',
    refresh_token: 'refresh-1',
    expires_at: 100,
    login_id: 'jong',
    user: { id: 'user-1' },
  }));

  let refreshCalls = 0;
  let seenAuth = '';
  const fetchImpl = async (url, options = {}) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === `${config.url}/auth/v1/token?grant_type=refresh_token`) {
      refreshCalls += 1;
      assert.deepEqual(JSON.parse(options.body), { refresh_token: 'refresh-1' });
      return jsonResponse({
        access_token: 'fresh-access',
        refresh_token: 'refresh-2',
        expires_at: Math.floor(Date.now() / 1000) + 3600,
        user: { id: 'user-1' },
      });
    }
    if (url.endsWith('/rest/v1/rpc/todo_snapshot_v2')) {
      seenAuth = options.headers.Authorization;
      return jsonResponse({ categories: [], tasks: [] });
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session: createStorage(), fetchImpl }, async () => {
    const cloud = await connectCloud();
    const snapshot = await cloud.snapshot();
    assert.deepEqual(snapshot, { categories: [], tasks: [] });
    assert.equal(refreshCalls, 1);
    assert.equal(seenAuth, 'Bearer fresh-access');
    const saved = JSON.parse(local.getItem(storageKey));
    assert.equal(saved.refresh_token, 'refresh-2');
    assert.equal(saved.login_id, 'jong');
  });
});

test('로그아웃하면 localStorage와 sessionStorage 세션이 모두 지워진다', async () => {
  const local = createStorage();
  const session = createStorage();
  local.setItem(storageKey, JSON.stringify({
    access_token: 'access-1',
    refresh_token: 'refresh-1',
    expires_at: Math.floor(Date.now() / 1000) + 3600,
    login_id: 'jong',
    user: { id: 'user-1' },
  }));

  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === `${config.url}/auth/v1/logout?scope=local`) return jsonResponse({});
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session, fetchImpl }, async () => {
    const cloud = await connectCloud();
    await cloud.logout();
    assert.equal(cloud.signedIn, false);
    assert.equal(local.getItem(storageKey), null);
    assert.equal(session.getItem(storageKey), null);
  });
});

test('여러 탭이 동시에 토큰을 갱신해도 한 번만 요청하고 새 토큰을 공유한다', async () => {
  const local = createStorage();
  local.setItem(storageKey, JSON.stringify({
    access_token: 'expired-access',
    refresh_token: 'refresh-1',
    expires_at: 100,
    login_id: 'jong',
    user: { id: 'user-1' },
  }));

  let chain = Promise.resolve();
  const locks = {
    request(_name, task) {
      const next = chain.then(() => task());
      chain = next.catch(() => {});
      return next;
    },
  };

  let refreshCalls = 0;
  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === `${config.url}/auth/v1/token?grant_type=refresh_token`) {
      refreshCalls += 1;
      await new Promise((resolve) => setTimeout(resolve, 15));
      return jsonResponse({
        access_token: 'rotated-access',
        refresh_token: 'refresh-2',
        expires_at: Math.floor(Date.now() / 1000) + 3600,
        user: { id: 'user-1' },
      });
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session: createStorage(), fetchImpl, locks }, async () => {
    const tabA = await connectCloud();
    const tabB = await connectCloud();
    await Promise.all([tabA.refresh('expired-access'), tabB.refresh('expired-access')]);
    assert.equal(refreshCalls, 1);
    assert.equal(tabA.session.access_token, 'rotated-access');
    assert.equal(tabB.session.access_token, 'rotated-access');
    assert.equal(tabB.session.refresh_token, 'refresh-2');

    // 다른 탭 로그아웃 이벤트 동기화 확인
    local.removeItem(storageKey);
    assert.equal(tabB.syncStorageEvent({ storageArea: local, key: storageKey }), 'signed_out');
    assert.equal(tabB.signedIn, false);
  });
});

test('localStorage 쓰기가 막힌 환경에서는 sessionStorage로 안전하게 폴백한다', async () => {
  const local = createStorage({ failOnSet: true });
  const session = createStorage();
  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === '/api/login') {
      return jsonResponse({
        access_token: 'access-fallback',
        refresh_token: 'refresh-fallback',
        expires_at: Math.floor(Date.now() / 1000) + 3600,
        login_id: 'jong',
        user: { id: 'user-1' },
      });
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session, fetchImpl }, async () => {
    const cloud = await connectCloud();
    await cloud.login('jong', 'secret-pass', { remember: true });
    assert.equal(cloud.signedIn, true);
    assert.equal(cloud.persistent, false);
    assert.ok(session.getItem(storageKey));
  });
});

test('만료된 refresh_token은 저장된 자동 로그인 세션을 지우고 SessionExpired를 던진다', async () => {
  const local = createStorage();
  local.setItem(storageKey, JSON.stringify({
    access_token: 'expired-access',
    refresh_token: 'revoked-refresh',
    expires_at: 100,
    login_id: 'jong',
    user: { id: 'user-1' },
  }));

  const fetchImpl = async (url) => {
    if (url === '/api/config') return jsonResponse(config);
    if (url === `${config.url}/auth/v1/token?grant_type=refresh_token`) {
      return jsonResponse({ message: 'Invalid Refresh Token' }, 400);
    }
    throw new Error(`Unexpected fetch: ${url}`);
  };

  await withMockBrowser({ local, session: createStorage(), fetchImpl }, async () => {
    const cloud = await connectCloud();
    await assert.rejects(() => cloud.refresh('expired-access'), SessionExpired);
    assert.equal(cloud.signedIn, false);
    assert.equal(local.getItem(storageKey), null);
  });
});
