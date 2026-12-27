"""Applique le registre des droits (droits/registre.json) aux pages du site.

    python3 droits/notices.py

Pour chaque outil dont la reproduction n'est pas autorisée ou n'a pas été vérifiée, la page devient une notice :
le nom, ce que l'outil mesure, ses auteurs et la mention des droits. Le questionnaire lui-même n'y figure plus.
Les cartes des pages d'accueil signalent ces notices. Les outils reproduits reçoivent la mention de leurs droits.
Le script écrit aussi DROITS.md. Il peut être relancé sans effet de bord.
"""

import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from poser_relief import pose  # noqa: E402 (le relief du socle, posé sur chaque notice écrite)
MARK = '<!-- notice-droits : page écrite par droits/notices.py à partir de droits/registre.json -->'
CARD_NOTE = "Non reproduit ici : il faut l'autorisation de l'auteur ou une licence."
MONTHS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

CSS_MARK = '/* Outils non reproduits : notice et mention des droits */'
CSS = CSS_MARK + """
.notice-apropos h2,
.notice-droits h2 {
    font-size: var(--font-size-lg);
    margin-bottom: 0.5rem;
}
.notice-apropos h2 { color: #7dd3fc; }
.notice-droits h2 { color: #fef3c7; }
.notice-apropos p + p,
.notice-droits p + p { margin-top: 0.5rem; }
.notice-retour {
    margin-top: 1.5rem;
    text-align: center;
}
.card-droits {
    margin: 0.75rem 0;
    font-size: var(--font-size-xs);
    color: var(--color-text-muted);
}
"""
CSS_LIGHT = CSS_MARK + """
body.light-questionnaire .notice-apropos h2 { color: #1d4ed8; }
body.light-questionnaire .notice-droits h2 { color: #92400e; }
body.light-questionnaire .notice-droits p { color: #374151; }
body.light-questionnaire .notice-droits a,
body.light-questionnaire .notice-retour a { color: #0c4a6e; }
"""


def read(path):
    return open(os.path.join(ROOT, path), encoding='utf-8').read()


def write(path, text):
    open(os.path.join(ROOT, path), 'w', encoding='utf-8').write(text)


def day(iso):
    year, month, number = iso.split('-')
    return f"{int(number)} {MONTHS[int(month) - 1]} {year}"


def host(url):
    return re.sub(r'^https?://(www\.)?', '', url).split('/')[0]


def plain(text):
    """Les titres repris de l'ancienne page perdent leur tiret long."""
    return text.replace(' \u2014 ', ' : ').replace('\u2014', ', ')


def why(entry):
    """Le paragraphe propre à l'outil : ce que dit la source, ou l'absence de lecture."""
    if entry.get('droits'):
        return (f"<p><strong>Ce que dit la source.</strong> {html.escape(entry['droits'], quote=False)} "
                f"<a href=\"{entry['source']}\" rel=\"noopener\">Source</a>, lue le {day(entry['lu_le'])}.</p>")
    if entry.get('editeur'):
        return (f"<p>Éditeur indiqué : {html.escape(entry['editeur'], quote=False)}. "
                "Ses conditions n'ont pas encore été lues pour ce site.</p>")
    return "<p>Ses conditions d'utilisation n'ont pas encore été lues pour ce site. Par précaution, son contenu a été retiré.</p>"


def reason(entry):
    """Le motif du retrait : celui de l'outil s'il en a un, sinon la règle générale du droit d'auteur."""
    if entry.get('motif'):
        return f"<p>{html.escape(entry['motif'], quote=False)}</p>"
    return ("<p>Cet outil est protégé par le droit d'auteur. Le reproduire, même en partie, demande l'autorisation "
            "de ses auteurs ou une licence de son éditeur.</p>")


def where(entry):
    if entry.get('ou'):
        return f"<p>Pour l'utiliser : <a href=\"{entry['ou']}\" rel=\"noopener\">{host(entry['ou'])}</a>.</p>"
    return "<p>Pour l'utiliser, adressez-vous à ses auteurs ou à son éditeur.</p>"


