/**
 * Dark Theme Template - JavaScript Utilities
 * ==========================================
 */

// ========================================
// Filter Buttons Handler
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    initFilterButtons();
    initSearchInput();
    initModal();
});

/**
 * Initialize filter button toggle behavior
 */
function initFilterButtons() {
    const filterButtons = document.querySelectorAll('.filter-btn');
    
    filterButtons.forEach(button => {
        button.addEventListener('click', () => {
            filterButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
            
            // Trigger custom event for filtering
            const filterValue = button.textContent.trim();
            document.dispatchEvent(new CustomEvent('filterChange', { 
                detail: { filter: filterValue } 
            }));
        });
    });
}

/**
 * Initialize search input with debounce
 */
function initSearchInput() {
    const searchInput = document.querySelector('.input[type="text"]');
    if (!searchInput) return;
    
    let debounceTimer;
    
    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const searchTerm = e.target.value.toLowerCase().trim();
            document.dispatchEvent(new CustomEvent('searchChange', { 
                detail: { term: searchTerm } 
            }));
        }, 300);
    });
}

/**
 * Modal utilities
 */
function initModal() {
    // Close modal on overlay click
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-overlay')) {
            closeModal();
        }
    });
    
    // Close modal on Escape key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
}

/**
 * Open a modal with content
 * @param {string} content - HTML content for the modal
 */
