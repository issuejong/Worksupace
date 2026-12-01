import { connectCloud, SessionExpired } from './cloud.js';

const element = (id) => document.getElementById(id);
const account = element('account');
const workspace = element('workspace');
const quick = element('quick-add');
const taskDialog = element('task-editor');
const categoryDialog = element('category-editor');
const settingsDialog = element('settings-dialog');
const deleteDialog = element('delete-dialog');
const taskForm = element('task-form');
const categoryForm = element('category-form');
const loginForm = element('login-form');
const weekdays = ['일', '월', '화', '수', '목', '금', '토'];
const fullDate = new Intl.DateTimeFormat('ko-KR', { dateStyle: 'full' });
const longMonth = new Intl.DateTimeFormat('ko-KR', { year: 'numeric', month: 'long' });

let cloud;
let snapshot = { categories: [], tasks: [] };
let selected = new Date();
let visibleMonth = firstOfMonth(selected);
let categoryFilter = '';
let editingTask;
let editingCategory;
let deletingTask;
let pendingWrite = false;
let loadVersion = 0;
let renderedDay = '';

function dateKey(date) {
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()].map((n, i) => String(n).padStart(i === 0 ? 4 : 2, '0')).join('-');
}

function firstOfMonth(date) {
  return new Date(date.getFullYear(), date.getMonth(), 1, 12);
}

function offsetDate(date, step) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + step, 12);
}

function weekStart(date) { return offsetDate(date, -((date.getDay() + 6) % 7)); }

function node(tag, className, label) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (label !== undefined) item.textContent = label;
  return item;
}

function control(className, label, action) {
  const button = node('button', className, label);
  button.type = 'button';
  button.addEventListener('click', action);
  return button;
}

function dot(color) {
  const marker = node('span', 'dot');
  if (color) marker.dataset.color = color;
  marker.setAttribute('aria-hidden', 'true');
  return marker;
}

function selectDay(date) {
  selected = date;
  visibleMonth = firstOfMonth(date);
  render();
}

function dateButton(date, taskDays, today, monthly) {
  const day = dateKey(date);
  const button = control('', null, () => selectDay(date));
  button.dataset.focus = `${monthly ? 'month' : 'week'}-${day}`;
  button.setAttribute('aria-label', fullDate.format(date));
  button.setAttribute('aria-pressed', String(day === dateKey(selected)));
  if (day === today) {
    button.classList.add('today');
    button.setAttribute('aria-current', 'date');
  }
  if (taskDays.has(day)) button.classList.add('has-tasks');
  if (monthly) {
    button.textContent = date.getDate();
    if (date.getMonth() !== visibleMonth.getMonth()) button.classList.add('outside');
  } else {
    button.append(node('small', '', weekdays[date.getDay()]), node('strong', '', date.getDate()));
  }
  return button;
}

function renderCalendar(today) {
  const taskDays = new Set(snapshot.tasks.map((task) => task.due_date));
  element('full-date').textContent = fullDate.format(selected);
  element('day-heading').textContent = dateKey(selected) === today ? '오늘' : `${selected.getMonth() + 1}월 ${selected.getDate()}일`;
  element('month-label').textContent = longMonth.format(visibleMonth);
  element('week').replaceChildren(...Array.from({ length: 7 }, (_, index) => dateButton(offsetDate(weekStart(selected), index), taskDays, today, false)));
  element('month-grid').replaceChildren(...Array.from({ length: 42 }, (_, index) => dateButton(offsetDate(weekStart(visibleMonth), index), taskDays, today, true)));
}

function options(select, preferred) {
  select.replaceChildren(...snapshot.categories.map((category) => new Option(category.title, category.id)));
  if (snapshot.categories.some((category) => category.id === preferred)) select.value = preferred;
}

function renderCategories() {
  if (!snapshot.categories.some((category) => category.id === categoryFilter)) categoryFilter = '';
  const rows = [{ id: '', title: '전체 할 일' }, ...snapshot.categories].map((category) => {
    const row = node('div', 'category-row');
    const filter = control('category-filter', '', () => { categoryFilter = category.id; render(); });
    filter.dataset.focus = `category-${category.id}`;
    filter.setAttribute('aria-pressed', String(category.id === categoryFilter));
    if (category.id) filter.append(dot(category.color));
    filter.append(node('span', 'category-name', category.title));
    row.append(filter);
    if (category.id) {
      const edit = control('icon-button category-edit', '⋯', () => openCategory(category));
      edit.dataset.focus = `edit-category-${category.id}`;
      edit.setAttribute('aria-label', `${category.title} 카테고리 편집`);
      row.append(edit);
    }
    return row;
  });
  element('categories').replaceChildren(...rows);
  const select = element('quick-category');
  options(select, categoryFilter || select.value);
}

