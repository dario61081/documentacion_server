import { test, expect } from '@playwright/test';

// Smoke test: login page renders and contains expected elements
// We use the standalone login template at /auth/login

test.describe('Auth Login Page', () => {
  test('should load and show login form', async ({ page }) => {
    await page.goto('/auth/login');

    // Basic expectations
    await expect(page).toHaveTitle(/Iniciar Sesión/i);

    // Header content rendered
    await expect(page.getByText('Iniciar Sesión')).toBeVisible();

    // Form fields present
    const username = page.locator('input[name="username"]');
    const password = page.locator('input[name="password"]');
    await expect(username).toBeVisible();
    await expect(password).toBeVisible();

    // Submit button present
    const submit = page.locator('button[type="submit"], input[type="submit"]');
    await expect(submit).toBeVisible();
  });
});
