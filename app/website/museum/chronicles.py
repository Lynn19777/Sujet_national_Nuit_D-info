"""
Chroniques des années de la Galerie du Temps, chargées par la migration 0004.

Années 2007-2025 : sujets, dates et chiffres repris tels quels des pages d'archives officielles
de la Nuit de l'Info (https://www.nuitdelinfo.com/archives/<année>) ; sujet 2025 tel qu'il figure
dans la fiche officielle du sujet ; 2026 d'après le sujet national 2026. Les « sites » sont les
« hubs participants » des archives. Le contexte ne cite que des faits largement documentés.

Années 2027-2046 : souvenirs du futur, c'est-à-dire de la fiction, cohérente avec les pièces exposées.
"""

NBSP = " "


def n(value):
    """1012 → « 1 012 » avec une espace insécable, comme on écrit les nombres en français."""
    return f"{value:,}".replace(",", NBSP)


HISTORY = [
    {
        "year": 2007,
        "night_icon": "🌙",
        "night_subject": "Le défi d'une nuit, un projet de folie, votre seul ennui : le lever du soleil",
        "night_dates": "du jeudi 6 décembre (16 h 37) au vendredi 7 décembre 2007 (8 h)",
        "participants": 202, "teams": 23, "sites": 9, "schools": None, "challenges": 7,
        "night_note": "La toute première Nuit de l'Info. Le principe est posé : développer une application web "
                      "en une seule nuit, du coucher au lever du soleil.",
        "context": "Le web devient participatif : on parle de « web 2.0 », Facebook est ouvert à tous depuis "
                   "septembre 2006 et le premier iPhone sort en juin 2007. C'est dans ce monde-là que naît "
                   "la Nuit de l'Info.",
        "outlook": f"Le pari : recommencer chaque année, avec un nouveau sujet et toujours plus d'équipes. "
                   f"Dix-huit ans plus tard, en 2025, ils seront {n(6177)} participants.",
    },
    {
        "year": 2008,
        "night_icon": "💬",
        "night_subject": "Nuit « sociable », communicante et innovante !",
        "night_dates": "du jeudi 4 décembre (16 h 54) au vendredi 5 décembre 2008 (8 h 32)",
        "participants": 231, "teams": 33, "sites": 8, "schools": None, "challenges": 9,
        "night_note": "Deuxième édition : 33 équipes se partagent 9 défis.",
        "context": "La crise financière éclate à l'automne. Côté technologie, l'App Store (juillet) puis le premier "
                   "téléphone Android (octobre) ouvrent l'ère des applications mobiles, et le Grand collisionneur "
                   "de hadrons démarre au CERN en septembre.",
        "outlook": "Les réseaux sociaux entrent dans le quotidien : ils reviendront dans les sujets de la Nuit "
                   "en 2009, en 2011 et en 2015.",
    },
    {
        "year": 2009,
        "night_icon": "♻️",
        "night_subject": "Développement durable, recyclage, réseaux sociaux & GreenIT : réseau social de "
                         "récupération et valorisation des déchets informatiques",
        "night_dates": "du jeudi 3 décembre (16 h 39) au vendredi 4 décembre 2009 (8 h 02)",
        "participants": 584, "teams": 79, "sites": None, "schools": None, "challenges": None,
        "night_note": f"La participation fait un bond : {n(584)} participants et 79 équipes, plus du double de 2008.",
        "context": "L'informatique découvre son empreinte écologique et le « Green IT » devient un mot d'ordre. "
                   "Quelques jours après la Nuit s'ouvre le sommet de Copenhague sur le climat (COP15).",
        "outlook": "La COP15 se terminera sans accord contraignant. Le développement durable reste au programme : "
                   "en 2010, la Nuit planchera sur le covoiturage.",
    },
    {
        "year": 2010,
        "night_icon": "🚗",
        "night_subject": "Développement durable : l'organisation du co-voiturage au sein d'une communauté universitaire",
        "night_dates": "du jeudi 2 décembre (16 h 40) au vendredi 3 décembre 2010 (8 h)",
        "participants": 1012, "teams": 115, "sites": 18, "schools": None, "challenges": 29,
        "night_note": f"Cap symbolique : pour la première fois, plus de mille participants ({n(1012)}). "
                      "La Nuit n'est jamais redescendue sous ce seuil depuis.",
        "context": "L'iPad, sorti en avril, popularise les tablettes, et Instagram apparaît en octobre. "
                   "Les smartphones commencent à changer la façon de se déplacer et de s'organiser.",
        "outlook": "Covoiturage et plateformes de partage vont se développer tout au long de la décennie.",
    },
    {
        "year": 2011,
        "night_icon": "🌐",
        "night_subject": "Réseau social, quand tu t'offres à nous !",
        "night_dates": "du jeudi 1er décembre (16 h 41) au vendredi 2 décembre 2011 (7 h 59)",
        "participants": 1361, "teams": 144, "sites": 22, "schools": None, "challenges": 30,
        "night_note": f"{n(1361)} participants répartis sur 22 sites, autour des réseaux sociaux.",
        "context": "Pendant le « Printemps arabe », les réseaux sociaux servent à s'informer et à se mobiliser. "
                   "Facebook dépasse les 800 millions d'utilisateurs.",
        "outlook": "Ce que l'on partage, et qui exploite nos données, va devenir une question centrale : "
                   "elle éclatera au grand jour en 2013.",
    },
    {
        "year": 2012,
        "night_icon": "🏰",
        "night_subject": "Promotion et valorisation du patrimoine culturel français",
        "night_dates": "du jeudi 6 décembre (16 h 33) au vendredi 7 décembre 2012 (8 h 11)",
        "participants": 2113, "teams": 203, "sites": 30, "schools": None, "challenges": 36,
        "night_note": f"Le cap des deux mille est franchi : {n(2113)} participants. "
                      "L'équipe « Insomniie », de Strasbourg, remporte le défi national.",
        "context": "Une année faste pour la science : outil CRISPR-Cas9 publié en juin, boson de Higgs annoncé "
                   "en juillet, rover Curiosity posé sur Mars en août. En février, le Raspberry Pi est lancé.",
        "outlook": "Des outils autrefois réservés aux grands laboratoires, l'édition du génome comme les "
                   "micro-ordinateurs, vont se diffuser dans les universités, les écoles et les fablabs.",
    },
    {
        "year": 2013,
        "night_icon": "🛒",
        "night_subject": "Y-Commerce, le commerce pour vous et par vous (Your Commerce)",
        "night_dates": "du jeudi 5 décembre (16 h 36) au vendredi 6 décembre 2013 (8 h 04)",
        "participants": 2853, "teams": 294, "sites": 32, "schools": 79, "challenges": 54,
        "night_note": f"{n(2853)} participants venus de 79 écoles, et 54 défis : le record de défis proposés "
                      "en une seule Nuit.",
        "context": "En juin, les révélations d'Edward Snowden sur la surveillance de masse font de la vie privée "
                   "en ligne un sujet mondial. Le commerce en ligne, lui, continue de grandir.",
        "outlook": "Chiffrer le web devient une priorité : le projet Let's Encrypt, annoncé en 2014, "
                   "ouvrira au public fin 2015.",
    },
    {
        "year": 2014,
        "night_icon": "⛑️",
        "night_subject": "La Nuit au service de l'Humanité",
        "night_dates": "du jeudi 4 décembre (16 h 36) au vendredi 5 décembre 2014 (8 h 04)",
        "participants": 2913, "teams": 337, "sites": 43, "schools": 90, "challenges": 44,
        "night_note": "Un sujet tourné vers l'humanitaire ; 44 défis proposés par 41 partenaires.",
        "context": "L'épidémie d'Ebola en Afrique de l'Ouest mobilise l'aide humanitaire internationale. "
                   "En novembre, le robot européen Philae se pose sur une comète.",
        "outlook": "Le numérique au service de l'urgence restera au cœur de la Nuit : les urgences en 2015, "
                   "l'aide aux réfugiés en 2016.",
    },
    {
        "year": 2015,
        "night_icon": "📢",
        "night_subject": "Urgences et réseaux sociaux",
        "night_dates": "du jeudi 3 décembre (16 h 40) au vendredi 4 décembre 2015 (8 h 01)",
        "participants": 2847, "teams": 366, "sites": 45, "schools": 100, "challenges": 32,
        "night_note": "366 équipes issues de 100 écoles. Comme chaque année, la Nuit s'achève au lever du soleil : "
                      "8 h 01 ce matin-là.",
        "context": "Après les attentats du 13 novembre à Paris, les réseaux sociaux ont servi à se signaler en "
                   "sécurité et à proposer un abri. La COP21 s'est ouverte au Bourget le 30 novembre.",
        "outlook": "L'Accord de Paris sera adopté le 12 décembre, une semaine après la Nuit. Et les détecteurs LIGO "
                   "ont déjà capté, sans que le public le sache, les premières ondes gravitationnelles.",
    },
    {
        "year": 2016,
        "night_icon": "🧭",
        "night_subject": "Venir en aide aux réfugiés",
        "night_partner": "Médecins Sans Frontières",
        "night_dates": "du jeudi 1er décembre (16 h 40) au vendredi 2 décembre 2016 (8 h)",
        "participants": 3064, "teams": 392, "sites": 44, "schools": 100, "challenges": 39,
        "night_note": f"Dixième édition : la barre des trois mille participants est franchie ({n(3064)}). "
                      "L'équipe « Erreur 404 » remporte le défi national.",
        "context": "Des centaines de milliers de personnes traversent la Méditerranée pour fuir les guerres. "
                   "En mars, le programme AlphaGo bat le champion Lee Sedol au jeu de go.",
        "outlook": "Les applications de traduction et d'accès aux droits pour les personnes déplacées vont se "
                   "multiplier ; l'intelligence artificielle, elle, s'apprête à entrer partout.",
    },
    {
        "year": 2017,
        "night_icon": "🚦",
        "night_subject": "En route pour la fête ! (la sécurité routière)",
        "night_dates": "du jeudi 7 décembre (16 h 38) au vendredi 8 décembre 2017 (8 h 06)",
        "participants": 3325, "teams": 462, "sites": 47, "schools": 109, "challenges": 51,
        "night_note": "462 équipes et 51 défis proposés par 51 partenaires. L'équipe « Error 418 » "
                      "remporte le défi national.",
        "context": "Les essais de véhicules autonomes se multiplient, et la sécurité routière reste un grand "
                   "enjeu de santé publique, surtout au retour des soirées.",
        "outlook": "Prévention, covoiturage, retour en sécurité : les applications de mobilité responsable "
                   "vont continuer de se développer.",
    },
    {
        "year": 2018,
        "night_icon": "🧗",
        "night_subject": "L'assistance numérique d'un explorateur en conditions extrêmes",
        "night_dates": "du jeudi 6 décembre (16 h 39) au vendredi 7 décembre 2018 (8 h 05)",
        "participants": 4023, "teams": 554, "sites": 56, "schools": 124, "challenges": 50,
        "night_note": f"Cap des quatre mille : {n(4023)} participants. L'équipe « Un clavier AZERTY en vaut 2 » "
                      "remporte le défi national.",
        "context": "Le RGPD entre en application dans l'Union européenne le 25 mai. Des chercheurs améliorent "
                   "par accident une enzyme capable de digérer le plastique PET.",
        "outlook": "Protéger les données personnelles devient un réflexe de conception pour toute une "
                   "génération de développeurs.",
    },
    {
        "year": 2019,
        "night_icon": "🎓",
        "night_subject": "Augmenter le pouvoir d'agir des étudiant·e·s en situation de précarité",
        "night_partner": "Communauté Université Grenoble Alpes",
        "night_dates": "du jeudi 5 décembre (16 h 39) au vendredi 6 décembre 2019 (8 h 03)",
        "participants": 4185, "teams": 582, "sites": 55, "schools": 107, "challenges": 52,
        "night_note": f"Record de l'époque : {n(4185)} participants. 259 équipes relèvent le défi de la nuit ; "
                      "« Dream Team 1 » (Université de Lyon) le remporte.",
        "context": "En avril, le monde découvre la première image d'un trou noir. La jeunesse se mobilise pour "
                   "le climat avec les grèves scolaires.",
        "outlook": "Personne ne le sait encore : quelques mois plus tard, une pandémie va bouleverser les études, "
                   "et les cours passeront à distance.",
    },
    {
        "year": 2020,
        "night_icon": "🏄",
        "night_subject": "Suivre l'activité des surfeurs et l'exposition à leur milieu",
        "night_partner": "Surfrider Foundation",
        "night_dates": "du jeudi 3 décembre (16 h 39) au vendredi 4 décembre 2020 (8 h 02)",
        "participants": 1308, "teams": 226, "sites": 33, "schools": 69, "challenges": 30,
        "night_note": f"En pleine crise sanitaire, la participation chute à {n(1308)} personnes, "
                      f"contre {n(4185)} l'année précédente. La Nuit a lieu malgré tout.",
        "context": "La pandémie de COVID-19 impose confinements et télétravail. Fin novembre, AlphaFold résout "
                   "le casse-tête de la forme des protéines ; le 2 décembre, un premier vaccin à ARN messager "
                   "est autorisé au Royaume-Uni.",
        "outlook": f"Les campagnes de vaccination démarrent quelques jours après la Nuit. L'édition suivante "
                   f"retrouvera {n(3637)} participants.",
    },
    {
        "year": 2021,
        "night_icon": "⚓",
        "night_subject": "L'informatique à l'aide de l'histoire des sauvetages en mer",
        "night_partner": "IUT du Littoral Côte d'Opale (Calais)",
        "night_dates": "du jeudi 2 décembre (16 h 40) au vendredi 3 décembre 2021 (8 h)",
        "participants": 3637, "teams": 525, "sites": 56, "schools": 114, "challenges": 40,
        "night_note": f"La Nuit se relève : {n(3637)} participants. 418 équipes relèvent le défi de la nuit ; "
                      "« Connect'ique » (IUT Robert Schuman) le remporte.",
        "context": "En avril, l'hélicoptère Ingenuity réussit le premier vol motorisé sur Mars. Le télescope "
                   "spatial James-Webb est prêt à partir.",
        "outlook": "James-Webb décollera le 25 décembre et livrera ses premières images en juillet 2022. "
                   "Un an après la Nuit, une IA conversationnelle grand public sera lancée.",
    },
    {
        "year": 2022,
        "night_icon": "🎲",
        "night_subject": "SexInfo, la prévention par le jeu",
        "night_partner": "Sida Info Service",
        "night_dates": "du jeudi 1er décembre (16 h 35) au vendredi 2 décembre 2022 (8 h)",
        "participants": 4615, "teams": 694, "sites": 62, "schools": 130, "challenges": 52,
        "night_note": "La Nuit commence le 1er décembre, Journée mondiale de lutte contre le sida. "
                      "518 équipes relèvent le défi de la nuit ; « L'équipe de choc » (Montpellier) le remporte.",
        "context": "ChatGPT est lancé le 30 novembre, la veille de la Nuit. En septembre, la sonde DART a dévié "
                   "la trajectoire d'un astéroïde.",
        "outlook": "Trois jours après la Nuit, la fusion nucléaire atteint l'ignition. Les IA génératives, elles, "
                   "vont s'inviter dans tous les métiers du numérique.",
    },
    {
        "year": 2023,
        "night_icon": "🌡️",
        "night_subject": "Faire face au changement climatique : le vrai du faux",
        "night_partner": "Réseau Action Climat",
        "night_dates": "du jeudi 7 décembre (16 h 38) au vendredi 8 décembre 2023 (8 h 06)",
        "participants": 5213, "teams": 744, "sites": 62, "schools": 141, "challenges": 47,
        "night_note": f"La Nuit dépasse les cinq mille participants ({n(5213)}). L'équipe « Ratiscrum V3 » "
                      "remporte le défi national.",
        "context": "2023 s'annonce comme l'année la plus chaude jamais mesurée, et la COP28 se tient à Dubaï "
                   "pendant la Nuit. Sur les réseaux, la désinformation climatique circule vite.",
        "outlook": "2024 battra à son tour le record de chaleur : démêler le vrai du faux sur le climat reste "
                   "un enjeu majeur.",
    },
    {
        "year": 2024,
        "night_icon": "🌊",
        "night_subject": "Et si l'océan était un corps humain ?",
        "night_dates": "du jeudi 5 décembre (16 h 39) au vendredi 6 décembre 2024 (8 h 04)",
        "participants": 6027, "teams": 904, "sites": 72, "schools": 160, "challenges": 44,
        "night_note": f"Plus de six mille participants pour la première fois ({n(6027)}). 753 équipes relèvent "
                      "le défi de la nuit ; « Keskonfoula » (Montpellier) le remporte.",
        "context": "Paris accueille les Jeux olympiques et paralympiques. Les prix Nobel saluent l'intelligence "
                   "artificielle : physique pour les réseaux de neurones, chimie pour la conception et la "
                   "prédiction de la structure des protéines.",
        "outlook": "La conférence des Nations unies sur l'océan doit se tenir à Nice en juin 2025.",
    },
    {
        "year": 2025,
        "night_icon": "🏘️",
        "night_subject": "Le Village Numérique Résistant : comment les établissements scolaires peuvent tenir "
                         "tête aux Big Tech ?",
        "night_partner": "le collectif enseignant NIRD et le Bureau de la Nuit de l'Info 2025",
        "night_dates": "du jeudi 4 décembre (16 h 34) au vendredi 5 décembre 2025 (8 h 04)",
        "participants": 6177, "teams": 903, "sites": 79, "schools": 175, "challenges": 42,
        "night_note": f"Nouveau record : {n(6177)} participants, 79 sites et 175 écoles. L'équipe « Siraj » "
                      "(Institut Supérieur du Numérique) remporte le défi de la nuit.",
        "context": "La fin du support de Windows 10, en octobre, pousse à remplacer des millions d'ordinateurs "
                   "encore fonctionnels. La souveraineté numérique devient un sujet politique en Europe.",
        "outlook": "La vingtième édition est annoncée pour décembre 2026, avec trois sujets au choix au lieu d'un.",
    },
    {
        "year": 2026,
        "night_icon": "🏛️",
        "night_subject": "Créer votre musée des réussites de l'Humanité (le nouveau sujet, parmi trois)",
        "night_dates": "du jeudi 3 décembre (16 h 39) au vendredi 4 décembre 2026 (8 h 01)",
        "participants": None, "teams": None, "sites": None, "schools": None, "challenges": None,
        "night_note": "Vingtième édition, « année spéciale, sujets spéciaux » : deux anciens sujets et un nouveau. "
                      "Ce musée est né cette nuit-là.",
        "context": "Vingt ans de défis informatiques, de sujets climatiques et sociaux, de créativité et de "
                   "nuits blanches. Pour fêter ça, la Nuit propose trois sujets au lieu d'un.",
        "outlook": "La suite est dans ce musée : un prompt tapé au hasard, un voyage jusqu'en 2046, et des "
                   "souvenirs du futur à exposer avant 8 h 01.",
    },
]

