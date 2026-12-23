const cloudConfig = require('../lib/cloud-config');

module.exports = async (request, response) => {
  response.setHeader('Cache-Control', 'no-store');
  if (request.method !== 'POST') {
    response.setHeader('Allow', 'POST');
    return response.status(405).json({ message: 'POST is required.' });
  }
  const { origin, host } = request.headers;
  if (origin && origin !== `https://${host}`) return response.status(403).json({ message: 'Invalid origin.' });

  const { identifier, password } = request.body ?? {};
  const loginID = typeof identifier === 'string' ? identifier.trim().toLowerCase() : '';
  const reserved = process.env.TODO_LOGIN_ID?.trim().toLowerCase();
  if (!/^[a-z0-9_]{3,64}$/.test(loginID) || loginID === reserved ||
      typeof password !== 'string' || password.length < 8 || new TextEncoder().encode(password).length > 72) {
    return response.status(400).json({ code: 'invalid_signup' });
  }

  const config = cloudConfig(process.env);
  if (!config) return response.status(503).json({ code: 'signup_unavailable' });
  try {
    const auth = await fetch(`${config.url}/auth/v1/signup`, {
      method: 'POST',
      headers: { apikey: config.key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: `${loginID}@accounts.todobyjong.invalid`, password }),
      redirect: 'error',
      signal: AbortSignal.timeout(10000),
    });
    const result = await auth.json();
    if (auth.ok || ['user_already_exists', 'email_exists'].includes(result?.code ?? result?.error_code)) {
      return response.status(202).json({});
    }
    if (auth.status === 429) return response.status(429).json({ code: 'signup_rate_limit' });
    if ((result?.code ?? result?.error_code) === 'weak_password') return response.status(400).json({ code: 'weak_password' });
  } catch { /* Leave upstream response details on the server. */ }
  return response.status(503).json({ code: 'signup_unavailable' });
};
