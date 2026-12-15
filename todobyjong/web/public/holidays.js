const key = 'todobyjong-holidays';

export function replaceYears(previous, updates) {
  const years = new Set(Object.keys(updates).map(day => day.slice(0, 4)));
  const retained = Object.entries(previous).filter(([day]) => !years.has(day.slice(0, 4)));
  return { ...Object.fromEntries(retained), ...updates };
}

export async function loadHolidays(display) {
  if (window.nativePlanner) {
    display(await window.nativePlanner.holidays());
    return;
  }
  let cached = {};
  try { cached = JSON.parse(localStorage.getItem(key)) || {}; } catch {}
  let bundled = {};
  try {
    const response = await fetch('/calendar/holidays.json');
    if (response.ok) bundled = await response.json();
  } catch {}
  display(replaceYears(bundled, cached));
  try {
    const response = await fetch('/api/holidays');
    if (!response.ok) return;
    cached = replaceYears(cached, await response.json());
    display(replaceYears(bundled, cached));
    localStorage.setItem(key, JSON.stringify(cached));
  } catch { /* 오프라인에서는 마지막으로 받은 공휴일을 유지한다. */ }
}
