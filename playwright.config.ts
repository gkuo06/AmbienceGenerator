import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests', testMatch: '**/*.browser.ts', workers: 1, timeout: 180000,
  use: { baseURL: 'http://127.0.0.1:4173', viewport: { width: 1440, height: 900 }, headless: true, channel: 'chromium', launchOptions: { args: process.platform === 'win32' ? ['--use-angle=d3d11'] : [] } },
  reporter: [['list'], ['json', { outputFile: `${process.env.CAFE_TEST_OUTPUT ?? 'artifacts/phase1'}/reports/browser-results.json` }]],
});
