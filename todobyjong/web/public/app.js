import { setupTaskExport } from './task-export.js';
import { loadHolidays } from './holidays.js';
import { setupMemo } from './memo.js';
import { setupSidebarResize } from './sidebar-resize.js';
import { connectCloud, SessionExpired } from './cloud.js';
import { calendarDays, dateKey, mondayFirst, offsetDate, offsetMonth, routineLabel, routineOccurs, weekdayIndex, weekdays } from './planner.js';
import { setupSocial } from './social.js';

const element = (id) => document.getElementById(id);
const memo = setupMemo();
const account = element('account');
const workspace = element('workspace');
setupSidebarResize(workspace, element('workspace-sidebar'), element('sidebar-resize'));
const taskDialog = element('task-editor');
const taskActions = element('task-actions');
const destination = element('move-calendar');
const listActions = element('list-actions');
const overdueDialog = element('overdue-dialog');
const categoryDialog = element('category-editor');
const settingsDialog = element('settings-dialog');
const deleteDialog = element('delete-dialog');
const routineDialog = element('routine-editor');
const routinesDialog = element('routines-dialog');
const historyDialog = element('history-dialog');
const calendarDialog = element('calendar-dialog');
const wideLayout = matchMedia('(min-width: 70rem)');
const lightPreference = matchMedia('(prefers-color-scheme: light)');
const taskForm = element('task-form');
const categoryForm = element('category-form');
const routineForm = element('routine-form');
const loginForm = element('login-form');
const signupForm = element('signup-form');

function showAuthForm(signup, status = '') {
  loginForm.hidden = signup;
  signupForm.hidden = !signup;
  if (signup) loginForm.elements.password.value = '';
  else signupForm.reset();
  message(element('login-status'), status);
}
const fullDate = new Intl.DateTimeFormat('ko-KR', { dateStyle: 'full' });
const longMonth = new Intl.DateTimeFormat('ko-KR', { year: 'numeric', month: 'long' });
const dayHeading = new Intl.DateTimeFormat('ko-KR', { month: 'long', day: 'numeric', weekday: 'long' });

let cloud;
let snapshot = { categories: [], tasks: [] };
let selected = new Date();
let holidays = {};
const savedCalendarView = localStorage.getItem('todobyjong-calendar-view');
let calendarView = savedCalendarView === 'week' ? 'week' : 'month';
let showAllTasks = false;
let categoryFilter = '';
let inlineDraft;
let cancelActiveDrag;
const collapsedCategories = new Set();
let editingTask;
let actionTask;
let editingCategory;
let editingRoutine;
let deletingItem;
let sortingCategory;
let pendingWrite = false;
let loadVersion = 0;
let renderedDay = '';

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
  if (dateKey(date) !== dateKey(selected)) inlineDraft = undefined;
  selected = date;
  showAllTasks = false;
  render();
}

function placeCalendar() {
  const panel = element('calendar-panel');
  const destination = element(wideLayout.matches ? 'planner-side' : 'calendar-dialog-panel');
  const focused = panel.contains(document.activeElement);
  const inDialog = calendarDialog.open;
  const active = document.activeElement;
  if (wideLayout.matches && inDialog) calendarDialog.close();
  if (panel.parentElement === destination) return;
  destination.append(panel);
  if (focused || inDialog) {
    if (wideLayout.matches) (focused ? active : panel.querySelector('[aria-pressed="true"]'))?.focus();
    else element('calendar-open').focus();
  }
}

function applyTheme(preference) {
  const light = preference === 'system' ? lightPreference.matches : preference === 'light';
  document.documentElement.dataset.theme = light ? 'light' : 'dark';
  const icon = light ? '/icon.png' : '/icon-dark-mode.png';
  element('favicon').href = lightPreference.matches ? '/icon.png' : '/icon-dark-mode.png';
  for (const image of document.querySelectorAll('.app-icon')) image.src = icon;
}

function visibleCategory(id) { return !categoryFilter || id === categoryFilter; }

function routinesFor(day, filter = visibleCategory, includeSuggestions = false) {
  const statuses = new Map((snapshot.routine_days ?? []).filter((entry) => entry.scheduled_on === day)
    .map((entry) => [entry.routine_id, entry.status]));
  return (snapshot.routines ?? []).filter((routine) => filter(routine.category_id)
    && (statuses.has(routine.id) || ((includeSuggestions || !routine.manual_add) && routineOccurs(routine, day))))
    .map((routine) => ({ routine, day, status: statuses.get(routine.id) }))
    .sort((a, b) => (a.routine.time_of_day ?? '24:00').localeCompare(b.routine.time_of_day ?? '24:00'));
}

function dateButton(date, today, monthly) {
  const day = dateKey(date);
  const tasks = snapshot.tasks.filter((task) => task.due_date === day && visibleCategory(task.category_id));
  const routines = routinesFor(day).filter((entry) => entry.status !== 'skipped');
  const remaining = tasks.filter((task) => !task.is_complete).length + routines.filter((entry) => entry.status !== 'completed').length;
  const ids = new Set([...tasks.map((task) => task.category_id), ...routines.map((entry) => entry.routine.category_id)]);
  const button = control('', null, () => {
    selectDay(date);
    if (calendarDialog.open) calendarDialog.close();
  });
  if (holidays[day]) {
    button.title = holidays[day];
    button.classList.add('holiday');
  }
  button.dataset.focus = `${monthly ? 'month' : 'week'}-${day}`;
  button.setAttribute('aria-label', `${fullDate.format(date)}${holidays[day] ? ', ' + holidays[day] : ''}, 할 일 ${tasks.length}개, 고정 일정 ${routines.length}개, 남은 할 일 ${remaining}개`);
  button.setAttribute('aria-pressed', String(!showAllTasks && day === dateKey(selected)));
  if (day === today) {
    button.classList.add('today');
    button.setAttribute('aria-current', 'date');
  }
  if (monthly && date.getMonth() !== selected.getMonth()) button.classList.add('outside');
  if (!monthly) button.append(node('small', '', weekdays[date.getDay()]));
  button.append(node('strong', '', date.getDate()));
  const markers = node('span', 'day-markers');
  markers.append(...snapshot.categories.filter((category) => ids.has(category.id)).slice(0, 3).map((category) => dot(category.color)));
  const status = node('span', 'day-count', remaining > 99 ? '99+' : remaining || (ids.size ? '✓' : ''));
  status.setAttribute('aria-hidden', 'true');
  if (!remaining && ids.size) status.classList.add('is-complete');
  const detail = node('span', 'day-detail');
  detail.append(status, markers);
  button.append(detail);
  return button;
}

function renderCalendar(today) {
  const monthly = calendarView === 'month';
  const grid = element('calendar-grid');
  grid.className = monthly ? 'month-grid' : 'week';
  element('full-date').hidden = showAllTasks;
  const context = element('full-date');
  context.textContent = `${selected.getFullYear()}년`;
  const holiday = holidays[dateKey(selected)];
  const heading = element('day-heading');
  heading.textContent = showAllTasks ? '전체 할 일' : dayHeading.format(selected);
  if (!showAllTasks && holiday) heading.append(node('span', 'holiday-name', holiday));
  element('month-label').textContent = longMonth.format(selected);
  element('calendar-weekdays').hidden = !monthly;
  for (const button of document.querySelectorAll('[data-calendar-view]')) {
    button.setAttribute('aria-pressed', String(button.dataset.calendarView === calendarView));
  }
  for (const button of document.querySelectorAll('[data-period]')) {
    button.setAttribute('aria-label', `${Number(button.dataset.period) < 0 ? '이전' : '다음'} ${monthly ? '달' : '주'}`);
  }
  grid.replaceChildren(...calendarDays(selected, monthly).map((date) => dateButton(date, today, monthly)));
}

function options(select, preferred) {
  select.replaceChildren(...snapshot.categories.map((category) => new Option(category.title, category.id)));
  if (snapshot.categories.some((category) => category.id === preferred)) select.value = preferred;
}

