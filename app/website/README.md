# Musée des réussites de l'Humanité (2006–2046)

Site Django réalisé pour le sujet national de la **Nuit de l'Info 2026** : créer « votre musée des réussites
de l'Humanité », ouvert à toutes et à tous et accessible au plus grand nombre.

Tout le musée tient sur **une seule page d'accueil** (`/`), découpée en sections. Le menu, qui reste visible en
haut de l'écran, mène à chaque section par une ancre.

## Ce que contient la page

| Demandé par le sujet | Section |
| --- | --- |
| Salles thématiques | `#salles` : six salles (Cosmos, Vivant, Planète, Numérique, Vivre ensemble, Cabinet des curiosités) ; chaque pièce se déplie avec « En savoir plus » |
| Inventions de 2006 à 2046 | `#frise` : la **Galerie des Ailes**, un couloir de musée en 3D qui raconte **Red Bull de 2006 à 2046**, un tableau génératif par année (41 en tout). Survolé, un tableau se décolle du mur ; cliqué, il ouvre son cartel : l'année, ses exploits, son chiffre et ce qui allait suivre. Faits vérifiés jusqu'en 2026, puis une faille temporelle et les exploits du futur (fiction). Vue liste sans JavaScript. |
| « Vos souvenirs du futur s'effacent » | Barre de progression jusqu'à 8 h 01 ; les illustrations des pièces futures pâlissent et peuvent être ravivées |
| Accessible au plus grand nombre | `#accessibilite` : préférences d'affichage, navigation clavier, contraste AA, fonctionne sans JavaScript |

Aussi sur la page : recherche (`/?q=…#recherche`), livre d'or modéré (`#livre-d-or`) et présentation (`#a-propos`).
L'administration Django reste sur `/admin/`.

Les pièces « Histoire vérifiée » relatent des faits réels ; les pièces « Souvenir du futur » sont de la fiction.

## Défi Red Bull « Prends tes ailes ! » (300 Mo de mémoire au maximum)

La Galerie des Ailes (`museum/redbull.py`, `museum/paintings.py`, `static/museum/js/gallery.js`) reste légère :

- chaque tableau est une image SVG servie à part (`/toiles/<année>.svg`, en cache une semaine) au lieu d'être
  recopié dans la page : le HTML de l'accueil passe d'environ 609 Ko à environ 298 Ko ;
- `gallery.js` ne charge une toile que lorsque sa travée approche et retire son `src` au loin, quand un cartel
  est ouvert ou quand la galerie quitte l'écran : quelques toiles décodées à la fois, sur 41 ;
- le contenu de la galerie est une constante rangée une seule fois par processus, chaque toile n'est dessinée qu'une fois ;
- une jauge sous le couloir affiche en direct le tas JavaScript de la page (navigateurs Chromium) face au budget de 300 Mo.

## Lancer le site (Windows, PowerShell)

