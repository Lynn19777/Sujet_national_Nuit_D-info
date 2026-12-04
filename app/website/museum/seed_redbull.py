"""
Contenu des salles du Musée des Ailes : les exploits Red Bull de 2006 à 2046.
Chargé par la migration 0006, qui remplace l'ancien contenu des salles.

Pièces « histoire » (2006-2026) : faits largement documentés ; chiffres 2025 tirés de la fiche
du défi « Prends tes ailes ! » de la Nuit de l'Info 2026.
Pièces « futur » (2027-2046) : souvenirs du futur rapportés de 2046, de la fiction assumée,
cohérente avec la Galerie des Ailes (museum/redbull.py).
"""

DEFI = "https://www.nuitdelinfo.com/defis/01a22c65-1a7a-7ec5-af15-6634b2c866b0"

ROOMS = [
    {
        "slug": "formule-1", "name": "Salle de la Formule 1", "icon": "🏎️", "theme": "numerique",
        "tagline": "Vingt ans de titres et de records",
        "description": "Deux écuries, des pilotes formés dès l'adolescence et des voitures parmi les plus "
                       "rapides de l'histoire : de la première victoire à Monza aux huit titres de champion du monde.",
    },
    {
        "slug": "ciel", "name": "Salle du Ciel", "icon": "🪂", "theme": "cosmos",
        "tagline": "Voler plus haut, plus vite",
        "description": "Courses d'avions entre des pylônes, saut depuis le bord de l'espace, traversée des Alpes "
                       "en parapente : les exploits qui ont pris la devise « donne des ailes » au pied de la lettre.",
    },
    {
        "slug": "football", "name": "Salle du Football", "icon": "⚽", "theme": "ensemble",
        "tagline": "Des clubs bâtis pour gagner",
        "description": "New York, Salzbourg, Leipzig : des clubs repris ou fondés de zéro, devenus des places "
                       "fortes de leur championnat et des écoles de jeunes talents.",
    },
    {
        "slug": "extreme", "name": "Salle des Sports extrêmes", "icon": "🚵", "theme": "planete",
        "tagline": "Repousser les limites du corps",
        "description": "Falaises, pentes de glace et crêtes du désert : les compétitions où les athlètes "
                       "inventent des figures que personne n'avait osé tenter.",
    },
    {
        "slug": "aventure", "name": "Salle de l'Aventure Red Bull", "icon": "🪽", "theme": "curiosites",
        "tagline": "D'une canette à 178 pays",
        "description": "Lancé en Autriche le 1er avril 1987, Red Bull a créé une catégorie entière, celle des "
                       "boissons énergisantes. Cette salle raconte l'entreprise, ses chiffres, et le défi lancé "
                       "aux développeurs de la Nuit de l'Info 2026.",
    },
    {
        "slug": "futur", "name": "Salle des Exploits du futur", "icon": "🔮", "theme": "vivant",
        "tagline": "Rapportés de 2046",
        "description": "Ce que nous avons vu en 2046, avant que les souvenirs ne s'effacent : des exploits "
                       "imaginés pour inspirer, pas des faits établis.",
    },
]


def x(slug, year, title, room, origin, icon, who, place, summary, description, impact, featured=False):
    memory = "futur" if year > 2026 else "histoire"
    return {
        "slug": slug, "year": year, "title": title, "room": room, "origin": origin, "memory": memory,
        "icon": icon, "who": who, "place": place, "summary": summary, "description": description,
        "impact": impact, "featured": featured,
    }