function renderCategories() {
  if (!snapshot.categories.some((category) => category.id === categoryFilter)) categoryFilter = '';
  const day = dateKey(selected);
  const items = showAllTasks ? snapshot.tasks : snapshot.tasks.filter((task) => task.due_date === day);
  const visibleRoutines = showAllTasks ? [] : routinesFor(day, () => true).filter(({ status }) => status !== 'skipped');
  const counts = new Map();
  for (const id of [...items.map((task) => task.category_id), ...visibleRoutines.map(({ routine }) => routine.category_id)]) {
    counts.set(id, (counts.get(id) ?? 0) + 1);
  }
  const rows = [{ id: '', title: '전체 할 일' }, ...snapshot.categories].map((category) => {
    const row = node('div', 'category-row');
    const filter = control('category-filter', '', () => { categoryFilter = category.id; render(); });
    filter.dataset.focus = `category-${category.id}`;
    filter.setAttribute('aria-pressed', String(category.id === categoryFilter));
    if (category.id) filter.append(dot(category.color));
    filter.append(node('span', 'category-name', category.title));
    filter.append(node('span', 'category-count', category.id ? counts.get(category.id) ?? 0 : items.length + visibleRoutines.length));
    row.append(filter);
    if (category.id) {
      row.dataset.categoryOrder = category.id;
      if (canReorderCategories()) enableCategoryReorder(row, filter, category, '[data-category-order]');
      const edit = control('icon-button category-edit', '⋯', () => openCategory(category));
      edit.dataset.focus = `edit-category-${category.id}`;
      edit.setAttribute('aria-label', `${category.title} 카테고리 편집`);
      row.append(edit);
    }
    return row;
  });
  element('categories').replaceChildren(...rows);
}

function dropPosition(element, y) {
  const rect = element.getBoundingClientRect();
  return y < rect.top + rect.height / 2 ? 'before' : 'after';
}

function canReorderCategories() {
  return Array.isArray(snapshot.routines) && snapshot.categories.length > 1;
}

