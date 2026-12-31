// Comme etapes.cjs, utiliser Playwright et servir le dépôt en HTTP.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const base = process.argv[2] || 'http://127.0.0.1:8055/';

async function verifier(page, chemin) {
    await page.goto(new URL(chemin, base).href);
    await page.evaluate(() => document.fonts.ready);
    const ids = await page.locator('[id]').evaluateAll(elements => elements.map(e => e.id));
    assert.equal(new Set(ids).size, ids.length, chemin + ' · identifiants uniques');
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), chemin);
}

async function tester(page, largeur) {
    const erreurs = [];
    page.on('pageerror', e => erreurs.push(e.message));
    await verifier(page, 'Cas_Cliniques/urgences_psychiatriques.html#step-3');
    for (const [id, signe] of [
        ['toxi', /ivresse isolée/],
        ['sevrage', /alcoolémie reste positive/],
        ['confusion', /Ne pas utiliser le CIWA-Ar/],
        ['incertain', /chronologie/],
    ]) {
        await page.locator('#node-start button').first().press('Enter');
        await page.locator(`#node-agit button[onclick*="result-${id}"]`).press('Enter');
        const resultat = page.locator('#result-' + id);
        await resultat.waitFor();
        assert.match(await resultat.innerText(), signe);
        assert.equal(await page.locator('#decision-tree .decision-node:not(.hidden)').count(), 1);
        await page.locator('button[onclick="resetDecisionTree()"]').press('Enter');
    }
    await page.locator('[data-step="4"]').first().press('Enter');
    const cours = page.locator('#pec-agitation');
    assert.match(await cours.innerText(), /hors AMM/);
    assert.doesNotMatch(await cours.innerText(), /y compris si l.agitation est liée à l.alcool/i);
    assert.match(await cours.innerText(), /jamais utilisé seul/);
    assert.match(await cours.innerText(), /QTc dépasse 500 ms/);
    for (const [quiz, reponse] of [['pec-q1','B'], ['pec-intox','A'], ['pec-sevrage','C']]) {
        const options = page.locator(`[data-quiz="${quiz}"] button`);
        for (const choix of await options.all()) {
            await choix.press('Enter');
            const retour = page.locator('#feedback-' + quiz);
            const attendu = await choix.getAttribute('data-option') === reponse ? 'success' : 'error';
            assert(await retour.evaluate((e, c) => e.classList.contains(c), attendu));
            assert((await retour.innerText()).length > 30);
        }
    }
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await page.emulateMedia({media:'print'});
    assert(await page.locator('#agitation-alcool').isVisible());
    await page.emulateMedia({media:'screen'});
    await verifier(page, 'Cas_Cliniques/psychiatrie_sujet_age.html#step-4');
    await page.locator('#step-4 [data-case="delirium"]').press('Enter');
    assert.match(await page.locator('#pec-delirium').innerText(), /Pas de CIWA-Ar/);
    await verifier(page, 'Trouble_d_usage_substance/Protocoles_sevrage.html');
    assert.match(await page.locator('#tab-alcool').innerText(), /Ne pas l’utiliser en cas de delirium/);
    await page.locator('#tabbtn-tabac').press('Enter');
    assert(await page.locator('#tab-tabac').isVisible());
    await page.locator('#tabbtn-alcool').press('Enter');
    assert(await page.locator('#tbl-bzd').isVisible());
    assert.deepEqual(erreurs, []);
    console.log(largeur, 'px · arbre, quiz, impression, confusion et sevrage');
}

(async () => {
    const b = await chromium.launch({executablePath: process.env.CHROMIUM || undefined});
    try {
        for (const width of [320, 390, 1280]) {
            const page = await b.newPage({viewport: {width, height: 800}, reducedMotion: 'reduce'});
            page.setDefaultTimeout(4500);
            await tester(page, width);
            await page.close();
        }
    } finally { await b.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
