import { writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import dotenv from 'dotenv';

const repositoryRoot = resolve(process.cwd(), '../..');
dotenv.config({ path: resolve(repositoryRoot, '.env') });
dotenv.config({ path: resolve(repositoryRoot, '.env.local') });

const authUrl = process.env.NEON_AUTH_BASE_URL;
const realtimeUrl = process.env.NEON_REALTIME_URL;
const adminEmail = process.env.DEQA_ADMIN_EMAIL;
if (!authUrl || !realtimeUrl || !adminEmail) {
  throw new Error('NEON_AUTH_BASE_URL, NEON_REALTIME_URL, and DEQA_ADMIN_EMAIL are required to build the app.');
}

const config = {
  authUrl,
  realtimeUrl,
  adminEmail: adminEmail.trim().toLowerCase(),
};
const output = `// Generated from Neon environment variables by scripts/generate-neon-config.mjs.\nexport const neonConfig = ${JSON.stringify(config, null, 2)} as const;\n`;
await writeFile(resolve(process.cwd(), 'src/app/neon-config.generated.ts'), output, 'utf8');