EXHIBITS = [
    # ---------------------------------------------------------------- Formule 1
    x("toro-rosso", 2006, "Naissance de la Scuderia Toro Rosso", "formule-1", "equipe", "🏎️",
      "Red Bull", "Faenza, Italie",
      "Red Bull rachète l'écurie Minardi et aligne une seconde équipe de Formule 1.",
      "L'ancienne Minardi devient Toro Rosso en 2006. À côté de Red Bull Racing, elle sert à former les jeunes "
      "pilotes du programme de la marque.",
      "Vettel, Ricciardo, Verstappen ou Gasly y feront leurs débuts avant de gagner des Grands Prix."),
    x("vettel-monza-2008", 2008, "Vettel gagne sous la pluie de Monza", "formule-1", "pilote", "🌧️",
      "Sebastian Vettel, Scuderia Toro Rosso", "Monza, Italie",
      "À 21 ans, Vettel offre à Red Bull sa toute première victoire en Formule 1.",
      "Le 14 septembre 2008, parti en pole position sous la pluie, Vettel remporte le Grand Prix d'Italie avec "
      "la petite équipe Toro Rosso. Il devient le plus jeune vainqueur de l'époque.",
      "Promu chez Red Bull Racing, il y gagnera quatre titres mondiaux.", True),
    x("premiere-victoire-rbr", 2009, "Premier doublé de Red Bull Racing", "formule-1", "equipe", "🏁",
      "Sebastian Vettel et Mark Webber", "Shanghai, Chine",
      "Au Grand Prix de Chine, Red Bull Racing signe sa première victoire, et un doublé.",
      "Le 19 avril 2009, avec une voiture conçue pour la nouvelle réglementation, Vettel gagne devant son "
      "coéquipier Mark Webber.",
      "L'équipe finit deuxième du championnat : le titre est en vue."),
    x("titres-2010-2013", 2010, "Quatre titres de suite", "formule-1", "pilote", "🏆",
      "Sebastian Vettel, Red Bull Racing", "Abou Dhabi, puis le monde entier",
      "De 2010 à 2013, Red Bull Racing gagne quatre titres pilotes et quatre titres constructeurs d'affilée.",
      "En 2010, Vettel devient à 23 ans le plus jeune champion du monde de l'histoire. Suivent un record de "
      "15 pole positions en 2011 et neuf victoires de suite en 2013.",
      "Une équipe fondée en 2005 s'installe parmi les plus titrées de la discipline."),
    x("verstappen-debut", 2015, "Un pilote de 17 ans en Formule 1", "formule-1", "pilote", "🧒",
      "Max Verstappen, Scuderia Toro Rosso", "Melbourne, Australie",
      "Verstappen devient le plus jeune pilote de l'histoire de la Formule 1.",
      "Au Grand Prix d'Australie 2015, il prend le départ à 17 ans, avant même d'avoir l'âge du permis de conduire.",
      "Les règles changent ensuite : il faut désormais avoir 18 ans pour piloter en F1."),
    x("verstappen-barcelone", 2016, "Victoire dès la première course", "formule-1", "pilote", "🥇",
      "Max Verstappen, Red Bull Racing", "Barcelone, Espagne",
      "Pour sa première course chez Red Bull Racing, Verstappen gagne à 18 ans.",
      "Le 15 mai 2016, au Grand Prix d'Espagne, il devient le plus jeune vainqueur de l'histoire de la discipline.",
      "Le record de précocité tient toujours."),
    x("honda-autriche", 2019, "Le pari Honda gagne en Autriche", "formule-1", "ingenieurs", "🔧",
      "Red Bull Racing et Honda", "Red Bull Ring, Spielberg, Autriche",
      "Première victoire du moteur Honda de l'ère hybride, sur le circuit de Red Bull.",
      "Annoncé en 2018, le partenariat avec Honda paie dès le 30 juin 2019 : Verstappen remonte le peloton et gagne "
      "à domicile pour Red Bull.",
      "Le duo moteur-châssis mènera aux titres des années suivantes."),
    x("gasly-monza", 2020, "La surprise AlphaTauri à Monza", "formule-1", "equipe", "🎉",
      "Pierre Gasly, Scuderia AlphaTauri", "Monza, Italie",
      "Douze ans après Vettel, la seconde équipe de Red Bull regagne à Monza.",
      "Le 6 septembre 2020, l'ex-Toro Rosso renommée AlphaTauri remporte le Grand Prix d'Italie avec le pilote "
      "français Pierre Gasly.",
      "La preuve que le programme des jeunes pilotes forme des vainqueurs."),
    x("verstappen-champion", 2021, "Le premier titre de Verstappen", "formule-1", "pilote", "👑",
      "Max Verstappen, Red Bull Racing", "Abou Dhabi",
      "Après un duel d'une saison entière, Verstappen devient champion du monde.",
      "Le titre se joue au dernier tour de la dernière course, le 12 décembre 2021.",
      "Le début de quatre titres consécutifs, de 2021 à 2024."),
    x("rb19", 2023, "La RB19, 21 victoires sur 22", "formule-1", "ingenieurs", "🚀",
      "Red Bull Racing", "Milton Keynes, Royaume-Uni",
      "La voiture de 2023 gagne 21 des 22 Grands Prix de la saison.",
      "Verstappen remporte 19 courses, un record sur une saison, et son coéquipier Sergio Pérez deux. Une domination "
      "rarement vue en Formule 1.",
      "Une référence pour les ingénieurs : une voiture rapide sur tous les types de circuits.", True),
    x("powertrains", 2026, "Un moteur maison avec Ford", "formule-1", "ingenieurs", "⚙️",
      "Red Bull Ford Powertrains", "Milton Keynes, Royaume-Uni",
      "Pour la réglementation 2026, Red Bull court avec son propre moteur.",
      "Red Bull a monté sa propre division moteur, en partenariat avec Ford, pour les nouveaux groupes "
      "propulseurs de 2026.",
      "Pour la première fois, l'équipe conçoit à la fois son châssis et son moteur."),
    # ---------------------------------------------------------------- Ciel
    x("stratos", 2012, "Red Bull Stratos", "ciel", "athlete", "🪂",
      "Felix Baumgartner et l'équipe Red Bull Stratos", "Roswell, Nouveau-Mexique",
      "Un saut depuis environ 39 km d'altitude, et le mur du son franchi en chute libre.",
      "Le 14 octobre 2012, Felix Baumgartner monte sous un ballon d'hélium jusqu'au bord de l'espace, puis saute. "
      "Il atteint 1 357 km/h, plus vite que le son, sans aucun véhicule. Des millions de personnes suivent le saut en direct.",
      "Les données recueillies servent à améliorer les combinaisons et les procédures d'évacuation à très haute altitude.",
      True),
    x("air-race-retour", 2014, "Le retour de la Red Bull Air Race", "ciel", "athlete", "🛩️",
      "Les pilotes de la Red Bull Air Race", "Partout dans le monde",
      "Après trois ans d'arrêt, la course d'avions la plus rapide reprend.",
      "Les pilotes slaloment entre des pylônes gonflables, à quelques mètres du sol ou de l'eau, contre le chronomètre. "
      "La série durera jusqu'en 2019.",
      "Un spectacle qui a fait découvrir le pilotage de précision à un large public."),
    x("x-alps-maurer", 2023, "Huit victoires de suite à la X-Alps", "ciel", "athlete", "🏔️",
      "Christian « Chrigel » Maurer", "L'arc alpin",
      "Le Suisse remporte la Red Bull X-Alps pour la huitième fois consécutive.",
      "Dans cette course, on traverse les Alpes uniquement à pied ou en parapente, sur plus de 1 000 km. Maurer la "
      "gagne à chaque édition de 2009 à 2023.",
      "Une domination unique dans l'une des épreuves d'endurance les plus dures du monde."),
    # ---------------------------------------------------------------- Football
    x("new-york-red-bulls", 2006, "Les New York Red Bulls", "football", "club", "🗽",
      "Red Bull", "New York et New Jersey, États-Unis",
      "Red Bull rachète les MetroStars, qui deviennent les New York Red Bulls.",
      "En mars 2006, le club de Major League Soccer change de nom et de couleurs. En 2010, il inaugure son propre "
      "stade, la Red Bull Arena, à Harrison.",
      "En 2013, le club remporte son premier trophée majeur, le Supporters' Shield de la meilleure équipe de la saison."),
    x("salzbourg-champion", 2007, "Salzbourg champion d'Autriche", "football", "club", "🏆",
      "FC Red Bull Salzbourg", "Salzbourg, Autriche",
      "Un an après son rachat, le club remporte le championnat d'Autriche 2006-2007.",
      "Premier titre sous les couleurs de Red Bull, le début d'une longue série de championnats nationaux.",
      "Le club devient un tremplin pour de jeunes joueurs, avant les plus grands championnats européens."),
    x("leipzig-fondation", 2009, "Fondation du RB Leipzig", "football", "club", "⚽",
      "RB Leipzig", "Leipzig, Allemagne",
      "Un club créé de zéro, qui part de la cinquième division allemande.",
      "Fondé en 2009, le club monte division après division jusqu'à la Bundesliga, atteinte en 2016. Dès sa première "
      "saison au plus haut niveau, il finit deuxième.",
      "Leipzig ira jusqu'en demi-finale de la Ligue des champions en 2020."),
    x("leipzig-coupe", 2022, "Leipzig soulève la Coupe d'Allemagne", "football", "club", "🏆",
      "RB Leipzig", "Berlin, Allemagne",
      "Le RB Leipzig remporte son premier grand trophée.",
      "Treize ans après sa fondation, le club gagne la Coupe d'Allemagne en 2022, puis la conserve en 2023.",
      "Le club s'installe durablement parmi les grands d'Allemagne."),
    # ---------------------------------------------------------------- Sports extrêmes
    x("rampage", 2008, "Le retour de Red Bull Rampage", "extreme", "athlete", "🚵",
      "Les pilotes de VTT freeride", "Virgin, Utah, États-Unis",
      "La compétition de VTT freeride la plus spectaculaire du monde reprend après trois ans d'absence.",
      "Sur des crêtes de grès quasi verticales, les pilotes creusent leurs lignes à la pelle puis enchaînent sauts et "
      "figures devant les juges.",
      "Rampage fait naître des figures qui deviendront des classiques du VTT."),
    x("cliff-diving", 2009, "La Red Bull Cliff Diving World Series", "extreme", "athlete", "🤿",
      "Les plongeuses et plongeurs de haut vol", "Falaises du monde entier",
      "Un circuit mondial de plongeon depuis des falaises, à 27 mètres pour les hommes.",
      "Lancée en 2009, la série emmène les athlètes sur des falaises, des ponts et des plateformes au-dessus de la mer.",
      "Le plongeon de haut vol entre aux championnats du monde de natation en 2013."),
    x("crashed-ice", 2010, "Un championnat du monde sur la glace", "extreme", "athlete", "⛸️",
      "Les patineurs de Red Bull Crashed Ice", "Villes du monde entier",
      "La descente en patins sur un tremplin de glace devient un championnat du monde.",
      "Quatre patineurs s'élancent à la fois sur une piste de glace pleine de bosses et de virages, au milieu d'une ville.",
      "Un nouveau sport, l'ice cross downhill, est né de ces courses."),
    # ---------------------------------------------------------------- Aventure Red Bull
    x("media-house", 2007, "Red Bull Media House", "aventure", "marque", "🎬",
      "Red Bull", "Salzbourg, Autriche",
      "Red Bull crée sa propre maison de production pour raconter ses exploits.",
      "Films, magazines et diffusions en direct : la marque filme elle-même les compétitions qu'elle organise.",
      "Ses équipes filmeront notamment le saut Stratos en 2012."),
    x("canettes-2025", 2025, "13,969 milliards de canettes", "aventure", "marque", "📈",
      "Red Bull", "178 pays",
      "Les chiffres de Red Bull en 2025, présentés aux Nuitudiants dans la fiche du défi.",
      "13,969 milliards de canettes vendues dans le monde en 2025, 178 pays, 21 924 collaborateurs à la fin de "
      "l'année, et plus de 900 athlètes et équipes soutenus.",
      "Une boisson lancée en 1987 dans un seul pays est devenue une marque mondiale.", True),
    x("defi-prends-tes-ailes", 2026, "Le défi « Prends tes ailes ! »", "aventure", "marque", "💻",
      "Red Bull et le hub ISTY Mantes, pour la Nuit de l'Info 2026", "En ligne, partout en France",
      "Red Bull met les développeurs au défi de créer des sites plus légers.",
      "Red Bull lance aux développeurs de la Nuit de l'Info 2026 un défi sur la légèreté du code. Ce musée le relève.",
      "Du code plus léger, des pages plus rapides, et moins de matériel à renouveler."),
    # ---------------------------------------------------------------- Futur (fiction)
    x("canette-boucle", 2027, "La canette qui revient", "futur", "marque", "♻️",
      "Les usines de 2027", "Partout",
      "Chaque canette vide redevient une canette pleine en moins de soixante jours.",
      "Souvenir de 2046 : la consigne devient universelle et l'aluminium circule en boucle fermée.",
      "L'aluminium devient la matière la plus recyclée de la planète."),
    x("stratos-2", 2028, "Stratos II, depuis 50 km", "futur", "athlete", "🎈",
      "Une athlète de l'équipe Stratos II", "Au-dessus du désert",
      "Seize ans après Baumgartner, un saut depuis le bord de la mésosphère.",
      "Le ballon est gonflé à l'hydrogène vert ; la combinaison est fabriquée sur mesure en impression 3D.",
      "Les combinaisons servent de modèle aux tenues d'évacuation des stations spatiales."),
    x("air-race-solaire", 2030, "L'Air Race solaire", "futur", "athlete", "☀️",
      "Les pilotes de 2030", "Au-dessus d'un lac",
      "Les avions de course reviennent, sans une goutte de kérosène.",
      "Des monoplaces électriques couverts de cellules solaires slaloment entre les pylônes.",
      "Les avions-taxis électriques profitent de leurs batteries."),
    x("ring-energie-positive", 2035, "Le Red Bull Ring à énergie positive", "futur", "ingenieurs", "☀️",
      "Les ingénieurs du Red Bull Ring", "Spielberg, Autriche",
      "Le circuit produit plus d'énergie qu'il n'en consomme.",
      "Souvenir de 2046 : tribunes couvertes de panneaux solaires, stockage dans les batteries des monoplaces "
      "retraitées ; le surplus éclaire les villages de Styrie.",
      "Les autres circuits du calendrier suivent l'exemple en moins de dix ans."),
    x("f1-hydrogene", 2037, "La Formule 1 à l'hydrogène", "futur", "ingenieurs", "💧",
      "Les ingénieurs de 2037", "Sur les circuits",
      "Les monoplaces ne rejettent plus que de la vapeur d'eau.",
      "Le bruit change, la vitesse reste : les moteurs à hydrogène prennent le relais.",
      "Les camions de livraison profitent des progrès des moteurs."),
    x("flugtag-lunaire", 2038, "Le Flugtag lunaire", "futur", "equipe", "🌕",
      "Des équipes d'étudiants", "Sur la Lune",
      "Une machine volante de bambou et de toile parcourt 312 mètres en faible gravité.",
      "Le concours des machines volantes faites maison quitte les quais pour la surface de la Lune.",
      "Le record ne sera battu qu'en 2045."),
    x("ailes-humaines", 2045, "Les ailes humaines", "futur", "athlete", "🪽",
      "Un athlète de 2045", "Une falaise au bord de la mer",
      "Un vol de quatre minutes avec des ailes battantes légères.",
      "Le plus vieux rêve de l'aviation, enfin à portée d'un être humain.",
      "Red Bull donne des ailes, au sens propre."),
]


def load(apps):
    """Remplace le contenu des salles par les exploits Red Bull."""
    Room = apps.get_model("museum", "Room")
    Exhibit = apps.get_model("museum", "Exhibit")
    Exhibit.objects.all().delete()
    Room.objects.all().delete()
    rooms = {}
    for order, data in enumerate(ROOMS, start=1):
        rooms[data["slug"]] = Room.objects.create(order=order, **data)
    for data in EXHIBITS:
        data = dict(data)
        room = rooms[data.pop("room")]
        featured = data.pop("featured")
        Exhibit.objects.create(room=room, is_featured=featured, **data)


def unload(apps):
    for name in ["Exhibit", "Room"]:
        apps.get_model("museum", name).objects.all().delete()
