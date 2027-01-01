// Servir le dépôt avec python3 -m http.server 8055, puis lancer ce fichier avec Playwright.
// CHROMIUM peut désigner un exécutable. Passer l'adresse du serveur en premier argument.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');

const base = process.argv[2] || 'http://127.0.0.1:8055/';
const cours = [
    {
        path: 'Transculturelle/Effets_contextuels.html',
        plan: 'plan-effets',
        cas: 'cas-placebo',
        source: 'Saueressig',
    },
    {
        path: 'Transculturelle/Psychiatrie_integrative.html',
        plan: 'plan-bpsce',
        cas: 'cas-rendez-vous',
        source: 'Eisenberg',
    },
    {
        path: 'Ressources_Formation/Guide_Question_Recherche.html',
        plan: 'plan-recherche',
        cas: 'application-recherche',
        source: 'Richardson',
    },
];

async function verifier(browser, { path, plan, cas, source }) {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
    const erreurs = [];
    page.on('pageerror', error => erreurs.push(error.message));
    const adresse = new URL(path, base).href;
    const activité = page.locator('#' + cas);
    const volet = activité.locator('details');
    const réponse = volet.locator('p').first();
    const commande = volet.locator('summary');
    const recherche = plan === 'plan-recherche';
    try {
        await page.goto(adresse);
        await page.evaluate(() => document.fonts.ready);
        const raccourci = page.locator(`#${plan} a[href="#${cas}"], .page-header a[href="#${cas}"]`).first();
        await raccourci.press('Enter');
        await page.waitForURL(url => url.hash === '#' + cas);
        await activité.waitFor();
        assert.equal(await activité.locator('.cours-questions li').count(), 2);
        assert.equal(await réponse.isVisible(), false);
        assert((await commande.boundingBox()).height >= 44, path + ' · zone tactile');

        await commande.press('Enter');
        assert.equal(await réponse.isVisible(), true);
        const lienSource = recherche
            ? activité.locator('a[href="#source-pico"]')
            : activité.getByRole('link', { name: new RegExp(source) }).first();
        const href = await lienSource.getAttribute('href');
        await lienSource.press('Enter');
        const référence = page.locator(href);
        await référence.waitFor();
        assert((await référence.innerText()).includes(source), path + ' · référence de la correction');
        await page.getByRole('link', { name: /Reprendre le cas|Reprendre l’atelier/ }).first().press('Enter');
        await activité.waitFor();
        await activité.locator(`a[href="#${plan}"]`).press('Enter');
        assert.equal(new URL(page.url()).hash, '#' + plan, path + ' · retour au plan');

        await page.goto(adresse + '#' + cas);
        await page.reload();
        await activité.waitFor();
        assert.equal(await réponse.isVisible(), false);
        await commande.press('Space');
        assert.equal(await réponse.isVisible(), true);
        for (const [width, height] of [[320, 740], [360, 640], [768, 1024], [1280, 800], [1920, 1080]]) {
            await page.setViewportSize({ width, height });
            assert(await activité.evaluate(e => e.scrollWidth <= e.clientWidth + 1), path + ' · débordement à ' + width);
        }
        await page.setViewportSize({ width: 320, height: 740 });
        await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
        assert(await activité.evaluate(e => e.scrollWidth <= e.clientWidth + 1), path + ' · débordement à 200 %');
        await page.evaluate(() => { document.documentElement.style.fontSize = ''; });
        await commande.press('Enter');
        await page.emulateMedia({ media: 'print' });
        await réponse.waitFor({ state: 'visible', timeout: 2000 });
        assert.equal(await réponse.isVisible(), true, path + ' · correction imprimable');
        if (recherche) assert.equal(await page.locator('.step-content:visible').count(), 5);
        await page.emulateMedia({ media: 'screen' });
        await réponse.waitFor({ state: 'hidden', timeout: 2000 });
        assert.equal(await réponse.isVisible(), false, path + ' · volet remis en place');

        if (recherche) {
            await page.locator('.step-btn[data-step="2"]').press('Enter');
            assert.equal(new URL(page.url()).hash, '#step-2');
            assert.equal(await page.locator('.step-btn[data-step="2"]').getAttribute('aria-current'), 'step');
            assert.equal(await page.evaluate(() => document.activeElement.id), 'step-2-title');
            await page.locator('.step-btn[data-step="4"]').press('Enter');
            await page.goBack();
            await page.locator('#step-2').waitFor();
            assert.equal(await page.locator('#step-4').isVisible(), false);
        } else if (cas === 'cas-rendez-vous') {
            await page.locator('#btn-illness button').press('Enter');
            assert.equal(await page.locator('#content-illness').isVisible(), true);
        } else {
            assert.equal(await page.locator('#placeboChart').isVisible(), true);
            assert.equal(await page.locator('#contextChart').isVisible(), true);
        }
        assert.deepEqual(erreurs, [], path);
    } finally {
        await page.close();
    }
}

(async () => {
    const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
    try {
        for (const page of cours) {
            await verifier(browser, page);
            console.log(page.path + ' · cas, navigation, clavier, zoom et impression vérifiés');
        }
    } finally {
        await browser.close();
    }
})().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