function enableCategoryReorder(source, handle, category, selector) {
  const group = handle.closest(selector) ?? source;
  const reorder = (anchor, placement) => {
    const ids = snapshot.categories.map(({ id }) => id).filter((id) => id !== category.id);
    const index = ids.indexOf(anchor);
    if (index < 0) return;
    ids.splice(index + (placement === 'after' ? 1 : 0), 0, category.id);
    if (ids.every((id, i) => id === snapshot.categories[i].id)) return;
    return write('reorder_categories', { ids }, element('workspace-status'), handle, true);
  };
  handle.setAttribute('aria-keyshortcuts', 'Alt+ArrowUp Alt+ArrowDown');
  handle.addEventListener('keydown', (event) => {
    if (!event.altKey || !['ArrowUp', 'ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    const position = snapshot.categories.findIndex(({ id }) => id === category.id);
    const up = event.key === 'ArrowUp';
    const neighbor = snapshot.categories[position + (up ? -1 : 1)];
    if (neighbor) void reorder(neighbor.id, up ? 'before' : 'after');
  });
  enableDrag(source, handle, category.title, category.color, (hit, y) => {
    const target = hit?.closest(selector);
    if (!target || target === group || target.parentElement !== group.parentElement) return undefined;
    return { element: target, placement: dropPosition(target, y) };
  }, ({ element: anchor, placement }) => reorder(anchor.dataset.categoryOrder ?? anchor.dataset.taskCategory, placement));
}

function enableRowReorder(row, label, task, peers, color) {
  row.dataset.taskId = task.id;
  const status = element('workspace-status');
  const reorder = (anchor, placement) => write('reorder_task', {
    id: task.id, anchor_id: anchor, placement, source_day: task.due_date,
  }, status, label, 'layout');
  if (snapshot.task_layout_version && peers.length > 1) {
    label.setAttribute('aria-keyshortcuts', 'ArrowUp ArrowDown');
    label.addEventListener('keydown', (event) => {
      if (!['ArrowUp', 'ArrowDown'].includes(event.key)) return;
      event.preventDefault();
      const direction = event.key === 'ArrowUp' ? -1 : 1;
      const anchor = peers[peers.findIndex(({ id }) => id === task.id) + direction];
      if (anchor) void reorder(anchor.id, direction < 0 ? 'before' : 'after');
    });
  }
  enableDrag(row, label, task.title, color, (hit, y) => {
    const group = hit?.closest('[data-task-category]');
    if (!group) return undefined;
    const crossCategory = group.dataset.taskCategory !== task.category_id;
    const list = group.querySelector('.scheduled-tasks');
    const rows = [...(list?.querySelectorAll('[data-task-id]') ?? [])]
      .filter((peer) => peer.dataset.done === row.dataset.done);
    const anchor = rows.find((peer) => {
      const rect = peer.getBoundingClientRect();
      return y >= rect.top && y < rect.bottom;
    });
    if (crossCategory) {
      const next = anchor ?? (rows.length && y < list.getBoundingClientRect().top ? rows[0] : rows.at(-1));
      const placement = next ? dropPosition(next, y) : 'category';
      return { element: next ?? group.querySelector('h3'), category: group.dataset.taskCategory, list, placement };
    }
    if (snapshot.task_layout_version && anchor && anchor !== row) {
      const step = rows.indexOf(anchor) - rows.indexOf(row);
      const placement = step === 1 ? 'after' : step === -1 ? 'before' : dropPosition(anchor, y);
      return { element: anchor, placement };
    }
  }, ({ element: anchor, category, placement }) => category
    ? write('move_task_category', { task, category, anchor: anchor.dataset.taskId, placement }, status, label)
    : reorder(anchor.dataset.taskId, placement));
}

function enableDrag(source, label, title, color, findTarget, commit) {
  label.classList.add('task-draggable');
  let origin;
  let target;
  let previewCard;
  let offset;
  let slot;
  let shifted = [];
  let point;
  let scrollFrame;
  let settling = false;
  let suppressClick = false;
  let hold;
  const cancel = () => finish(false);
  function clearSlot() {
    for (const row of shifted) row.style.removeProperty('--drag-shift');
    shifted = [];
    target?.list?.style.removeProperty('--drag-room');
    delete source.dataset.dragSlot;
    slot.hidden = true;
  }
  function preview(x, y) {
    point = { x, y };
    const left = Math.max(6, Math.min(x - offset.x, innerWidth - previewCard.offsetWidth - 6));
    previewCard.style.transform = `translate3d(${left}px, ${y - offset.y}px, 0)`;
    const next = findTarget(document.elementFromPoint(x, y), y);
    if (target?.element !== next?.element || target?.placement !== next?.placement) {
      if (target) delete target.element.dataset.drop;
      clearSlot();
      target = next;
      if (target) target.element.dataset.drop = target.placement;
    }
    const anchor = target?.element;
    // Keep the calendar rows stationary so shifted buttons cannot change the hit target.
    if (calendarDialog.contains(source) || !anchor) return;
    if (target.category) {
      const rect = source.getBoundingClientRect();
      const boundary = anchor.getBoundingClientRect();
      const list = target.list;
      const rows = [...(list?.children ?? [])];
      const insertion = rows.indexOf(anchor) + (target.placement === 'after' ? 1 : 0);
      if (list) list.style.setProperty('--drag-room', `${rect.height}px`);
      shifted = insertion < 0 ? [] : rows.slice(insertion);
      for (const row of shifted) row.style.setProperty('--drag-shift', `${rect.height}px`);
      const edge = target.placement === 'before' ? boundary.top : boundary.bottom;
      slot.hidden = false;
      slot.style.transform = `translate3d(${boundary.left}px, ${edge}px, 0)`;
      return;
    }
    if (anchor.parentElement !== source.parentElement) return;
    const rows = Array.from(source.parentElement.children);
    const from = rows.indexOf(source);
    const to = rows.indexOf(anchor) + (target.placement === 'after' ? 1 : 0);
    const down = to > from;
    const rect = source.getBoundingClientRect();
    const boundary = anchor.getBoundingClientRect();
    shifted = down ? rows.slice(from + 1, to) : rows.slice(to, from);
    for (const row of shifted) row.style.setProperty('--drag-shift', `${rect.height * (down ? -1 : 1)}px`);
    if (!shifted.length) return;
    source.dataset.dragSlot = '';
    slot.hidden = false;
    const edge = target.placement === 'after' ? boundary.bottom : boundary.top;
    slot.style.transform = `translate3d(${rect.left}px, ${down ? edge - rect.height : edge}px, 0)`;
  }
  function scrollNearEdge() {
    if (!previewCard || settling) return;
    const edge = 86;
    const bottom = innerHeight - (innerWidth < 760 ? 60 : 0);
    const delta = Math.max(0, point.y - bottom + edge) - Math.max(0, edge - point.y);
    if (delta) {
      const before = scrollY;
      window.scrollBy(0, Math.max(-15, Math.min(15, delta / 6)));
      if (scrollY !== before) preview(point.x, point.y);
    }
    scrollFrame = requestAnimationFrame(scrollNearEdge);
  }
  function startDrag() {
    if (pendingWrite || previewCard || !origin || !source.isConnected) return;
    const rect = source.getBoundingClientRect();
    offset = { x: origin.x - rect.left, y: origin.y - rect.top };
    previewCard = node('div', 'drag-preview');
    previewCard.setAttribute('aria-hidden', 'true');
    previewCard.style.width = `${Math.min(rect.width, innerWidth - 12)}px`;
    previewCard.style.minHeight = `${rect.height}px`;
    slot = node('div', 'drag-slot');
    slot.hidden = true;
    slot.setAttribute('aria-hidden', 'true');
    slot.style.width = `${rect.width}px`;
    slot.style.height = `${rect.height}px`;
    const layer = source.closest('dialog[open]') ?? document.body;
    layer.append(slot);
    previewCard.append(dot(color), node('span', '', title));
    layer.append(previewCard);
    suppressClick = true;
    source.dataset.dragging = '';
    cancelActiveDrag = cancel;
    preview(origin.x, origin.y);
    scrollFrame = requestAnimationFrame(scrollNearEdge);
  }
  function finish(drop) {
    clearTimeout(hold);
    cancelAnimationFrame(scrollFrame);
    const destination = drop && !settling ? target : undefined;
    if (destination && !calendarDialog.contains(source)) {
      settling = true;
      closeInlineEntry();
      previewCard.classList.add('is-settling');
      void Promise.resolve(commit(target)).finally(() => { if (settling) finish(false); });
      return;
    }
    if (target) delete target.element.dataset.drop;
    if (previewCard) {
      clearSlot();
      delete source.dataset.dragging;
      previewCard.remove();
      slot.remove();
      previewCard = undefined;
    }
    if (cancelActiveDrag === cancel) cancelActiveDrag = undefined;
    settling = false;
    target = undefined;
    origin = undefined;
    if (destination) void commit(destination);
  }

  label.addEventListener('click', (event) => {
    if (suppressClick && event.detail !== 0) event.stopImmediatePropagation();
    suppressClick = false;
  }, { capture: true });
  label.addEventListener('pointerdown', (event) => {
    if (event.pointerType === 'touch' || event.button !== 0 || pendingWrite || settling) return;
    suppressClick = false;
    origin = { x: event.clientX, y: event.clientY };
    label.setPointerCapture(event.pointerId);
  });
  label.addEventListener('pointermove', (event) => {
    // Touch pointers get implicit capture even when pointerdown ignores them.
    if (event.pointerType === 'touch' || !label.hasPointerCapture(event.pointerId) || !origin) return;
    if (!previewCard && Math.abs(event.clientY - origin.y) >= 5) startDrag();
    if (previewCard) preview(event.clientX, event.clientY);
  });
  label.addEventListener('pointerup', (event) => { if (event.pointerType !== 'touch') finish(true); });
  label.addEventListener('lostpointercapture', (event) => { if (event.pointerType !== 'touch' && !settling) finish(false); });

  label.addEventListener('touchstart', (event) => {
    if (event.touches.length !== 1 || pendingWrite) return finish(false);
    suppressClick = false;
    const { clientX, clientY } = event.touches[0];
    origin = { x: clientX, y: clientY };
    hold = setTimeout(startDrag, 500);
    cancelActiveDrag = cancel;
  }, { passive: true });
  label.addEventListener('touchmove', (event) => {
    if (!origin || event.touches.length !== 1) return finish(false);
    const { clientX, clientY } = event.touches[0];
    if (!previewCard && Math.hypot(clientX - origin.x, clientY - origin.y) > 8) return finish(false);
    if (previewCard) {
      if (event.cancelable) event.preventDefault();
      preview(clientX, clientY);
    }
  }, { passive: false });
  label.addEventListener('touchend', (event) => {
    if (previewCard && event.cancelable) event.preventDefault();
    finish(true);
  }, { passive: false });
  label.addEventListener('touchcancel', () => finish(false));
  label.addEventListener('contextmenu', (event) => { if (origin || previewCard) event.preventDefault(); });
}

function taskRow(task, context, peers, category) {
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
  const edit = control('task-label', '', () => openTaskActions(task));
  edit.dataset.focus = `edit-${task.id}`;
  edit.setAttribute('aria-haspopup', 'dialog');
  edit.append(node('span', 'task-title', task.title));
  const date = context === 'overdue' || context === 'all' ? task.due_date ?? '날짜 미정' : '';
  const details = [date, task.notes, task.repeat_rule !== 'never' ? '반복' : ''].filter(Boolean).join(' · ');
  if (details) edit.append(node('span', 'task-notes muted', details));
  row.append(check, edit);
  if (context === 'overdue') {
    const move = control('move', '오늘로', () => write('move_task', { id: task.id, due_date: dateKey(new Date()) }, element('overdue-status'), move));
    move.setAttribute('aria-label', `${task.title} 오늘로 옮기기`);
    row.append(move);
  } else {
    if (context === 'selected' && (snapshot.categories.length > 1 || (snapshot.task_layout_version && peers.length > 1))) {
      enableRowReorder(row, edit, task, peers, category.color);
    }
    const actions = control('icon-button task-more', '⋮', () => openTaskActions(task));
    actions.setAttribute('aria-label', `${task.title} 옵션`);
    actions.setAttribute('aria-haspopup', 'dialog');
    row.append(actions);
  }
  return row;
}

function isRoutineSuggestion({ routine, status }) {
  return routine.manual_add && !status;
}

function routineRow(entry) {
  const { routine, day, status } = entry;
  const row = node('li', 'task-row');
  row.dataset.done = status === 'completed' || status === 'skipped';
  if (isRoutineSuggestion(entry)) {
    row.classList.add('routine-suggestion');
    const marker = node('span', 'routine-suggestion-marker');
    marker.setAttribute('aria-hidden', 'true');
    const edit = control('task-label', [routine.title, routine.time_of_day?.slice(0, 5)].filter(Boolean).join(' '), () => openRoutine(routine));
    const add = control('icon-button', '+', () => write('set_routine_day',
      { id: routine.id, scheduled_on: day, status: 'added' }, element('workspace-status'), add, true));
    add.setAttribute('aria-label', `${routine.title} 추가`);
    add.dataset.focus = `routine-check-${routine.id}`;
    row.append(marker, edit, add);
    return row;
  }
  const check = node('label', 'check');
  const input = node('input');
  input.type = 'checkbox';
  input.checked = status === 'completed';
  input.disabled = status === 'skipped';
  input.dataset.focus = `routine-check-${routine.id}`;
  input.setAttribute('aria-label', `${routine.title} 완료`);
  input.addEventListener('change', async () => {
    const changed = await write('set_routine_day', { id: routine.id, scheduled_on: day, status: input.checked ? 'completed' : routine.manual_add ? 'added' : null },
      element('workspace-status'), input, true);
    if (!changed) input.checked = status === 'completed';
  });
  check.append(input);
  const edit = control('task-label', '', () => openRoutine(routine));
  edit.dataset.focus = `routine-edit-${routine.id}`;
  const details = [routine.time_of_day?.slice(0, 5), status === 'skipped' ? '건너뜀' : ''].filter(Boolean);
  edit.append(node('span', 'task-title', routine.title));
  if (details.length) edit.append(node('span', 'task-notes muted', details.join(' · ')));
  row.append(check, edit);
  if (status === 'skipped' || routineOccurs(routine, day)) {
    const skip = control('move', status === 'skipped' ? '다시 표시' : routine.manual_add ? '추가 취소' : '건너뛰기', () => write('set_routine_day',
      { id: routine.id, scheduled_on: day, status: status === 'skipped' || routine.manual_add ? null : 'skipped' }, element('workspace-status'), skip, true));
    skip.dataset.focus = `routine-skip-${routine.id}`;
    skip.setAttribute('aria-label', `${routine.title} ${skip.textContent}`);
    row.append(skip);
  }
  return row;
}

function inlineEntry(category, draft) {
  const form = node('form', 'inline-task-entry');
  const input = node('input');
  input.name = 'title';
  input.required = true;
  input.placeholder = '할 일 입력';
  input.value = draft.title;
  input.dataset.focus = `inline-${category.id}`;
  input.setAttribute('aria-label', `${category.title} 할 일 입력`);
  input.addEventListener('input', () => { draft.title = input.value; });
  const cancel = control('icon-button', '×', () => {
    inlineDraft = undefined;
    render();
    element('lists').querySelector(`[data-focus="add-${CSS.escape(category.id)}"]`)?.focus();
  });
  cancel.setAttribute('aria-label', '입력 닫기');
  const submit = node('button', 'primary', '추가');
  submit.type = 'submit';
  const status = node('p', 'error');
  status.setAttribute('role', 'alert');
  status.hidden = true;
  form.append(input, submit, cancel, status);
  form.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !pendingWrite) { event.preventDefault(); cancel.click(); }
  });
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const title = draft.title.trim();
    if (!title || pendingWrite) return;
    if (await write('add_task', { id: crypto.randomUUID(), title, category_id: category.id, due_date: draft.day },
      status, submit) && inlineDraft === draft && draft.title.trim() === title) {
      draft.title = '';
      const current = element('lists').querySelector(`[data-focus="inline-${CSS.escape(category.id)}"]`);
      if (current) { current.value = ''; current.focus(); }
    }
  });
  return form;
}

