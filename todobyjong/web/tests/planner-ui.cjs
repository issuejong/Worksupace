// node web/tests/planner-ui.cjs — Playwright와 Chrome 필요. 외부 네트워크와 실제 계정은 사용하지 않는다.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const directory = path.resolve(__dirname, '../public');
const html = execFileSync('python3', [path.resolve(__dirname, '../../Scripts/bundle-planner.py')], { encoding: 'utf8' });

async function checkAutoLogin(browser) {
  const context = await browser.newContext();
  const data = { categories: [{ id: 'c', title: '할 일', color: 'pine' }], routines: [], tasks: [] };
  let refreshCount = 0;
  await context.route('**/*', route => {
    const req = route.request(), url = new URL(req.url());
    if (url.pathname === '/api/config') return route.fulfill({ json: { url: 'https://test.supabase.co', key: 'sb_publishable_test' } });
    if (url.pathname === '/api/login') {
      return route.fulfill({ json: {
        access_token: 'initial-access', refresh_token: 'refresh-1',
        expires_at: 100, login_id: 'jong', user: { id: 'user-1' },
      } });
    }
    if (url.hostname === 'test.supabase.co' && url.pathname === '/auth/v1/token') {
      refreshCount += 1;
      return route.fulfill({ json: {
        access_token: 'refreshed-access', refresh_token: 'refresh-2',
        expires_at: 9999999999, user: { id: 'user-1' },
      } });
    }
    if (url.hostname === 'test.supabase.co') {
      if (url.pathname.includes('snapshot')) return route.fulfill({ json: data });
      if (url.pathname.includes('memo')) return route.fulfill({ json: { revision: 1, body: '' } });
      return route.fulfill({ json: {} });
    }
    const file = directory + (url.pathname === '/' ? '/index.html' : url.pathname);
    return fs.existsSync(file) ? route.fulfill({ path: file }) : route.fulfill({ json: {} });
  });
  const first = await context.newPage();
  await first.emulateMedia({ colorScheme: 'light' });
  await first.goto('https://planner.invalid/');
  const favicon = first.locator('#favicon');
  assert.equal(await favicon.getAttribute('href'), '/icon.png');
  await first.emulateMedia({ colorScheme: 'dark' });
  await first.waitForSelector('#favicon[href="/icon-dark-mode.png"]', { state: 'attached' });
  await first.emulateMedia({ colorScheme: 'light' });
  await first.waitForSelector('#favicon[href="/icon.png"]', { state: 'attached' });
  assert.equal(await first.locator('#login-form [name="remember"]').isChecked(), true);
  await first.locator('#login-form [name="identifier"]').fill('jong');
  await first.locator('#login-form [name="password"]').fill('sample-pass-42');
  await first.locator('#login-form [type="submit"]').click();
  await first.locator('#workspace').waitFor();
  assert.equal(refreshCount, 1);
  await first.close();

  const reopened = await context.newPage();
  await reopened.goto('https://planner.invalid/');
  await reopened.locator('#workspace').waitFor();
  assert.equal(await reopened.locator('#account-label').textContent(), 'jong');
  await context.close();
}

async function checkSignup(browser) {
  const page = await browser.newPage();
  let requests = 0;
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.pathname === '/api/config') return route.fulfill({ json: { url: 'https://test.supabase.co', key: 'sb_publishable_test' } });
    if (url.pathname === '/api/signup') {
      requests += 1;
      assert.deepEqual(route.request().postDataJSON(), { identifier: 'new_member', password: 'sample-pass-42' });
      return route.fulfill({ status: 202, json: {} });
    }
    const file = directory + (url.pathname === '/' ? '/index.html' : url.pathname);
    return fs.existsSync(file) ? route.fulfill({ path: file }) : route.fulfill({ json: {} });
  });
  await page.goto('https://planner.invalid/');
  await page.locator('#signup-open').click();
  const form = page.locator('#signup-form');
  await form.locator('[name="identifier"]').fill('New_member');
  await form.locator('[name="password"]').fill('sample-pass-42');
  await form.locator('[name="confirmation"]').fill('another-pass');
  await form.locator('[type="submit"]').click();
  await page.getByText('비밀번호가 서로 달라요.').waitFor();
  assert.equal(requests, 0);
  await form.locator('[name="confirmation"]').fill('sample-pass-42');
  await form.locator('[type="submit"]').click();
  await page.getByText(/가입을 신청했어요/).waitFor();
  assert.equal(requests, 1);
  assert.equal(await page.locator('#login-form [name="identifier"]').inputValue(), 'new_member');
  await page.close();
}

