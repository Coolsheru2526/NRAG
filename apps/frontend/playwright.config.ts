import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  use: {
    baseURL: "http://127.0.0.1:3000",
    headless: true,
    launchOptions: {
      executablePath: "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    },
  },
  webServer: {
    command: "npm run start",
    url: "http://127.0.0.1:3000/sign-in",
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