Depuis ce dossier (`app/website`) :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Puis ouvrir http://127.0.0.1:8000/. La commande `migrate` crée la base SQLite **et charge tout le contenu
du musée** (migration `museum/migrations/0002_seed_content.py`, données dans `museum/seed.py` ; chroniques
annuelles et historique de la Nuit de l'Info : migration `0004_seed_chronicles.py`, données dans `museum/chronicles.py`).

Sous macOS ou Linux, remplacer `.\.venv\Scripts\python.exe` par `.venv/bin/python`.

Pour gérer le contenu depuis `/admin/` :

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py test museum
```

## Organisation

```
app/website/
├── config/                       réglages, routes racine
├── museum/
│   ├── models.py                 salles, réussites, livre d'or, chroniques annuelles
│   ├── views.py                  la vue unique de la page d'accueil
│   ├── seed.py                   contenu du musée (chargé par migration)
│   ├── chronicles.py             contexte de chaque année et historique de la Nuit de l'Info (chargés par migration)
│   ├── paintings.py              tableaux génératifs (SVG)
│   ├── templates/museum/
│   │   ├── base.html             en-tête, menu des sections, pied de page
│   │   ├── landing.html          la page unique, qui assemble les sections
│   │   ├── sections/             un gabarit par section (frise, salles, livre d'or…)
│   │   └── includes/             fiche d'une réussite, tableau et décor de la galerie
│   ├── static/museum/            feuilles de style (site, galerie), scripts (site, galerie, préférences), favicon
│   └── tests.py
└── requirements.txt
```

## Choix techniques

- **Galerie du Temps** (`templates/museum/sections/frise.html`, `static/museum/css/gallery.css`, `static/museum/js/gallery.js`) :
  couloir construit en CSS 3D (murs, sol de marbre, verrière en berceau de 5 lames, arcs à clé de voûte gravée).
  La caméra avance d'une travée par clic, flèche du clavier ou bouton. Seules la travée courante et les trois
  suivantes sont dessinées (les plus lointaines en couleurs unies), une brume ferme le couloir, et la scène
  s'endort hors de l'écran.
- **Décrocher un tableau** : le navigateur ne sait pas viser un plan vu presque de profil, donc le survol est
  calculé en script à partir du rectangle à l'écran de chaque tableau et de son empreinte au mur. Le tableau
  survolé se décolle du mur ; au clic, il vole jusqu'à la caméra (une même liste de transformations 3D entre
  les trois états, animée par la carte graphique), puis son cadre passe en douceur dans un `<dialog>` plein
  écran (technique FLIP). Tant que le cartel est ouvert, le couloir est **déchargé** (`visibility: hidden`) ;
  il est rechargé à la sortie, derrière le fond encore opaque, avant que le tableau ne regagne son mur.
  Échap, le bouton « Raccrocher » ou un clic sur le fond referment le cartel ; « Année précédente / suivante »
  change de tableau sans quitter le cartel.
- **Chroniques annuelles** (`museum/chronicles.py`, modèle `YearChronicle`) : pour chaque année, le contexte
  et ce qu'on pouvait en attendre ; pour chaque Nuit de l'Info depuis 2007, les chiffres des
  archives officielles, `https://www.nuitdelinfo.com/archives/<année>` (dates, sujet, partenaire, participants,
  équipes, sites, défis). Chaque édition a son tableau, même sans réussite exposée cette année-là, et un
  histogramme commun des participants (un seul `<template>` partagé) situe l'édition dans l'histoire de la Nuit.
- **Tableaux génératifs** (`museum/paintings.py`) : un SVG unique par année, composé selon la salle dominante
  (nocturne cosmique, étude organique, paysage, composition néo-plastique, ronde, surréalisme) et tiré d'un
  générateur initialisé par l'année, donc identique à chaque visite. Les années du futur ont des aurores et se brouillent.
  Les années de Nuit de l'Info sans pièce exposée deviennent un « Nocturne » : une école dont le nombre de fenêtres
  allumées suit le nombre de participants. Les SVG sont mis en cache en mémoire.
- **Poids de la page** : compression gzip (`GZipMiddleware`), environ 100 Ko transférés pour toute la page.
- **Identité visuelle** inspirée du site de la Nuit de l'Info : barre turquoise de compte à rebours « craie »,
  bleu nuit et jaune lune, titres en capitales à deux graisses, chemins pointillés entre les sections.

- **Une seule page** : rendue côté serveur ; les fiches détaillées se déplient sur place
  (`<details>`), sans JavaScript. Le script ouvre automatiquement le bloc visé par une ancre et signale la section
  en cours dans le menu.
- **Sobriété** : aucune ressource externe (polices, CDN, traceurs), illustrations en emojis.
- **Sécurité** : Content-Security-Policy stricte (`default-src 'self'`, aucun script en ligne) grâce au support CSP
  natif de Django 6.1, protection CSRF, champ piège anti-robots sur le livre d'or, échappement de tous les contenus.
- **Production** : définir `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` et `DJANGO_ALLOWED_HOSTS`, puis
  `manage.py collectstatic`.
