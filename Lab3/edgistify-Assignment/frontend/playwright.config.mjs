import { defineConfig, devices } from '@playwright/test';
import { fileURLToPath } from 'node:url';

export default defineConfig({
    testDir: './e2e',
    workers: 1,
    retries: 0,
    forbidOnly: Boolean(process.env.CI),
    reporter: [
        ['list'],
        ['html', { open: 'never' }],
        ['junit', { outputFile: 'playwright-junit.xml' }],
    ],
    use: {
        baseURL: 'http://127.0.0.1:5173',
        trace: 'retain-on-failure',
        screenshot: 'only-on-failure',
    },
    projects: [
        { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    ],
    webServer: [
        {
            command: 'npm start',
            cwd: fileURLToPath(new URL('../backend/', import.meta.url)),
            port: 5000,
            reuseExistingServer: false,
        },
        {
            command: 'npm run dev -- --host 127.0.0.1 --port 5173 --strictPort',
            url: 'http://127.0.0.1:5173',
            reuseExistingServer: false,
        },
    ],
});