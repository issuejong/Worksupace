export const weekdays = ['일', '월', '화', '수', '목', '금', '토'];
export const mondayFirst = [...weekdays.slice(1), weekdays[0]];

export function dateKey(date) {
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()]
    .map((value, index) => String(value).padStart(index === 0 ? 4 : 2, '0')).join('-');
}

export function offsetDate(date, days) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + days, 12);
}

export function offsetMonth(date, months) {
  const lastDay = new Date(date.getFullYear(), date.getMonth() + months + 1, 0, 12).getDate();
  return new Date(date.getFullYear(), date.getMonth() + months, Math.min(date.getDate(), lastDay), 12);
}

export function weekdayIndex(date) { return (date.getDay() + 6) % 7; }

export function calendarDays(date, monthly) {
  let first = date;
  let last = date;
  if (monthly) {
    first = new Date(date.getFullYear(), date.getMonth(), 1, 12);
    last = new Date(date.getFullYear(), date.getMonth() + 1, 0, 12);
  }
  first = offsetDate(first, -weekdayIndex(first));
  last = offsetDate(last, 6 - weekdayIndex(last));
  const length = epochDay(dateKey(last)) - epochDay(dateKey(first)) + 1;
  return Array.from({ length }, (_, index) => offsetDate(first, index));
}

function epochDay(key) { return Date.parse(`${key}T00:00:00Z`) / 86400000; }
function monday(day) { return day - ((day + 3) % 7 + 7) % 7; }

export function routineOccurs(routine, day) {
  if (day < routine.start_on || (routine.end_on && day > routine.end_on) || routine.every < 1) return false;
  const days = epochDay(day);
  const starts = epochDay(routine.start_on);
  switch (routine.frequency) {
    case 'daily': return (days - starts) % routine.every === 0;
    case 'weekly':
      return ((monday(days) - monday(starts)) / 7) % routine.every === 0 && (routine.weekdays & (1 << (days - monday(days)))) !== 0;
    case 'monthly': {
      const [year, month, dayOfMonth] = day.split('-').map(Number);
      const [startYear, startMonth] = routine.start_on.split('-').map(Number);
      return ((year - startYear) * 12 + month - startMonth) % routine.every === 0 && dayOfMonth === routine.month_day;
    }
    default: return false;
  }
}

export function routineLabel(routine) {
  if (routine.frequency === 'daily') return routine.every === 1 ? '매일' : `${routine.every}일마다`;
  if (routine.frequency === 'weekly') {
    const days = mondayFirst.filter((_, index) => routine.weekdays & (1 << index));
    return `${routine.every === 1 ? '매주' : `${routine.every}주마다`} ${days.join('·')}`;
  }
  return `${routine.every === 1 ? '매월' : `${routine.every}개월마다`} ${routine.month_day}일`;
}