function taskRow(task, context) {
  const row = node('li', 'task-row');
  row.dataset.done = task.is_complete;
  const check = node('label', 'check');
  const input = node('input');
  input.type = 'checkbox';
  input.checked = task.is_complete;
  input.dataset.focus = `complete-${task.id}`;
  input.setAttribute('aria-label', `${task.title} 완료`);
  input.addEventListener('change', async () => {
    const changed = await write('complete_task', { id: task.id, is_complete: input.checked }, element('workspace-status'), input);
    if (!changed) input.checked = task.is_complete;
  });
  check.append(input);
  const edit = control('task-label', '', () => openTask(task));
  edit.dataset.focus = `edit-${task.id}`;
  edit.append(node('span', 'task-title', task.title));
  const date = context === 'overdue' ? task.due_date?.slice(5).replace('-', '/') : '';
  const details = [date, task.notes, task.repeat_rule !== 'never' ? '반복' : ''].filter(Boolean).join(' · ');
  if (details) edit.append(node('span', 'task-notes muted', details));
  row.append(check, edit);
  if (context === 'overdue') {
    const move = control('move', '오늘로', () => write('move_task', { id: task.id, due_date: dateKey(new Date()) }, element('workspace-status'), move));
    move.setAttribute('aria-label', `${task.title} 오늘로 옮기기`);
    row.append(move);
  }
  return row;
}

function section(tasks, context, title) {
  const panel = node('section', context === 'selected' ? '' : 'task-section');
  if (title) panel.append(node('h2', '', title));
  const byCategory = Map.groupBy(tasks, (task) => task.category_id);
  for (const category of snapshot.categories) {
    const grouped = byCategory.get(category.id);
    if (!grouped?.length) continue;
    const group = node('div', 'task-group');
    const heading = node('h3');
    heading.append(dot(category.color), category.title);
    const list = node('ul', 'task-list');
    list.append(...grouped.map((task) => taskRow(task, context)));
    group.append(heading, list);
    panel.append(group);
  }
  return panel;
}

function render() {
  const focused = document.activeElement?.dataset.focus;
  const today = dateKey(new Date());
  const day = dateKey(selected);
  renderedDay = today;
  renderCalendar(today);
  renderCategories();
  const tasks = snapshot.tasks.filter((task) => !categoryFilter || task.category_id === categoryFilter);
  const scheduled = tasks.filter((task) => task.due_date === day);
  const overdue = tasks.filter((task) => task.due_date && task.due_date < today && !task.is_complete);
  const unscheduled = tasks.filter((task) => !task.due_date);
  element('progress').textContent = scheduled.length ? `${scheduled.filter((task) => task.is_complete).length} / ${scheduled.length} 완료` : '';
  const groups = [scheduled.length ? section(scheduled, 'selected') : node('p', 'empty', '이날에 등록된 할 일이 없어요.')];
  if (day === today && overdue.length) groups.push(section(overdue, 'overdue', '밀린 할 일'));
  if (day === today && unscheduled.length) groups.push(section(unscheduled, 'unscheduled', '날짜 미정'));
  element('lists').replaceChildren(...groups);
  if (focused) workspace.querySelector(`[data-focus="${CSS.escape(focused)}"]`)?.focus({ preventScroll: true });
}

function message(target, content) {
  target.textContent = content;
  target.hidden = !content;
}

function errorMessage(error) {
  if (error.code === '42501') return 'todobyjong에 등록된 개인 계정으로 로그인해 주세요.';
  return error instanceof SessionExpired || !error.status ? error.message : '작업을 마치지 못했어요. 잠시 후 다시 시도해 주세요.';
}

function showLogin(content = '') {
  ++loadVersion;
  for (const dialog of document.querySelectorAll('dialog[open]')) dialog.close();
  workspace.hidden = true;
  account.hidden = false;
  loginForm.hidden = !cloud;
  loginForm.reset();
  snapshot = { categories: [], tasks: [] };
  categoryFilter = '';
  element('lists').replaceChildren();
  element('quick-title').value = '';
  message(element('login-status'), content);
}

async function readLatest() {
  const version = ++loadVersion;
  const next = await cloud.snapshot();
  if (version !== loadVersion) return;
  if (JSON.stringify(snapshot) !== JSON.stringify(next) || renderedDay !== dateKey(new Date())) {
    snapshot = next;
    render();
  }
}

async function refresh(manual = false) {
  if (pendingWrite || workspace.hidden || (document.hidden && !manual)) return;
  try { await readLatest(); }
  catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else if (manual) message(element('workspace-status'), errorMessage(error));
  }
}

async function enterWorkspace() {
  await cloud.change('bootstrap');
  snapshot = await cloud.snapshot();
  account.hidden = true;
  workspace.hidden = false;
  element('account-label').textContent = cloud.accountLabel;
  render();
}

async function connect() {
  const retry = element('retry-connection');
  retry.hidden = true;
  message(element('login-status'), '연결을 확인하는 중…');
  try {
    cloud = await connectCloud();
    if (cloud.signedIn) await enterWorkspace();
    else showLogin();
  } catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else {
      loginForm.hidden = true;
      retry.hidden = false;
      message(element('login-status'), error.status === 503
        ? '동기화 저장소를 설정하는 중이에요.'
        : '동기화 서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.');
    }
  }
}

