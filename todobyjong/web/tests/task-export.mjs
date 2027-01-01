import assert from 'node:assert/strict';
import { test } from 'node:test';
import { taskCSV } from '../public/task-export.js';

test('한글, 쉼표, 따옴표와 여러 줄 메모를 보존하고 수식 실행을 막는다', () => {
  const csv = taskCSV([{ title: '회의, "준비"', notes: '첫째\n둘째', category_id: 'a',
    is_complete: true, repeat_rule: 'weekly', due_date: null },
    { title: ' =1+2', notes: '@test', due_date: '2026-12-16', repeat_rule: 'never' }],
    [{ id: 'a', title: '+업무' }]);
  assert.equal(csv, '\uFEFF"날짜","카테고리","할 일","상태","메모","반복"\r\n'
    + '"","\'+업무","회의, ""준비""","완료","첫째\n둘째","매주"\r\n'
    + '"2026-12-16","미분류","\' =1+2","미완료","\'@test","반복 안 함"\r\n');
});
