import { defineConfig, devices } from '@playwright/test';
import { basePath } from './src/lib/links.mjs';

const url = `http://127.0.0.1:4321${basePath}/`;
// site.spec.mjs runs the full behaviour and accessibility suite in Chromium at three widths. render.spec.mjs checks
// that pages are styled and fit across three engines at representative phone, tablet, laptop and wide sizes.
// These are desktop builds of the engines with emulated screens, not physical devices.
const rendering = [
  ['android-360', 'Pixel 7', { width: 360, height: 800 }],
  ['android-412', 'Pixel 7', { width: 412, height: 915 }],
  ['iphone-390', 'iPhone 13', { width: 390, height: 844 }],
  ['tablet-768', 'iPad Mini', { width: 768, height: 1024 }],
  ['laptop-1366', 'Desktop Firefox', { width: 1366, height: 768 }],
  ['desktop-1920', 'Desktop Firefox', { width: 1920, height: 1080 }],
  ['ultrawide-2560', 'Desktop Chrome', { width: 2560, height: 1440 }],
];
export default defineConfig({
  testDir: './tests',
  testMatch: '*.spec.mjs',
  forbidOnly: !!process.env.CI,
  // Hosted runners have four vCPUs; Playwright's default would use two. Retries stay at zero.
  workers: process.env.CI ? 4 : undefined,
  reporter: 'list',
  use: { baseURL: url, ...(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {}) },
  projects: [
    ...[360, 768, 1280].map((width) => ({ name: `${width}px`, testIgnore: 'render.spec.mjs', use: { viewport: { width, height: 800 } } })),
    ...rendering.map(([name, device, viewport]) => ({ name, testMatch: 'render.spec.mjs', use: { ...devices[device], viewport } })),
  ],
  webServer: { command: 'npm run preview', url, reuseExistingServer: false },
});
