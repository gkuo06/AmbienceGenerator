import { defineConfig } from '@playwright/test';
import base from './playwright.config';

export default defineConfig({
  ...base, testMatch: '**/*.bench.ts', retries: 0, workers: 1, reporter: 'list', timeout: 240000,
});
