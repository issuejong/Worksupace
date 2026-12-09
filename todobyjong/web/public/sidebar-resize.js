export function setupSidebarResize(workspace, sidebar, handle) {
  const key = 'todobyjong.sidebarWidth';
  const savedWidth = Number(localStorage.getItem(key));
  let preferred = savedWidth > 0 ? savedWidth : undefined;
  let drag;

  function limits() {
    const available = workspace.clientWidth || document.documentElement.clientWidth;
    const rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
    const minimum = 12 * rem;
    return [minimum, Math.max(minimum, Math.min(30 * rem, available * 0.4))];
  }

  function layout(width = drag?.target ?? preferred) {
    const [min, max] = limits();
    if (width !== undefined) {
      workspace.style.setProperty('--sidebar-width', `${Math.round(Math.min(max, Math.max(min, width)))}px`);
    }
    handle.setAttribute('aria-valuemin', Math.round(min));
    handle.setAttribute('aria-valuemax', Math.round(max));
    handle.setAttribute('aria-valuenow', Math.round(sidebar.getBoundingClientRect().width || min));
  }

  function persist(width) {
    preferred = Math.round(width);
    localStorage.setItem(key, String(preferred));
    layout();
  }

  handle.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || drag) return;
    drag = { id: event.pointerId, x: event.clientX, width: sidebar.getBoundingClientRect().width };
    handle.setPointerCapture(event.pointerId);
    handle.dataset.dragging = '';
  });
  handle.addEventListener('pointermove', (event) => {
    if (drag?.id !== event.pointerId) return;
    drag.target = drag.width + event.clientX - drag.x;
    layout();
  });
  handle.addEventListener('pointerup', (event) => {
    if (drag?.id !== event.pointerId) return;
    drag = undefined;
    persist(sidebar.getBoundingClientRect().width);
    delete handle.dataset.dragging;
  });
  handle.addEventListener('lostpointercapture', () => {
    if (!drag) return;
    drag = undefined;
    if (preferred === undefined) workspace.style.removeProperty('--sidebar-width');
    layout();
    delete handle.dataset.dragging;
  });
  handle.addEventListener('keydown', (event) => {
    const width = sidebar.getBoundingClientRect().width;
    const [min, max] = limits();
    const targets = { ArrowLeft: width - 16, ArrowRight: width + 16, Home: min, End: max };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    persist(Math.min(max, Math.max(min, targets[event.key])));
  });

  new ResizeObserver(() => layout()).observe(workspace);
  addEventListener('resize', () => layout());
  layout();
}
