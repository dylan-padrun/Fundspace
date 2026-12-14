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
  await page.getByRole('button', { name: 'Öffnen' }).waitFor();
  await page.getByText('Nicht geladen: Einstellungen.').waitFor();
  const partialLoadSurvived = await page.getByRole('button', { name: 'Öffnen' }).count() === 1;
  await page.keyboard.press('Tab');
  const keyboardReachedControl = await page.evaluate(() => {
    const active = document.activeElement;
    return active instanceof HTMLElement && active !== document.body &&
      active.getBoundingClientRect().width > 0 && getComputedStyle(active).outlineStyle !== 'none';
  });
  await page.keyboard.press('Tab');
  const keyboardReachedAnalysis = await page.evaluate(() => document.activeElement?.textContent?.trim() === 'KI-Bewertungen');
  await page.keyboard.press('Enter');
  await page.getByRole('heading', { name: 'KI-Bewertungen' }).waitFor();
  await page.getByRole('button', { name: 'Recherche', exact: true }).click();
  await page.unroute('**/api/settings');

  // Covers must not obscure the title or the open action at narrow widths.
  await page.setViewportSize({ width: 320, height: 540 });
  async function checkEntry(view) {
    const entry = page.locator(`.${view} .entry`);
    await entry.waitFor();
    return entry.evaluate((item) => {
      const title = item.querySelector('h2');
      const cover = item.querySelector('.print').getBoundingClientRect();
      const open = item.querySelector('button').getBoundingClientRect();
      const text = title.getBoundingClientRect();
      const singleLine = text.height <= parseFloat(getComputedStyle(title).lineHeight) + 1;
      const separate = cover.right <= text.left || cover.bottom <= text.top;
      return title.textContent === 'Thun' && singleLine && separate && open.right <= innerWidth &&
        document.documentElement.scrollWidth === innerWidth;
    });
  }
  const compactGallery = await checkEntry('gallery');
  await page.getByRole('button', { name: 'Liste', exact: true }).click();
  const compactList = await checkEntry('list');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.getByRole('button', { name: 'Galerie' }).click();
  await page.locator('.gallery .open').hover();
  const reducedMotion = await page.locator('.entry').evaluate(
    (entry) => entry.getAnimations({ subtree: true }).length === 0,
  );
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.getByRole('button', { name: 'Neue Recherche' }).click();
  await page.getByRole('checkbox').first().check();
  await page.getByRole('searchbox').focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  const keyboardSkippedList = await page.evaluate(() => document.activeElement?.id === 'wizard-actions');
  await page.getByRole('button', { name: 'Weiter' }).click();
  await page.getByRole('button', { name: 'Meine Recherchen' }).click();
  await page.getByRole('button', { name: 'Entwurf fortsetzen' }).click();
  await page.getByRole('heading', { name: /Schritt 2 · Rechtsformen/ }).waitFor();
  await page.getByRole('button', { name: 'Meine Recherchen' }).click();
  await page.setViewportSize({ width: 1440, height: 1000 });

  await page.getByRole('button', { name: 'Öffnen' }).click();
  await page.getByRole('heading', { name: /Thun/ }).waitFor();
  await page.getByRole('button', { name: 'Fortsetzen' }).click();
  await page.getByRole('button', { name: 'Pausieren' }).waitFor();
  await page.getByRole('button', { name: 'Pausieren' }).click();
  await page.getByRole('button', { name: 'Fortsetzen' }).waitFor({ timeout: 10000 });
  await page.getByRole('button', { name: 'Fortsetzen' }).click();
  await page.getByText('Die Recherche ist abgeschlossen.').waitFor({ timeout: 10000 });

  await page.getByRole('button', { name: 'Einstellungen' }).click();
  await page.getByRole('combobox', { name: 'Modell', exact: true }).waitFor();
  await page.getByRole('button', { name: 'Installierte Modelle laden' }).click();
  await page.getByRole('combobox', { name: 'Modell', exact: true }).selectOption('synthetic:two');
  await page.getByRole('button', { name: 'Modell speichern' }).click();
  await page.getByText('Modell gespeichert').waitFor();

  await page.getByRole('combobox', { name: 'Anbieter' }).selectOption('openai');
  await page.getByText('Modell: GPT-5.4 mini.').waitFor();
  await page.getByRole('button', { name: 'KI-Bewertungen' }).click();
  await page.getByLabel('Recherche').selectOption({ index: 1 });
  await page.getByLabel('Vereinsprofil').selectOption('synthetic-profile');
  await page.getByText('OpenAI erhält beim Start', { exact: false }).waitFor();
  await page.getByRole('button', { name: 'Mit OpenAI bewerten' }).click();
  await page.getByText('1 von 1 verarbeitet', { exact: false }).waitFor({ timeout: 10000 });
  await page.getByText('1 Bewertungen gespeichert', { exact: false }).waitFor({ timeout: 10000 });

  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Bewertete Excel herunterladen' }).click();
  const download = await downloadPromise;
  await download.saveAs('/tmp/fundspace-browser-rated.xlsx');

  const layouts = [];
  for (const [width, zoom] of [[1440, '100%'], [960, '100%'], [640, '200%'], [390, '100%'], [320, '100%']]) {
    await page.setViewportSize({ width, height: 900 });
    layouts.push(await page.evaluate(() => ({
      width: innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    })).then((layout) => ({ ...layout, zoom })));
  }

  await browser.close();
  const result = {
    compactGallery,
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
  if (!compactGallery || !compactList || !reducedMotion || !keyboardSkippedList || !partialLoadSurvived ||
      !keyboardReachedControl || !keyboardReachedAnalysis || errors.length ||
      layouts.some((layout) => layout.scrollWidth > layout.clientWidth)) process.exit(1);
}

main().catch((error) => { console.error(error); process.exit(1); });
