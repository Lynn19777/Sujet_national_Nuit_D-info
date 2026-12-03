"""
Contenu initial du musée, chargé par la migration 0002.

Les pièces « histoire » relatent des faits réels (2006–2026).
Les pièces « futur » sont des souvenirs du futur rapportés de 2046 : de la fiction assumée.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")

ROOMS = [
    {
        "slug": "cosmos",
        "name": "Salle Cosmos",
        "icon": "🔭",
        "theme": "cosmos",
        "tagline": "Regarder plus loin que jamais",
        "description": (
            "Des comètes aux trous noirs, l'Humanité a appris à écouter, photographier "
            "et même bousculer l'Univers. Cette salle rassemble les exploits qui ont "
            "repoussé notre horizon."
        ),
    },
    {
        "slug": "vivant",
        "name": "Salle du Vivant",
        "icon": "🧬",
        "theme": "vivant",
        "tagline": "Comprendre, soigner, réparer",
        "description": (
            "Ciseaux génétiques, vaccins conçus en quelques semaines, protéines dévoilées "
            "par l'intelligence artificielle : quarante ans de découvertes qui ont changé "
            "notre façon de prendre soin du vivant."
        ),
    },
    {
        "slug": "planete",
        "name": "Salle Planète",
        "icon": "🌍",
        "theme": "planete",
        "tagline": "Réparer notre maison commune",
        "description": (
            "Climat, énergie, eau, déchets : les solutions diplomatiques, scientifiques "
            "ou bricolées au fond d'un garage qui ont permis à l'Humanité de tenir bon."
        ),
    },
    {
        "slug": "numerique",
        "name": "Salle Numérique",
        "icon": "💻",
        "theme": "numerique",
        "tagline": "Des machines au service des humains",
        "description": (
            "Ordinateurs à quelques euros, web chiffré pour toutes et tous, intelligences "
            "artificielles enfin sobres : le numérique devenu bien commun."
        ),
    },
    {
        "slug": "vivre-ensemble",
        "name": "Salle Vivre ensemble",
        "icon": "🤝",
        "theme": "ensemble",
        "tagline": "Les inventions qui rapprochent",
        "description": (
            "Une réussite n'est pas toujours une machine. Ici : traduire, réparer, "
            "partager le savoir… et passer des nuits blanches à coder entre étudiants."
        ),
    },
    {
        "slug": "cabinet-des-curiosites",
        "name": "Cabinet des curiosités",
        "icon": "🗝️",
        "theme": "curiosites",
        "tagline": "Improbable, génial ou franchement inutile",
        "description": (
            "Les trouvailles les plus étonnantes de 2006 à 2046, nées d'un concours "
            "d'inventeurs, d'un fond de frigo ou d'un prompt tapé au hasard."
        ),
    },
]

# Champs : slug, année, titre, salle, origine, nature, icône, qui, où, résumé,
# description, impact, à la une.
EXHIBITS = [
    # ---------- Histoire vérifiée (2006–2026) ----------
    {
        "slug": "premiere-nuit-de-l-info",
        "year": 2007,
        "title": "La première Nuit de l'Info",
        "room": "vivre-ensemble",
        "origin": "collectif",
        "memory": "histoire",
        "icon": "🌙",
        "who": "Des étudiantes, des étudiants, leurs enseignants et des entreprises partenaires",
        "place": "Partout en France",
        "summary": (
            "Une nuit, un sujet, des équipes d'étudiants : un défi national qui allait "
            "traverser vingt éditions."
        ),
        "description": (
            "Le principe est simple et un peu fou : du coucher au lever du soleil, des "
            "équipes relèvent un défi informatique dévoilé au début de la nuit. "
            "Enseignants et partenaires les accompagnent jusqu'au petit matin."
        ),
        "impact": (
            "Vingt éditions plus tard, des milliers de « Nuitudiants » ont appris à coder "
            "vite, à travailler en équipe et à défendre une idée en une seule nuit."
        ),
        "featured": True,
    },
    {
        "slug": "boson-de-higgs",
        "year": 2012,
        "title": "La découverte du boson de Higgs",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "⚛️",
        "who": "Les collaborations ATLAS et CMS au CERN",
        "place": "Genève, frontière franco-suisse",
        "summary": (
            "La dernière pièce manquante du modèle standard, traquée dans un anneau "
            "de 27 kilomètres."
        ),
        "description": (
            "Le 4 juillet 2012, le CERN annonce l'observation d'une nouvelle particule "
            "compatible avec le boson de Higgs, prédit près de cinquante ans plus tôt. "
            "Il a fallu le Grand collisionneur de hadrons (LHC) et des milliers de "
            "chercheuses et chercheurs pour le débusquer."
        ),
        "impact": (
            "Elle confirme comment les particules acquièrent leur masse et prouve qu'une "
            "collaboration de plus de cent pays peut bâtir l'instrument scientifique le "
            "plus complexe jamais construit."
        ),
        "featured": False,
    },
    {
        "slug": "crispr-cas9",
        "year": 2012,
        "title": "Les ciseaux génétiques CRISPR-Cas9",
        "room": "vivant",
        "origin": "savant",
        "memory": "histoire",
        "icon": "✂️",
        "who": "Emmanuelle Charpentier et Jennifer Doudna",
        "place": "Umeå (Suède) et Berkeley (États-Unis)",
        "summary": (
            "Un outil emprunté aux bactéries qui permet de modifier l'ADN avec une "
            "précision inédite."
        ),
        "description": (
            "En étudiant la manière dont les bactéries se défendent contre les virus, "
            "Emmanuelle Charpentier et Jennifer Doudna montrent en 2012 que le système "
            "CRISPR-Cas9 peut être programmé pour couper l'ADN à un endroit choisi."
        ),
        "impact": (
            "La technique a transformé la recherche biologique et ouvert la voie à de "
            "nouveaux traitements. Elle a valu aux deux chercheuses le prix Nobel de "
            "chimie 2020."
        ),
        "featured": True,
    },
    {
        "slug": "raspberry-pi",
        "year": 2012,
        "title": "Le Raspberry Pi",
        "room": "numerique",
        "origin": "collectif",
        "memory": "histoire",
        "icon": "🍓",
        "who": "La fondation Raspberry Pi",
        "place": "Cambridge (Royaume-Uni)",
        "summary": (
            "Un ordinateur complet de la taille d'une carte de crédit, pensé pour que "
            "chacun puisse apprendre à programmer."
        ),
        "description": (
            "Lancé en février 2012, ce petit ordinateur vendu à prix modique devait "
            "redonner aux élèves le goût de bidouiller. Il a vite conquis les écoles, "
            "les fablabs et les inventeurs du dimanche."
        ),
        "impact": (
            "Stations météo, robots, consoles de jeu, serveurs maison : des millions de "
            "projets sont nés sur cette petite carte."
        ),
        "featured": False,
    },
    {
        "slug": "philae-sur-une-comete",
        "year": 2014,
        "title": "Philae se pose sur une comète",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "☄️",
        "who": "L'Agence spatiale européenne (ESA) et ses partenaires, mission Rosetta",
        "place": "Comète 67P/Tchourioumov-Guérassimenko",
        "summary": (
            "Après dix ans de voyage, un petit robot européen se pose pour la première "
            "fois sur le noyau d'une comète."
        ),
        "description": (
            "Le 12 novembre 2014, l'atterrisseur Philae se détache de la sonde Rosetta. "
            "Ses harpons ne se déclenchent pas : il rebondit deux fois avant de s'immobiliser "
            "à l'ombre d'une falaise. Il a pourtant le temps de transmettre ses mesures."
        ),
        "impact": (
            "Rosetta et Philae ont révélé la composition d'une comète, vestige des débuts "
            "du système solaire. Et ont rappelé qu'en exploration, la chance compte aussi."
        ),
        "featured": True,
    },
    {
        "slug": "accord-de-paris",
        "year": 2015,
        "title": "L'Accord de Paris sur le climat",
        "room": "planete",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🕊️",
        "who": "Les délégations de près de 200 pays réunies à la COP21",
        "place": "Le Bourget, Paris",
        "summary": (
            "Pour la première fois, presque tous les pays du monde s'engagent ensemble à "
            "limiter le réchauffement climatique."
        ),
        "description": (
            "Le 12 décembre 2015, à l'issue de la COP21, l'accord est adopté : contenir "
            "le réchauffement nettement en dessous de 2 °C et poursuivre les efforts pour "
            "le limiter à 1,5 °C."
        ),
        "impact": (
            "Il a fixé un cap commun et un rendez-vous régulier pour relever les ambitions "
            "de chaque pays."
        ),
        "featured": False,
    },
    {
        "slug": "ondes-gravitationnelles",
        "year": 2015,
        "title": "L'écoute des ondes gravitationnelles",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🌊",
        "who": "Les collaborations LIGO et Virgo",
        "place": "États-Unis et Italie",
        "summary": (
            "Cent ans après la prédiction d'Einstein, on capte enfin le frémissement de "
            "l'espace-temps."
        ),
        "description": (
            "Le 14 septembre 2015, les détecteurs LIGO enregistrent un signal venu de la "
            "fusion de deux trous noirs, à plus d'un milliard d'années-lumière. L'annonce "
            "est faite en février 2016."
        ),
        "impact": (
            "Une nouvelle façon d'observer l'Univers est née : on ne fait plus que le "
            "regarder, on l'écoute. Prix Nobel de physique 2017."
        ),
        "featured": False,
    },
    {
        "slug": "lets-encrypt",
        "year": 2015,
        "title": "Let's Encrypt : le web chiffré pour toutes et tous",
        "room": "numerique",
        "origin": "collectif",
        "memory": "histoire",
        "icon": "🔒",
        "who": "Internet Security Research Group (ISRG), organisation à but non lucratif",
        "place": "En ligne",
        "summary": (
            "Des certificats HTTPS gratuits et automatiques, pour que chaque site puisse "
            "protéger ses visiteurs."
        ),
        "description": (
            "Ouverte au public fin 2015, cette autorité de certification distribue "
            "gratuitement les certificats nécessaires au cadenas du navigateur, sans "
            "démarches compliquées."
        ),
        "impact": (
            "Le chiffrement, longtemps réservé aux grands sites, est devenu la norme sur "
            "le web."
        ),
        "featured": False,
    },
    {
        "slug": "enzyme-mangeuse-de-plastique",
        "year": 2018,
        "title": "L'enzyme mangeuse de plastique",
        "room": "planete",
        "origin": "hasard",
        "memory": "histoire",
        "icon": "🦠",
        "who": "Des équipes japonaises, britanniques et américaines",
        "place": "Japon, Royaume-Uni et États-Unis",
        "summary": (
            "Une bactérie trouvée dans un centre de recyclage digère le plastique PET, et "
            "un accident de laboratoire la rend plus efficace."
        ),
        "description": (
            "En 2016, des chercheurs japonais décrivent une bactérie capable de se nourrir "
            "de PET. En 2018, en étudiant la structure de son enzyme, une équipe "
            "britanno-américaine la modifie… et la rend involontairement plus performante."
        ),
        "impact": (
            "Ce hasard heureux a relancé la recherche sur le recyclage biologique des "
            "plastiques."
        ),
        "featured": True,
    },
    {
        "slug": "premiere-image-trou-noir",
        "year": 2019,
        "title": "La première image d'un trou noir",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🕳️",
        "who": "La collaboration Event Horizon Telescope",
        "place": "Radiotélescopes du monde entier",
        "summary": (
            "Des radiotélescopes répartis sur toute la planète combinés en un télescope "
            "virtuel grand comme la Terre."
        ),
        "description": (
            "Le 10 avril 2019, le monde découvre l'ombre du trou noir supermassif de la "
            "galaxie M87, entourée d'un anneau de lumière. Une image reconstituée à partir "
            "d'une montagne de données."
        ),
        "impact": (
            "Ce qui n'était qu'une prédiction théorique est devenu une image que chacun "
            "peut regarder."
        ),
        "featured": False,
    },
    {
        "slug": "vaccins-arn-messager",
        "year": 2020,
        "title": "Les vaccins à ARN messager",
        "room": "vivant",
        "origin": "savant",
        "memory": "histoire",
        "icon": "💉",
        "who": "Katalin Karikó, Drew Weissman et de nombreuses équipes",
        "place": "Monde entier",
        "summary": (
            "Des recherches longtemps jugées sans avenir permettent de concevoir un vaccin "
            "en un temps record."
        ),
        "description": (
            "Pendant des décennies, Katalin Karikó a persévéré sur l'ARN messager malgré "
            "le scepticisme. Ses travaux avec Drew Weissman ont rendu possibles les "
            "vaccins autorisés fin 2020 contre le COVID-19."
        ),
        "impact": (
            "Une nouvelle famille de vaccins et de traitements est née. Prix Nobel de "
            "physiologie ou médecine 2023."
        ),
        "featured": False,
    },
    {
        "slug": "alphafold",
        "year": 2020,
        "title": "AlphaFold dévoile la forme des protéines",
        "room": "vivant",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🧩",
        "who": "Demis Hassabis, John Jumper et l'équipe de DeepMind",
        "place": "Londres (Royaume-Uni)",
        "summary": (
            "Une intelligence artificielle prédit la forme 3D des protéines, un casse-tête "
            "vieux de cinquante ans."
        ),
        "description": (
            "Fin 2020, lors de la compétition CASP14, AlphaFold prédit la structure des "
            "protéines avec une précision proche de l'expérience. Ses prédictions ont "
            "ensuite été partagées librement avec les chercheurs."
        ),
        "impact": (
            "Des laboratoires du monde entier gagnent des années de travail. Prix Nobel de "
            "chimie 2024, partagé avec David Baker."
        ),
        "featured": False,
    },
    {
        "slug": "ingenuity-vole-sur-mars",
        "year": 2021,
        "title": "Ingenuity vole sur Mars",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🚁",
        "who": "Le Jet Propulsion Laboratory de la NASA",
        "place": "Cratère Jezero, Mars",
        "summary": (
            "Un hélicoptère de 1,8 kg réalise le premier vol motorisé et contrôlé sur une "
            "autre planète."
        ),
        "description": (
            "Le 19 avril 2021, Ingenuity s'élève de quelques mètres dans l'atmosphère "
            "très ténue de Mars. Prévu pour cinq vols, il en réalisera 72."
        ),
        "impact": (
            "Il a prouvé qu'on pouvait explorer d'autres mondes par les airs, ouvrant la "
            "voie à de futurs drones planétaires."
        ),
        "featured": True,
    },
    {
        "slug": "ignition-fusion",
        "year": 2022,
        "title": "L'ignition de la fusion nucléaire",
        "room": "planete",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "☀️",
        "who": "Le National Ignition Facility, Lawrence Livermore National Laboratory",
        "place": "Californie (États-Unis)",
        "summary": (
            "Pour la première fois, une réaction de fusion produit plus d'énergie que "
            "celle apportée au combustible par les lasers."
        ),
        "description": (
            "Le 5 décembre 2022, 192 lasers compriment une minuscule capsule d'hydrogène. "
            "La réaction libère environ 3,15 mégajoules pour 2,05 mégajoules reçus."
        ),
        "impact": (
            "Un jalon symbolique vers l'énergie des étoiles, même si le chemin vers une "
            "centrale reste long."
        ),
        "featured": False,
    },
    {
        "slug": "dart-devie-un-asteroide",
        "year": 2022,
        "title": "DART dévie un astéroïde",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "histoire",
        "icon": "🎯",
        "who": "La NASA et le laboratoire de physique appliquée Johns Hopkins",
        "place": "Système Didymos–Dimorphos",
        "summary": (
            "Une sonde percute volontairement un astéroïde pour tester la défense "
            "planétaire."
        ),
        "description": (
            "Le 26 septembre 2022, la sonde DART s'écrase sur Dimorphos, petite lune "
            "d'astéroïde. Son orbite est raccourcie d'environ 32 minutes."
        ),
        "impact": (
            "Première démonstration que l'Humanité peut modifier la trajectoire d'un "
            "objet céleste."
        ),
        "featured": False,
    },
    {
        "slug": "le-prompt-temporel",
        "year": 2026,
        "title": "Le prompt qui ouvrit une faille temporelle",
        "room": "cabinet-des-curiosites",
        "origin": "hasard",
        "memory": "futur",
        "icon": "🌀",
        "who": "Une équipe de Nuitudiants, quelques minutes avant la 20e édition",
        "place": "Une salle de TP, quelque part en France",
        "summary": (
            "En tapant n'importe quoi dans une obscure IA, des étudiants se retrouvent "
            "projetés vingt ans dans le futur."
        ),
        "description": (
            "Le 3 décembre 2026, peu avant 16 h 39, un prompt saisi au hasard ouvre une "
            "fenêtre sur 2046. Le voyage est bref, mais nos voyageurs rapportent des "
            "souvenirs de toutes les réussites exposées dans ce musée."
        ),
        "impact": (
            "Sans ce hasard, ce musée n'existerait pas. Problème : les souvenirs du futur "
            "s'effacent au lever du jour."
        ),
        "featured": True,
    },
    # ---------- Souvenirs du futur (2027–2046) ----------
    {
        "slug": "parapluie-a-rideau-d-air",
        "year": 2027,
        "title": "Le parapluie à rideau d'air",
        "room": "cabinet-des-curiosites",
        "origin": "lepine",
        "memory": "futur",
        "icon": "☂️",
        "who": "Une inventrice primée au concours Lépine",
        "place": "Paris",
        "summary": "Plus de toile qui se retourne : un manche souffle un dôme d'air qui dévie la pluie.",
        "description": (
            "Un petit ventilateur silencieux dans le manche crée un rideau d'air circulaire. "
            "Il ne protège pas d'une tempête, mais il ne se retourne jamais."
        ),
        "impact": "Les poubelles de France ne débordent plus de parapluies cassés les jours de vent.",
        "featured": False,
    },
    {
        "slug": "droit-a-la-reparation",
        "year": 2028,
        "title": "Le droit à la réparation universel",
        "room": "vivre-ensemble",
        "origin": "collectif",
        "memory": "futur",
        "icon": "🔧",
        "who": "Les Repair Cafés et des associations de consommateurs",
        "place": "Europe, puis le monde",
        "summary": (
            "Chaque appareil électronique doit rester réparable quinze ans, plans et "
            "pièces en libre accès."
        ),
        "description": (
            "Après des années de mobilisation, une loi impose des appareils démontables, "
            "des pièces détachées disponibles et des notices publiques."
        ),
        "impact": (
            "Les montagnes de déchets électroniques fondent et les métiers de la "
            "réparation reviennent dans chaque quartier."
        ),
        "featured": False,
    },
    {
        "slug": "beton-qui-respire",
        "year": 2029,
        "title": "Le béton qui respire",
        "room": "planete",
        "origin": "equipe",
        "memory": "futur",
        "icon": "🧱",
        "who": "Une équipe d'ingénieures en matériaux et de maçons",
        "place": "Lyon",
        "summary": "Un béton qui absorbe du CO₂ en durcissant, au lieu d'en émettre.",
        "description": (
            "En remplaçant une partie du ciment par des minéraux qui fixent le carbone de "
            "l'air, ce béton capture davantage de CO₂ qu'il n'en faut pour le fabriquer."
        ),
        "impact": "Chaque nouveau bâtiment devient un petit puits de carbone.",
        "featured": False,
    },
    {
        "slug": "chaussettes-qui-se-retrouvent",
        "year": 2030,
        "title": "Les chaussettes qui se retrouvent",
        "room": "cabinet-des-curiosites",
        "origin": "lepine",
        "memory": "futur",
        "icon": "🧦",
        "who": "Un retraité inventif, médaille d'or du concours Lépine",
        "place": "Nantes",
        "summary": "Des micro-aimants tissés qui réunissent les paires à la sortie du lave-linge.",
        "description": (
            "Chaque paire porte une signature magnétique unique. À la sortie de la machine, "
            "les chaussettes se rapprochent toutes seules de leur jumelle."
        ),
        "impact": "Le grand mystère de la chaussette orpheline est enfin résolu.",
        "featured": False,
    },
    {
        "slug": "ia-sobre",
        "year": 2030,
        "title": "L'IA sobre",
        "room": "numerique",
        "origin": "collectif",
        "memory": "futur",
        "icon": "🌱",
        "who": "Un collectif open source de chercheuses, d'étudiants et de bénévoles",
        "place": "Partout, en ligne",
        "summary": (
            "Un assistant aussi utile que les grands modèles, qui tourne sur un vieux "
            "téléphone avec l'énergie d'une ampoule."
        ),
        "description": (
            "En misant sur des modèles plus petits, spécialisés et partagés librement, le "
            "collectif montre que l'intelligence artificielle n'a pas besoin de centres de "
            "données géants pour rendre service."
        ),
        "impact": "L'IA devient un outil local, frugal et accessible même sans connexion.",
        "featured": False,
    },
    {
        "slug": "traducteur-langue-des-signes",
        "year": 2031,
        "title": "Le traducteur de langue des signes de poche",
        "room": "vivre-ensemble",
        "origin": "equipe",
        "memory": "futur",
        "icon": "🤟",
        "who": "Une équipe réunissant personnes sourdes, interprètes et informaticiens",
        "place": "Toulouse",
        "summary": (
            "Une application qui traduit en temps réel la langue des signes en voix et "
            "en texte, et inversement."
        ),
        "description": (
            "Conçue avec et par la communauté sourde, elle reconnaît les signes, "
            "l'expression du visage et le contexte, puis répond avec un avatar signant."
        ),
        "impact": (
            "Guichets, cabinets médicaux et salles de classe deviennent enfin accessibles "
            "sans attendre un interprète."
        ),
        "featured": True,
    },
    {
        "slug": "vaccin-universel-grippe",
        "year": 2032,
        "title": "Le vaccin universel contre la grippe",
        "room": "vivant",
        "origin": "savant",
        "memory": "futur",
        "icon": "🛡️",
        "who": "Une immunologiste obstinée et son laboratoire",
        "place": "Institut de recherche, Marseille",
        "summary": "Une seule injection protège contre toutes les souches de grippe pendant dix ans.",
        "description": (
            "Plutôt que de viser les parties du virus qui changent chaque hiver, le vaccin "
            "cible une région qui ne varie presque jamais."
        ),
        "impact": "Fini la course annuelle au vaccin : les grandes épidémies de grippe s'éteignent.",
        "featured": False,
    },
    {
        "slug": "grille-pain-qui-ne-brule-jamais",
        "year": 2033,
        "title": "Le grille-pain qui ne brûle jamais",
        "room": "cabinet-des-curiosites",
        "origin": "lepine",
        "memory": "futur",
        "icon": "🍞",
        "who": "Deux lycéennes lauréates du concours Lépine",
        "place": "Lille",
        "summary": "Un capteur d'odeur arrête la cuisson à l'instant précis où la tartine est dorée.",
        "description": (
            "Un nez électronique analyse les arômes de la tartine et coupe la chaleur "
            "avant le moindre noircissement."
        ),
        "impact": "Les détecteurs de fumée des cuisines peuvent enfin se reposer le matin.",
        "featured": False,
    },
    {
        "slug": "sel-qui-stocke-le-soleil",
        "year": 2033,
        "title": "Le sel qui stocke le soleil",
        "room": "planete",
        "origin": "equipe",
        "memory": "futur",
        "icon": "🧂",
        "who": "Une coopérative d'énergie citoyenne et un laboratoire universitaire",
        "place": "Montpellier",
        "summary": "Des batteries au sodium, abondant et bon marché, pour garder l'énergie du jour la nuit.",
        "description": (
            "Sans métaux rares, ces batteries utilisent le sodium du sel ordinaire. "
            "Installées dans chaque quartier, elles lissent la production solaire."
        ),
        "impact": "L'électricité renouvelable devient disponible jour et nuit, partout.",
        "featured": False,
    },
    {
        "slug": "grand-menage-orbital",
        "year": 2034,
        "title": "Le grand ménage orbital",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "futur",
        "icon": "🛰️",
        "who": "Une coalition d'agences spatiales et de jeunes entreprises",
        "place": "Orbite basse terrestre",
        "summary": "Des remorqueurs spatiaux capturent les débris qui menaçaient les satellites.",
        "description": (
            "Filets, harpons et bras robotiques ramènent les vieux satellites et les "
            "morceaux de fusées vers l'atmosphère, où ils se consument."
        ),
        "impact": "L'orbite terrestre redevient un bien commun praticable pour les générations futures.",
        "featured": False,
    },
    {
        "slug": "desalinisation-solaire-passive",
        "year": 2035,
        "title": "La désalinisation solaire passive",
        "room": "planete",
        "origin": "lepine",
        "memory": "futur",
        "icon": "💧",
        "who": "Un inventeur autodidacte, grand prix du concours Lépine",
        "place": "Marseille",
        "summary": "Un panneau-éponge qui transforme l'eau de mer en eau potable, sans électricité.",
        "description": (
            "Posé sur l'eau, le panneau chauffe au soleil, évapore l'eau de mer et "
            "condense de l'eau douce, tandis que le sel est rejeté au fil de la journée."
        ),
        "impact": (
            "Des villages côtiers du monde entier accèdent à l'eau potable avec un objet "
            "qui ne coûte presque rien."
        ),
        "featured": True,
    },
    {
        "slug": "recifs-imprimes",
        "year": 2036,
        "title": "Les récifs imprimés",
        "room": "planete",
        "origin": "collectif",
        "memory": "futur",
        "icon": "🐠",
        "who": "Des plongeurs bénévoles, des biologistes marins et des makers",
        "place": "Océan Indien et Méditerranée",
        "summary": "Des structures imprimées en 3D sur lesquelles les coraux repoussent dix fois plus vite.",
        "description": (
            "Imprimées en argile et en matériaux naturels, ces structures imitent les "
            "récifs et accueillent de jeunes coraux élevés en nurserie."
        ),
        "impact": "Des kilomètres de récifs renaissent, et les poissons avec eux.",
        "featured": False,
    },
    {
        "slug": "stylo-qui-corrige",
        "year": 2037,
        "title": "Le stylo qui corrige l'orthographe",
        "room": "cabinet-des-curiosites",
        "origin": "lepine",
        "memory": "futur",
        "icon": "🖊️",
        "who": "Une institutrice et son neveu, prix spécial du concours Lépine",
        "place": "Strasbourg",
        "summary": "Il vibre doucement quand on s'apprête à écrire une faute d'accord.",
        "description": (
            "Le stylo reconnaît les lettres tracées et vibre à l'approche d'une faute, "
            "sans jamais la corriger à la place de l'élève."
        ),
        "impact": "Les dictées deviennent un jeu, et l'accord du participe passé n'effraie plus personne.",
        "featured": False,
    },
    {
        "slug": "organes-imprimes",
        "year": 2038,
        "title": "Les organes imprimés à la demande",
        "room": "vivant",
        "origin": "savant",
        "memory": "futur",
        "icon": "🫀",
        "who": "Un chirurgien rêveur et une équipe de bio-ingénieurs",
        "place": "Hôpital universitaire, Bordeaux",
        "summary": "Des reins et des foies bio-imprimés à partir des cellules du patient lui-même.",
        "description": (
            "Une bio-imprimante dépose couche après couche les cellules du patient. "
            "L'organe obtenu n'est pas rejeté par son organisme."
        ),
        "impact": "Les listes d'attente pour une greffe disparaissent peu à peu.",
        "featured": False,
    },
    {
        "slug": "reveil-qui-negocie",
        "year": 2039,
        "title": "Le réveil qui négocie",
        "room": "cabinet-des-curiosites",
        "origin": "lepine",
        "memory": "futur",
        "icon": "⏰",
        "who": "Un étudiant chronique en retard, lauréat du concours Lépine",
        "place": "Rennes",
        "summary": "Il accorde cinq minutes de plus… seulement si votre agenda le permet.",
        "description": (
            "Le réveil consulte l'agenda, la météo et le trafic, puis négocie de vive voix "
            "le nombre de minutes de sommeil encore possibles."
        ),
        "impact": "Les retards aux cours de 8 h chutent de façon spectaculaire.",
        "featured": False,
    },
    {
        "slug": "reseau-citoyen-resilient",
        "year": 2040,
        "title": "Le réseau citoyen résilient",
        "room": "numerique",
        "origin": "collectif",
        "memory": "futur",
        "icon": "📡",
        "who": "Des associations de quartier et des radioamateurs",
        "place": "Villes et villages du monde entier",
        "summary": (
            "Un réseau maillé, géré par les habitants, qui continue de fonctionner quand "
            "tout le reste est coupé."
        ),
        "description": (
            "Chaque toit accueille une petite antenne qui relaie les messages de proche en "
            "proche. Lors des catastrophes, les secours et les familles restent en contact."
        ),
        "impact": "La communication d'urgence ne dépend plus d'une seule infrastructure fragile.",
        "featured": False,
    },
    {
        "slug": "village-lunaire-international",
        "year": 2041,
        "title": "Le premier village lunaire international",
        "room": "cosmos",
        "origin": "equipe",
        "memory": "futur",
        "icon": "🌕",
        "who": "Des astronautes et des scientifiques d'une trentaine de pays",
        "place": "Pôle Sud lunaire",
        "summary": "Une base permanente partagée, construite avec la poussière de la Lune.",
        "description": (
            "Des robots impriment les abris avec le régolithe lunaire. Les équipes de "
            "toutes nationalités s'y relaient pour la science."
        ),
        "impact": "La Lune devient un laboratoire commun plutôt qu'un territoire à conquérir.",
        "featured": False,
    },
    {
        "slug": "bibliotheque-des-savoir-faire",
        "year": 2043,
        "title": "La Bibliothèque universelle des savoir-faire",
        "room": "vivre-ensemble",
        "origin": "collectif",
        "memory": "futur",
        "icon": "📚",
        "who": "Des millions d'anciens, d'artisans et d'enfants qui les filment",
        "place": "Partout, dans toutes les langues",
        "summary": "Recettes, gestes d'artisans, techniques de réparation : tout le savoir-faire humain, en libre accès.",
        "description": (
            "Grands-parents et artisans transmettent leurs gestes devant la caméra de leurs "
            "petits-enfants. Tout est sous-titré, signé et traduit."
        ),
        "impact": "Aucun savoir-faire ne disparaît plus avec la dernière personne qui le maîtrisait.",
        "featured": False,
    },
    {
        "slug": "foret-des-mille-villes",
        "year": 2044,
        "title": "La forêt des mille villes",
        "room": "planete",
        "origin": "collectif",
        "memory": "futur",
        "icon": "🌳",
        "who": "Des habitants, des écoles et des mairies de mille villes",
        "place": "Mille villes sur cinq continents",
        "summary": "Des micro-forêts plantées dans chaque cour d'école et chaque parking oublié.",
        "description": (
            "Une plantation dense d'essences locales sur quelques mètres carrés crée en "
            "quelques années un îlot de fraîcheur et de biodiversité."
        ),
        "impact": "Les villes gagnent plusieurs degrés de fraîcheur pendant les canicules.",
        "featured": False,
    },
    {
        "slug": "le-yaourt-oublie",
        "year": 2045,
        "title": "Le yaourt oublié",
        "room": "vivant",
        "origin": "hasard",
        "memory": "futur",
        "icon": "🥛",
        "who": "Un stagiaire distrait et le réfrigérateur de son laboratoire",
        "place": "Clermont-Ferrand",
        "summary": "Un yaourt oublié trois mois au fond d'un frigo révèle une bactérie qui nourrit les sols.",
        "description": (
            "En nettoyant le réfrigérateur du labo, on découvre dans un vieux yaourt une "
            "bactérie capable de fixer l'azote de l'air au profit de toutes les cultures."
        ),
        "impact": "Les engrais chimiques deviennent inutiles. Le stagiaire est embauché.",
        "featured": False,
    },
    {
        "slug": "musee-des-reussites",
        "year": 2046,
        "title": "Le Musée des réussites de l'Humanité",
        "room": "vivre-ensemble",
        "origin": "collectif",
        "memory": "futur",
        "icon": "🏛️",
        "who": "Une équipe de Nuitudiants, une nuit de décembre 2026",
        "place": "Ici même",
        "summary": "Le musée que vous visitez, imaginé en une nuit pour que les souvenirs du futur ne s'effacent pas.",
        "description": (
            "De retour de 2046, une équipe a tout consigné avant l'aube : les inventions, "
            "les découvertes, les hasards et les aventures humaines qui méritaient d'être "
            "exposés."
        ),
        "impact": "À vous de jouer : chaque visiteur peut contribuer à construire cet avenir.",
        "featured": False,
    },
]

COLLECTIONS = [
    {
        "slug": "cabinet-des-hasards-heureux",
        "name": "Le cabinet des hasards heureux",
        "icon": "🍀",
        "description": (
            "Une bactérie dans un centre de recyclage, un rebond sur une comète, un prompt "
            "tapé au hasard, un yaourt oublié : la preuve que la chance sourit aux esprits "
            "curieux."
        ),
        "exhibits": [
            "enzyme-mangeuse-de-plastique",
            "philae-sur-une-comete",
            "le-prompt-temporel",
            "le-yaourt-oublie",
        ],
    },
    {
        "slug": "trouvailles-du-concours-lepine",
        "name": "Les trouvailles du concours Lépine du futur",
        "icon": "🏅",
        "description": (
            "Le célèbre concours d'inventeurs a continué de récompenser les idées les plus "
            "ingénieuses… et les plus inattendues. Sélection 2027–2039."
        ),
        "exhibits": [
            "parapluie-a-rideau-d-air",
            "chaussettes-qui-se-retrouvent",
            "grille-pain-qui-ne-brule-jamais",
            "desalinisation-solaire-passive",
            "stylo-qui-corrige",
            "reveil-qui-negocie",
        ],
    },
    {
        "slug": "petits-objets-grands-effets",
        "name": "Petits objets, grands effets",
        "icon": "🔍",
        "description": (
            "Une carte de crédit qui calcule, un hélicoptère de 1,8 kg, une enzyme "
            "invisible : la taille ne fait pas la grandeur."
        ),
        "exhibits": [
            "raspberry-pi",
            "ingenuity-vole-sur-mars",
            "enzyme-mangeuse-de-plastique",
            "crispr-cas9",
            "traducteur-langue-des-signes",
        ],
    },
]

EXHIBITIONS = [
    {
        "slug": "quarante-ans-d-ingeniosite",
        "title": "Quarante ans d'ingéniosité (2006–2046)",
        "kind": "permanente",
        "summary": "Le grand parcours chronologique du musée, de la première Nuit de l'Info au musée lui-même.",
        "description": (
            "Une sélection des réussites qui ont le plus marqué ces quarante années, "
            "présentées dans l'ordre du temps pour mesurer le chemin parcouru."
        ),
        "starts_at": None,
        "ends_at": None,
        "exhibits": [
            "premiere-nuit-de-l-info",
            "crispr-cas9",
            "philae-sur-une-comete",
            "accord-de-paris",
            "vaccins-arn-messager",
            "ignition-fusion",
            "traducteur-langue-des-signes",
            "desalinisation-solaire-passive",
            "bibliotheque-des-savoir-faire",
            "musee-des-reussites",
        ],
    },
    {
        "slug": "le-futur-a-besoin-de-tout-le-monde",
        "title": "Le futur a besoin de tout le monde",
        "kind": "permanente",
        "summary": "Les réussites qui ont rendu le monde plus accessible, plus solidaire et plus ouvert.",
        "description": (
            "Un avenir réussi est un avenir où personne n'est laissé de côté. Cette "
            "exposition rassemble les inventions pensées pour et avec toutes et tous."
        ),
        "starts_at": None,
        "ends_at": None,
        "exhibits": [
            "premiere-nuit-de-l-info",
            "lets-encrypt",
            "droit-a-la-reparation",
            "traducteur-langue-des-signes",
            "reseau-citoyen-resilient",
            "bibliotheque-des-savoir-faire",
        ],
    },
    {
        "slug": "la-nuit-des-20-ans",
        "title": "La Nuit des 20 ans",
        "kind": "ephemere",
        "summary": "Une exposition qui ne dure qu'une nuit, comme vos souvenirs du futur.",
        "description": (
            "Du 3 décembre 2026 à 16 h 39 au 4 décembre à 8 h 01, le musée célèbre la 20e "
            "édition de la Nuit de l'Info et le voyage temporel qui a tout déclenché."
        ),
        "starts_at": datetime(2026, 12, 3, 16, 39, tzinfo=PARIS),
        "ends_at": datetime(2026, 12, 4, 8, 1, tzinfo=PARIS),
        "exhibits": [
            "premiere-nuit-de-l-info",
            "le-prompt-temporel",
            "musee-des-reussites",
        ],
    },
    {
        "slug": "retrospective-annees-2010",
        "title": "Rétrospective : les années 2010",
        "kind": "ephemere",
        "summary": "Une décennie de premières : particules, comètes, ondes et trous noirs.",
        "description": (
            "Un retour sur la décennie où l'on a découvert le boson de Higgs, écouté les "
            "ondes gravitationnelles et photographié un trou noir."
        ),
        "starts_at": datetime(2026, 9, 1, 10, 0, tzinfo=PARIS),
        "ends_at": datetime(2026, 11, 30, 18, 0, tzinfo=PARIS),
        "exhibits": [
            "boson-de-higgs",
            "crispr-cas9",
            "raspberry-pi",
            "philae-sur-une-comete",
            "ondes-gravitationnelles",
            "premiere-image-trou-noir",
        ],
    },
    {
        "slug": "2046-l-annee-d-apres",
        "title": "2046, l'année d'après",
        "kind": "ephemere",
        "summary": "Une plongée dans les souvenirs du futur… si vous vous en souvenez encore.",
        "description": (
            "Une exposition entièrement consacrée aux réussites de 2027 à 2046, pour ne "
            "pas laisser ces souvenirs s'effacer tout à fait."
        ),
        "starts_at": datetime(2027, 1, 15, 10, 0, tzinfo=PARIS),
        "ends_at": datetime(2027, 6, 30, 18, 0, tzinfo=PARIS),
        "exhibits": [
            "beton-qui-respire",
            "ia-sobre",
            "vaccin-universel-grippe",
            "grand-menage-orbital",
            "recifs-imprimes",
            "village-lunaire-international",
            "foret-des-mille-villes",
        ],
    },
]

TOURS = [
    {
        "slug": "le-grand-voyage",
        "title": "Le grand voyage 2006–2046",
        "audience": "Tout public",
        "duration_minutes": 20,
        "summary": "Dix étapes pour traverser quarante ans de réussites, du passé vérifié au futur entrevu.",
        "intro": (
            "Bonjour, je suis Mémo, votre guide temporel. J'ai accompagné les Nuitudiants "
            "en 2046 et je me souviens de tout… enfin, presque. Dépêchons-nous avant que "
            "mes souvenirs ne s'effacent !"
        ),
        "outro": (
            "Notre voyage s'achève. Vous l'avez vu : les grandes réussites naissent de "
            "savants obstinés, de collectifs passionnés et parfois d'un heureux hasard. "
            "La prochaine pièce du musée, c'est peut-être vous qui l'inventerez."
        ),
        "stops": [
            ("premiere-nuit-de-l-info", "Tout commence par une nuit blanche. En 2007, des étudiants découvrent qu'on peut inventer beaucoup en très peu de temps, à condition de le faire ensemble."),
            ("crispr-cas9", "Regardez ces ciseaux : ils coupent l'ADN. Deux chercheuses les ont trouvés en observant comment les bactéries se défendent. Comme quoi, les plus petits êtres ont beaucoup à nous apprendre."),
            ("philae-sur-une-comete", "Dix ans de voyage, deux rebonds, un atterrissage dans l'ombre… et pourtant, mission accomplie. Retenez la leçon de Philae : on peut réussir même quand rien ne se passe comme prévu."),
            ("accord-de-paris", "Ici, pas de machine : un texte signé par presque tous les pays. Parfois, la plus grande invention, c'est de se mettre d'accord."),
            ("vaccins-arn-messager", "Katalin Karikó a travaillé des décennies sur une idée que peu de gens croyaient utile. Quand le monde en a eu besoin, elle était prête."),
            ("ignition-fusion", "Pendant une fraction de seconde, on a allumé une petite étoile sur Terre. Le chemin vers l'énergie de la fusion est long, mais la première marche est franchie."),
            ("le-prompt-temporel", "Et voici le moment où tout bascule : un prompt tapé au hasard, un voyage de vingt ans dans le futur. Attention, à partir d'ici, ce sont des souvenirs du futur !"),
            ("traducteur-langue-des-signes", "En 2031, la langue des signes se traduit en temps réel. Cette invention a été conçue avec les personnes sourdes, pas seulement pour elles. C'est ce qui l'a rendue si juste."),
            ("desalinisation-solaire-passive", "Un panneau, du soleil, de l'eau de mer : et voilà de l'eau potable. Son inventeur l'a présentée au concours Lépine. Les meilleures idées sont souvent les plus simples."),
            ("musee-des-reussites", "Dernière étape : ce musée lui-même, imaginé en une nuit. Merci de l'avoir visité. Je sens mes souvenirs s'effacer… à vous de les faire vivre !"),
        ],
    },
    {
        "slug": "les-petits-genies",
        "title": "Les petits génies",
        "audience": "Enfants de 8 à 12 ans",
        "duration_minutes": 10,
        "summary": "Une visite courte et rigolote : robots, hélicoptères martiens et chaussettes magiques.",
        "intro": (
            "Salut ! Moi c'est Mémo, un robot qui vient de 2046. Je vais te montrer cinq "
            "inventions incroyables. Prêt ? C'est parti !"
        ),
        "outro": (
            "Bravo, tu as terminé la visite ! Toi aussi, tu peux inventer quelque chose. "
            "Il suffit d'une idée, d'un peu de curiosité… et de ne pas avoir peur de rater."
        ),
        "stops": [
            ("raspberry-pi", "Tu vois cette carte toute petite ? C'est un vrai ordinateur ! Des enfants comme toi s'en servent pour fabriquer des robots et des jeux vidéo."),
            ("ingenuity-vole-sur-mars", "Cet hélicoptère pèse à peu près comme un gros melon. Il a volé sur Mars ! Il devait voler cinq fois, il a volé soixante-douze fois. Quel champion !"),
            ("chaussettes-qui-se-retrouvent", "Tu perds toujours une chaussette ? En 2030, quelqu'un a inventé des chaussettes avec de minuscules aimants qui retrouvent leur jumelle toutes seules !"),
            ("recifs-imprimes", "Sous la mer, les coraux sont la maison des poissons. Des plongeurs ont imprimé des récifs pour les aider à repousser. Les poissons sont revenus !"),
            ("le-yaourt-oublie", "Un stagiaire a oublié son yaourt au fond du frigo pendant trois mois. Beurk ? Non : dedans, il y avait une bactérie qui aide les plantes à pousser !"),
        ],
    },
    {
        "slug": "vive-les-accidents",
        "title": "Vive les accidents !",
        "audience": "Curieuses et curieux de tous âges",
        "duration_minutes": 8,
        "summary": "Quatre réussites nées d'un hasard, d'une erreur ou d'un oubli.",
        "intro": (
            "On dit souvent qu'il ne faut pas se tromper. Pourtant, certaines des plus "
            "belles découvertes viennent d'une erreur. Suivez Mémo, le guide qui oublie "
            "parfois des choses lui aussi."
        ),
        "outro": (
            "Le hasard ne fait pas tout : il faut encore quelqu'un pour le remarquer. "
            "Restez curieux, même face à vos erreurs !"
        ),
        "stops": [
            ("philae-sur-une-comete", "Les harpons de Philae ne se sont pas déclenchés. Le robot a rebondi deux fois. Les ingénieurs ont dû improviser… et ont quand même récupéré de précieuses données."),
            ("enzyme-mangeuse-de-plastique", "Des chercheurs voulaient seulement comprendre comment fonctionne une enzyme. En la modifiant, ils l'ont rendue meilleure par accident !"),
            ("le-prompt-temporel", "Taper n'importe quoi dans une IA n'est pas une méthode recommandée… sauf quand cela vous envoie en 2046."),
            ("le-yaourt-oublie", "La leçon du yaourt oublié : avant de jeter quelque chose d'étrange, regardez-le de plus près."),
        ],
    },
]


def load(apps):
    """Crée tout le contenu du musée. `apps` est le registre fourni par la migration."""
    Room = apps.get_model("museum", "Room")
    Exhibit = apps.get_model("museum", "Exhibit")
    Collection = apps.get_model("museum", "Collection")
    Exhibition = apps.get_model("museum", "Exhibition")
    GuidedTour = apps.get_model("museum", "GuidedTour")
    TourStop = apps.get_model("museum", "TourStop")

    rooms = {}
    for order, data in enumerate(ROOMS, start=1):
        rooms[data["slug"]] = Room.objects.create(order=order, **data)

    exhibits = {}
    for data in EXHIBITS:
        data = dict(data)
        room = rooms[data.pop("room")]
        featured = data.pop("featured")
        exhibits[data["slug"]] = Exhibit.objects.create(room=room, is_featured=featured, **data)

    for order, data in enumerate(COLLECTIONS, start=1):
        data = dict(data)
        slugs = data.pop("exhibits")
        collection = Collection.objects.create(order=order, **data)
        collection.exhibits.set([exhibits[slug] for slug in slugs])

    for order, data in enumerate(EXHIBITIONS, start=1):
        data = dict(data)
        slugs = data.pop("exhibits")
        exhibition = Exhibition.objects.create(order=order, **data)
        exhibition.exhibits.set([exhibits[slug] for slug in slugs])

    for order, data in enumerate(TOURS, start=1):
        data = dict(data)
        stops = data.pop("stops")
        tour = GuidedTour.objects.create(order=order, **data)
        for position, (slug, narration) in enumerate(stops, start=1):
            TourStop.objects.create(
                tour=tour, exhibit=exhibits[slug], position=position, narration=narration
            )


def unload(apps):
    for name in ["TourStop", "GuidedTour", "Exhibition", "Collection", "Exhibit", "Room"]:
        apps.get_model("museum", name).objects.all().delete()
