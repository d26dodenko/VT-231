
import { defineConfig } from "@playwright/test";

const isCI = Boolean(process.env.CI);
const baseURL = isCI
  ? "http://127.0.0.1:5173"
  : "http://localhost:5173";

export default defineConfig({
  testDir: "./tests",
  fullyParallel: true,
  workers: isCI ? 2 : undefined,
  reporter: [["list"], ["html", { open: "never" }]],

  use: {
    baseURL,
    browserName: "chromium",
    headless: isCI,
    screenshot: "only-on-failure",
    trace: "retain-on-failure",

    ...(isCI
      ? {}
      : {
          launchOptions: {
            executablePath:
              "C:/Program Files/Google/Chrome/Application/chrome.exe",
          },
        }),
  },

  webServer: isCI
    ? {
        command: "npm run dev -- --host 127.0.0.1",
        url: baseURL,
        reuseExistingServer: false,
        timeout: 60000,
      }
    : undefined,
});
