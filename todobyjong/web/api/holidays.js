const { normalize } = require('../lib/holidays');

module.exports = async (request, response) => {
  if (request.method !== 'GET') {
    response.setHeader('Allow', 'GET');
    return response.status(405).end();
  }
  const year = Number(new Intl.DateTimeFormat('en', { year: 'numeric', timeZone: 'Asia/Seoul' }).format(new Date()));
  const updates = await Promise.allSettled([year - 1, year, year + 1].map(async y => {
    const source = await fetch(`https://calendar.daehyeoni.dev/${y}.json`, {
      signal: AbortSignal.timeout(4000), redirect: 'error'
    });
    if (!source.ok) throw new Error('공휴일 조회 실패');
    return normalize(y, await source.json());
  }));
  // 누락된 연도는 기기에 저장한 자료를 유지한다.
  const days = Object.assign({}, ...updates.filter(item => item.status === 'fulfilled').map(item => item.value));
  response.setHeader('Cache-Control', 'public, max-age=3600, s-maxage=21600, stale-while-revalidate=86400');
  return response.json(days);
};
