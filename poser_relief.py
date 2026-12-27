"""Pose le relief du socle commun sur les pages du site.

    python3 poser_relief.py

Pour chaque page : les feuilles du socle dans <head>, <body class="luxe">, les classes lx-* sur les pièces écrites
en HTML, et les couleurs écrites dans la page remplacées par des variables qui suivent le thème. La barre de
navigation devient la barre fixe du socle. Les textes et le contenu des blocs <script> ne sont pas touchés. Le script peut être relancé : il ne change rien à une page déjà posée.
droits/notices.py l'applique aux pages qu'il écrit.
"""

import colorsys
import glob
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
# Une maquette React autonome, sans feuille du site, et une page de renvoi, sans barre.
HORS = {'Design_System/index.html', 'Enfant_ado/Guide_pour_parents_courageux.html'}
SOCLE = ['polices/polices.css', 'jetons.css', 'base.css', 'luxe.css', 'luxe-nuit.css']
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr',
        'path', 'circle', 'rect', 'line', 'polygon', 'polyline', 'ellipse', 'stop', 'use'}

# --- Classes -----------------------------------------------------------------

TOUCHES = {'btn-primary', 'btn-secondary', 'btn-print', 'btn-action', 'btn-restart', 'btn-step', 'solution-button',
           'btn-success', 'link-btn', 'btn-print-plan', 'btn'}
PETITES = {'btn-test', 'example-btn', 'timer-btn'}
ONGLETS = {'case-tab', 'tab-btn', 'tab-button', 'vignette-btn', 'age-tab', 'nav-btn', 'outil-tab',
           'framework-tab-button', 'profile-tab'}
SCHEMAS = {'brain-diagram', 'schema-facteurs', 'chart-card', 'chart-container', 'flow-fig', 'flowchart'}
ENCADRES = {'info-box', 'warning-box', 'danger-box', 'interpretation'}


def classes_voulues(tag, classes, attrs, dans_nav, page):
    c = set(classes)
    ajout = []
    if 'navigation-bar' in c:
        return ['lx-bande', 'lx-bande--haut', 'barre-fixe']
    if c & {'btn-home', 'btn-back'} or (dans_nav and tag in ('a', 'button')):
        return ['lx-touche', 'lx-touche--sombre']
    if tag == 'footer' or 'footer' in c:
        return ['lx-bande', 'lx-bande--bas'] if tag == 'footer' else []
    if 'badge' in c and not c & {'badge-psy', 'badge-pat', 'badge-ctx'}:  # les voix d'un dialogue gardent leur couleur
        ajout.append('lx-plaque')
    deja = any(x.startswith('lx-touche') for x in c)
    if not deja and 'btn-danger' not in c:
        if 'analyze-btn' in c:
            ajout += ['lx-touche', 'lx-touche--pleine']
        elif c & PETITES:
            ajout += ['lx-touche', 'lx-touche--petite']
        elif c & TOUCHES:
            ajout.append('lx-touche')
    if c & {'portal-card', 'category-card'}:
        ajout += ['lx-carte', 'lx-carte--touche']
    if 'glass-card' in c and not c & (ENCADRES | SCHEMAS):
        ajout.append('lx-carte')
    if c & {'info-box', 'warning-box'} and 'glass-card' not in c:
        ajout.append('lx-creux')
    if c & ONGLETS:
        ajout.append('lx-onglet')
    if 'progress-bar' in c:
        ajout.append('lx-piste')
    if 'progress-fill' in c:
        ajout.append('lx-plein')
    if tag in ('textarea', 'select') or (tag == 'input' and re.search(r'type="(text|number|date|email|search)"', attrs)):
        ajout.append('lx-champ')
    if c & SCHEMAS:
        ajout.append('fond-clair')
    return ajout


# --- Couleurs ----------------------------------------------------------------

