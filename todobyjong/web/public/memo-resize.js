export function setupMemoResize(panel, handle) {
  const sidebar = panel.closest('.workspace-bar');
  const menu = sidebar.querySelector('.workspace-actions');
  const key = 'todobyjong.memoHeight';
  const saved = Number(localStorage.getItem(key));
  let preferred = saved > 0 ? saved : undefined;
  let drag;

  function limits() {
    const minimum = 112;
    const style = getComputedStyle(sidebar);
    const bottom = sidebar.getBoundingClientRect().bottom - parseFloat(style.paddingBottom);
    const menuBottom = menu.getBoundingClientRect().top + menu.scrollHeight;
    return [minimum, Math.max(minimum, Math.floor(bottom - menuBottom - parseFloat(style.rowGap)))];
  }

  function layout() {
    if (!panel.clientWidth) return;
    const [min, max] = limits();
    const defaultHeight = 10 * parseFloat(getComputedStyle(document.documentElement).fontSize);
    const height = Math.round(Math.max(min, Math.min(max, drag?.target ?? preferred ?? defaultHeight)));
    panel.style.setProperty('--memo-height', `${height}px`);
    handle.setAttribute('aria-valuemin', min);
    handle.setAttribute('aria-valuemax', max);
    handle.setAttribute('aria-valuenow', height);
  }

  function persist(height) {
    preferred = height;
    localStorage.setItem(key, String(height));
    layout();
  }

  handle.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || drag) return;
    drag = { id: event.pointerId, y: event.clientY, height: panel.getBoundingClientRect().height };
    handle.setPointerCapture(event.pointerId);
    handle.dataset.dragging = '';
  });
  handle.addEventListener('pointermove', (event) => {
    if (drag?.id !== event.pointerId) return;
    drag.target = drag.height + drag.y - event.clientY;
    layout();
  });
  handle.addEventListener('pointerup', (event) => {
    if (drag?.id !== event.pointerId) return;
    drag = undefined;
    delete handle.dataset.dragging;
    persist(panel.getBoundingClientRect().height);
  });
  handle.addEventListener('lostpointercapture', () => {
    if (!drag) return;
    drag = undefined;
    delete handle.dataset.dragging;
    layout();
  });
  handle.addEventListener('keydown', (event) => {
    const height = panel.getBoundingClientRect().height;
    const [min, max] = limits();
    const targets = { ArrowUp: height + 16, ArrowDown: height - 16, Home: min, End: max };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    persist(Math.max(min, Math.min(max, targets[event.key])));
  });

  const observer = new ResizeObserver(layout);
  for (const node of [sidebar, menu, sidebar.querySelector('.brand'), sidebar.querySelector('.header-tools')]) {
    observer.observe(node);
  }
  layout();
}
