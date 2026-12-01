const cloudConfig = require('../lib/cloud-config');

module.exports = (request, response) => {
  response.setHeader('Cache-Control', 'no-store');
  if (request.method !== 'GET') {
    response.setHeader('Allow', 'GET');
    return response.status(405).json({ message: 'Method not allowed.' });
  }
  const config = cloudConfig(process.env);
  return config ? response.json(config) : response.status(503).json({ message: 'Cloud configuration is missing.' });
};