COULEUR = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^()]*\)|(?<![-\w.#])(?:white|black)(?![-\w(])')
ARDOISES = {(248, 250, 252), (241, 245, 249), (226, 232, 240), (203, 213, 225), (148, 163, 184), (100, 116, 139),
            (71, 85, 105), (51, 65, 85), (30, 41, 59), (15, 23, 42), (249, 250, 251), (243, 244, 246),
            (229, 231, 235), (209, 213, 219), (156, 163, 175), (107, 114, 128), (75, 85, 99), (55, 65, 81),
            (31, 41, 55), (17, 24, 39), (160, 174, 192), (176, 190, 201), (169, 182, 198), (213, 221, 232),
            (20, 29, 47), (19, 27, 44), (20, 33, 61), (20, 24, 24), (61, 69, 69)}


def lis(c):
    c = c.strip().lower()
    if c == 'white':
        return 255, 255, 255, 1.0
    if c == 'black':
        return 0, 0, 0, 1.0
    if c.startswith('#'):
        h = c[1:]
        if len(h) in (3, 4):
            h = ''.join(x * 2 for x in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
    n = [x for x in re.split(r'[,\s/]+', c[c.index('(') + 1:-1].strip()) if x]
    try:
        r, g, b = (int(float(x)) for x in n[:3])
        a = float(n[3].rstrip('%')) / (100 if n[3].endswith('%') else 1) if len(n) > 3 else 1.0
    except (ValueError, IndexError):
        return None
    return r, g, b, a


def teinte(r, g, b):
    """Renvoie (neutre, nom de la teinte, clarté)."""
    h, clarte, _ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h *= 360
    ecart = max(r, g, b) - min(r, g, b)
    neutre = (r, g, b) in ARDOISES or ecart < (8 if clarte > 0.85 else 30) or (clarte < 0.2 and ecart < 50)
    if h < 12 or h >= 345:
        nom = 'rouge'
    elif h < 25.5:
        nom = 'orange'
    elif h < 65:
        nom = 'ambre'
    elif h < 165:
        nom = 'vert'
    elif h < 186:
        nom = 'sarcelle'
    elif h < 200:
        nom = 'cyan'
    elif h < 232:
        nom = 'bleu'
    elif h < 250:
        nom = 'indigo'
    elif h < 290:
        nom = 'violet'
    else:
        nom = 'rose'
    return neutre, nom, clarte


def en_clair(litteral, role, solide):
    """Page claire à l'origine : la couleur reste le jour, le soir une variable --n-* la remplace."""
    r, g, b, a = lis(litteral)
    neutre, nom, l = teinte(r, g, b)
    v = None
    if role == 'texte':
        if solide or a < 0.6:
            return litteral
        if neutre and 0.42 <= l <= 0.62:
            return 'var(--encre-3)'  # ce gris passait sous 4,5 sur le papier
        if neutre:
            v = 'encre' if l < 0.22 else 'encre2' if l < 0.42 else 'encre3' if l <= 0.62 else None
        elif l < 0.72:
            v = nom
    elif role == 'fond':
        if a < 0.5 or l <= 0.85:
            return litteral
        v = ('surface' if l > 0.985 else 'encart') if neutre else f'{nom}-fond'
    elif role == 'bord':
        if neutre and l > 0.75 and a >= 0.9:
            v = 'filet'
        elif neutre and l < 0.3:
            v = 'bord'
    return f'var(--n-{v}, {litteral})' if v else litteral


def en_sombre(litteral, role, solide):
    """Page sombre à l'origine (accueil et portails) : la couleur devient un jeton, clair ou sombre."""
    r, g, b, a = lis(litteral)
    neutre, nom, l = teinte(r, g, b)
    blanc = (r, g, b) == (255, 255, 255)
    if role == 'texte':
        if solide or (a < 0.6 and not neutre):
            return litteral
        if blanc:
            return litteral  # le blanc de ces pages est posé sur un aplat (étiquette, bouton, pictogramme)
        if neutre:
            if l > 0.9:
                return 'var(--encre)'
            return 'var(--encre-2)' if l > 0.62 else 'var(--encre-3)' if l > 0.4 else litteral
        return f'var(--s-{nom})'
    if role == 'fond':
        if blanc and a < 0.55:
            return litteral if solide and a > 0.12 else 'var(--lx-fond-encart)'
        if neutre and l < 0.3:
            return 'var(--s-surface)' if a >= 0.5 else 'var(--lx-fond-encart)'
        return litteral
    if role == 'bord' and (neutre or blanc) and (a < 0.6 or l < 0.3 or l > 0.75):
        return 'var(--s-filet)'
    return litteral


def role_de(prop):
    if prop.startswith('--'):
        if re.search(r'shadow|glow|rgb|cat-', prop):
            return None
        if re.search(r'tint|fond|bg|light-bg', prop):
            return 'fond'
        if re.search(r'border|rule|line', prop):
            return 'bord'
        return 'texte'
    if prop in ('color', '-webkit-text-fill-color'):
        return 'texte'
    if prop.startswith('background'):
        return 'fond'
    if prop.startswith(('border', 'outline')):
        return 'bord'
    return None


DECL = re.compile(r'(?P<prop>(?<![-\w])(?:--)?[a-zA-Z][-\w]*)(?P<sep>\s*:\s*)'
                  r'(?P<val>(?:url\((?:"[^"]*"|\'[^\']*\'|[^)]*)\)|"[^"]*"|\'[^\']*\'|[^;{}"\'])+)')
MASQUE = re.compile(r'url\((?:"[^"]*"|\'[^\']*\'|[^)]*)\)|var\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*\)')
FONDS_DU_SITE = {'color-primary': 'lx-petrole-clair', 'color-primary-light': 'lx-petrole-clair',
                 'color-primary-dark': 'lx-petrole-fonce', 'brand-teal': 'lx-petrole-clair',
                 'brand-teal-2': 'lx-petrole-clair', 'brand-teal-deep': 'lx-petrole-clair',
                 'brand-teal-dark': 'lx-petrole-fonce'}


def hors_masque(valeur, fonction):
    morceaux, dernier = [], 0
    for m in MASQUE.finditer(valeur):
        morceaux.append(fonction(valeur[dernier:m.start()]))
        morceaux.append(m.group(0))
        dernier = m.end()
    morceaux.append(fonction(valeur[dernier:]))
    return ''.join(morceaux)


def fond_solide(corps, sombre):
    """Vrai si la règle pose un fond franc qui reste le même le soir : son texte clair ne change pas."""
    for d in DECL.finditer(corps):
        if not d['prop'].startswith('background'):
            continue
        if re.search(r'var\(--(cat-(main|dark|light)|brand-|color-primary|lx-petrole|lx-fond-email|hue)', d['val']):
            return True
        for x in COULEUR.findall(MASQUE.sub('', d['val'])):
            v = lis(x)
            if not v:
                continue
            neutre, _, l = teinte(*v[:3])
            if v[3] >= 0.6 and l < 0.75 and not (sombre and neutre and l < 0.3):
                return True
    return False


def declarations(corps, sombre, selecteur=''):
    # Les pictogrammes blancs sont posés sur un aplat de couleur écrit dans une autre règle.
    solide = fond_solide(corps, sombre) or bool(re.search(r'icon|-number', selecteur))
    peindre = en_sombre if sombre else en_clair

    def une(d):
        prop, val = d['prop'].lower(), d['val']
        if prop == 'font-family' and '@font-face' not in selecteur:
            if 'Lexend' in val:
                val = 'var(--police-titre)'
            elif re.search(r"'Inter'|Atkinson Hyperlegible Next'", val):
                val = 'var(--police-texte)'
        role = role_de(prop)
        if role == 'fond':
            val = re.sub(r'var\(--(%s)\)' % '|'.join(sorted(FONDS_DU_SITE, key=len, reverse=True)),
                         lambda m: f'var(--{FONDS_DU_SITE[m[1]]})', val)
        if role == 'texte' and not solide and not prop.startswith('--'):
            val = re.sub(r'^var\(--cat-(main|light)\)(?=\s*(!important)?\s*$)', r'var(--cat-readable, var(--cat-\1))', val)
        if role:
            val = hors_masque(val, lambda s: COULEUR.sub(
                lambda m: peindre(m[0], role, solide) if lis(m[0]) else m[0], s))
        return d['prop'] + d['sep'] + val

    return DECL.sub(une, corps)


def feuille(css, sombre):
    def regle(m):
        selecteur, corps = m[1], declarations(m[3], sombre, m[1])
        # Une variable de page garderait sa valeur du soir dans un bloc à fond clair : on l'y reprend.
        if re.search(r'--[\w-]+\s*:\s*var\(--n-', corps) and '.fond-clair' not in selecteur:
            queue = re.search(r'\s*$', selecteur)[0]
            net = selecteur[:len(selecteur) - len(queue)]
            nom = net.split('*/')[-1].strip()
            if nom and not nom.startswith('@') and ',' not in nom:
                selecteur = net + (', .fond-clair' if nom == ':root' else f', {nom} .fond-clair') + queue
        return selecteur + m[2] + corps + m[4]

    return re.sub(r'([^{}]*)(\{)([^{}]*)(\})', regle, css)


# --- Noms de la copie d'essai (css/luxe.css) -> jetons du socle ---------------

ESSAI = {'--lx-encre-2': '--encre-2', '--lx-encre': '--encre', '--lx-titre': '--police-titre',
         '--lx-texte': '--police-texte', '--lx-ivoire': '--feuille', '--lx-filet': '--s-filet',
         '--lx-brique': '--s-brique', '--lx-laiton': '--s-laiton'}


def sans_essai(texte):
    for ancien, nouveau in ESSAI.items():
        texte = re.sub(re.escape(ancien) + r'(?![-\w])', nouveau, texte)
    return texte


# --- La page ------------------------------------------------------------------

BALISE = re.compile(r'<(?P<fin>/?)(?P<nom>[a-zA-Z][-\w]*)(?P<attrs>(?:\s+[^\s"\'<>/=]+(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s"\'<>`]+))?)*)(?P<queue>\s*/?)>')


def pose_les_feuilles(page, texte):
    prefixe = '../' * page.count('/')
    if 'vendor/socle/jetons.css' in texte:
        return texte
    # La copie d'essai et les anciennes polices s'en vont : le socle les remplace.
    texte = re.sub(r'[ \t]*<link rel="stylesheet" href="[^"]*css/luxe\.css"\s*/?>\n', '', texte) \
        if re.search(r'href="[^"]*css/styles\.css"', texte) else \
        re.sub(r'<link rel="stylesheet" href="[^"]*css/luxe\.css"\s*/?>', '@SOCLE@', texte)
    texte = re.sub(r'[ \t]*<link rel="stylesheet" href="[^"]*vendor/fonts/fonts\.css"\s*/?>\n', '', texte)

    def liens(indent):
        return '\n'.join(f'{indent}<link rel="stylesheet" href="{prefixe}vendor/socle/{f}">' for f in SOCLE)

    texte = texte.replace('@SOCLE@', liens('').replace('\n', '\n'))
    return re.sub(r'^([ \t]*)(<link rel="stylesheet" href="[^"]*css/styles\.css"\s*/?>)',
                  lambda m: liens(m[1]) + '\n' + m[1] + m[2], texte, count=1, flags=re.M)


# La barre est la première chose de <body> : rangée dans un bloc, elle s'en irait avec lui.
BARRE_DANS_UN_BLOC = re.compile(
    r'([ \t]*<div\b[^>]*>[ \t]*\n(?:\s*?\n)?)((?:[ \t]*<!--[^\n]*-->[ \t]*\n)?[ \t]*<nav class="navigation-bar.*?</nav>[ \t]*\n)',
    re.S)


def pose_la_barre(page, texte):
    """La barre reste en haut de l'écran ; l'accueil tient en plus sur un écran."""
    if 'navigation-bar' not in texte:
        return texte
    prefixe = '../' * page.count('/')
    # naviguer.* : la maison, le retour et la tête des fenêtres. Il vient après barre.*.
    feuilles = ['barre.css', 'naviguer.css'] + (['ecran.css'] if page == 'index.html' else [])
    modules = ['barre.js', 'naviguer.js'] + (['ecran.js'] if page == 'index.html' else [])

    def module(f):
        return f'<script type="module" src="{prefixe}vendor/socle/{f}"></script>'

    texte = BARRE_DANS_UN_BLOC.sub(r'\2\1', texte)
    # L'ancien programme cachait la barre quand on descendait.
    texte = re.sub(r'<script src="[^"]*js/entete\.js" defer></script>', module('barre.js'), texte)
    for f in feuilles:
        if f'vendor/socle/{f}' not in texte:
            fin = list(re.finditer(r'^([ \t]*)<link rel="stylesheet"[^>]*>', texte, re.M))[-1]
            lien = f'\n{fin[1]}<link rel="stylesheet" href="{prefixe}vendor/socle/{f}">'
            texte = texte[:fin.end()] + lien + texte[fin.end():]
    for f in modules:
        if module(f) not in texte:
            texte = texte.replace('</head>', f'    {module(f)}\n</head>', 1)
    return texte


def pose(page, texte):
    """Renvoie la page posée. `page` est son chemin depuis la racine du site."""
    texte = pose_les_feuilles(page, texte)
    if page.startswith('Design_System/') or 'lx-' in texte:
        texte = sans_essai(texte)
    claire = bool(re.search(r'<body[^>]*light-questionnaire', texte))
    sombre = not claire and not page.startswith('Design_System/') and page != 'Guides/profil_pro.html'

    # Les blocs script et les commentaires sont mis de côté.
    gardes = []

    def garde(m):
        gardes.append(m[0])
        return f'\x00{len(gardes) - 1}\x00'

    texte = re.sub(r'<script\b[^>]*>.*?</script>|<!--.*?-->', garde, texte, flags=re.S)
    texte = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m[1] + garde_style(m[2], sombre, gardes) + m[3],
                   texte, flags=re.S)

    ouvertes, sorties, parents_de_canvas = [], [], set()
    for m in BALISE.finditer(texte):
        nom = m['nom'].lower()
        if m['fin']:
            for i in range(len(ouvertes) - 1, -1, -1):
                if ouvertes[i][0] == nom:
                    del ouvertes[i:]
                    break
            continue
        if nom == 'canvas' and ouvertes:
            parents_de_canvas.add(ouvertes[-1][1])
        dans_nav = any(o[2] for o in ouvertes)
        sorties.append((m, dans_nav))
        if nom not in VOID and not m['queue'].strip():
            ouvertes.append((nom, m.start(), 'navigation-bar' in m['attrs']))

    morceaux, dernier = [], 0
    for m, dans_nav in sorties:
        nom, attrs = m['nom'].lower(), m['attrs']
        cm = re.search(r'(\sclass=")([^"]*)(")', attrs)
        classes = cm[2].split() if cm else []
        ajout = classes_voulues(nom, classes, attrs, dans_nav, page)
        if m.start() in parents_de_canvas:
            ajout.append('fond-clair')
        if nom == 'body':
            ajout.append('luxe')
        if 'fond-clair' in ajout and 'lx-carte' in ajout:
            ajout.remove('lx-carte')  # la carte du soir est sombre : un schéma reste sur fond clair
        ajout = [a for a in dict.fromkeys(ajout) if a not in classes]
        neuf = attrs
        if ajout:
            if cm:
                neuf = neuf[:cm.start(2)] + ' '.join(classes + ajout) + neuf[cm.end(2):]
            else:
                neuf = f' class="{" ".join(ajout)}"' + neuf
        neuf = re.sub(r'(\sstyle=")([^"]*)(")',
                      lambda s: s[1] + (s[2] if '${' in s[2] else declarations(s[2], sombre)) + s[3], neuf)
        if neuf != attrs:
            morceaux.append(texte[dernier:m.start('attrs')])
            morceaux.append(neuf)
            dernier = m.end('attrs')
    morceaux.append(texte[dernier:])
    texte = ''.join(morceaux)
    return pose_la_barre(page, re.sub('\x00(\\d+)\x00', lambda m: gardes[int(m[1])], texte))


def garde_style(css, sombre, gardes):
    css = feuille(css, sombre)
    gardes.append(css)
    return f'\x00{len(gardes) - 1}\x00'


def main():
    changees = 0
    for chemin in sorted(glob.glob('**/*.html', root_dir=ROOT, recursive=True)):
        page = chemin.replace(os.sep, '/')
        if page in HORS or page.startswith('vendor/'):
            continue
        with open(os.path.join(ROOT, page), encoding='utf-8', newline='') as f:
            avant = f.read()
        apres = pose(page, avant)
        if apres != avant:
            with open(os.path.join(ROOT, page), 'w', encoding='utf-8', newline='') as f:
                f.write(apres)
            changees += 1
    print(changees, 'pages changées')


if __name__ == '__main__':
    main()
