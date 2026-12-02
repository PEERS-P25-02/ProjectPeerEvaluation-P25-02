const { test, expect } = require('./helpers/fixtures.cjs');
const { mailpitRequest } = require('./helpers/target.cjs');

// The reset token appears in the browser URL and request body.
test.use({ trace: 'off', screenshot: 'off', video: 'off' });

test('professor resets a password from the email link and signs in', async ({
  page,
  fixture,
  baseURL,
}) => {
  const { email } = fixture.accounts.owner;
  const password = 'ChangedSyntheticPassword123!';
  await page.goto('/');
  await page.getByRole('button', { name: 'Forgot Password?' }).click();
  await page.getByPlaceholder('Enter your email').fill(email);
  await page.getByRole('button', { name: 'Send Reset Link' }).click();
  await expect(
    page.getByText(
      'If your email is registered, you will receive password reset instructions.',
    ),
  ).toBeVisible();

  let messageIds;
  await expect
    .poll(async () => {
      messageIds = await fixture.mailpitMessageIds();
      return messageIds.length;
    })
    .toBe(1);
  const message = await (
    await mailpitRequest(fixture.context, `/api/v1/message/${messageIds[0]}`)
  ).json();
  expect(message.Subject).toBe('Password Reset Request');
  expect(message.To.map((recipient) => recipient.Address)).toEqual([email]);
  const href = message.HTML.match(/href="([^"]+)"/)?.[1];
  const link = URL.parse(href ?? '');
  expect(link?.origin).toBe(baseURL);
  expect(/^#\/reset-password\/[a-f0-9]{64}$/.test(link?.hash ?? '')).toBe(true);
  await page.goto(href).catch(() => {
    throw new Error('Could not open the password reset email link');
  });

  await expect(
    page.getByRole('heading', { name: 'Reset Your Password' }),
  ).toBeVisible();
  await page.getByPlaceholder('New Password', { exact: true }).fill(password);
  await page.getByPlaceholder('Confirm New Password').fill(password);
  await page.getByRole('button', { name: 'Update Password' }).click();
  await expect(
    page.getByText('Password updated successfully! You can now log in.'),
  ).toBeVisible();
  await expect(
    page.getByRole('heading', { name: 'Professor Login' }),
  ).toBeVisible();
  await page.getByLabel('Email:').fill(email);
  await page.getByLabel('Password:').fill(password);
  await page.getByRole('button', { name: 'Login', exact: true }).click();
  await expect(
    page.getByText('Course Management Dashboard', { exact: true }),
  ).toBeVisible();
});