function closeInlineEntry() {
  inlineDraft = undefined;
  element('lists').querySelector('.inline-task-entry')?.remove();
}

document.addEventListener('click', (event) => {
  if (inlineDraft && !event.target.closest('.inline-task-entry, .category-quick-add, #release-offer')) closeInlineEntry();
});

function section(tasks, context, title, routines = []) {
  const panel = node('section', context === 'selected' ? '' : 'task-section');
  if (title) panel.append(node('h2', '', title));
  const byCategory = new Map();
  for (const task of tasks) {
    if (!byCategory.has(task.category_id)) byCategory.set(task.category_id, []);
    byCategory.get(task.category_id).push(task);
  }
  for (const category of snapshot.categories) {
    const grouped = byCategory.get(category.id) ?? [];
    if (context === 'selected' ? !visibleCategory(category.id) : !grouped.length) continue;
    const entries = context === 'selected' ? routines.filter(({ routine }) => routine.category_id === category.id) : [];
    const scheduled = entries.filter(entry => !isRoutineSuggestion(entry));
    const count = grouped.length + scheduled.filter(({ status }) => status !== 'skipped').length;
    const group = node('div', 'task-group');
    const heading = node('h3');
    if (context === 'selected') {
      group.dataset.taskCategory = category.id;
      const collapsed = collapsedCategories.has(category.id);
      const toggle = control('category-disclosure', '', () => {
        if (collapsed) collapsedCategories.delete(category.id);
        else collapsedCategories.add(category.id);
        render();
      });
      toggle.dataset.focus = `group-${category.id}`;
      toggle.setAttribute('aria-expanded', String(!collapsed));
      toggle.append(dot(category.color), node('span', '', category.title), node('small', 'muted', count));
      const add = control('icon-button category-quick-add', '+', () => {
        const day = dateKey(selected);
        if (inlineDraft?.category !== category.id || inlineDraft.day !== day) {
          inlineDraft = { category: category.id, day, title: '' };
        }
        collapsedCategories.delete(category.id);
        render();
        element('lists').querySelector(`[data-focus="inline-${CSS.escape(category.id)}"]`)?.focus();
      });
      add.dataset.focus = `add-${category.id}`;
      add.setAttribute('aria-label', `${category.title}에 할 일 추가`);
      heading.append(toggle);
      if (grouped.length > 1 && snapshot.task_layout_version) {
        const sort = control('icon-button category-sort', '', () => {
          sortingCategory = { category, grouped, day: dateKey(selected) };
          message(element('category-sort-status'), '');
          element('category-sort-dialog').showModal();
        });
        sort.setAttribute('aria-label', `${category.title} 정렬`);
        sort.setAttribute('aria-haspopup', 'dialog');
        sort.dataset.focus = `sort-category-${category.id}`;
        const icon = node('span', 'sort-arrows');
        icon.setAttribute('aria-hidden', 'true');
        icon.append(node('span'), node('span'));
        sort.append(icon);
        heading.append(sort);
      }
      heading.append(add);
      group.append(heading);
    } else heading.append(dot(category.color), category.title);
    if (!heading.parentElement) group.append(heading);
    if (context !== 'selected' || !collapsedCategories.has(category.id)) {
      const list = node('ul', context === 'selected' ? 'task-list scheduled-tasks' : 'task-list');
      for (const complete of [false, true]) {
        const peers = grouped.filter((task) => task.is_complete === complete);
        list.append(...peers.map((task) => taskRow(task, context, peers, category)));
        list.append(...scheduled.filter(({ status }) => (status === 'completed') === complete).map(routineRow));
      }
      list.append(...entries.filter(isRoutineSuggestion).map(routineRow));
      group.append(list);
      if (context === 'selected' && inlineDraft?.category === category.id && inlineDraft.day === dateKey(selected)) {
        group.append(inlineEntry(category, inlineDraft));
      }
    }
    panel.append(group);
  }
  return panel;
}

function renderOverdue() {
  const today = dateKey(new Date());
  const overdue = snapshot.tasks.filter((task) => task.due_date && task.due_date < today && !task.is_complete);
  element('overdue-list').replaceChildren(overdue.length ? section(overdue, 'overdue') : node('p', 'empty', '밀린 할 일이 없어요.'));
}

function render() {
  cancelActiveDrag?.();
  const focused = document.activeElement?.dataset.focus;
  const activeScope = calendarDialog.open ? calendarDialog : workspace;
  const today = dateKey(new Date());
  const day = dateKey(selected);
  renderedDay = today;
  renderCategories();
  renderCalendar(today);
  const tasks = snapshot.tasks.filter((task) => !categoryFilter || task.category_id === categoryFilter);
  element(showAllTasks ? 'nav-today' : 'nav-all').removeAttribute('aria-current');
  element(showAllTasks ? 'nav-all' : 'nav-today').setAttribute('aria-current', 'page');
  element('day-controls').hidden = showAllTasks;
  element('day-progress').hidden = showAllTasks;
  element('list-actions-open').hidden = showAllTasks;
  element('routines-open').hidden = !Array.isArray(snapshot.routines);
  if (showAllTasks) {
    element('tasks-left').textContent = `할 일 ${tasks.length}개`;
    element('progress').textContent = '';
    const sorted = [...tasks].sort((a, b) => (b.due_date ?? '').localeCompare(a.due_date ?? ''));
    element('lists').replaceChildren(sorted.length ? section(sorted, 'all') : node('p', 'empty', '등록된 할 일이 없어요.'));
    if (focused) activeScope.querySelector(`[data-focus="${CSS.escape(focused)}"]`)?.focus({ preventScroll: true });
    return;
  }
  const scheduled = tasks.filter((task) => task.due_date === day);
  const routines = routinesFor(day);
  const routineCount = routines.filter((entry) => entry.status !== 'skipped').length;
  const done = scheduled.filter((task) => task.is_complete).length + routines.filter((entry) => entry.status === 'completed').length;
  const total = scheduled.length + routineCount;
  const unscheduled = tasks.filter((task) => !task.due_date);
  element('tasks-left').textContent = total && done === total ? '모두 완료' : `남은 할 일 ${total - done}개`;
  element('progress').textContent = total ? `${done} / ${total} 완료` : '';
  const percent = total ? Math.round(done / total * 100) : 0;
  element('completion-meter').value = percent;
  element('completion-percent').textContent = `${percent}%`;
  const groups = [];
  if (snapshot.categories.length) groups.push(section(scheduled, 'selected', undefined, routinesFor(day, visibleCategory, true)));
  if (!groups.length) groups.push(node('p', 'empty', '이날에 등록된 할 일이 없어요.'));
  if (day === today && unscheduled.length) groups.push(section(unscheduled, 'unscheduled', '날짜 미정'));
  element('lists').replaceChildren(...groups);
  if (overdueDialog.open) renderOverdue();
  if (focused) activeScope.querySelector(`[data-focus="${CSS.escape(focused)}"]`)?.focus({ preventScroll: true });
}

function message(target, content) {
  target.textContent = content;
  target.hidden = !content;
}

function errorMessage(error) {
  if (error.code === '42501') return '관리자 승인을 받은 계정으로 로그인해 주세요.';
  if ((error instanceof SessionExpired || !error.status) && typeof error.message === 'string' && error.message.trim()) {
    return error.message;
  }
  return '작업을 마치지 못했어요. 잠시 후 다시 시도해 주세요.';
}

