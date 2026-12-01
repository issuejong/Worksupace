module.exports = function cloudConfig(env) {
  const url = env.SUPABASE_URL?.trim().replace(/\/$/, '');
  const key = env.SUPABASE_PUBLISHABLE_KEY?.trim();
  if (!/^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(url ?? '') || !/^sb_publishable_[A-Za-z0-9_-]+$/.test(key ?? '')) {
    return null;
  }
  return { url, key };
};
