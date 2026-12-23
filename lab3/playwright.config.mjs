import { defineConfig } from '@playwright/test';

const port = process.env.SHOP_PORT || '4173';
const baseURL = `http://127.0.0.1:${port}`;

export default defineConfig({
  testDir: './tests/e2e',
  workers: 1,
  timeout: 20000,
  reporter: [
    ['list'],
    ['junit', { outputFile: 'artifacts/playwright.xml' }],
    ['html', { outputFolder: 'artifacts/playwright-report', open: 'never' }],
  ],
  outputDir: 'artifacts/playwright-results',
  use: {
    baseURL, browserName: 'chromium', viewport: { width: 1280, height: 900 },
    screenshot: 'only-on-failure', trace: 'retain-on-failure',
  },
  webServer: {
    command: 'node scripts/shop.mjs',
    url: `${baseURL}/ready`,
    timeout: 180000,
    reuseExistingServer: false,
  },
});
