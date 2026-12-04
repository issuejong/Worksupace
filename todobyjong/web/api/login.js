const cloudConfig = require('../lib/cloud-config');

module.exports = async (request, response) => {
  response.setHeader('Cache-Control', 'no-store');
  if (request.method !== 'POST') {
    response.setHeader('Allow', 'POST');
    return response.status(405).json({ message: 'POST is required.' });
  }
  const { origin, host } = request.headers;
  if (origin && origin !== `https://${host}`) return response.status(403).json({ message: 'Invalid origin.' });

  const config = cloudConfig(process.env);
  const unavailable = { message: '로그인 서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.' };
  if (!config) return response.status(503).json(unavailable);

  const { identifier, password } = request.body ?? {};
  const invalid = { message: '아이디와 비밀번호를 확인해 주세요.' };
  if (typeof identifier !== 'string' || typeof password !== 'string' || !password) {
    return response.status(401).json(invalid);
  }
  const loginID = identifier.trim().toLowerCase();
  if (!/^[a-z0-9_]{3,64}$/.test(loginID)) return response.status(401).json(invalid);

  const ownerID = process.env.TODO_LOGIN_ID?.trim().toLowerCase();
  const ownerEmail = process.env.TODO_LOGIN_EMAIL?.trim();
  const email = loginID === ownerID && ownerEmail ? ownerEmail : `${loginID}@accounts.todobyjong.invalid`;

  try {
    const auth = await fetch(`${config.url}/auth/v1/token?grant_type=password`, {
      method: 'POST',
      headers: { apikey: config.key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
      redirect: 'error',
      signal: AbortSignal.timeout(10000),
    });
    if ([400, 401, 403].includes(auth.status)) return response.status(401).json(invalid);
    if (auth.status === 429) {
      return response.status(429).json({ message: '로그인 시도가 많아요. 잠시 후 다시 시도해 주세요.' });
    }
    if (auth.ok) {
      const session = await auth.json();
      return response.json({ ...session, login_id: loginID });
    }
  } catch {
    return response.status(503).json(unavailable);
  }
  return response.status(503).json(unavailable);
};
