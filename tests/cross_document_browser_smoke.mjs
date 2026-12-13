import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
import { chromium } from 'playwright';

const source = path.resolve('laboratory/examples/design-studies/continuity/documents');
const output = process.env.MAUFORMA_BROWSER_EVIDENCE || 'cross-document-browser-artifacts';
const files = {
  '/': ['index.html', 'text/html'],
  '/field-optic.html': ['field-optic.html', 'text/html'],
  '/style.css': ['style.css', 'text/css'],
  '/observe.js': ['observe.js', 'text/javascript'],
};
const server = http.createServer(async (request, response) => {
  const file = files[new URL(request.url, 'http://localhost').pathname];
  if (!file) {
    response.writeHead(404).end();
    return;
  }
  try {
    const body = await fs.readFile(path.join(source, file[0]));
    response.writeHead(200, { 'Content-Type': file[1] }).end(body);
  } catch {
    response.writeHead(500).end();
  }
});

await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROME_PATH });
  const base = 'http://127.0.0.1:' + server.address().port;
  const states = [];
  await fs.mkdir(output, { recursive: true });
  for (const scenario of [
    { name: 'animated', reducedMotion: 'no-preference', javaScriptEnabled: true },
    { name: 'reduced', reducedMotion: 'reduce', javaScriptEnabled: true },
    { name: 'script-disabled', reducedMotion: 'reduce', javaScriptEnabled: false },
  ]) {
    const { name, ...settings } = scenario;
    const context = await browser.newContext({ ...settings, viewport: { width: 390, height: 700 } });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(base + '/');
    await page.screenshot({ path: path.join(output, name + '-collection.png') });
    await page.keyboard.press('Tab');
    assert.equal(await page.locator(':focus').getAttribute('href'), 'field-optic.html');
    const documentNavigation = page.waitForResponse(
      response => response.url() === base + '/field-optic.html' && response.request().resourceType() === 'document',
    );
    await page.keyboard.press('Enter');
    assert.equal((await documentNavigation).status(), 200);
    await page.waitForURL('**/field-optic.html');
    await page.getByRole('heading', { name: 'Field optic' }).waitFor();
    assert.equal(await page.locator('[data-accession="field-optic-07"]').count(), 1);
    let transition = 'unobservable';
    if (scenario.javaScriptEnabled) {
      await page.waitForFunction(() => ['ready', 'skipped', 'none'].includes(document.documentElement.dataset.navigationTransition));
      transition = await page.locator('html').getAttribute('data-navigation-transition');
      if (name === 'animated') assert.equal(transition, 'ready');
      else assert.ok(['skipped', 'none'].includes(transition));
    }
    await page.screenshot({ path: path.join(output, name + '-detail.png') });
    await page.goBack();
    await page.getByRole('heading', { name: 'Instrument collection' }).waitFor();
    await page.goForward();
    await page.getByRole('heading', { name: 'Field optic' }).waitFor();
    assert.deepEqual(errors, []);
    states.push({ scenario: name, transition, documentResponse: 200, keyboardNavigation: true, history: true });
    await context.close();
  }
  const direct = await browser.newPage();
  await direct.goto(base + '/field-optic.html');
  await direct.getByRole('heading', { name: 'Field optic' }).waitFor();
  assert.equal(await direct.getByRole('link', { name: 'Instrument collection' }).count(), 1);
  const report = { scope: 'Local multi-document study in headless Chromium', browser: browser.version(), states, directURL: true };
  await fs.writeFile(path.join(output, 'navigation.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report));
} finally {
  await browser?.close();
  server.close();
}