function showLogin(content = '') {
  if (window.nativePlanner) return void window.nativePlanner.fallback();
  memo.disconnect();
  ++loadVersion;
  for (const dialog of document.querySelectorAll('dialog[open]')) dialog.close();
  workspace.hidden = true;
  account.hidden = false;
  showAuthForm(false, content);
  loginForm.hidden = !cloud;
  loginForm.reset();
  snapshot = { categories: [], tasks: [] };
  categoryFilter = '';
  showAllTasks = false;
  inlineDraft = undefined;
  collapsedCategories.clear();
  element('lists').replaceChildren();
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
  if (!window.nativePlanner) await cloud.change('bootstrap');
  snapshot = await cloud.snapshot();
  account.hidden = true;
  workspace.hidden = false;
  element('account-label').textContent = cloud.accountLabel;
  render();
  memo.connect(cloud);
  if (window.nativePlanner) void window.nativePlanner.ready();
  else void checkRelease();
}

async function connect() {
  const retry = element('retry-connection');
  retry.hidden = true;
  message(element('login-status'), '연결을 확인하는 중…');
  try {
    cloud = await (window.nativePlanner?.connect() ?? connectCloud());
    const showSignup = new URLSearchParams(location.search).get('signup') === '1';
    if (cloud.signedIn && !showSignup) {
      if (!window.nativePlanner) message(element('login-status'), '자동 로그인 중…');
      await enterWorkspace();
    }
    else {
      showLogin();
      if (showSignup) showAuthForm(true);
    }
  } catch (error) {
    if (window.nativePlanner) return void window.nativePlanner.fallback();
    if (error instanceof SessionExpired) showLogin(error.message);
    else if (error.code === '42501') {
      await cloud.logout().catch(() => {});
      showLogin(errorMessage(error));
    }
    else {
      loginForm.hidden = true;
      signupForm.hidden = true;
      retry.hidden = false;
      message(element('login-status'), error.status === 503
        ? '동기화 저장소를 설정하는 중이에요.'
        : '동기화 서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.');
    }
  }
}

async function write(kind, payload, status, button, planner = false) {
  if (pendingWrite) return false;
  pendingWrite = true;
  ++loadVersion;
  if (button) button.disabled = true;
  message(status, '');
  try {
    if (kind === 'move_task_category') {
      const warning = await cloud.moveTaskCategory(payload.task, payload.category, payload.anchor, payload.placement);
      if (typeof warning === 'string') message(status, warning);
    } else if (kind === 'delete_category') await cloud.rpc('todo_delete_category', payload);
    else if (kind === 'add_routine' || kind === 'edit_routine') await cloud.saveRoutine(kind, payload);
    else if (planner === 'list') await cloud.listAction(kind, payload);
    else if (planner === 'layout') await cloud.layoutChange(kind, payload);
    else if (planner) await cloud.plannerChange(kind, payload);
    else await cloud.change(kind, payload);
  }
  catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else if (error.code === '22023' && ['reorder_task', 'move_task_category'].includes(kind)) {
      message(status, '할 일 위치가 바뀌었어요. 새로고침한 뒤 다시 옮겨 주세요.');
    }
    else message(status, errorMessage(error));
    return false;
  } finally {
    if (button) button.disabled = false;
    pendingWrite = false;
  }
  if (kind === 'delete_task' || (planner === 'list' && kind === 'delete')) {
    const removed = new Set(kind === 'delete_task' ? [payload.id] : payload.ids);
    snapshot.tasks = snapshot.tasks.filter(task => !removed.has(task.id));
    render();
  }
  try { await readLatest(); }
  catch (error) {
    if (error instanceof SessionExpired) showLogin(error.message);
    else message(element('workspace-status'), '저장했지만 목록을 새로고침하지 못했어요.');
  }
  return true;
}

function renderHistory(view) {
  const results = element('history-results');
  element('history-field').hidden = view === 'stats';
  for (const button of historyDialog.querySelectorAll('[data-history-view]')) {
    button.setAttribute('aria-pressed', String(button.dataset.historyView === view));
  }
  if (view === 'stats') {
    const days = calendarDays(selected, true).filter((date) => date.getMonth() === selected.getMonth()).map(dateKey);
    const dates = new Set(days);
    const entries = snapshot.tasks.filter((task) => dates.has(task.due_date))
      .map((task) => ({ category: task.category_id, done: task.is_complete }));
    for (const day of days) {
      for (const { routine, status } of routinesFor(day, () => true)) {
        if (status !== 'skipped') entries.push({ category: routine.category_id, done: status === 'completed' });
      }
    }
    results.replaceChildren(node('h3', '', longMonth.format(selected)));
    if (!entries.length) {
      results.append(node('p', 'empty', '이번 달에 등록된 일정이 없어요.'));
      return;
    }
    const addProgress = (title, items) => {
      if (!items.length) return;
      const count = items.filter(({ done }) => done).length;
      const field = node('label', 'history-progress', `${title} · ${count} / ${items.length} 완료`);
      const progress = node('progress');
      progress.max = items.length;
      progress.value = count;
      field.append(progress);
      results.append(field);
    };
    addProgress('전체', entries);
    for (const category of snapshot.categories) {
      addProgress(category.title, entries.filter((entry) => entry.category === category.id));
    }
    return;
  }

  const query = element('history-query').value.trim().normalize().toLocaleLowerCase('ko-KR');
  const categoryTitles = new Map(snapshot.categories.map(({ id, title }) => [id, title]));
  results.replaceChildren();
  if (!query) return;
  const addMatch = (item, detail, open) => {
    const category = categoryTitles.get(item.category_id) ?? '';
    if (![item.title, item.notes ?? '', category].some((value) => value.normalize().toLocaleLowerCase('ko-KR').includes(query))) return;
    const button = control('quiet history-result', item.title, () => {
      historyDialog.close();
      open(item);
    });
    button.append(node('small', '', [category, detail].filter(Boolean).join(' · ')));
    results.append(button);
  };
  for (const task of snapshot.tasks) addMatch(task, task.due_date ?? '날짜 미정', openTask);
  for (const routine of snapshot.routines ?? []) addMatch(routine, '고정 일정', openRoutine);
  if (!results.childElementCount) results.append(node('p', 'empty', '검색 결과가 없어요.'));
}

function openTaskActions(task) {
  actionTask = task;
  element('task-actions-title').textContent = task.title;
  const category = snapshot.categories.find(({ id }) => id === task.category_id);
  element('task-actions-details').textContent = [category?.title, task.due_date ?? '날짜 미정', task.is_complete ? '완료' : '미완료'].filter(Boolean).join(' · ');
  const now = new Date();
  element('task-to-today').disabled = task.due_date === dateKey(now);
  element('task-to-tomorrow').disabled = task.due_date === dateKey(offsetDate(now, 1));
  for (const [id, direction] of [['task-order-up', -1], ['task-order-down', 1]]) {
    element(id).hidden = !taskOrderNeighbor(task, direction);
  }
  message(element('task-actions-error'), '');
  taskActions.showModal();
}

function taskOrderNeighbor(task, offset) {
  if (!snapshot.task_layout_version || task.due_date !== dateKey(selected)) return;
  const rows = snapshot.tasks.filter((row) => row.due_date === task.due_date && row.category_id === task.category_id && row.is_complete === task.is_complete);
  const index = rows.findIndex(({ id }) => id === task.id);
  return index < 0 ? undefined : rows[index + offset];
}

async function moveTaskFromActions(day, button) {
  const task = actionTask;
  if (!task || !day || day === task.due_date) return;
  if (await write('move_task', { id: task.id, due_date: day }, element('task-actions-error'), button) && actionTask === task) {
    taskActions.close();
  }
}

function openTask(task, field = 'title') {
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
  fields[field].focus();
}

function openCategory(category) {
  editingCategory = category;
  element('category-editor-title').textContent = category ? '카테고리 편집' : '카테고리 추가';
  categoryForm.elements.title.value = category?.title ?? '';
  categoryForm.elements.color.value = category?.color ?? 'pine';
  message(categoryForm.querySelector('[data-error]'), '');
  updateCategoryPosition();
  categoryDialog.showModal();
}