async function write(kind, payload, status, button) {
  if (pendingWrite) return false;
  pendingWrite = true;
  ++loadVersion;
  if (button) button.disabled = true;
  message(status, '');
  try { await cloud.change(kind, payload); }
  catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else message(status, errorMessage(error));
    return false;
  } finally {
    if (button) button.disabled = false;
    pendingWrite = false;
  }
  try { await readLatest(); }
  catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else message(element('workspace-status'), '저장했지만 목록을 새로고침하지 못했어요.');
  }
  return true;
}

function openTask(task) {
  editingTask = task;
  const fields = taskForm.elements;
  fields.title.value = task.title;
  fields.notes.value = task.notes;
  fields.due_date.value = task.due_date ?? '';
  fields.repeat_rule.value = task.repeat_rule;
  fields.repeat_rule.disabled = !task.due_date;
  options(fields.category_id, task.category_id);
  message(taskForm.querySelector('[data-error]'), '');
  taskDialog.showModal();
}

function openCategory(category) {
  editingCategory = category;
  element('category-editor-title').textContent = category ? '카테고리 편집' : '카테고리 추가';
  categoryForm.elements.title.value = category?.title ?? '';
  categoryForm.elements.color.value = category?.color ?? 'pine';
  message(categoryForm.querySelector('[data-error]'), '');
  categoryDialog.showModal();
}

loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = loginForm.querySelector('[type="submit"]');
  const data = new FormData(loginForm);
  button.disabled = true;
  message(element('login-status'), '로그인 중…');
  try {
    await cloud.login(data.get('identifier').trim(), data.get('password'));
    await enterWorkspace();
    loginForm.reset();
  } catch (error) {
    if (error.code === '42501') await cloud.logout().catch(() => {});
    message(element('login-status'), errorMessage(error));
  }
  finally { button.disabled = false; }
});

quick.addEventListener('submit', async (event) => {
  event.preventDefault();
  const title = quick.elements.title.value.trim();
  if (!title) return quick.elements.title.focus();
  const added = await write('add_task', { id: crypto.randomUUID(), title, category_id: quick.elements.category_id.value, due_date: dateKey(selected) },
    element('workspace-status'), quick.querySelector('[type="submit"]'));
  if (added && quick.elements.title.value.trim() === title) quick.elements.title.value = '';
});

taskForm.elements.due_date.addEventListener('input', () => { taskForm.elements.repeat_rule.disabled = !taskForm.elements.due_date.value; });
taskForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(taskForm));
  if (!data.title.trim()) return taskForm.elements.title.focus();
  data.id = editingTask.id;
  data.due_date ||= null;
  if (await write('edit_task', data, taskForm.querySelector('[data-error]'), taskForm.querySelector('[type="submit"]'))) taskDialog.close();
});

categoryForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(categoryForm));
  if (!data.title.trim()) return categoryForm.elements.title.focus();
  data.id = editingCategory?.id ?? crypto.randomUUID();
  if (await write(editingCategory ? 'edit_category' : 'add_category', data, categoryForm.querySelector('[data-error]'),
    categoryForm.querySelector('[type="submit"]'))) categoryDialog.close();
});

element('delete-task').addEventListener('click', () => {
  deletingTask = editingTask;
  element('delete-label').textContent = deletingTask.title;
  message(deleteDialog.querySelector('[data-error]'), '');
  deleteDialog.showModal();
});
element('delete-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  if (await write('delete_task', { id: deletingTask.id }, deleteDialog.querySelector('[data-error]'), event.submitter)) {
    deleteDialog.close();
    taskDialog.close();
  }
});

element('add-category').addEventListener('click', () => openCategory());
element('today-button').addEventListener('click', () => selectDay(new Date()));
element('settings-open').addEventListener('click', () => settingsDialog.showModal());
element('refresh').addEventListener('click', () => { settingsDialog.close(); void refresh(true); });
element('retry-connection').addEventListener('click', connect);
element('logout').addEventListener('click', async () => {
  const button = element('logout');
  if (pendingWrite) return;
  button.disabled = true;
  try { await cloud.logout(); } catch { /* The local session was cleared. */ }
  finally { button.disabled = false; showLogin(); }
});
for (const button of document.querySelectorAll('[data-close]')) button.addEventListener('click', () => button.closest('dialog').close());
for (const button of document.querySelectorAll('[data-week]')) button.addEventListener('click', () => selectDay(offsetDate(selected, Number(button.dataset.week) * 7)));
for (const button of document.querySelectorAll('[data-month]')) button.addEventListener('click', () => {
  visibleMonth = new Date(visibleMonth.getFullYear(), visibleMonth.getMonth() + Number(button.dataset.month), 1, 12);
  renderCalendar(dateKey(new Date()));
});

document.addEventListener('visibilitychange', () => void refresh());
window.addEventListener('focus', () => void refresh());
window.setInterval(() => void refresh(), 30000);
void connect();