# Souvenirs du futur : fiction, cohérente avec les pièces de chaque année.
FUTURE = [
    (2027, "On bricole des objets plus simples et plus robustes, pensés pour durer, même les parapluies.",
     "Une loi qui rende enfin tous les appareils réparables."),
    (2028, "Les tiroirs débordent de téléphones en panne ; les ateliers de réparation se multiplient dans "
           "les quartiers.", "Construire sans réchauffer la planète, en commençant par le béton."),
    (2029, "Le bâtiment, gros émetteur de CO₂, cherche sa révolution.",
     "Une intelligence artificielle qui consomme beaucoup moins."),
    (2030, "Les centres de données consomment trop ; un collectif parie sur la sobriété. Au lavoir, "
           "les chaussettes s'égarent toujours.", "Rendre chaque échange accessible, y compris en langue des signes."),
    (2031, "L'accessibilité devient une exigence : on conçoit avec les personnes concernées, pas seulement "
           "pour elles.", "Un vaccin qui protège de toutes les grippes."),
    (2032, "Chaque hiver, la grippe sature encore les hôpitaux.",
     "Des batteries sans métaux rares pour stocker l'énergie du soleil."),
    (2033, "Le solaire produit beaucoup, mais seulement le jour : il faut stocker. Et les tartines brûlent toujours.",
     "Nettoyer l'orbite terrestre encombrée de débris."),
    (2034, "Des millions de débris menacent les satellites dont dépendent la météo et les communications.",
     "De l'eau potable accessible sans électricité."),
    (2035, "Sur les côtes, l'eau douce manque.", "Sauver les récifs coralliens."),
    (2036, "Les coraux blanchissent sous l'effet de la chaleur.",
     "Réconcilier les élèves avec l'orthographe."),
    (2037, "Les dictées font toujours trembler les élèves.", "Faire disparaître les listes d'attente pour une greffe."),
    (2038, "Des milliers de patients attendent un organe compatible.", "Des matins sans retard."),
    (2039, "Les cours de 8 h restent une épreuve.", "Des réseaux qui tiennent même quand tout est coupé."),
    (2040, "Tempêtes et inondations coupent parfois toutes les communications.",
     "Un premier village partagé sur la Lune."),
    (2041, "Plusieurs pays visent le pôle Sud lunaire : coopérer ou se disputer ?",
     "Sauver les savoir-faire qui disparaissent."),
    (2043, "Des gestes d'artisans se perdent faute d'être transmis.", "Rafraîchir les villes."),
    (2044, "Les canicules rendent les villes étouffantes.", "Se passer des engrais chimiques."),
    (2045, "Les sols s'appauvrissent et les engrais coûtent cher.",
     "Que quelqu'un raconte tout cela avant que les souvenirs ne s'effacent."),
    (2046, "Quarante ans après 2006, malgré des évènements parfois terribles, l'Humanité a trouvé un moyen "
           "de vivre et de se développer intelligemment.",
     "Retour en 2026 : ces souvenirs s'effaceront à 8 h 01. À vous de construire cet avenir."),
]


def load(apps):
    YearChronicle = apps.get_model("museum", "YearChronicle")
    for data in HISTORY:
        YearChronicle.objects.create(**{"night_partner": "", **data})
    for year, context, outlook in FUTURE:
        YearChronicle.objects.create(year=year, context=context, outlook=outlook)


def unload(apps):
    apps.get_model("museum", "YearChronicle").objects.all().delete()
