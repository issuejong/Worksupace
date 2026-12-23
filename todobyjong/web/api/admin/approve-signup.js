const signupAdmin = require('../../lib/signup-admin');

module.exports = signupAdmin('POST', 'todo_approve_signup', (body) => {
  const id = body?.request_id;
  return typeof id === 'string' && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)
    ? { request_id: id }
    : null;
});
