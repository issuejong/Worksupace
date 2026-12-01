function cloudConfig(env) {
  const url = env.SUPABASE_URL?.trim().replace(/\/$/, '');
  const key = env.SUPABASE_PUBLISHABLE_KEY?.trim();
  if (!/^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(url ?? '') || !/^sb_publishable_[A-Za-z0-9_-]+$/.test(key ?? '')) {
    return null;
  }
  return { url, key };
}

module.exports = (request, response) => {
  response.setHeader('Cache-Control', 'no-store');
  if (request.method !== 'GET') {
    response.setHeader('Allow', 'GET');
    return response.status(405).json({ message: 'Method not allowed.' });
  }
  const config = cloudConfig(process.env);
  return config ? response.json(config) : response.status(503).json({ message: 'Cloud configuration is missing.' });
};
