export function setupMemo() {
  const editor = document.getElementById('memo-editor');
  const panel = document.getElementById('pinned-memo');
  const dialog = document.getElementById('memo-dialog');
  const open = document.getElementById('memo-open');
  const expand = document.getElementById('memo-expand');
  const field = document.getElementById('memo-body');
  const status = document.getElementById('memo-status');
  const saveButton = document.getElementById('memo-save');
  const retry = document.getElementById('memo-retry');
  const narrow = matchMedia('(width < 47.5rem)');
  let current;

  function place() {
    const target = narrow.matches || dialog.open ? dialog : panel;
    if (editor.parentElement !== target) target.append(editor);
  }
  function feedback(text = '', loadFailed = false) {
    status.textContent = text;
    status.hidden = !text;
    retry.hidden = !loadFailed;
    updateSaveButton();
  }
  function updateSaveButton() {
    saveButton.disabled = !current || current.revision === undefined || current.saving || current.draft === undefined;
    saveButton.textContent = current?.conflict ? '내 메모 저장' : '저장';
  }
  async function save(state) {
    if (!state || state.revision === undefined || state.saving || state.draft === undefined) return;
    state.saving = true;
    const body = state.draft;
    feedback('저장 중…');
    try {
      const result = await state.cloud.pinnedMemo({ body, revision: state.revision });
      if (current !== state) return;
      state.revision = result.revision;
      state.conflict = !result.saved && result.body !== body;
      if (state.conflict) {
        feedback('다른 기기에서 메모를 수정했어요.');
      } else {
        if (state.draft === body) state.draft = undefined;
        feedback(state.draft === undefined ? '저장됨' : '저장하지 않음');
      }
    } catch {
      if (current === state) feedback('메모를 저장하지 못했어요.');
    } finally {
      state.saving = false;
      if (current === state) updateSaveButton();
    }
  }
  async function refresh() {
    const state = current;
    if (!state || state.loading || state.saving || state.draft !== undefined) return;
    state.loading = true;
    try {
      const memo = await state.cloud.pinnedMemo();
      if (current !== state || state.draft !== undefined || state.saving || memo.revision < (state.revision ?? 0)) return;
      if (memo.revision !== state.revision) field.value = memo.body;
      const firstLoad = state.revision === undefined;
      state.revision = memo.revision;
      field.disabled = false;
      if (firstLoad) feedback();
    } catch {
      if (current === state && state.revision === undefined) feedback('메모를 불러오지 못했어요.', true);
    } finally {
      state.loading = false;
    }
  }
  field.addEventListener('input', () => {
    if (!current) return;
    current.draft = field.value;
    if (!current.conflict && !current.saving) feedback('저장하지 않음');
  });
  saveButton.addEventListener('click', () => void save(current));
  retry.addEventListener('click', () => void refresh());
  function showMemo() {
    dialog.showModal();
    place();
  }
  open.addEventListener('click', showMemo);
  expand.addEventListener('click', showMemo);
  dialog.addEventListener('close', () => {
    place();
    if (!narrow.matches) expand.focus();
  });
  narrow.addEventListener('change', place);
  place();

  return {
    connect(cloud) {
      this.disconnect();
      current = { cloud };
      feedback('불러오는 중…');
      void refresh();
    },
    disconnect() {
      current = undefined;
      field.value = '';
      field.disabled = true;
      feedback();
    },
    refresh,
  };
}