def notice(entry):
    old = read(entry['page'])
    title = plain(re.search(r'<title>(.*?)</title>', old, re.S).group(1).strip())
    nav = plain(re.search(r'[ \t]*<nav class="navigation-bar[^"]*">.*?</nav>', old, re.S).group(0))
    tint = re.search(r':root\s*\{[^}]*--cat-main[^}]*\}', old)
    style = f"    <style>\n        {tint.group(0)}\n    </style>\n" if tint else ''
    name = html.escape(entry['nom'], quote=False)
    short = html.escape(entry['sigle'], quote=False)
    authors = html.escape(entry['auteurs'], quote=False)
    about = html.escape(entry['a_propos'], quote=False)
    summary = ("Cet outil n'est pas reproduit sur ce site." if entry.get('motif')
               else "Cet outil est protégé par le droit d'auteur et n'est pas reproduit sur ce site.")
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{html.escape(entry['sigle'])} ({html.escape(entry['nom'])}) : notice. {summary}">
    <title>{title}</title>
    <link rel="stylesheet" href="../css/styles.css">
    <link rel="stylesheet" href="../css/questionnaire-light.css">
{style}<script type="module" src="../vendor/socle/barre.js"></script>
</head>
<body class="light-questionnaire">
    {MARK}
    <a href="#main-content" class="skip-link">Aller au contenu principal</a>
{nav}

    <main id="main-content" class="container" tabindex="-1">
        <header class="glass-card page-header" style="text-align: center; margin-bottom: 1.5rem;">
            <h1 class="gradient-text page-title">{name}</h1>
            <p class="page-subtitle">{short} : notice. Cet outil n'est pas reproduit sur ce site.</p>
        </header>

        <section class="info-box notice-apropos">
            <h2><i class="fas fa-info-circle" aria-hidden="true"></i> À propos de cet outil</h2>
            <p>{about}</p>
            <p>Auteurs : {authors}.</p>
        </section>

        <section class="warning-box notice-droits">
            <h2><i class="fas fa-lock" aria-hidden="true"></i> Pourquoi il n'est pas reproduit</h2>
            {reason(entry)}
            {why(entry)}
            {where(entry)}
        </section>

        <p class="notice-retour"><a href="Page_d_accueil.html">Retour à la liste des outils</a></p>
    </main>

    <footer class="footer">
        <p><strong>{short} : {name}</strong></p>
        <p>{authors}</p>
        <p>Notice : Dr FENOHASINA | Psychiatre</p>
    </footer>

    <script src="../js/app.js" defer></script>
</body>
</html>
"""


def mark_cards(pages):
    """Sur les pages d'accueil, la carte d'une notice l'annonce avant le clic."""
    for index in sorted(glob.glob(os.path.join(ROOT, '*', 'Page_d_accueil.html'))):
        folder = os.path.basename(os.path.dirname(index))
        page = open(index, encoding='utf-8').read()
        starts = [m.start() for m in re.finditer(r'<(?:a|div)\b[^>]*class="portal-card[^"]*"', page)]
        out, last = [], 0
        for i, start in enumerate(starts):
            end = starts[i + 1] if i + 1 < len(starts) else len(page)
            block = page[start:end]
            href = re.search(r'href="([^"#]+\.html)"', block)
            entry = pages.get(f"{folder}/{href.group(1)}") if href else None
            if entry and 'card-droits' in block:
                # Une mention qui change (droits lus depuis, autre motif) remplace l'ancienne sur la carte.
                block = re.sub(r'(<p class="card-droits">).*?(</p>)',
                               lambda m: m.group(1) + html.escape(entry.get('mention') or CARD_NOTE, quote=False) + m.group(2), block, count=1, flags=re.S)
            elif entry:
                block = re.sub(r'(<(?:span|a)\b[^>]*class="btn-(?:start|action|test)[^"]*"[^>]*>)(\s*).*?(\s*</(?:span|a)>)',
                               r'\1\2Voir la notice &rarr;\3', block, count=1, flags=re.S)
                block = re.sub(r'(<div class="card-description"[^>]*>.*?</div>)',
                               lambda m: m.group(1) + f'\n          <p class="card-droits">{html.escape(entry.get("mention") or CARD_NOTE, quote=False)}</p>', block, count=1, flags=re.S)
                if entry.get('carte'):
                    block = re.sub(r'<h3([^>]*)>.*?</h3>', lambda m: f"<h3{m.group(1)}>{html.escape(entry['carte'][0], quote=False)}</h3>", block, count=1, flags=re.S)
                    block = re.sub(r'(<p class="card-subtitle"[^>]*>).*?(</p>)', lambda m: m.group(1) + html.escape(entry['carte'][1], quote=False) + m.group(2), block, count=1, flags=re.S)
            out.append(page[last:start])
            out.append(block)
            last = end
        out.append(page[last:])
        open(index, 'w', encoding='utf-8').write(''.join(out))


