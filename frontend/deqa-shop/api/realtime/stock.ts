import { createRemoteJWKSet, jwtVerify } from 'jose';
import { createRealtime, rawSql } from '@neon/realtime/server';

const authUrl = process.env.NEON_AUTH_BASE_URL;
const jwksUrl = process.env.NEON_AUTH_JWKS_URL;
const realtimeSecret = process.env.NEON_REALTIME_SECRET;
const adminEmail = process.env.DEQA_ADMIN_EMAIL?.trim().toLowerCase();
const databaseUrl = process.env.DATABASE_URL;

if (!authUrl || !jwksUrl || !realtimeSecret || !adminEmail || !databaseUrl) {
  throw new Error('Neon Auth, Realtime, database, and DEQA_ADMIN_EMAIL environment variables are required.');
}

const issuer = new URL(authUrl).origin;
const jwks = createRemoteJWKSet(new URL(jwksUrl));
const databaseName = decodeURIComponent(new URL(databaseUrl).pathname.split('/').filter(Boolean)[0] || 'neondb');
const realtime = createRealtime({ secret: realtimeSecret, db: databaseName });
const stockQuery = rawSql<{ id: number; quantity: number }>(
  'SELECT id, quantity FROM inventory_productvariation ORDER BY id',
);

export default async function handler(request: any, response: any) {
  if (request.method !== 'GET') {
    response.setHeader('Allow', 'GET');
    return response.status(405).json({ detail: 'Method not allowed.' });
  }

  const authorization = request.headers.authorization ?? '';
  const token = authorization.match(/^Bearer\s+(.+)$/i)?.[1];
  if (!token) return response.status(401).json({ detail: 'Authentication required.' });

  try {
    const { payload } = await jwtVerify(token, jwks, {
      algorithms: ['EdDSA'],
      issuer,
      audience: issuer,
    });
    if (
      String(payload.email ?? '').trim().toLowerCase() !== adminEmail ||
      payload.emailVerified !== true ||
      payload.banned === true
    ) {
      return response.status(403).json({ detail: 'Administrator access required.' });
    }
    const sealedQuery = await realtime.seal({ query: stockQuery });
    return response.status(200).json(sealedQuery);
  } catch {
    return response.status(401).json({ detail: 'Invalid or expired authentication token.' });
  }
}
