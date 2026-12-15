import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import { replaceYears } from '../public/holidays.js';
import { calendarDays, dateKey } from '../public/planner.js';
const require = createRequire(import.meta.url);
const dates = require('../public/calendar/holidays.json');
const { normalize } = require('../lib/holidays.js');

test('월간 달력에 설 연휴와 대체공휴일이 구분된다', () => {
  const month = calendarDays(new Date(2027, 1, 7), true);
  assert.deepEqual(month.map(day => dates[dateKey(day)]).filter(Boolean),
    ['설날', '설날', '설날', '대체공휴일(설날)']);
  assert.equal(dates['2025-05-05'], '어린이날 · 부처님오신날');
  assert.equal(dates['2026-09-25'], '추석');
});

test('공휴일 정정 시 빠진 날짜를 지우고 다른 연도는 유지한다', () => {
  const old = { '2026-05-11': '임시공휴일', '2027-01-01': '신정' };
  assert.deepEqual(replaceYears(old, { '2026-01-01': '신정' }),
    { '2026-01-01': '신정', '2027-01-01': '신정' });
  assert.deepEqual(replaceYears(old, {}), old);
});

test('불완전한 자료와 잘못된 날짜는 기존 연도를 덮어쓰지 않는다', () => {
  const data = Object.fromEntries(Object.entries(dates).filter(([day]) => day.startsWith('2026-'))
    .map(([day, label]) => [day, [label]]));
  assert.equal(normalize(2026, data)['2026-02-17'], '설날');
  assert.throws(() => normalize(2027, data));
  assert.throws(() => normalize(2026, { ...data, '2026-02-30': ['설날'] }));
  assert.throws(() => normalize(2026, {}));
});
