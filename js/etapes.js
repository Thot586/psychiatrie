// Les cas et le guide conservent leurs propres activités et leur ordre de lecture.
// Chaque visite garde uniquement son étape, l'onglet du cas fictif et la hauteur lue.
function installerEtapes(afficher) {
    const active = () => document.querySelector('.step-content.active');
    const onglets = [...document.querySelectorAll('.case-tab[data-case]')];
    const cible = () => document.getElementById(location.hash.slice(1));
    const repere = () => ({
        etape: active().id,
        onglet: onglets.findIndex(t => t.getAttribute('aria-selected') === 'true'),
        y: window.scrollY,
    });
    // Un retour très rapide peut précéder la sauvegarde différée du défilement.
    const positions = new Map();
    let visite = history.state?.visite || 0;
    let compteur = Date.now();
    let attente;
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';

    function garder() {
        clearTimeout(attente);
        const point = repere();
        positions.set(visite, point);
        history.replaceState({ ...history.state, visite, parcours: point }, '');
    }

    function montrer(section, ancre, point) {
        const onglet = onglets[point?.onglet];
        if (onglet && onglet.getAttribute('aria-selected') !== 'true') onglet.click();
        afficher(section.id.slice(5));
        const titre = section.querySelector('h2');
        titre.tabIndex = -1;
        titre.focus({ preventScroll: true });
        if (Number.isFinite(point?.y)) {
            scrollTo({ top: point.y, behavior: 'instant' });
            return;
        }
        // Les deux barres peuvent devenir statiques dans une fenêtre basse.
        const hauteur = [...document.querySelectorAll('.barre-fixe, .sticky-header')]
            .filter(e => ['fixed', 'sticky'].includes(getComputedStyle(e).position))
            .reduce((h, e) => h + e.getBoundingClientRect().height, 0);
        const cibleLecture = ancre && ancre !== section ? ancre : titre;
        const haut = scrollY + cibleLecture.getBoundingClientRect().top - hauteur - 12;
        scrollTo({ top: haut, behavior: 'instant' });
    }

    function retrouver() {
        clearTimeout(attente);
        visite = history.state?.visite ?? ++compteur;
        const point = positions.get(visite) || history.state?.parcours;
        const ancre = cible();
        const section = ancre?.closest('.step-content') || document.getElementById(point?.etape);
        if (section) montrer(section, ancre, point);
        else if (!location.hash) afficher('1');
        // Une ancre hors des étapes (plan, bibliographie) garde son défilement natif.
        garder();
    }

    window.goToStep = function (numero) {
        const section = document.getElementById('step-' + numero);
        if (!section?.matches('.step-content')) return;
        garder();
        if (location.hash !== '#' + section.id) {
            visite = ++compteur;
            history.pushState({ visite }, '', '#' + section.id);
        }
        montrer(section);
        garder();
    };
    addEventListener('popstate', () => {
        positions.set(visite, repere());
        retrouver();
    });
    addEventListener('scroll', () => {
        clearTimeout(attente);
        attente = setTimeout(garder, 120);
    }, { passive: true });
    addEventListener('pagehide', garder);
    // Mémoriser la visite juste avant de suivre une ancre du document.
    document.addEventListener('click', e => {
        if (e.target.closest('a[href^="#"]')) garder();
    }, true);
    if (location.hash || history.state?.parcours) retrouver();
    else garder();
}