function updateCategoryPosition() {
  const index = snapshot.categories.findIndex((category) => category.id === editingCategory?.id);
  const remove = element('delete-category');
  remove.hidden = index < 0;
  remove.disabled = snapshot.categories.length < 2;
  element('category-position').hidden = !Array.isArray(snapshot.routines) || index < 0;
  for (const button of document.querySelectorAll('[data-category-offset]')) {
    const next = index + Number(button.dataset.categoryOffset);
    button.disabled = next < 0 || next >= snapshot.categories.length;
  }
}

function showRoutines() {
  const rules = snapshot.routines ?? [];
  const rows = rules.map((routine) => {
    const button = control('routine-rule', '', () => { routinesDialog.close(); openRoutine(routine); });
    const details = [routineLabel(routine), routine.time_of_day?.slice(0, 5)].filter(Boolean).join(' · ');
    button.append(node('strong', '', routine.title), node('small', 'muted', details));
    return button;
  });
  element('routine-rules').replaceChildren(...(rows.length ? rows : [node('p', 'muted', '반복할 일정과 요일을 추가해 보세요.')]));
  element('add-routine').disabled = !snapshot.categories.length;
  routinesDialog.showModal();
}

function updateRoutineFields() {
  const fields = routineForm.elements;
  const units = { daily: '일', weekly: '주', monthly: '개월' };
  element('interval-label').textContent = `반복 간격 (${units[fields.frequency.value]})`;
  element('routine-weekdays').hidden = fields.frequency.value !== 'weekly';
  element('routine-weekdays').disabled = fields.frequency.value !== 'weekly';
  element('routine-month-day').hidden = fields.frequency.value !== 'monthly';
  fields.month_day.required = fields.frequency.value === 'monthly';
  fields.month_day.disabled = fields.frequency.value !== 'monthly';
  fields.end_on.min = fields.start_on.value;
}

function openRoutine(routine) {
  if (!Array.isArray(snapshot.routines)) return;
  editingRoutine = routine;
  const fields = routineForm.elements;
  routineForm.reset();
  element('routine-heading').textContent = routine ? '고정 일정 편집' : '고정 일정 추가';
  fields.title.value = routine?.title ?? '';
  fields.notes.value = routine?.notes ?? '';
  fields.frequency.value = routine?.frequency ?? 'weekly';
  fields.manual_add.value = String(routine?.manual_add === true);
  fields.every.value = routine?.every ?? 1;
  fields.start_on.value = routine?.start_on ?? dateKey(selected);
  fields.end_on.value = routine?.end_on ?? '';
  fields.month_day.value = routine?.month_day ?? selected.getDate();
  fields.time_of_day.value = routine?.time_of_day?.slice(0, 5) ?? '';
  const weekdays = routine?.weekdays || (1 << weekdayIndex(selected));
  for (const input of element('routine-weekdays').querySelectorAll('input')) input.checked = Boolean(weekdays & Number(input.value));
  options(fields.category_id, routine?.category_id || categoryFilter);
  element('delete-routine').hidden = !routine;
  message(routineForm.querySelector('[data-error]'), '');
  updateRoutineFields();
  routineDialog.showModal();
}

function confirmDelete(item, planner) {
  deletingItem = { item, planner };
  element('delete-heading').textContent = planner ? '고정 일정을 삭제할까요?' : '이 할 일을 삭제할까요?';
  element('delete-label').textContent = planner ? `${item.title}의 반복 일정과 완료 기록이 삭제돼요.` : [item.title, item.due_date ?? "날짜 미정"].join(" · ");
  message(deleteDialog.querySelector('[data-error]'), '');
  deleteDialog.showModal();
}

element('signup-open').addEventListener('click', () => {
  showAuthForm(true);
  signupForm.elements.identifier.focus();
});
element('signup-back').addEventListener('click', () => {
  showAuthForm(false);
  loginForm.elements.identifier.focus();
});
signupForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const { identifier, password, confirmation } = signupForm.elements;
  if (password.value !== confirmation.value) {
    message(element('login-status'), '비밀번호가 서로 달라요.');
    confirmation.focus();
    return;
  }
  const loginID = identifier.value.trim().toLowerCase();
  const buttons = [...signupForm.querySelectorAll('button')];
  buttons.forEach(button => { button.disabled = true; });
  message(element('login-status'), '회원가입을 요청하는 중…');
  try {
    await cloud.signUp(loginID, password.value);
    showAuthForm(false, '가입을 신청했어요. 관리자가 승인한 뒤 로그인해 주세요.');
    loginForm.elements.identifier.value = loginID;
    loginForm.elements.password.focus();
  } catch (error) {
    message(element('login-status'), errorMessage(error));
  } finally {
    buttons.forEach(button => { button.disabled = false; });
  }
});

loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = loginForm.querySelector('[type="submit"]');
  const data = new FormData(loginForm);
  const remember = loginForm.elements.remember?.checked ?? true;
  button.disabled = true;
  message(element('login-status'), '로그인 중…');
  try {
    await cloud.login(data.get('identifier').trim(), data.get('password'), { remember });
    await enterWorkspace();
    loginForm.reset();
  } catch (error) {
    if (error.code === '42501') await cloud.logout().catch(() => {});
    message(element('login-status'), errorMessage(error));
  }
  finally { button.disabled = false; }
});

taskForm.elements.due_date.addEventListener('input', () => { taskForm.elements.repeat_rule.disabled = !taskForm.elements.due_date.value; });
element('task-to-today').addEventListener('click', (event) => void moveTaskFromActions(dateKey(new Date()), event.currentTarget));
element('task-to-tomorrow').addEventListener('click', (event) => void moveTaskFromActions(dateKey(offsetDate(new Date(), 1)), event.currentTarget));
let destinationState;
const confirmDate = element('move-calendar-confirm');
const moveStatus = element('move-calendar-status');

function renderDestination() {
  const { month, day, source } = destinationState;
  element('move-calendar-month').textContent = longMonth.format(month);
  const grid = element('move-calendar-days');
  const dates = calendarDays(month, true).map((date) => {
    if (date.getMonth() !== month.getMonth()) return node('span');
    const key = dateKey(date);
    const button = control('', date.getDate(), () => {
      destinationState.day = key;
      renderDestination();
      grid.querySelector('[aria-pressed="true"]')?.focus();
    });
    button.disabled = key === source;
    button.setAttribute('aria-label', fullDate.format(date));
    button.setAttribute('aria-pressed', String(day === key));
    if (key === dateKey(new Date())) button.setAttribute('aria-current', 'date');
    return button;
  });
  grid.replaceChildren(...dates);
  confirmDate.disabled = !day;
}

function openDestination(title, date, source, action) {
  destinationState = { month: date, day: dateKey(date) === source ? '' : dateKey(date), source, action };
  element('move-calendar-title').textContent = title;
  message(moveStatus, '');
  renderDestination();
  destination.showModal();
}
destination.querySelector('.destination-weekdays').append(...mondayFirst.map((day) => node('span', '', day)));
for (const button of destination.querySelectorAll('[data-move-month]')) {
  button.addEventListener('click', () => {
    destinationState.month = offsetMonth(destinationState.month, Number(button.dataset.moveMonth));
    destinationState.day = '';
    renderDestination();
  });
}
confirmDate.addEventListener('click', async () => {
  const state = destinationState;
  if (state?.day && await state.action(state.day)) destination.close();
});
element('task-choose-date').addEventListener('click', () => {
  const task = actionTask;
  taskActions.close();
  openDestination('다른 날짜로 옮기기', selected, task.due_date,
    (day) => write('move_task', { id: task.id, due_date: day }, moveStatus, confirmDate));
});

