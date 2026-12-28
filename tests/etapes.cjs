// Exécuter avec Playwright, après avoir servi la racine du dépôt en HTTP.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const base = process.argv[2] || 'http://127.0.0.1:8055/';
const pages = ['milieu_carceral', 'pedopsychiatrie', 'psychiatrie_sujet_age', 'urgences_psychiatriques']
  .map(nom => 'Cas_Cliniques/' + nom + '.html').concat('Ressources_Formation/Guide_Question_Recherche.html');

async function teste(b, chemin, largeur) {
  const erreurs = [];
  const page = await b.newPage({ viewport: { width: largeur, height: 720 }, reducedMotion: 'reduce' });
  page.on('pageerror', e => erreurs.push(e.message));
  const actif = () => page.locator('.step-content.active').getAttribute('id');
  const y = () => page.evaluate(() => scrollY);
  const stable = () => page.evaluate(() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok()))));
  const ouvrir = async n => {
    await page.evaluate(n => window.goToStep(n), n);
    await stable();
    assert.equal(await actif(), 'step-' + n);
    assert.equal(new URL(page.url()).hash, '#step-' + n);
    assert.equal(await page.locator('.step-btn[aria-current="step"]').getAttribute('data-step'), String(n));
    assert.ok(await page.evaluate(() => document.activeElement.matches('.step-content.active h2')));
  };
  try {
    await page.goto(new URL(chemin, base).href);
    await page.evaluate(() => document.fonts.ready);
    await ouvrir(2);
    const onglets = page.locator('.case-tab[data-case]');
    if (await onglets.count()) await onglets.nth(1).evaluate(e => e.click());
    await page.evaluate(() => scrollTo({ top: 570, behavior: 'instant' }));
    await stable();
    const avant = await y();
    assert.ok(avant > 0);
    await ouvrir(4);
    if (await onglets.count()) await onglets.first().evaluate(e => e.click());
    await page.evaluate(() => scrollTo({ top: 331, behavior: 'instant' }));
    const suivant = await y();
    await page.goBack();
    await stable();
    assert.equal(await actif(), 'step-2');
    assert.equal(await y(), avant, 'retour');
    if (await onglets.count()) assert.equal(await onglets.nth(1).getAttribute('aria-selected'), 'true');
    await page.goForward();
    await stable();
    assert.equal(await actif(), 'step-4');
    assert.equal(await y(), suivant, 'retour vers l’avant');
    const taille = await page.evaluate(() => history.length);
    await ouvrir(4);
    assert.equal(await page.evaluate(() => history.length), taille);
    await page.goto(new URL(chemin + '#step-3', base).href);
    await page.waitForURL(u => u.hash === '#step-3');
    await page.locator('#step-3.active').waitFor({ timeout: 3500 });
    await page.reload();
    await stable();
    assert.equal(await actif(), 'step-3');
    await page.locator('.step-btn[data-step="5"]').press('Enter');
    assert.equal(await actif(), 'step-5');
    await page.goBack();
    await stable();
    assert.equal(await actif(), 'step-3');
    assert.deepEqual(erreurs, []);
    console.log(chemin, largeur, 'étapes, historique, lien direct, clavier');
  } finally { await page.close(); }
}

(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
  try {
    for (const chemin of pages) for (const w of [360, 1280]) await teste(b, chemin, w);
  } finally { await b.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
