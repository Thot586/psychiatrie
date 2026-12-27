> Depuis décembre 2026, le site suit le relief du socle commun (copie dans `vendor/socle/`, posée par `poser_relief.py`) : la description ci-dessous, verre translucide et thème sombre seul, est celle de l'ancien gabarit.

# 🎨 Dark Theme Template

Un template de design moderne avec **glassmorphism**, **effets de glow**, et une palette **sky/slate** cohérente.

## ✨ Caractéristiques

- 🌙 **Dark Theme** élégant avec dégradés subtils
- 🪟 **Glassmorphism** (effets de verre translucide)
- ✨ **Shine Effects** (reflets au survol)
- 💡 **Glow Effects** (halos lumineux)
- 📱 **Responsive** (mobile-first)
- ♿ **Accessible** (focus visible, contraste optimal)

## 📁 Structure

```
template/
├── css/
│   └── styles.css      # Design system complet
├── js/
│   └── app.js          # Utilitaires JS
├── index.html          # Page démo
└── README.md           # Documentation
```

## 🚀 Utilisation

### 1. Copier le dossier template

Copiez ce dossier `template/` dans votre nouveau projet.

### 2. Inclure les fichiers

```html
<!DOCTYPE html>
<html lang="fr">
<head>
    <!-- Font Awesome (optionnel) -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    
    <!-- Styles du template -->
    <link rel="stylesheet" href="css/styles.css">
</head>
<body>
    <!-- Votre contenu -->
    
    <script src="js/app.js"></script>
</body>
</html>
```

## 🎯 Composants disponibles

### Cartes Glass

```html
<div class="glass-card card-glow shine-effect">
    <h3>Titre</h3>
    <p>Contenu de la carte</p>
</div>
```

### Boutons

```html
<button class="btn-primary">Primaire</button>
<button class="btn-secondary">Secondaire</button>
<button class="btn-ghost">Ghost</button>
<button class="btn-icon"><i class="fas fa-heart"></i></button>
```

### Filtres

```html
<button class="filter-btn active">Actif</button>
<button class="filter-btn">Inactif</button>
```

### Inputs

```html
<div class="input-with-icon">
    <i class="fas fa-search icon"></i>
    <input type="text" class="input" placeholder="Rechercher...">
</div>
```

### Badges

```html
<span class="badge badge-primary">Primary</span>
<span class="badge badge-success">Success</span>
<span class="badge badge-warning">Warning</span>
<span class="badge badge-danger">Danger</span>
```

### Header avec Glow

```html
<header class="header-glow">
    <div class="relative z-10 text-center">
        <h1 class="gradient-text">Titre</h1>
    </div>
</header>
```

## 🎨 Variables CSS

Personnalisez facilement les couleurs dans `css/styles.css` :

```css
:root {
    --color-primary: #0ea5e9;        /* Couleur principale */
    --color-bg-dark: #0f172a;        /* Fond sombre */
    --color-text-primary: #f8fafc;   /* Texte clair */
    /* ... voir le fichier pour toutes les variables */
}
```

## Matière et profondeur

- **Hauteurs** : `--elev-1` (posé), `--elev-2` (soulevé), `--elev-3` (flottant) et `--elev-pressed` (choix fait, enfoncé). Chacune associe un liseré de lumière, une ombre de contact nette et une ombre d'ambiance large ; les pages claires en ont leur version dans `questionnaire-light.css`. Les anciens jetons `--neo-*` pointent sur ces hauteurs.
- **Grain** : une tuile très légère (`images/textures/grain.png`, régénérée par `python3 make_grain.py`) sur le fond seulement, papier en clair, craie en sombre ; elle évite aussi les paliers dans les grands dégradés. Les cartes restent lisses. Retirée en contraste renforcé et à l'impression.
- **Quadrillage** : limité au haut de la page, il s'efface vers le bas.
- **Barre de navigation** : une seule rangée, qui reste en haut de l'écran quand on descend (`vendor/socle/barre.css` et `barre.js`, posés par `poser_relief.py`). Un titre trop long est coupé par des points. Un bandeau collé se cale dessous avec `var(--barre-haut)`.
- **Accueil** : les 14 rubriques tiennent sur le premier écran (`css/accueil.css`, `vendor/socle/ecran.js`).
- **Du très petit écran à l'écran géant** : aucune page ne déborde à 280, 320 ou 375 px (colonnes de grille en `minmax(min(100%, …), 1fr)`, médias et champs bornés à leur colonne, mots longs coupés). Sur un écran 4K ou plus réglé à 100 %, l'interface entière est agrandie (`zoom`, facteur `--z`) ; les hauteurs en `vh` s'écrivent `calc(100vh / var(--z, 1))` pour rester dans l'écran.

## 📝 License

Basé sur le design de IT Cheatsheets - Dr FENOHASINA Toto Jean Felicien