const listActionsForm = element('list-actions-form');
let listSource;
let listTasks = [];
function listWrite(kind, tasks, day, status, button) {
  return write(kind, { source_day: listSource, target_day: day, ids: tasks.map(({ id }) => id) }, status, button, 'list');
}
function showTaskSelection() {
  const selection = element('task-selection');
  selection.replaceChildren(...listTasks.map((task) => {
    const label = node('label', 'bulk-checkbox');
    const check = node('input');
    check.type = 'checkbox';
    check.value = task.id;
    label.append(check, node('span', '', task.title));
    return label;
  }));
  selection.hidden = false;
  element('list-menu-choices').hidden = true;
  element('selection-actions').hidden = false;
  element('bulk-submit').hidden = true;
  selection.querySelector('input')?.focus();
}
element('list-actions-open').addEventListener('click', () => {
  listSource = dateKey(selected);
  listTasks = snapshot.tasks.filter((task) => task.due_date === listSource);
  listActionsForm.reset();
  const isToday = listSource === dateKey(new Date());
  for (const radio of listActionsForm.querySelectorAll('[name="action"]')) {
    radio.disabled = !listTasks.length ||
      (radio.value === 'today' && isToday) ||
      (['today', 'tomorrow', 'move'].includes(radio.value) && listTasks.every((task) => task.is_complete));
  }
  element('list-menu-choices').hidden = false;
  element('task-selection').hidden = true;
  element('selection-actions').hidden = true;
  element('bulk-submit').hidden = false;
  element('bulk-submit').disabled = true;
  message(element('bulk-status'), '');
  listActions.showModal();
});
element('list-menu-choices').addEventListener('change', () => { element('bulk-submit').disabled = false; });
element('select-all-list-tasks').addEventListener('click', () => {
  for (const checkbox of element('task-selection').querySelectorAll('input')) checkbox.checked = true;
});
element('overdue-open').addEventListener('click', () => {
  listActions.close();
  message(element('overdue-status'), '');
  renderOverdue();
  overdueDialog.showModal();
});
function runListAction(kind, tasks, button) {
  const status = element('bulk-status');
  if (!tasks.length) return message(status, '할 일을 선택해 주세요.');
  if (kind === 'delete') {
    deletingItem = { tasks, source: listSource };
    element('delete-heading').textContent = '할 일 ' + tasks.length + '개를 삭제할까요?';
    element('delete-label').textContent = listSource + ' · ' + tasks.map(task => task.title).join(', ');
    message(deleteDialog.querySelector('[data-error]'), '');
    deleteDialog.showModal();
    return;
  }
  listActions.close();
  openDestination(kind === 'copy' ? '복사할 날짜' : '옮길 날짜', offsetDate(selected, 1), listSource,
    (day) => listWrite(kind, tasks, day, moveStatus, confirmDate));
}
listActionsForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const kind = listActionsForm.elements.action.value;
  const incomplete = listTasks.filter((task) => !task.is_complete);
  if (kind === 'select') showTaskSelection();
  if (kind === 'today') {
    const today = dateKey(new Date());
    if (today !== listSource && incomplete.length &&
        await listWrite('move', incomplete, today, element('bulk-status'), event.submitter)) listActions.close();
  }
  if (kind === 'tomorrow') {
    const tomorrow = dateKey(offsetDate(new Date(), 1));
    if (tomorrow === listSource) return runListAction('move', incomplete, event.submitter);
    if (await listWrite('move', incomplete, tomorrow, element('bulk-status'), event.submitter)) listActions.close();
  }
  if (kind === 'move') runListAction(kind, incomplete, event.submitter);
  if (kind === 'copy' || kind === 'delete') runListAction(kind, listTasks, event.submitter);
});
for (const button of document.querySelectorAll('[data-selection-action]')) {
  button.addEventListener('click', () => {
    const ids = new Set([...element('task-selection').querySelectorAll(':checked')].map((input) => input.value));
    runListAction(button.dataset.selectionAction, listTasks.filter((task) => ids.has(task.id)), button);
  });
}
for (const [id, field] of [['task-open-editor', 'title'], ['task-open-notes', 'notes']]) {
  element(id).addEventListener('click', () => {
    taskActions.close();
    openTask(actionTask, field);
  });
}
element('task-actions-delete').addEventListener('click', () => {
  taskActions.close();
  confirmDelete(actionTask, false);
});
for (const [id, direction] of [['task-order-up', -1], ['task-order-down', 1]]) {
  element(id).addEventListener('click', async (event) => {
    const task = actionTask;
    const anchor = taskOrderNeighbor(task, direction);
    if (anchor && await write('reorder_task', {
      id: task.id, anchor_id: anchor.id, placement: direction < 0 ? 'before' : 'after', source_day: task.due_date,
    }, element('task-actions-error'), event.currentTarget, 'layout')) taskActions.close();
  });
}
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

element('delete-category').addEventListener('click', () => {
  const category = editingCategory;
  const destination = snapshot.categories.find((entry) => entry.id !== category?.id);
  if (!category || !destination) return;
  deletingItem = { category, destination };
  element('delete-heading').textContent = '카테고리를 삭제할까요?';
  element('delete-label').textContent = `‘${category.title}’의 할 일과 고정 일정을 ‘${destination.title}’으로 옮겨요.`;
  message(deleteDialog.querySelector('[data-error]'), '');
  deleteDialog.showModal();
});

element('delete-task').addEventListener('click', () => {
  confirmDelete(editingTask, false);
});
element('delete-routine').addEventListener('click', () => confirmDelete(editingRoutine, true));
element('delete-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const { item, planner, tasks, source, category, destination } = deletingItem;
  if (category) {
    if (await write('delete_category', { source_id: category.id, destination_id: destination.id },
      deleteDialog.querySelector('[data-error]'), event.submitter)) {
      deleteDialog.close();
      categoryDialog.close();
    }
    return;
  }
  if (tasks) {
    if (source === listSource && await listWrite('delete', tasks, null, deleteDialog.querySelector('[data-error]'), event.submitter)) {
      deleteDialog.close();
      listActions.close();
    }
    return;
  }
  if (await write(planner ? 'delete_routine' : 'delete_task', { id: item.id }, deleteDialog.querySelector('[data-error]'), event.submitter, planner)) {
    deleteDialog.close();
    if (planner) routineDialog.close();
    else taskDialog.close();
  }
});

for (const [index, label] of mondayFirst.entries()) {
  const weekday = node('label', 'weekday-option');
  const input = node('input');
  input.type = 'checkbox';
  input.name = 'weekday';
  input.value = 1 << index;
  input.setAttribute('aria-label', `${label}요일`);
  weekday.append(input, node('span', '', label));
  element('routine-weekdays').append(weekday);
}

routineForm.elements.frequency.addEventListener('change', updateRoutineFields);
routineForm.elements.start_on.addEventListener('change', updateRoutineFields);
routineForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const values = new FormData(routineForm);
  const frequency = values.get('frequency');
  const title = values.get('title').trim();
  const weekdays = frequency === 'weekly' ? values.getAll('weekday').reduce((mask, value) => mask | Number(value), 0) : 0;
  const status = routineForm.querySelector('[data-error]');
  if (!title) return routineForm.elements.title.focus();
  if (frequency === 'weekly' && !weekdays) {
    message(status, '반복할 요일을 하나 이상 선택해 주세요.');
    element('routine-weekdays').querySelector('input').focus();
    return;
  }
  const payload = {
    id: editingRoutine?.id ?? crypto.randomUUID(), category_id: values.get('category_id'), title,
    notes: values.get('notes'), start_on: values.get('start_on'), end_on: values.get('end_on') || null,
    time_of_day: values.get('time_of_day') || null, frequency, every: Number(values.get('every')), weekdays,
    month_day: frequency === 'monthly' ? Number(values.get('month_day')) : null,
    manual_add: values.get('manual_add') === 'true',
  };
  if (await write(editingRoutine ? 'edit_routine' : 'add_routine', payload, status, event.submitter, true)) routineDialog.close();
});

for (const button of document.querySelectorAll('[data-category-offset]')) {
  button.addEventListener('click', async () => {
    const ids = snapshot.categories.map((category) => category.id);
    const index = ids.indexOf(editingCategory?.id);
    const next = index + Number(button.dataset.categoryOffset);
    if (index < 0 || next < 0 || next >= ids.length) return;
    [ids[index], ids[next]] = [ids[next], ids[index]];
    await write('reorder_categories', { ids }, categoryForm.querySelector('[data-error]'), button, true);
    updateCategoryPosition();
  });
}

const sortDialog = element('category-sort-dialog');
for (const button of sortDialog.querySelectorAll('[data-sort]')) {
  button.addEventListener('click', async () => {
    if (!sortingCategory) return;
    const { category, grouped, day } = sortingCategory;
    const rows = [...grouped].sort(button.dataset.sort === 'name'
      ? (a, b) => a.title.localeCompare(b.title, 'ko')
      : (a, b) => Number(a.is_complete) - Number(b.is_complete));
    if (await write('sort', { source_day: day, category_id: category.id, ids: rows.map(({ id }) => id) },
      element('category-sort-status'), button, 'list')) sortDialog.close();
  });
}
sortDialog.addEventListener('close', () => {
  const id = sortingCategory?.category.id;
  sortingCategory = undefined;
  if (id) element('lists').querySelector(`[data-focus="sort-category-${CSS.escape(id)}"]`)?.focus({ preventScroll: true });
});

