import { test, expect } from '@playwright/test';

// Smoke test for preferences persistence (theme toggle client-side) and sidebar tooltips behavior
// Requires an authenticated session. The CI prepares an 'admin' user with password 'admin'.

test.describe('Preferences and Sidebar Tooltips', () => {
  test('login, toggle theme, collapse sidebar and verify tooltips', async ({ page }) => {
    // Login
    await page.goto('/auth/login');
    await page.locator('input[name="username"]').fill('admin');
    await page.locator('input[name="password"]').fill('admin');
    await Promise.all([
      page.waitForURL(/\/(auth\/perfil|main\/dashboard|\/)?.*/i, { waitUntil: 'load' }),
      page.locator('button[type="submit"], input[type="submit"]').click(),
    ]);

    // Go to a page that extends base.html and shows sidebar & toggles
    await page.goto('/auth/perfil');

    // Theme toggle present
    const themeToggle = page.locator('.theme-toggle').first();
    await expect(themeToggle).toBeVisible();

    // Read current theme and toggle
    const beforeTheme = await page.evaluate(() => document.documentElement.getAttribute('data-theme'));
    await themeToggle.click();
    const afterTheme = await page.evaluate(() => document.documentElement.getAttribute('data-theme'));
    expect(afterTheme).not.toBe(beforeTheme);

    // localStorage updated
    const lsTheme = await page.evaluate(() => window.localStorage.getItem('theme'));
    expect(lsTheme).toBe(afterTheme);

    // Sidebar collapse button present
    const collapseBtn = page.locator('#sidebarCollapseBtn');
    await expect(collapseBtn).toBeVisible();

    // Ensure initially expanded (no sidebar-collapsed on body)
    const initiallyCollapsed = await page.evaluate(() => document.body.classList.contains('sidebar-collapsed'));
    // Toggle collapse
    await collapseBtn.click();
    const nowCollapsed = await page.evaluate(() => document.body.classList.contains('sidebar-collapsed'));
    expect(nowCollapsed).toBeTruthy();

    // When collapsed, tooltips should be enabled (data-bs-toggle="tooltip") on nav links
    const anyNavHasTooltip = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('.fiori-sidebar .nav-link')) as HTMLElement[];
      return links.some(l => l.getAttribute('data-bs-toggle') === 'tooltip');
    });
    expect(anyNavHasTooltip).toBeTruthy();

    // Expand again and expect tooltips disabled
    await collapseBtn.click();
    const nowExpanded = await page.evaluate(() => !document.body.classList.contains('sidebar-collapsed'));
    expect(nowExpanded).toBeTruthy();
    const tooltipsDisabled = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('.fiori-sidebar .nav-link')) as HTMLElement[];
      return links.every(l => !l.getAttribute('data-bs-toggle'));
    });
    expect(tooltipsDisabled).toBeTruthy();
  });
});