function openModal(content) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal-content">
            <button class="btn-icon" style="position: absolute; top: 1rem; right: 1rem;" onclick="closeModal()">
                <i class="fas fa-times"></i>
            </button>
            ${content}
        </div>
    `;
    document.body.appendChild(overlay);
    document.body.style.overflow = 'hidden';
}

/**
 * Close any open modal
 */
function closeModal() {
    const overlay = document.querySelector('.modal-overlay');
    if (overlay) {
        overlay.remove();
        document.body.style.overflow = '';
    }
}

// ========================================
// Animation Utilities
// ========================================

/**
 * Fade in elements on scroll
 */
function initScrollAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, { threshold: 0.1 });
    
    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(el);
    });
}

// ========================================
// Copy to Clipboard
// ========================================

/**
 * Copy text to clipboard with feedback
 * @param {string} text - Text to copy
 * @param {HTMLElement} button - Button element to show feedback on
 */
async function copyToClipboard(text, button) {
    try {
        await navigator.clipboard.writeText(text);
        
        // Store original content
        const originalHTML = button.innerHTML;
        
        // Show success feedback
        button.innerHTML = '<i class="fas fa-check"></i>';
        button.style.color = 'var(--color-success)';
        
        // Reset after 2 seconds
        setTimeout(() => {
            button.innerHTML = originalHTML;
            button.style.color = '';
        }, 2000);
        
    } catch (err) {
        console.error('Failed to copy:', err);
    }
}

// ========================================
// Theme Toggle (Optional)
// ========================================

/**
 * Toggle between dark and light theme
 * Note: This template is optimized for dark theme
 */
function toggleTheme() {
    document.body.classList.toggle('light-theme');
    const isDark = !document.body.classList.contains('light-theme');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
}

/**
 * Initialize theme from localStorage
 */
function initTheme() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
        document.body.classList.add('light-theme');
    }
}

// ========================================
// Auto-scroll to next unanswered question
// ========================================

/**
 * Auto-scroll to the next question after the user answers one.
 * Uses event delegation on clicks to answer buttons, radio labels, etc.
 * Works universally with all questionnaire patterns — no per-file changes needed.
 */
(function initAutoScroll() {
    // Selectors that indicate an answer interaction
    var answerSelectors = '.option-btn, .answer-btn, .options-grid label, .binary-options label, .likert-options label, .radio-options label';

    function handleAnswerClick(e) {
        var target = e.target.closest(answerSelectors);
        if (!target) return;

        var card = target.closest('.question-card');
        if (!card) return;

        // Find the next question-card in DOM order
        setTimeout(function() {
            var allCards = Array.from(document.querySelectorAll('.question-card'));
            var idx = allCards.indexOf(card);
            if (idx === -1 || idx >= allCards.length - 1) return;

            // Find next card that hasn't been fully answered
            for (var i = idx + 1; i < allCards.length; i++) {
                var next = allCards[i];
                // Skip cards already answered (if class is used)
                if (!next.classList.contains('answered')) {
                    next.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    return;
                }
            }
        }, 400);
    }

    // Also handle radio/checkbox change events (for native inputs)
    function handleRadioChange(e) {
        if (e.target.type !== 'radio' && e.target.type !== 'checkbox') return;
        var card = e.target.closest('.question-card');
        if (!card) return;

        setTimeout(function() {
            var allCards = Array.from(document.querySelectorAll('.question-card'));
            var idx = allCards.indexOf(card);
            if (idx === -1 || idx >= allCards.length - 1) return;

            for (var i = idx + 1; i < allCards.length; i++) {
                var next = allCards[i];
                if (!next.classList.contains('answered')) {
                    next.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    return;
                }
            }
        }, 400);
    }

    function init() {
        document.body.addEventListener('click', handleAnswerClick);
        document.body.addEventListener('change', handleRadioChange);
    }

    if (document.body) {
        init();
    } else {
        document.addEventListener('DOMContentLoaded', init);
    }
})();

// ========================================
// Impression
// ========================================

/**
 * Dépliage des <details> pendant l'impression.
 *
 * Le bloc @media print de css/styles.css déplie déjà les accordéons, les
 * panneaux d'onglets et la section résultats, y compris quand un maxHeight
 * inline est posé par le JS d'accordéon (max-height: none !important
 * l'emporte sur un style inline sans !important). Il n'y a donc rien à
 * écrire en inline ici.
 *
 * Un <details> natif fait exception : aucune règle CSS ne peut poser son
 * attribut open. Les gestionnaires ci-dessous ouvrent les <details> fermés
 * avant l'impression et referment exactement ceux-là après, de sorte que la
 * page retrouve son état d'origine. Ils sont posés sur window : ils couvrent
 * Ctrl+P et le menu du navigateur. Le bouton d'impression, lui, passe par
 * printResults(), qui appelle ces mêmes fonctions sans dépendre d'un
 * évènement.
 */
var printDetails = (function initPrintDetails() {
    // <details> ouverts par nos soins, seuls à refermer ensuite
    var openedForPrint = [];
    var prepared = false;

    function preparePrint() {
        if (prepared) return;
        prepared = true;

        openedForPrint = [];
        document.querySelectorAll('details:not([open])').forEach(function(el) {
            openedForPrint.push(el);
            el.open = true;
        });
    }

    function restorePrint() {
        if (!prepared) return;
        prepared = false;

        openedForPrint.forEach(function(el) {
            el.open = false;
        });
        openedForPrint = [];
    }

    window.addEventListener('beforeprint', preparePrint);
    window.addEventListener('afterprint', restorePrint);

    // Complément pour les navigateurs qui n'émettent pas beforeprint ni
    // afterprint : le basculement du média print sert alors de signal. Ce
    // repli ne couvre pas tout, Safari n'émettant pas non plus de change
    // fiable sur un MediaQueryList print autour de window.print(). Le seul
    // chemin sûr reste l'appel explicite fait par printResults(). Les deux
    // fonctions étant idempotentes, un navigateur qui émet plusieurs de ces
    // signaux n'ouvre ni ne referme deux fois.
    if (typeof window.matchMedia === 'function') {
        var printQuery = window.matchMedia('print');
        var onPrintMediaChange = function(e) {
            if (e.matches) {
                preparePrint();
            } else {
                restorePrint();
            }
        };

        if (typeof printQuery.addEventListener === 'function') {
            printQuery.addEventListener('change', onPrintMediaChange);
        } else if (typeof printQuery.addListener === 'function') {
            printQuery.addListener(onPrintMediaChange);
        }
    }

    return { prepare: preparePrint, restore: restorePrint };
})();

/**
 * Lance l'impression. Le dépliage est assuré par le CSS d'impression et par
 * la préparation appelée ici : aucun style inline n'est écrit, la page reste
 * donc dans l'état où l'utilisateur l'avait laissée.
 *
 * L'enchaînement préparation, window.print(), restauration est synchrone et
 * ne suppose aucun évènement. Les gardes de preparePrint() et restorePrint()
 * rendent inoffensifs beforeprint et afterprint s'ils arrivent aussi.
 *
 * Le try/finally garantit la restauration même si window.print() lève, par
 * exemple quand une politique de sécurité ou une extension bloque l'appel :
 * sans lui, les <details> ouverts pour l'impression resteraient dépliés.
 */
function printResults() {
    try {
        printDetails.prepare();
        window.print();
    } finally {
        printDetails.restore();
    }
}

// Export for ES modules if needed
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        openModal,
        closeModal,
        copyToClipboard,
        toggleTheme,
        printResults
    };
}
