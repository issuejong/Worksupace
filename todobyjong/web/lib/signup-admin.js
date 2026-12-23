const cloudConfig = require('./cloud-config');

module.exports = function signupAdmin(method, procedure, payloadFor = () => ({})) {
  return async (request, response) => {
    response.setHeader('Cache-Control', 'no-store');
    if (request.method !== method) {
      response.setHeader('Allow', method);
      return response.status(405).json({ message: '지원하지 않는 요청 방식이에요.' });
    }

    const { authorization, origin, host } = request.headers;
    if (origin && origin !== `https://${host}`) {
      return response.status(403).json({ message: '허용되지 않은 요청 출처예요.' });
    }
    if (typeof authorization !== 'string' || !/^Bearer [^\s]+$/i.test(authorization)) {
      return response.status(401).json({ message: '로그인이 필요해요.' });
    }

    const payload = payloadFor(request.body);
    if (!payload) return response.status(400).json({ message: '가입 신청 ID를 확인해 주세요.' });

    const config = cloudConfig(process.env);
    const unavailable = { message: '가입 승인 서버에 연결할 수 없어요.' };
    if (!config) return response.status(503).json(unavailable);

    try {
      // Supabase checks the caller's session and the administrator role.
      const upstream = await fetch(`${config.url}/rest/v1/rpc/${procedure}`, {
        method: 'POST',
        headers: { authorization, apikey: config.key, 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        redirect: 'error',
        signal: AbortSignal.timeout(10000),
      });
      if (upstream.status === 401) return response.status(401).json({ message: '다시 로그인해 주세요.' });
      if (upstream.status === 403) return response.status(403).json({ message: '가입 승인 권한이 없어요.' });
      if (!upstream.ok) return response.status(502).json(unavailable);
      const result = await upstream.json();
      return response.status(200).json(result);
    } catch {
      return response.status(503).json(unavailable);
    }
  };
};
