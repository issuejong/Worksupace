export function taskCSV(tasks, categories) {
  const names = new Map(categories.map(category => [category.id, category.title]));
  const repeats = { never: '반복 안 함', daily: '매일', weekly: '매주', monthly: '매월', yearly: '매년' };
  const rows = [['날짜', '카테고리', '할 일', '상태', '메모', '반복']];
  for (const task of tasks) {
    rows.push([task.due_date || '', names.get(task.category_id) ?? '미분류', task.title,
      task.is_complete ? '완료' : '미완료', task.notes ?? '', repeats[task.repeat_rule] ?? '']);
  }
  function quote(value) {
    // 스프레드시트가 사용자 입력을 수식으로 실행하지 않도록 한다.
    const text = /^\s*[=+@-]/.test(value) ? "'" + value : value;
    return '"' + text.replaceAll('"', '""') + '"';
  }
  return '\uFEFF' + rows.map(row => row.map(quote).join(',')).join('\r\n') + '\r\n';
}

export function setupTaskExport(getSnapshot, getDay) {
  const dialog = document.getElementById('task-export');
  const form = dialog.querySelector('form');
  const { start, end, period, category, status } = form.elements;
  const submit = form.querySelector('[type="submit"]');
  const error = form.querySelector('[role="alert"]');
  let saving = false;

  function preview() {
    const range = period.value === 'range';
    form.querySelector('[data-range]').hidden = !range;
    start.disabled = end.disabled = !range;
    const invalid = range && (!start.value || !end.value || start.value > end.value);
    const tasks = getSnapshot().tasks.filter(task =>
      (!range || (task.due_date && task.due_date >= start.value && task.due_date <= end.value))
      && (!category.value || category.value === task.category_id)
      && (!status.value || task.is_complete === (status.value === 'done')));
    error.textContent = invalid ? '시작일과 종료일을 순서대로 선택해 주세요.' : '';
    error.hidden = !invalid;
    submit.disabled = saving || invalid || !tasks.length;
    submit.textContent = saving ? '저장 중…' : 'CSV 저장 (' + tasks.length + '개)';
    return tasks;
  }

  document.getElementById('export-open').onclick = () => {
    form.reset();
    start.value = end.value = getDay();
    category.replaceChildren(new Option('모든 카테고리', ''),
      ...getSnapshot().categories.map(item => new Option(item.title, item.id)));
    preview();
    dialog.showModal();
  };
  form.oninput = preview;
  form.onsubmit = async event => {
    event.preventDefault();
    const tasks = preview();
    if (submit.disabled) return;
    const csv = taskCSV(tasks, getSnapshot().categories);
    saving = true;
    submit.disabled = true;
    submit.textContent = '저장 중…';
    try {
      if (window.nativePlanner) {
        await window.nativePlanner.exportTasks(csv);
      } else {
        const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
        const link = document.createElement('a');
        link.href = url;
        link.download = 'todobyjong.csv';
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 30000);
      }
      dialog.close();
    } catch {
      error.textContent = '파일을 저장하지 못했어요. 저장 위치를 확인하고 다시 시도해 주세요.';
      error.hidden = false;
    } finally {
      saving = false;
      submit.disabled = false;
      submit.textContent = 'CSV 저장 (' + tasks.length + '개)';
    }
  };
}
