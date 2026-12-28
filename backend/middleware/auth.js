const crypto = require('node:crypto');

const ADMIN_USER = process.env.ADMIN_USER;
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD;

const FORBIDDEN_PASSWORDS = new Set([
  'admin',
  'changeme',
  'password',
  'canvia_aixo_2026',
  'canvia_aixo_per_un_password_segur'
]);

function validateAdminConfig() {
  if (
    !ADMIN_USER ||
    !ADMIN_USER.trim() ||
    !ADMIN_PASSWORD ||
    !ADMIN_PASSWORD.trim() ||
    FORBIDDEN_PASSWORDS.has(ADMIN_PASSWORD.toLowerCase())
  ) {
    throw new Error(
      'ADMIN_USER/ADMIN_PASSWORD no configurats o amb un valor per defecte. '
      + "Genera una contrasenya amb: openssl rand -hex 24"
    );
  }
}

function safeEqual(value, expected) {
  const actualBuffer = Buffer.from(value);
  const expectedBuffer = Buffer.from(expected);

  return actualBuffer.length === expectedBuffer.length
    && crypto.timingSafeEqual(actualBuffer, expectedBuffer);
}

function unauthorized(res, error) {
  res.set('WWW-Authenticate', 'Basic realm="Admin Catalunya"');
  return res.status(401).json({ error });
}

function basicAuth(req, res, next) {
  const header = req.headers.authorization || '';
  const match = /^Basic[ \t]+([A-Za-z0-9+/]+={0,2})$/i.exec(header);

  if (!match) {
    return unauthorized(res, 'Autenticacio requerida');
  }

  const decoded = Buffer.from(match[1], 'base64').toString('utf8');
  const separator = decoded.indexOf(':');

  if (separator < 0) {
    return unauthorized(res, 'Credencials incorrectes');
  }

  const user = decoded.slice(0, separator);
  const password = decoded.slice(separator + 1);

  if (safeEqual(user, ADMIN_USER) && safeEqual(password, ADMIN_PASSWORD)) {
    return next();
  }

  return unauthorized(res, 'Credencials incorrectes');
}

validateAdminConfig();

module.exports = { basicAuth };