def credit(entry):
    """Sur un outil reproduit, le pied de page dit pourquoi il peut l'être."""
    page = read(entry['page'])
    if 'class="droits-outil"' in page:
        return
    line = (f"        <p class=\"droits-outil\">Droits de l'outil : {html.escape(entry['droits'], quote=False)} "
            f"<a href=\"{entry['source']}\" rel=\"noopener\">Source</a>, lue le {day(entry['lu_le'])}.</p>\n")
    foot = re.search(r'<footer[^>]*>.*?</footer>', page, re.S)
    block = foot.group(0)
    licence = re.search(r'[ \t]*<p[^>]*>\s*<a href="https://creativecommons', block)
    at = licence.start() if licence else block.rindex('</footer>')
    write(entry['page'], page[:foot.start()] + block[:at] + line + block[at:] + page[foot.end():])


def styles():
    for path, block in (('css/styles.css', CSS), ('css/questionnaire-light.css', CSS_LIGHT)):
        sheet = read(path)
        if CSS_MARK not in sheet:
            write(path, sheet.rstrip('\n') + '\n\n' + block)


def register(entries):
    rows = ["# Droits des outils du site", "",
            "Ce fichier est écrit par `droits/notices.py` à partir de `droits/registre.json`.", "",
            "Règle : un outil n'est reproduit que si la source de ses droits a été lue et l'autorise. Sinon la page",
            "devient une notice : son nom, ce qu'il mesure, ses auteurs, et la mention qu'il faut l'autorisation de",
            "l'auteur ou une licence. Je ne suis pas juriste : chaque ligne est à faire confirmer en cas de doute.", ""]
    kept = [e for e in entries if e['statut'] == 'reproduit']
    read_ = [e for e in entries if e['statut'] == 'notice' and e.get('droits') and not e.get('motif')]
    other = [e for e in entries if e['statut'] == 'notice' and e.get('motif')]
    unread = [e for e in entries if e['statut'] == 'notice' and not e.get('droits')]
    own = [e for e in entries if e['statut'] == 'propre']
    rows += [f"## Reproduits ({len(kept)})", "", "| Outil | Ce que dit la source | Source | Lue le | Réserve |", "| --- | --- | --- | --- | --- |"]
    rows += [f"| {e['sigle']} | {e['droits']} | {e['source']} | {day(e['lu_le'])} | {e.get('reserve') or ''} |" for e in kept]
    rows += ["", f"## Notices, droits lus ({len(read_)})", "", "| Outil | Ce que dit la source | Source | Lue le |", "| --- | --- | --- | --- |"]
    rows += [f"| {e['sigle']} | {e['droits']} | {e['source']} | {day(e['lu_le'])} |" for e in read_]
    rows += ["", f"## Notices, droits non lus : retirés par précaution ({len(unread)})", "",
             "Chaque outil de cette liste peut revenir si la lecture de ses droits l'autorise.", "",
             "| Outil | Nom | Auteurs | Éditeur indiqué |", "| --- | --- | --- | --- |"]
    rows += [f"| {e['sigle']} | {e['nom']} | {e['auteurs']} | {e.get('editeur') or ''} |" for e in unread]
    rows += ["", f"## Notices pour une autre raison que les droits ({len(other)})", "", "| Outil | Motif | Droits | Source |", "| --- | --- | --- | --- |"]
    rows += [f"| {e['sigle']} | {e['motif']} | {e.get('droits') or ''} | {e.get('source') or ''} |" for e in other]
    rows += ["", f"## Outils du site, non concernés ({len(own)})", "", "| Outil | Note |", "| --- | --- |"]
    rows += [f"| {e['sigle']} | {e['note']} |" for e in own]
    write('DROITS.md', '\n'.join(rows) + '\n')


def main():
    entries = json.load(open(os.path.join(ROOT, 'droits', 'registre.json'), encoding='utf-8'))
    notices = {e['page']: e for e in entries if e['statut'] == 'notice'}
    for entry in notices.values():
        write(entry['page'], pose(entry['page'], notice(entry)))
    mark_cards(notices)
    for entry in entries:
        if entry['statut'] == 'reproduit':
            credit(entry)
    styles()
    register(entries)
    print(len(notices), 'notices ;', sum(e['statut'] == 'reproduit' for e in entries), 'outils reproduits')


if __name__ == '__main__':
    main()