async function check(browser, platform, width) {
  const page = await browser.newPage({ viewport: { width, height: 800 }, hasTouch: width < 500 });
  page.setDefaultTimeout(4500);
  const errors = [];
  page.on('pageerror', error => { errors.push(error); console.error(error); });
  page.on('console', item => { if (item.type() === 'error') console.error(item.text().slice(0, 200)); });
  await page.clock.setFixedTime(new Date('2026-12-16T12:00:00'));
  const data = { categories: [{ id: 'c', title: '할 일', color: 'pine' }, { id: 'd', title: '기타', color: 'pine' }], routines: [], task_layout_version: 1,
    tasks: ['2026-12-15', '2026-12-16', '2026-12-18', null].map((due_date, i) => ({
      id: String(i), title: '검증' + i, due_date, is_complete: i === 0, notes: '메모' + i, category_id: 'c', repeat_rule: 'never',
    })) };
  let exported;
  const deleted = [];
  const moves = [];
  const categoryMoves = [];
  function rpc(target, body) {
    if (body?.kind === 'set_routine_day') {
      const { id, scheduled_on, status } = body.payload;
      data.routine_days = data.routine_days.filter(day => day.routine_id !== id || day.scheduled_on !== scheduled_on);
      if (status) data.routine_days.push({ routine_id: id, scheduled_on, status });
    }
    if (body?.kind === 'reorder_categories') {
      categoryMoves.push(body.payload.ids);
      data.categories = body.payload.ids.map(id => data.categories.find(category => category.id === id));
    }
    if (body?.kind === 'reorder_task') {
      moves.push(body.payload);
      const { id, anchor_id, placement } = body.payload;
      const [task] = data.tasks.splice(data.tasks.findIndex(t => t.id === id), 1);
      data.tasks.splice(data.tasks.findIndex(t => t.id === anchor_id) + Number(placement === 'after'), 0, task);
    }
    if (body?.kind === 'add_task') {
      data.tasks.push({ ...body.payload, notes: '', repeat_rule: 'never', is_complete: false });
    }
    if (body?.kind === 'edit_task') Object.assign(data.tasks.find(task => task.id === body.payload.id), body.payload);
    if (target.endsWith('todo_list_action') && body?.kind === 'move') {
      assert.equal(body.payload.source_day, '2026-12-15');
      assert.equal(body.payload.target_day, '2026-12-16');
      assert.equal(body.payload.ids.length, 1);
      for (const task of data.tasks) {
        if (body.payload.ids.includes(task.id)) task.due_date = body.payload.target_day;
      }
    }
    if (body?.kind === 'delete') {
      assert.deepEqual(body.payload.ids, ['1']);
      assert.equal(body.payload.source_day, '2026-12-16');
      data.tasks = data.tasks.filter(task => !body.payload.ids.includes(task.id));
    }
    if (body?.kind === 'delete_task') {
      deleted.push(body.payload.id);
      data.tasks = data.tasks.filter(task => task.id !== body.payload.id);
    }
    if (target.endsWith('todo_delete_category')) {
      assert.deepEqual(body, {source_id: 'c', destination_id: 'd'});
      for (const task of data.tasks) if (task.category_id === 'c') task.category_id = 'd';
      data.categories = data.categories.filter(category => category.id !== 'c');
    }
    if (target.includes('snapshot')) return data;
    if (target.includes('memo')) return { revision: 1, body: '' };
    return target.startsWith('rpc/') ? {} : [];
  }
  const signupRequestID = '00000000-0000-0000-0000-000000000001';
  let approved = false;
  function adminRequest(path, method, body) {
    if (path === '/api/admin/signup-requests') {
      assert.equal(method, 'GET');
      return { admin: true, requests: approved ? [] : [{ id: signupRequestID, identifier: 'sample_member' }] };
    }
    if (path === '/api/admin/approve-signup') {
      assert.equal(method, 'POST');
      assert.deepEqual(body, { request_id: signupRequestID });
      approved = true;
      return {};
    }
    throw new Error('Unexpected admin endpoint: ' + path);
  }
  if (platform !== 'web') {
    await page.exposeFunction('dispatchTest', request => {
      switch (request.command) {
        case 'account': return { value: { id: 'test', label: '테스트', theme: 'light' } };
        case 'request': return { value: request.path.startsWith('/api/admin/')
          ? adminRequest(request.path, request.method, request.body)
          : rpc(request.path, request.body) };
        case 'exportTasks': exported = request.value; return {};
        case 'holidays': return { value: {} };
        case 'fallback': errors.push('fallback');
      }
      return {};
    });
    await page.addInitScript(platform => {
      if (platform === 'android') {
        window.AndroidPlanner = { postMessage(raw) {
          const message = JSON.parse(raw);
          window.dispatchTest(message).then(result => window.receivePlannerResponse(message.id, result));
        } };
      } else window.webkit = { messageHandlers: { planner: { postMessage: window.dispatchTest } } };
    }, platform);
  } else {
    await page.addInitScript(() => sessionStorage.setItem('todobyjong-session:https://test.supabase.co',
      JSON.stringify({ access_token: 'test-access', refresh_token: 'test', expires_at: 9999999999, user: { id: 'test' } })));
  }
  await page.route('**/*', route => {
    const req = route.request(), url = new URL(req.url());
    if (platform !== 'web') return url.pathname === '/' ? route.fulfill({ contentType: 'text/html', body: html }) : route.abort();
    if (url.pathname === '/api/config') return route.fulfill({ json: { url: 'https://test.supabase.co', key: 'sb_publishable_test' } });
    if (url.pathname === '/api/holidays') return route.fulfill({ json: {} });
    if (url.pathname.startsWith('/api/admin/')) {
      assert.equal(req.headers().authorization, 'Bearer test-access');
      return route.fulfill({ json: adminRequest(url.pathname, req.method(), req.postDataJSON()) });
    }
    if (url.hostname === 'test.supabase.co') return route.fulfill({ json: rpc(url.pathname.slice(9), req.postDataJSON()) });
    const file = directory + (url.pathname === '/' ? '/index.html' : url.pathname);
    return fs.existsSync(file) ? route.fulfill({ path: file }) : route.abort();
  });
  await page.goto('https://planner.invalid/');
  const click = selector => page.locator(selector).click();
  if (platform === 'web') await click('#release-notes button');
  await page.locator('#workspace').waitFor();
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert.equal(await page.locator('[data-task-category] h3 .task-draggable').count(), 0);
  const task = page.locator('[data-focus="edit-1"].task-draggable');
  await task.scrollIntoViewIfNeeded();
  const box = await task.boundingBox();
  const x = box.x + 10, y = box.y + 10;
  const preview = page.locator('.drag-preview');
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x, y + 20);
  assert.equal(await preview.count(), 1);
  await page.mouse.up();
  await preview.waitFor({state: 'detached'});
  if (width < 500) {
    const touch = await page.context().newCDPSession(page);
    const send = (type, touchPoints) => touch.send('Input.dispatchTouchEvent', {type, touchPoints});
    await send('touchStart', [{x, y}]);
    await send('touchMove', [{x, y: y + 20}]);
    await page.waitForTimeout(550);
    assert.equal(await preview.count(), 0);
    await send('touchEnd', []);
    await task.scrollIntoViewIfNeeded();
    const pos = await task.boundingBox();
    await send('touchStart', [{x: pos.x + 10, y: pos.y + 10}]);
    await page.waitForTimeout(320);
    assert.equal(await preview.count(), 0);
    await preview.waitFor({state: 'visible', timeout: 450});
    await send('touchEnd', []);
    await preview.waitFor({state: 'detached'});
    await click('#calendar-open');
    const category = page.locator('[data-focus="category-c"]');
    await page.locator('[data-focus="category-d"]').scrollIntoViewIfNeeded();
    const first = await category.boundingBox();
    const second = await page.locator('[data-focus="category-d"]').boundingBox();
    const start = { x: first.x + 25, y: first.y + first.height / 2 };
    const end = { x: start.x, y: second.y + second.height * .75 };
    await send('touchStart', [start]);
    await send('touchMove', [{ ...start, y: start.y + 7 }]);
    await page.waitForTimeout(350);
    assert.equal(await preview.count(), 0);
    await send('touchCancel', []);
    await send('touchStart', [start]);
    await preview.waitFor();
    await send('touchMove', [end]);
    await page.locator('[data-category-order="d"][data-drop="after"]').waitFor();
    await send('touchEnd', []);
    assert.equal(await page.locator('.drag-preview, .drag-slot, [data-dragging], [data-drop]').count(), 0);
    await page.locator('[data-category-order="d"] + [data-category-order="c"]').waitFor();
    assert.deepEqual(categoryMoves, [['d', 'c']]);
    await page.keyboard.press('Escape');
  }
  for (const [menu, dialog] of [['settings-open','settings-dialog'],['history-open','history-dialog'],['social-open','social-dialog'],['routines-open','routines-dialog']]) {
    await click('#' + menu);
    await page.locator('#' + dialog + '[open]').waitFor();
    if (menu === 'settings-open') {
      await page.getByRole('button', { name: 'sample_member 승인' }).click();
      await page.getByText('sample_member 계정을 승인했어요.').waitFor();
      assert(approved);
      await click('#export-open');
      const exportForm = page.locator('#task-export');
      const save = exportForm.locator('[type="submit"]');
      assert.match(await save.textContent(), /4개/);
      await exportForm.locator('[name="category"]').selectOption('d');
      assert(await save.isDisabled());
      await exportForm.locator('[name="category"]').selectOption('c');
      await exportForm.locator('[name="period"]').selectOption('range');
      await exportForm.locator('[name="start"]').fill('2026-12-18');
      await exportForm.locator('[name="end"]').fill('2026-12-15');
      assert(await save.isDisabled());
      await exportForm.locator('[name="start"]').fill('2026-12-15');
      await exportForm.locator('[name="end"]').fill('2026-12-16');
      assert.match(await save.textContent(), /2개/);
      await exportForm.locator('[name="status"]').selectOption('open');
      assert.match(await save.textContent(), /1개/);
      const download = platform === 'web' ? page.waitForEvent('download') : null;
      await save.click();
      await exportForm.waitFor({ state: 'hidden' });
      if (download) exported = fs.readFileSync(await (await download).path(), 'utf8');
      assert.match(exported, /"2026-12-16","할 일","검증1","미완료","메모1"/);
      assert.doesNotMatch(exported, /검증[023]/);
    }
    await page.keyboard.press('Escape');
  }
  await click('[data-day-offset="-1"]');
  async function remove(index) {
    await click('[data-focus="edit-' + index + '"]');
    await click('#task-actions-delete');
    assert.match(await page.locator('#delete-label').textContent(), new RegExp('검증' + index));
    await click('#delete-dialog [data-close]');
    await click('[data-focus="edit-' + index + '"]');
    await click('#task-open-editor');
    assert.equal(await page.locator('#task-form [name=notes]').inputValue(), '메모' + index);
    await click('#delete-task');
    await click('#delete-form [type=submit]');
    await page.locator('[data-focus="edit-' + index + '"]').waitFor({ state: 'detached' });
  }
  await remove(0);
  await click('#today-button');
  await click('[data-day-offset="1"]');
  await click('[data-day-offset="1"]');
  await click('[data-focus="edit-2"]');
  await click('#task-choose-date');
  await page.locator('#move-calendar[open]').waitFor();
  await page.keyboard.press('Escape');
  await remove(2);
  await click('#nav-all');
  await remove(3);
  assert.deepEqual(deleted, ['0', '2', '3']);
  assert.deepEqual(data.tasks.map(task => task.id), ['1']);
  await click('#nav-today');
  if (width < 1120) await click('#calendar-open');
  await click('[data-calendar-view="week"]');
  assert.equal(await page.locator('#calendar-grid button').count(), 7);
  await click('[data-calendar-view="month"]');
  assert(await page.locator('#calendar-grid button').count() >= 28);
  const outside = page.locator('#calendar-grid .outside');
  assert(await outside.count() > 0);
  assert(await outside.locator('strong').first().evaluate(date => getComputedStyle(date).opacity === '0.5'));
  assert(await outside.locator('.day-detail').first().evaluate(detail => getComputedStyle(detail).opacity === '0.5'));
  assert(await page.locator('#calendar-grid [aria-pressed="true"] strong').evaluate(date => getComputedStyle(date).opacity === '1'));
  if (width < 1120) await page.keyboard.press('Escape');
  await click('#theme-toggle');
  await click(width < 760 ? '#memo-open' : '#memo-expand');
  await click('#memo-close');
  await click('[data-focus="add-c"]');
  await page.fill('.inline-task-entry input', '새 일정');
  await click('.inline-task-entry .primary');
  if (platform === 'mac' || width === 1280) {
    const rows = page.locator('.scheduled-tasks [data-task-id]');
    await rows.nth(1).waitFor();
    const first = await task.boundingBox();
    const second = await rows.nth(1).boundingBox();
    await page.mouse.move(first.x + 15, first.y + 10);
    await page.mouse.down();
    await page.mouse.move(first.x + 15, second.y + 8, {steps: 5});
    await preview.waitFor({state: 'visible'});
    await page.mouse.up();
    await page.waitForFunction(() => document.querySelector('.scheduled-tasks [data-task-id]')?.textContent.includes('새 일정'));
    assert.equal(moves.length, 1);
    assert.equal(moves[0].id, '1');
    assert.equal(moves[0].placement, 'after');
  }
  await page.getByText('새 일정', {exact:true}).first().click();
  await click('#task-open-notes');
  await page.fill('#task-form textarea', '수정 확인');
  await click('#task-form .primary');
  await page.getByText('수정 확인', {exact:true}).first().click();
  await click('#task-actions-delete');
  await click('#delete-form [type=submit]');
  await click('#list-actions-open');
  await click('#list-menu-choices input[value="delete"]');
  await click('#bulk-submit');
  await click('#delete-form [type=submit]');
  await page.locator('#list-actions').waitFor({state:'hidden'});
  assert.equal(data.tasks.length, 0);
  await click('[data-focus="add-c"]');
  await page.fill('.inline-task-entry input', '삭제 후에도 남을 할 일');
  await click('.inline-task-entry .primary');
  if (width < 1120) await click('#calendar-open');
  await click('[data-focus="edit-category-c"]');
  await click('#delete-category');
  assert.match(await page.locator('#delete-label').textContent(), /기타/);
  await click('#delete-form [data-close]');
  assert.equal(data.categories.length, 2);
  await click('#delete-category');
  await click('#delete-form [type="submit"]');
  await page.locator('[data-focus="edit-category-c"]').waitFor({state: 'detached'});
  assert.equal(data.tasks[0].category_id, 'd');
  await click('[data-focus="edit-category-d"]');
  assert(await page.locator('#delete-category').isDisabled());
  await page.keyboard.press('Escape');
  if (width < 1120) await page.keyboard.press('Escape');
  const todayOption = page.locator('#list-menu-choices input[value="today"]');
  await click('#list-actions-open');
  assert(await todayOption.isDisabled());
  await page.keyboard.press('Escape');
  await click('[data-day-offset="-1"]');
  await click('[data-focus="add-d"]');
  await page.fill('.inline-task-entry input', '오늘로 옮길 할 일');
  await click('.inline-task-entry .primary');
  await click('#list-actions-open');
  await todayOption.click();
  await click('#bulk-submit');
  await page.locator('#list-actions').waitFor({state: 'hidden'});
  await click('#today-button');
  await page.getByText('오늘로 옮길 할 일', {exact: true}).waitFor();
  const day = '2026-12-16';
  data.routines = ['비타민', '커밋', '렌즈'].map((title, index) => ({
    id: 'r' + index, title, category_id: 'd', start_on: day, frequency: 'daily', every: 1, manual_add: true,
  }));
  data.routine_days = ['added', 'completed'].map((status, index) => ({
    routine_id: 'r' + (index + 1), scheduled_on: day, status,
  }));
  await click('#settings-open');
  await click('#refresh');
  await page.keyboard.press('Escape');
  const list = page.locator('[data-task-category="d"] .scheduled-tasks');
  const titles = () => list.locator('.task-label').allTextContents();
  await list.locator('.routine-suggestion').waitFor();
  assert.deepEqual((await titles()).slice(-3), ['커밋', '렌즈', '비타민']);
  await list.getByRole('button', { name: '비타민 추가', exact: true }).click();
  await list.locator('.routine-suggestion').waitFor({ state: 'detached' });
  assert.deepEqual((await titles()).slice(-3), ['비타민', '커밋', '렌즈']);
  await list.getByRole('button', { name: '비타민 추가 취소' }).click();
  await list.locator('.routine-suggestion').waitFor();
  assert.deepEqual((await titles()).slice(-3), ['커밋', '렌즈', '비타민']);
  assert.deepEqual(errors, []);
  console.log(platform, width, 'OK');
  await page.close();
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    await checkAutoLogin(browser);
    await checkSignup(browser);
    for (const [platform, width] of [['mac', 1440], ['ios', 390], ['android', 360], ['web', 1280], ['web', 320]]) {
      await check(browser, platform, width);
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
