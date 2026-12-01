// Captura pantallas REALES de LoanCalcRD Web para el tráiler.
// Uso: node trailer/scripts/capture-web.cjs <url-base> [carpeta-salida]
// Ej.: node trailer/scripts/capture-web.cjs https://loancalcrd.pages.dev trailer/assets/captures
const path = require('node:path');
const { chromium } = require(path.resolve(__dirname, '../../calculadora-prestamos/node_modules/playwright'));

const base = (process.argv[2] || 'http://localhost:4200').replace(/\/$/, '');
const out = process.argv[3] || path.resolve(__dirname, '../assets/captures');

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 })).newPage();
  const shot = name => page.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 92 });

  await page.goto(`${base}/`, { waitUntil: 'networkidle' });
  await shot('web-home');

  await page.goto(`${base}/calculator`, { waitUntil: 'networkidle' });
  await page.getByLabel('Monto solicitado').fill('500000');
  await page.getByLabel('Tipo de préstamo').selectOption('Personal');
  await page.getByLabel('Tasa anual').fill('18');
  await page.getByRole('button', { name: /^36 meses$/ }).click();
  await page.getByLabel('Monto solicitado').blur();
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot('web-calculator');

  await page.getByRole('button', { name: 'Calcular préstamo' }).click();
  await page.waitForURL(/\/results$/);
  await page.waitForTimeout(500);
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot('web-results');

  await page.evaluate(() => document.getElementById('analisis')?.scrollIntoView({ block: 'start' }));
  await page.waitForTimeout(400);
  await shot('web-analysis');

  await browser.close();
  console.log('Capturas guardadas en', out);
})();
