// ========================================
// Barre de navigation : se retire quand on descend, revient dès qu'on remonte
// ========================================
// État sur <html data-entete="visible|cachee"> ; data-defile="oui" dès qu'on a quitté le haut.
// Elle reste visible en haut de page, quand le focus est dedans et quand un volet est ouvert.
// Les pages qui ont un second bandeau collant calé sous la barre la gardent visible.
(function initEnteteRetractable() {
    var bar = document.querySelector('.navigation-bar');
    if (!bar) return;
    var root = document.documentElement;
    var secondBandeau = document.querySelector('.progress-container, .step-nav, .sticky-header, .sticky-nav');
    var last = window.scrollY;
    var raf = 0;

    function set(v) {
        if (root.dataset.entete !== v) root.dataset.entete = v;
    }
    function read() {
        raf = 0;
        var y = window.scrollY;
        var d = y - last;
        root.dataset.defile = y > 8 ? 'oui' : 'non';
        var garder = secondBandeau || y < 120 || bar.contains(document.activeElement) ||
            document.querySelector('dialog[open], [aria-modal="true"]:not([hidden])');
        if (garder) { set('visible'); last = y; return; }
        if (d > 6) { set('cachee'); last = y; }
        else if (d < -6) { set('visible'); last = y; }
    }
    set('visible');
    root.dataset.defile = window.scrollY > 8 ? 'oui' : 'non';
    window.addEventListener('scroll', function () {
        if (!raf) raf = requestAnimationFrame(read);
    }, { passive: true });
    bar.addEventListener('focusin', function () { set('visible'); });
})();
