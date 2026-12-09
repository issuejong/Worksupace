export function setupMemo() {
  const editor = document.getElementById('memo-editor');
  const panel = document.getElementById('pinned-memo');
  const dialog = document.getElementById('memo-dialog');
  const open = document.getElementById('memo-open');
  const field = document.getElementById('memo-body');
  const status = document.getElementById('memo-status');
  const retry = document.getElementById('memo-retry');
  const narrow = matchMedia('(width < 47.5rem)');
  let current;

  function place() {
    (narrow.matches ? dialog : panel).append(editor);
    if (!narrow.matches && dialog.open) dialog.close();
  }
  function feedback(text = '', retryLabel = '') {
    status.textContent = text;
    status.hidden = !text;
    retry.hidden = !retryLabel;
    retry.textContent = retryLabel;
  }
  function schedule(state) {
    clearTimeout(state.timer);
    state.timer = setTimeout(() => void save(state), 700);
  }
  async function save(state) {
    if (!state || current !== state || state.revision === undefined || state.saving || state.conflict || state.draft === undefined) return;
    state.saving = true;
    const body = state.draft;
    feedback('저장 중…');
    try {
      const result = await state.cloud.pinnedMemo({ body, revision: state.revision });
      if (current !== state) return;
      state.revision = result.revision;
      if (!result.saved && result.body !== body) {
        state.conflict = true;
        feedback('다른 기기에서 메모를 수정했어요.', '내 메모 저장');
      } else if (state.draft === body) {
        state.draft = undefined;
        feedback('저장됨');
      }
    } catch {
      if (current === state) feedback('메모를 저장하지 못했어요.', '다시 저장');
      return;
    } finally {
      state.saving = false;
    }
    if (state.draft !== undefined && !state.conflict) schedule(state);
  }
  async function refresh() {
    const state = current;
    if (!state || state.loading || state.saving || state.draft !== undefined) return;
    state.loading = true;
    try {
      const memo = await state.cloud.pinnedMemo();
      if (current !== state || state.draft !== undefined || state.saving || memo.revision < (state.revision ?? 0)) return;
      if (memo.revision !== state.revision) field.value = memo.body;
      state.revision = memo.revision;
      field.disabled = false;
      if (retry.textContent === '다시 불러오기') feedback();
    } catch {
      if (current === state && state.revision === undefined) feedback('메모를 불러오지 못했어요.', '다시 불러오기');
    } finally {
      state.loading = false;
    }
  }
  field.addEventListener('input', () => {
    if (!current) return;
    current.draft = field.value;
    if (!current.conflict) {
      feedback('저장 예정');
      schedule(current);
    }
  });
  field.addEventListener('blur', () => void save(current));
  retry.addEventListener('click', () => {
    if (!current) return;
    if (current.revision === undefined) void refresh();
    else {
      current.conflict = false;
      void save(current);
    }
  });
  open.addEventListener('click', () => {
    dialog.showModal();
    if (!field.disabled) field.focus();
  });
  dialog.addEventListener('close', () => void save(current));
  narrow.addEventListener('change', place);
  place();

  return {
    connect(cloud) {
      this.disconnect();
      current = { cloud };
      feedback('불러오는 중…', '다시 불러오기');
      retry.hidden = true;
      void refresh();
    },
    disconnect() {
      if (current) clearTimeout(current.timer);
      current = undefined;
      field.value = '';
      field.disabled = true;
      feedback();
    },
    refresh,
    flush() { return save(current); },
  };
}
