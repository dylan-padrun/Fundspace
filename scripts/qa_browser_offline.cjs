// Offline Playwright checks. Requires a running qa_browser_offline_server.py.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

async function main() {
  const browser = await chromium.launch({ headless: true });
  const errors = [];
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('request', (request) => {
    if (!request.url().startsWith('http://127.0.0.1:8765/')) errors.push(`Unexpected external request: ${request.url()}`);
  });

  // Regression: a failed independent startup resource must not discard successes.
  let failSettings = true;
  await page.route('**/api/settings', async (route) => {
    if (failSettings) {
      failSettings = false;
      await route.fulfill({ status: 503, contentType: 'application/json', body: '{"detail":"synthetic settings failure"}' });
    } else await route.continue();
  });
  await page.goto('http://127.0.0.1:8765');
  const entry = page.locator('.research-list tbody button');
  await entry.waitFor();
  await page.getByText('Fundspace konnte folgende Bereiche nicht laden: Einstellungen.').waitFor();
  const partialLoadSurvived = await entry.count() === 1;
  await page.keyboard.press('Tab');
  const keyboardReachedControl = await page.evaluate(() => {
    const active = document.activeElement;
    return active instanceof HTMLElement && active !== document.body &&
      active.getBoundingClientRect().width > 0 && getComputedStyle(active).outlineStyle !== 'none';
  });
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  const keyboardReachedAnalysis = await page.evaluate(() => document.activeElement?.textContent?.trim() === 'KI-Bewertungen');
  await page.keyboard.press('Enter');
  await page.getByRole('heading', { name: 'KI-Bewertungen' }).waitFor();
  await page.getByRole('navigation', { name: 'Hauptnavigation' }).getByRole('button', { name: 'Meine Recherchen', exact: true }).click();
  await page.unroute('**/api/settings');

  const layouts = [];
  async function checkWidths(view) {
    for (const [width, height] of [[320, 540], [960, 540], [1280, 720], [1920, 1080], [2560, 1440], [3840, 2160]]) {
      await page.setViewportSize({ width, height });
      layouts.push(await page.evaluate((view) => ({
        view, width: innerWidth, scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
      }), view));
    }
  }
  await checkWidths('overview');
  await page.setViewportSize({ width: 320, height: 540 });
  const compactList = await entry.evaluate((button) => {
    const box = button.getBoundingClientRect();
    return button.textContent.includes('Thun') && box.left >= 0 && box.right <= innerWidth;
  });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await entry.hover();
  const reducedMotion = await entry.evaluate(
    (button) => button.getAnimations({ subtree: true }).length === 0,
  );
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.getByRole('button', { name: 'Neue Recherche' }).click();
  await page.getByRole('checkbox').first().check();
  await page.getByRole('searchbox').focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  const keyboardSkippedList = await page.evaluate(() => document.activeElement?.id === 'wizard-actions');
  await page.getByRole('button', { name: 'Zu den Rechtsformen' }).click();
  await page.locator('main').getByRole('button', { name: 'Meine Recherchen', exact: true }).click();
  await page.getByRole('button', { name: 'Entwurf fortsetzen' }).click();
  await page.getByRole('heading', { name: /Welche Rechtsformen/ }).waitFor();
  await page.locator('main').getByRole('button', { name: 'Meine Recherchen', exact: true }).click();
  await page.setViewportSize({ width: 1440, height: 1000 });

  await entry.focus();
  await page.keyboard.press('Enter');
  await page.getByRole('heading', { name: /Thun/ }).waitFor();
  await page.getByRole('button', { name: 'Abruf fortsetzen' }).click();
  await page.getByRole('button', { name: 'Abruf pausieren' }).waitFor();
  await page.getByRole('button', { name: 'Abruf pausieren' }).click();
  await page.getByRole('button', { name: 'Abruf fortsetzen' }).waitFor({ timeout: 10000 });
  await page.getByRole('button', { name: 'Abruf fortsetzen' }).click();
  await page.locator('.research-heading .status').filter({ hasText: 'Erledigt' }).waitFor({ timeout: 10000 });
  await page.locator('.research-detail tbody tr').first().waitFor();
  const columnCount = await page.locator('.research-detail th').count();
  await checkWidths('research');
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.getByText('Suchkriterien und Abrufdetails', { exact: false }).click();
  await page.getByText('Gewählter Umfang', { exact: true }).waitFor();
  await page.getByRole('button', { name: 'Archivieren', exact: true }).click();
  await page.getByRole('button', { name: 'Archiv', exact: true }).click();
  await entry.click();
  await page.getByRole('button', { name: 'Wiederherstellen' }).click();
  await page.getByRole('button', { name: 'Archiv verlassen' }).click();
  await entry.waitFor();

  await page.getByRole('button', { name: 'Einstellungen' }).click();
  await page.getByRole('combobox', { name: 'Modell', exact: true }).waitFor();
  await page.getByRole('button', { name: 'Lokal installierte Modelle anzeigen' }).click();
  await page.getByRole('combobox', { name: 'Modell', exact: true }).selectOption('synthetic:two');
  await page.getByRole('button', { name: 'Modell speichern' }).click();
  await page.getByText('Modell gespeichert').waitFor();

  await page.getByRole('combobox', { name: 'Anbieter' }).selectOption('openai');
  await page.getByText('Modell: GPT-5.4 mini.').waitFor();
  await page.getByRole('button', { name: 'KI-Bewertungen' }).click();
  await page.getByLabel('Recherche').selectOption({ index: 1 });
  await page.getByLabel('Vereinsprofil').selectOption('synthetic-profile');
  await page.getByText('OpenAI erhält für die Bewertung', { exact: false }).waitFor();
  const assessmentStarted = page.waitForResponse((response) =>
    response.url().endsWith('/api/assessments') && response.request().method() === 'POST' && response.ok());
  await page.getByRole('button', { name: 'Mit OpenAI bewerten' }).click();
  await assessmentStarted;
  await page.getByText('1 Bewertung gespeichert', { exact: false }).waitFor({ timeout: 10000 });

  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Recherche mit KI-Bewertungen als Excel exportieren' }).click();
  const download = await downloadPromise;
  await download.saveAs('/tmp/fundspace-browser-rated.xlsx');

  await checkWidths('analysis');
  await browser.close();
  const result = {
    columnCount,
    compactList,
    reducedMotion,
    keyboardSkippedList,
    partialLoadSurvived,
    pauseResume: true,
    modelChange: true,
    openAIConfirmationAndSyntheticRun: true,
    ratedExport: download.suggestedFilename(),
    keyboardReachedControl,
    keyboardReachedAnalysis,
    layouts,
    pageErrors: errors,
  };
  console.log(JSON.stringify(result, null, 2));
  if (columnCount !== 4 || !compactList || !reducedMotion || !keyboardSkippedList || !partialLoadSurvived ||
      !keyboardReachedControl || !keyboardReachedAnalysis || errors.length ||
      layouts.some((layout) => layout.scrollWidth > layout.clientWidth)) process.exit(1);
}

main().catch((error) => { console.error(error); process.exit(1); });
