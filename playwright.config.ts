import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: 'tests/ui',
  timeout: 30_000,
  use: {
    baseURL: 'http://127.0.0.1:5000',
    headless: true,
  },
  webServer: {
    command: 'python run_app.py',
    url: 'http://127.0.0.1:5000',
    timeout: 60_000,
    reuseExistingServer: true,
    env: {
      GIT_SYNC_ENABLED: '0',
      FLASK_ENV: 'testing'
    }
  },
});