element('add-category').addEventListener('click', () => openCategory());
element('routines-open').addEventListener('click', showRoutines);
element('add-routine').addEventListener('click', () => { routinesDialog.close(); openRoutine(); });
element('today-button').addEventListener('click', () => selectDay(new Date()));
element('nav-today').addEventListener('click', () => {
  categoryFilter = '';
  selectDay(new Date());
});
element('nav-all').addEventListener('click', () => {
  categoryFilter = '';
  showAllTasks = true;
  render();
});
for (const button of document.querySelectorAll('[data-day-offset]')) {
  button.addEventListener('click', () => selectDay(offsetDate(selected, Number(button.dataset.dayOffset))));
}
placeCalendar();
wideLayout.addEventListener('change', placeCalendar);
element('calendar-open').addEventListener('click', () => {
  if (wideLayout.matches) return;
  placeCalendar();
  calendarDialog.showModal();
  element('calendar-grid').querySelector('[aria-pressed="true"]')?.focus();
});
calendarDialog.addEventListener('close', () => {
  cancelActiveDrag?.();
  if (!wideLayout.matches && !workspace.hidden && !document.querySelector('dialog[open]')) {
    element('calendar-open').focus({ preventScroll: true });
  }
});
setupSocial({ cloud: () => cloud, element, node, control, message, showLogin });
element('history-open').addEventListener('click', () => {
  element('history-query').value = '';
  renderHistory('search');
  historyDialog.showModal();
  element('history-query').focus();
});
element('history-query').addEventListener('input', () => renderHistory('search'));
for (const button of historyDialog.querySelectorAll('[data-history-view]')) {
  button.addEventListener('click', () => renderHistory(button.dataset.historyView));
}
async function loadSignupRequests() {
  const panel = element('signup-admin');
  const rows = element('signup-requests');
  const status = element('signup-admin-status');
  panel.hidden = true;
  rows.replaceChildren();
  message(status, '');
  const client = cloud;
  let result;
  try { result = await client.signupRequests(); }
  catch { return; }
  if (client !== cloud || !settingsDialog.open || !result?.admin) return;
  panel.hidden = false;
  if (!result.requests.length) message(status, '대기 중인 가입 신청이 없어요.');
  for (const request of result.requests) {
    const approve = control('quiet', request.identifier + ' 승인', async () => {
      approve.disabled = true;
      try {
        await client.approveSignup(request.id);
        approve.remove();
        message(status, request.identifier + ' 계정을 승인했어요.');
      } catch (error) {
        approve.disabled = false;
        message(status, errorMessage(error));
      }
    });
    rows.append(approve);
  }
}

setupTaskExport(() => snapshot, () => dateKey(selected));
element('settings-open').addEventListener('click', () => {
  settingsDialog.showModal();
  void loadSignupRequests();
});
const themePicker = element('theme-picker');
const themeToggle = element('theme-toggle');
const smallThemeLayout = matchMedia('(width < 47.5rem)');
function placeThemeToggle() {
  const target = document.querySelector(smallThemeLayout.matches ? '.header-tools' : '.day-tools');
  if (themeToggle.parentElement === target) return;
  const focused = document.activeElement === themeToggle;
  target.append(themeToggle);
  if (focused) themeToggle.focus({ preventScroll: true });
}
smallThemeLayout.addEventListener('change', placeThemeToggle);
placeThemeToggle();
const savedTheme = localStorage.getItem('todobyjong-theme');
const themePreference = () => themePicker.querySelector(':checked').value;
function updateTheme() {
  applyTheme(themePreference());
  const dark = document.documentElement.dataset.theme === 'dark';
  const label = dark ? '라이트 모드로 전환' : '다크 모드로 전환';
  themeToggle.setAttribute('aria-label', label);
  themeToggle.title = label;
  themeToggle.querySelector('[data-theme-icon="sun"]').toggleAttribute('hidden', !dark);
  themeToggle.querySelector('[data-theme-icon="moon"]').toggleAttribute('hidden', dark);
}
if (['light', 'system'].includes(savedTheme)) themePicker.querySelector(`input[value="${savedTheme}"]`).checked = true;
themePicker.addEventListener('change', () => {
  localStorage.setItem('todobyjong-theme', themePreference());
  if (window.nativePlanner) void window.nativePlanner.theme(themePreference());
  updateTheme();
});
themeToggle.addEventListener('click', () => {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  themePicker.querySelector(`input[value="${next}"]`).checked = true;
  themePicker.dispatchEvent(new Event('change'));
});
lightPreference.addEventListener('change', updateTheme);
updateTheme();
element('refresh').addEventListener('click', () => { settingsDialog.close(); void refresh(true); });
element('retry-connection').addEventListener('click', connect);
element('logout').addEventListener('click', async () => {
  const button = element('logout');
  if (pendingWrite) return;
  button.disabled = true;
  try { await memo.flush(); await cloud.logout(); } catch { /* The local session was cleared. */ }
  finally { button.disabled = false; if (!window.nativePlanner) showLogin(); }
});
for (const button of document.querySelectorAll('[data-close]')) button.addEventListener('click', () => button.closest('dialog').close());
for (const button of document.querySelectorAll('[data-period]')) button.addEventListener('click', () => {
  const direction = Number(button.dataset.period);
  inlineDraft = undefined;
  selected = calendarView === 'month' ? offsetMonth(selected, direction) : offsetDate(selected, direction * 7);
  render();
});
for (const button of document.querySelectorAll('[data-calendar-view]')) button.addEventListener('click', () => {
  calendarView = button.dataset.calendarView;
  localStorage.setItem('todobyjong-calendar-view', calendarView);
  render();
});

document.addEventListener('visibilitychange', () => void refresh());
window.addEventListener('focus', () => { void refresh(); void memo.refresh(); });
if (!window.nativePlanner) {
  window.addEventListener('storage', (event) => {
    const status = cloud?.syncStorageEvent?.(event);
    if (status === 'signed_out' && !workspace.hidden) showLogin('다른 탭에서 로그아웃됐어요.');
    if (status === 'account_changed' && !workspace.hidden) showLogin('다른 탭에서 로그인 계정이 바뀌었어요.');
  });
}
window.setInterval(() => { void refresh(); if (!document.hidden) void memo.refresh(); }, 30000);
void connect();

function refreshHolidays() {
  void loadHolidays(days => {
    holidays = days;
    if (!workspace.hidden) renderCalendar(dateKey(new Date()));
  });
}
refreshHolidays();
window.setInterval(refreshHolidays, 24 * 60 * 60 * 1000);

const version = document.querySelector('meta[name="app-version"]').content;
const offer = element('release-offer');
let dismissedVersion;
let seenVersion = localStorage.getItem('todobyjong-release-seen');

async function checkRelease() {
  if (window.nativePlanner || workspace.hidden || document.hidden) return;
  try {
    const response = await fetch('/release/current.json', { cache: 'no-store' });
    if (!response.ok) return;
    const release = await response.json();
    if (workspace.hidden || document.hidden) return;
    if (release.version.localeCompare(version, 'en', { numeric: true }) > 0) {
      offer.dataset.version = release.version;
      offer.hidden = dismissedVersion === release.version;
    } else if (release.version === version && seenVersion !== version && !document.querySelector('dialog[open]')) {
      element('release-title').textContent = `업데이트 소식 · ${version}`;
      element('release-changes').replaceChildren(...release.changes.map(text => node('p', '', text)));
      element('release-notes').showModal();
      seenVersion = version;
      localStorage.setItem('todobyjong-release-seen', version);
    }
  } catch { /* 연결이 복구되면 다음 확인 시 다시 시도한다. */ }
}

element('release-later').onclick = () => {
  dismissedVersion = offer.dataset.version;
  offer.hidden = true;
};
element('release-reload').onclick = async () => {
  if (pendingWrite || inlineDraft) {
    message(element('workspace-status'), '작성 중인 할 일을 저장한 뒤 다시 눌러 주세요.');
    return;
  }
  await memo.flush();
  if (memo.hasDraft() || pendingWrite || inlineDraft || document.querySelector('dialog[open]')) {
    message(element('workspace-status'), '저장 중인 내용을 확인하고 다시 눌러 주세요.');
    return;
  }
  location.reload();
};
document.addEventListener('visibilitychange', () => void checkRelease());
window.setInterval(checkRelease, 10 * 60 * 1000);
