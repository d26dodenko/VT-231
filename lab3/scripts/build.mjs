import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { build } from 'vite';

const frontend = fileURLToPath(new URL('../.shop/frontend/', import.meta.url));
const tsc = fileURLToPath(new URL('../node_modules/typescript/bin/tsc', import.meta.url));
const result = spawnSync(process.execPath, [tsc, '-b'], { cwd: frontend, stdio: 'inherit' });
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status ?? 1);
await build({
  root: frontend,
  build: { outDir: fileURLToPath(new URL('../artifacts/build/', import.meta.url)), emptyOutDir: true },
});
