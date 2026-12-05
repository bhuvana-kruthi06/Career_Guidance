import { expect, test } from '@playwright/test';

test('register, complete assessment, and retain a saved career', async ({ page }) => {
  const suffix = `${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const email = `pathfinder-e2e-${suffix}@example.test`;
  const password = 'PathfinderE2E!2026';
  let accessToken = '';

  page.on('response', async (response) => {
    if (!response.url().includes('/api/auth/') || !['register', 'login'].some((path) => response.url().endsWith(`/${path}`))) return;
    try {
      const body = await response.json();
      if (body.accessToken) accessToken = body.accessToken;
    } catch { /* Non-success responses do not include a session token. */ }
  });

  try {
    await page.goto('/register');
    await page.getByLabel('Full name').fill('E2E Student');
    await page.getByLabel('Email address').fill(email);
    await page.getByLabel(/Password/).fill(password);
    await page.getByRole('button', { name: /Create account/ }).click();
    await expect(page).toHaveURL(/\/account$/);

    await page.getByRole('link', { name: /Career match/ }).click();

    await expect(page.getByRole('heading', { name: 'First, a little about you.' })).toBeVisible();
    await page.getByLabel(/What should we call you/).fill('E2E Student');
    await page.getByLabel(/Where are you in your journey/).selectOption('Student');
    await page.getByLabel(/What are you studying or working in/).fill('Computer science');
    await page.getByRole('button', { name: /Continue/ }).click();

    await expect(page.getByRole('heading', { name: 'What kind of work sounds good?' })).toBeVisible();
    await page.getByRole('button', { name: /Investigating/ }).click();
    await page.getByRole('button', { name: /Continue/ }).click();

    await expect(page.getByRole('heading', { name: 'What are your strengths?' })).toBeVisible();
    const skillGroups = page.getByRole('group', { name: /^Rate / });
    await expect(skillGroups).toHaveCount(6);
    for (let index = 0; index < await skillGroups.count(); index += 1) {
      const group = skillGroups.nth(index);
      const skillName = (await group.getAttribute('aria-label')).replace(/^Rate /, '');
      await group.getByRole('button', { name: `Rate ${skillName} 4 of 5` }).click();
    }

    await page.getByRole('button', { name: /Show my career ideas/ }).click();
    await expect(page.getByRole('heading', { name: /Career ideas/ })).toBeVisible({ timeout: 30_000 });
    const firstCareer = page.locator('.career-card').first();
    await expect(firstCareer).toBeVisible({ timeout: 30_000 });
    const careerName = await firstCareer.locator('h3').innerText();
    await firstCareer.getByRole('button', { name: /Save/ }).click();
    await expect(firstCareer.getByRole('button', { name: /Saved/ })).toBeVisible();

    await page.goto('/account');
    await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible();
    await page.getByRole('link', { name: /Career match/ }).click();
    await expect(page).toHaveURL(/\/match$/);
    await expect(page.locator('.career-card').first().getByRole('button', { name: /Saved/ })).toBeVisible({ timeout: 15_000 });
    const savedResponse = await page.evaluate((token) => fetch('/api/me/saved-careers', {
      credentials: 'include', headers: { Authorization: `Bearer ${token}` },
    }).then(async (response) => ({ status: response.status, body: await response.json() })), accessToken);
    expect(savedResponse.status).toBe(200);
    const savedCareers = savedResponse.body;
    expect(savedCareers.some((career) => career.occupation_title === careerName)).toBe(true);
  } finally {
    if (accessToken) {
      try {
        const cleanupStatus = await page.evaluate(async (token) => {
          const csrf = await fetch('/api/auth/csrf', { credentials: 'include' }).then((response) => response.json());
          return fetch('/api/me', { method: 'DELETE', credentials: 'include', headers: {
            Authorization: `Bearer ${token}`, 'X-XSRF-TOKEN': csrf.token,
          } }).then((response) => response.status);
        }, accessToken);
        expect(cleanupStatus).toBe(200);
      } catch (cleanupError) { throw new Error(`Could not remove the temporary E2E account: ${cleanupError.message}`); }
    }
  }
});
