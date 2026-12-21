import { fileURLToPath } from "node:url";
import process from "node:process";
import { defineConfig, devices } from "@playwright/test";

const apiUrl = "http://127.0.0.1:8011";
const appUrl = "http://127.0.0.1:4173";

export default defineConfig({
  testDir: "./tests/e2e",
  forbidOnly: Boolean(process.env.CI),
  reporter: [
    ["list"],
    ["html", { open: "never" }],
    ["junit", { outputFile: "test-results/junit.xml" }],
  ],
  use: {
    baseURL: appUrl,
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
    locale: "en-US",
    timezoneId: "UTC",
  },
  projects: [
    { name: "desktop-chromium", use: devices["Desktop Chrome"] },
    { name: "mobile-chromium", use: devices["Pixel 7"] },
  ],
  webServer: [
    {
      command: "python -m tests.run --serve 8011",
      cwd: fileURLToPath(new URL("../backend/", import.meta.url)),
      url: apiUrl,
      reuseExistingServer: false,
      gracefulShutdown: { signal: "SIGTERM", timeout: 5_000 },
    },
    {
      command: "npm run preview -- --host 127.0.0.1 --port 4173 --strictPort",
      env: { ECOQUIZ_API_PROXY_TARGET: apiUrl },
      url: appUrl,
      reuseExistingServer: false,
    },
  ],
});
