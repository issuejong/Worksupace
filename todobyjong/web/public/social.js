import { SessionExpired } from './cloud.js';

export function setupSocial({ cloud, element, node, control, message, showLogin }) {
  const dialog = element('social-dialog');
  const content = element('social-content');
  const status = element('social-status');
  let generation = 0;
  let conversation;
  let busy = false;

  const read = (table, filters) => cloud().table(table, filters);
  const write = (table, method, filters, body) => cloud().table(table, filters, { method, body });

  function report(error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else if (error.code === '23505') message(status, '이미 등록된 아이디 또는 친구 요청이에요.');
    else if (error.status) message(status, '작업을 마치지 못했어요. 새로고침 후 다시 시도해 주세요.');
    else message(status, error.message);
  }

  async function change(action) {
    if (busy) return;
    busy = true;
    const version = generation;
    message(status, '저장하는 중…');
    try {
      await action();
      if (dialog.open && version === generation) await refresh();
    } catch (error) {
      if (dialog.open && version === generation) report(error);
    } finally { busy = false; }
  }

  function section(title) {
    const container = node('section');
    container.append(node('h3', '', title));
    return container;
  }

  function form(label, fields, submit) {
    const container = node('form');
    for (const { name, title, attributes = {}, multiline } of fields) {
      const field = node(multiline ? 'textarea' : 'input');
      const wrapper = node('label', '', title);
      field.name = name;
      field.required = true;
      for (const [key, value] of Object.entries(attributes)) field.setAttribute(key, value);
      wrapper.append(field);
      container.append(wrapper);
    }
    const button = node('button', 'primary', label);
    button.type = 'submit';
    container.append(button);
    container.addEventListener('submit', (event) => {
      event.preventDefault();
      const values = Object.fromEntries([...new FormData(container)].map(([key, value]) => [key, value.trim()]));
      if (Object.values(values).every(Boolean)) void change(() => submit(values));
      else message(status, '빈칸을 채워 주세요.');
    });
    return container;
  }

  const handle = { name: 'handle', title: '친구 아이디', attributes: { pattern: '[a-z0-9_]{3,24}', maxlength: 24, autocapitalize: 'none' } };
  const body = (title) => ({ name: 'body', title, multiline: true, attributes: { maxlength: 1000, rows: 2 } });

  function profileForm(account) {
    return form('프로필 만들기', [
      { ...handle, title: '내 아이디 (영문 소문자·숫자·밑줄, 3~24자)' },
      { name: 'display_name', title: '표시 이름', attributes: { maxlength: 40 } },
    ], (data) => write('todo_profiles', 'POST', {}, { ...data, owner_id: account }));
  }

  function feed(posts, names, account) {
    const container = section('공개 피드');
    container.append(form('공개하기', [body('회원에게 공개할 글')], (data) =>
      write('todo_posts', 'POST', {}, { ...data, author_id: account })));
    for (const post of posts) {
      const row = node('article');
      row.append(node('strong', '', names.get(post.author_id)), node('p', '', post.body));
      if (post.author_id === account) {
        row.append(control('quiet', '글 삭제', () => change(() => write('todo_posts', 'DELETE', { id: `eq.${post.id}` }))));
      }
      container.append(row);
    }
    return container;
  }

  function friends(friendships, names, account) {
    const container = section('친구');
    container.append(form('친구 요청', [handle], async (data) => {
      const [profile] = await read('todo_profiles', { handle: `eq.${data.handle}`, limit: 1 });
      if (!profile || profile.owner_id === account) throw new Error('다른 회원의 아이디를 확인해 주세요.');
      await write('todo_friendships', 'POST', {}, { requester: account, recipient: profile.owner_id });
    }));
    for (const item of friendships) {
      const incoming = item.recipient === account;
      const other = incoming ? item.requester : item.recipient;
      const filters = { requester: `eq.${item.requester}`, recipient: `eq.${item.recipient}` };
      const row = node('article');
      row.append(node('strong', '', names.get(other)));
      if (item.accepted) {
        row.append(control('quiet', '메시지 보기', () => { conversation = other; void refresh(); }));
      } else if (incoming) {
        row.append(control('quiet', '수락', () => change(() => write('todo_friendships', 'PATCH', filters, { accepted: true }))));
      } else row.append(node('p', '', '수락 대기 중'));
      const label = item.accepted ? '친구 삭제' : incoming ? '거절' : '요청 취소';
      row.append(control('quiet', label, () => change(() => write('todo_friendships', 'DELETE', filters))));
      container.append(row);
    }
    return container;
  }

  async function thread(account, other, name) {
    const rows = await read('todo_messages', {
      or: `(and(sender.eq.${account},recipient.eq.${other}),and(sender.eq.${other},recipient.eq.${account}))`,
      order: 'created_at.desc,id.desc', limit: 50,
    });
    const container = section(`${name}님과의 메시지`);
    container.append(control('quiet', '공개 피드로', () => { conversation = undefined; void refresh(); }));
    for (const entry of rows.reverse()) {
      const row = node('article');
      row.append(node('strong', '', entry.sender === account ? '나' : name), node('p', '', entry.body));
      container.append(row);
    }
    container.append(form('보내기', [body('메시지')], (data) =>
      write('todo_messages', 'POST', {}, { ...data, sender: account, recipient: other })));
    return container;
  }

  async function refresh() {
    const version = ++generation;
    if (!dialog.open) return;
    message(status, '불러오는 중…');
    const account = cloud().accountID;
    try {
      if (!account) throw new Error('친구 기능을 열려면 다시 로그인해 주세요.');
      const [friendships, posts] = await Promise.all([
        read('todo_friendships'),
        read('todo_posts', { order: 'created_at.desc,id.desc', limit: 30 }),
      ]);
      const ids = [...new Set([account, ...friendships.flatMap(({ requester, recipient }) => [requester, recipient]),
        ...posts.map(({ author_id }) => author_id)])];
      const profiles = (await Promise.all(Array.from({ length: Math.ceil(ids.length / 40) }, (_, page) =>
        read('todo_profiles', { owner_id: `in.(${ids.slice(page * 40, (page + 1) * 40).join(',')})` })))).flat();
      if (!dialog.open || version !== generation) return;
      const names = new Map(profiles.map((profile) => [profile.owner_id, `${profile.display_name} (@${profile.handle})`]));
      const panels = [];
      if (!names.has(account)) {
        panels.push(node('p', '', '친구가 볼 이름과 아이디를 정하세요. 기존 할 일과 메모는 비공개예요.'), profileForm(account));
      } else {
        const other = conversation;
        if (other && friendships.some((item) => item.accepted && [item.requester, item.recipient].includes(other))) {
          panels.push(await thread(account, other, names.get(other)));
        } else {
          conversation = undefined;
          panels.push(friends(friendships, names, account));
        }
      }
      if (!conversation) {
        if (names.has(account)) panels.push(feed(posts, names, account));
        else if (posts.length) {
          const preview = section('공개 피드');
          for (const post of posts) {
            const row = node('article');
            row.append(node('strong', '', names.get(post.author_id)), node('p', '', post.body));
            preview.append(row);
          }
          panels.push(preview);
        }
      }
      if (!dialog.open || version !== generation) return;
      content.replaceChildren(...panels);
      message(status, '');
    } catch (error) {
      if (dialog.open && version === generation) report(error);
    }
  }

  element('social-open').addEventListener('click', () => { dialog.showModal(); void refresh(); });
  element('social-refresh').addEventListener('click', () => { if (!busy) void refresh(); });
  dialog.addEventListener('close', () => {
    ++generation;
    conversation = undefined;
    content.replaceChildren();
    message(status, '');
  });
}
