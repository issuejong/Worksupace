// https://calendar.daehyeoni.dev/ — 공공데이터포털 공휴일 정보
function normalize(year, data) {
  const result = {};
  for (const [date, names] of Object.entries(data)) {
    if (!date.startsWith(year + '-') || !/^\d{4}-\d{2}-\d{2}$/.test(date)
        || new Date(date).toISOString().slice(0, 10) !== date
        || !Array.isArray(names) || !names.length || names.length > 5
        || !names.every(name => typeof name === 'string' && name.trim() && name.length <= 60)) {
      throw new Error('잘못된 공휴일 데이터');
    }
    result[date] = [...new Set(names)].join(' · ').replaceAll('1월1일', '신정').replaceAll('기독탄신일', '성탄절');
  }
  if (!result[year + '-01-01'] || !result[year + '-12-25'] || Object.keys(result).length < 12) {
    throw new Error('불완전한 공휴일 데이터');
  }
  return result;
}

module.exports = { normalize };
