import assert from 'node:assert/strict';
import test from 'node:test';
import list from '../api/admin/signup-requests.js';
import approve from '../api/admin/approve-signup.js';

async function call(endpoint, method, headers = {}, body) {
  const response = {
    headers: {},
    setHeader(name, value) { this.headers[name] = value; },
    status(status) { this.statusCode = status; return this; },
    json(value) { this.body = value; },
  };
  await endpoint({ method, headers, body }, response);
  return response;
}

test('가입 승인 API는 요청 방식과 인증 헤더, 신청 ID를 검증한다', async () => {
  const wrongMethod = await call(list, 'POST');
  assert.equal(wrongMethod.statusCode, 405);
  assert.equal(wrongMethod.headers.Allow, 'GET');
  assert.equal((await call(list, 'GET')).statusCode, 401);
  assert.equal((await call(approve, 'POST', { authorization: 'Bearer test' }, { request_id: 'invalid' })).statusCode, 400);
});

test('승인 API는 호출자의 토큰을 전달하고 DB의 권한 거부를 유지한다', async (t) => {
  const previousURL = process.env.SUPABASE_URL;
  const previousKey = process.env.SUPABASE_PUBLISHABLE_KEY;
  process.env.SUPABASE_URL = 'https://test.supabase.co';
  process.env.SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_test';
  t.after(() => {
    if (previousURL === undefined) delete process.env.SUPABASE_URL;
    else process.env.SUPABASE_URL = previousURL;
    if (previousKey === undefined) delete process.env.SUPABASE_PUBLISHABLE_KEY;
    else process.env.SUPABASE_PUBLISHABLE_KEY = previousKey;
  });

  const mock = t.mock.method(globalThis, 'fetch', async () => new Response('{}', { status: 403 }));
  const headers = { authorization: 'Bearer test' };
  const body = { request_id: '00000000-0000-0000-0000-000000000001' };
  assert.equal((await call(approve, 'POST', headers, body)).statusCode, 403);
  const [url, options] = mock.mock.calls[0].arguments;
  assert.equal(url, 'https://test.supabase.co/rest/v1/rpc/todo_approve_signup');
  assert.equal(options.headers.authorization, headers.authorization);
  assert.deepEqual(JSON.parse(options.body), body);

  mock.mock.mockImplementation(async () => Response.json({ admin: true, requests: [] }));
  assert.deepEqual((await call(list, 'GET', headers)).body, { admin: true, requests: [] });
  assert.equal(mock.mock.calls[1].arguments[0], 'https://test.supabase.co/rest/v1/rpc/todo_signup_requests_for_admin');
});
