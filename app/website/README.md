# Musée des réussites de l'Humanité (2006–2046)

Site Django réalisé pour le sujet national de la **Nuit de l'Info 2026** : créer « votre musée des réussites
de l'Humanité », ouvert à toutes et à tous et accessible au plus grand nombre.

Tout le musée tient sur **une seule page d'accueil** (`/`), découpée en sections. Le menu, qui reste visible en
haut de l'écran, mène à chaque section par une ancre.

## Ce que contient la page

| Demandé par le sujet | Section |
| --- | --- |
| Salles thématiques | `#salles` : six salles (Cosmos, Vivant, Planète, Numérique, Vivre ensemble, Cabinet des curiosités) ; chaque pièce se déplie avec « En savoir plus » |
| Inventions de 2006 à 2046 | `#frise` : 37 réussites année par année, filtrables par nature, origine et salle |
| Visites guidées | `#visites` : trois visites commentées par Mémo, chaque commentaire lisible à voix haute |
| Expositions permanentes ou éphémères | `#expositions` : statut calculé selon l'heure (dont une exposition qui ne dure que la Nuit) |
| Collections insolites | `#collections` : hasards heureux, trouvailles du concours Lépine, petits objets aux grands effets |
| « Vos souvenirs du futur s'effacent » | Barre de progression jusqu'à 8 h 01 ; les illustrations des pièces futures pâlissent et peuvent être ravivées |
| Accessible au plus grand nombre | `#accessibilite` : préférences d'affichage, navigation clavier, contraste AA, fonctionne sans JavaScript |

Aussi sur la page : recherche (`/?q=…#recherche`), livre d'or modéré (`#livre-d-or`) et présentation (`#a-propos`).
L'administration Django reste sur `/admin/`.

Les pièces « Histoire vérifiée » relatent des faits réels ; les pièces « Souvenir du futur » sont de la fiction.

## Lancer le site (Windows, PowerShell)

Depuis ce dossier (`app/website`) :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Puis ouvrir http://127.0.0.1:8000/. La commande `migrate` crée la base SQLite **et charge tout le contenu
du musée** (migration `museum/migrations/0002_seed_content.py`, données dans `museum/seed.py`).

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
│   ├── models.py                 salles, réussites, collections, expositions, visites, livre d'or
│   ├── views.py                  la vue unique de la page d'accueil
│   ├── seed.py                   contenu du musée (chargé par migration)
│   ├── templates/museum/
│   │   ├── base.html             en-tête, menu des sections, pied de page
│   │   ├── landing.html          la page unique, qui assemble les sections
│   │   ├── sections/             un gabarit par section (salles, frise, visites…)
│   │   └── includes/             fiche d'une réussite, cartes d'exposition
│   ├── static/museum/            une feuille de style, deux petits scripts, un favicon
│   └── tests.py
└── requirements.txt
```

## Choix techniques

- **Une seule page** : rendue côté serveur ; les fiches détaillées et les visites se déplient sur place
  (`<details>`), sans JavaScript. Le script ouvre automatiquement le bloc visé par une ancre et signale la section
  en cours dans le menu.
- **Sobriété** : aucune ressource externe (polices, CDN, traceurs), illustrations en emojis.
- **Sécurité** : Content-Security-Policy stricte (`default-src 'self'`, aucun script en ligne) grâce au support CSP
  natif de Django 6.1, protection CSRF, champ piège anti-robots sur le livre d'or, échappement de tous les contenus.
- **Production** : définir `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` et `DJANGO_ALLOWED_HOSTS`, puis
  `manage.py collectstatic`.
