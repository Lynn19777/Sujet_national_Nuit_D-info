"""
La Galerie des Ailes : Red Bull de 2006 à 2046, un tableau par année.

Années 2006-2026 : des faits largement documentés (sport automobile, football, exploits aériens),
et pour 2025 les chiffres que Red Bull donne dans la fiche du défi « Prends tes ailes ! »
de la Nuit de l'Info 2026 (https://www.nuitdelinfo.com/defis/01a22c65-1a7a-7ec5-af15-6634b2c866b0).

Années 2027-2046 : souvenirs du futur, c'est-à-dire de la fiction, rapportée de 2046 pour inspirer.

Ce contenu est une constante Python : il est chargé une fois par processus, sans requête en base
à chaque visite (un des choix « mémoire légère » du défi).
"""

from dataclasses import dataclass

PRESENT_YEAR = 2026
FIRST_YEAR, LAST_YEAR = 2006, 2046

# Les « disciplines » choisissent la composition du tableau (voir paintings.paint_redbull).
DISCIPLINES = {
    "circuit": "Course sur circuit",
    "ciel": "Voltige dans le ciel",
    "stratos": "Bord de l'espace",
    "stade": "Ferveur du stade",
    "montagne": "Paysage extrême",
    "canette": "L'aventure de la marque",
}


@dataclass(frozen=True)
class Exploit:
    icon: str
    title: str
    text: str


@dataclass(frozen=True)
class Year:
    year: int
    discipline: str
    title: str
    context: str
    exploits: tuple
    outlook: str
    figure: str = ""          # le chiffre de l'année, en une ligne
    figure_label: str = ""

    @property
    def is_future(self):
        return self.year > PRESENT_YEAR

    @property
    def icons(self):
        return [exploit.icon for exploit in self.exploits]

    @property
    def style(self):
        return DISCIPLINES[self.discipline] + (", école du futur" if self.is_future else "")


def _year(year, discipline, title, context, exploits, outlook, figure="", figure_label=""):
    return Year(year, discipline, title, context, tuple(Exploit(*e) for e in exploits), outlook, figure, figure_label)


YEARS = (
    # ------------------------------------------------------------------ histoire vérifiée
    _year(
        2006, "stade", "Deux nouvelles écuries",
        "Red Bull, lancé en Autriche le 1er avril 1987, ne se contente plus de sponsoriser : la marque achète "
        "des équipes entières, en football comme en Formule 1.",
        [
            ("⚽", "Les New York Red Bulls", "En mars, Red Bull rachète le club de football des MetroStars, "
             "qui devient les New York Red Bulls."),
            ("🏎️", "Naissance de la Scuderia Toro Rosso", "L'ancienne écurie Minardi devient Toro Rosso, "
             "seconde équipe de Formule 1 de la marque, à côté de Red Bull Racing."),
        ],
        "Deux écuries de F1 : de quoi former de jeunes pilotes. Le premier à percer arrive deux ans plus tard.",
    ),
    _year(
        2007, "stade", "Salzbourg en tête",
        "Un an après son rachat par Red Bull, le club de Salzbourg vise déjà le haut du championnat autrichien.",
        [
            ("🏆", "Red Bull Salzbourg champion d'Autriche", "Le club remporte le championnat d'Autriche "
             "2006-2007, son premier titre sous les couleurs de Red Bull."),
        ],
        "Le club deviendra un habitué des titres nationaux et un tremplin pour de jeunes joueurs.",
    ),
    _year(
        2008, "circuit", "Sous la pluie de Monza",
        "En F1, les petites équipes gagnent rarement. Encore moins la seconde équipe d'une marque de boisson.",
        [
            ("🌧️", "Vettel gagne à Monza", "Le 14 septembre, Sebastian Vettel, 21 ans, remporte le Grand Prix "
             "d'Italie avec Toro Rosso : première victoire d'une équipe Red Bull, et plus jeune vainqueur "
             "de l'époque."),
        ],
        "Vettel est promu chez Red Bull Racing pour 2009.",
        "21 ans", "l'âge de Sebastian Vettel lors de sa victoire à Monza",
    ),
    _year(
        2009, "circuit", "Premier doublé",
        "Nouvelle réglementation technique en F1 : les cartes sont rebattues.",
        [
            ("🏁", "Première victoire de Red Bull Racing", "Le 19 avril, au Grand Prix de Chine, Vettel et "
             "Mark Webber offrent à l'équipe sa première victoire, et un doublé."),
            ("⚽", "Fondation du RB Leipzig", "En Allemagne, Red Bull crée un club qui partira de la "
             "cinquième division."),
        ],
        "Red Bull Racing termine deuxième du championnat : le titre est en vue.",
    ),
    _year(
        2010, "circuit", "Le premier sacre",
        "Le championnat se joue à la dernière course, à Abou Dhabi, entre quatre pilotes.",
        [
            ("🏆", "Double titre en Formule 1", "Red Bull Racing remporte le titre des constructeurs et "
             "Sebastian Vettel devient, à 23 ans, le plus jeune champion du monde de l'histoire."),
            ("🏟️", "La Red Bull Arena", "En mars, les New York Red Bulls inaugurent leur stade, à Harrison, "
             "dans le New Jersey."),
        ],
        "Le début d'une série de quatre titres consécutifs.",
        "23 ans", "l'âge de Vettel, plus jeune champion du monde de F1",
    ),
    _year(
        2011, "circuit", "La saison des pole positions",
        "Red Bull Racing domine la saison du début à la fin.",
        [
            ("⏱️", "15 pole positions", "Vettel signe 15 pole positions en une saison, un record, et conserve "
             "son titre de champion du monde."),
        ],
        "Une troisième saison de suite au sommet se prépare.",
        "15", "pole positions de Vettel en 2011, record sur une saison",
    ),
    _year(
        2012, "stratos", "Le saut de Stratos",
        "Le 14 octobre, des millions de personnes suivent en direct une capsule suspendue sous un ballon, "
        "au-dessus du Nouveau-Mexique.",
        [
            ("🪂", "Red Bull Stratos", "Felix Baumgartner saute d'environ 39 kilomètres d'altitude et devient "
             "le premier humain à franchir le mur du son en chute libre, sans véhicule."),
            ("🏆", "Troisième titre de Vettel", "En F1, Red Bull Racing et Vettel gagnent encore les deux "
             "championnats."),
        ],
        "Les données du saut serviront à améliorer les combinaisons et les procédures d'évacuation "
        "à très haute altitude.",
        "1 357 km/h", "la vitesse maximale de Felix Baumgartner en chute libre",
    ),
    _year(
        2013, "circuit", "Neuf de suite",
        "Dernière saison des moteurs V8 en Formule 1.",
        [
            ("🔥", "Neuf victoires consécutives", "Vettel termine la saison sur neuf victoires de suite, "
             "un record à l'époque, et remporte son quatrième titre."),
        ],
        "En 2014, les moteurs hybrides arrivent et la hiérarchie change.",
        "4", "titres consécutifs pour Red Bull Racing, de 2010 à 2013",
    ),
    _year(
        2014, "ciel", "Le retour des avions",
        "Après trois ans d'arrêt, la course aérienne la plus rapide du monde reprend.",
        [
            ("🛩️", "Red Bull Air Race", "Les pilotes reviennent slalomer entre des pylônes gonflables, "
             "à quelques mètres du sol ou de l'eau."),
            ("🏁", "Ricciardo gagne au Canada", "Daniel Ricciardo, nouveau venu chez Red Bull Racing, "
             "remporte sa première course."),
        ],
        "La série Air Race durera jusqu'en 2019.",
    ),
    _year(
        2015, "circuit", "Un pilote de 17 ans",
        "Toro Rosso fait confiance à un pilote qui n'a pas encore son permis de conduire.",
        [
            ("🧒", "Verstappen débute en F1", "Max Verstappen prend le départ du Grand Prix d'Australie "
             "à 17 ans : le plus jeune pilote de l'histoire de la discipline."),
        ],
        "Il sera promu chez Red Bull Racing dès l'année suivante.",
        "17 ans", "l'âge de Max Verstappen à son premier Grand Prix",
    ),
    _year(
        2016, "circuit", "Victoire pour un premier jour",
        "Pour sa toute première course avec Red Bull Racing, Verstappen part quatrième à Barcelone.",
        [
            ("🥇", "Le plus jeune vainqueur", "Le 15 mai, Max Verstappen gagne le Grand Prix d'Espagne "
             "à 18 ans : record de précocité toujours debout."),
        ],
        "Une nouvelle génération de pilotes s'installe.",
        "18 ans", "l'âge de Verstappen lors de sa première victoire",
    ),
    _year(
        2017, "stade", "Leipzig chez les grands",
        "Huit ans après sa fondation, le RB Leipzig termine sa première saison en première division allemande.",
        [
            ("⚽", "Vice-champion d'Allemagne", "Pour sa première saison en Bundesliga, Leipzig finit "
             "deuxième et se qualifie pour la Ligue des champions."),
        ],
        "Le club ira jusqu'en demi-finale de la Ligue des champions en 2020.",
    ),
    _year(
        2018, "circuit", "Monaco et un nouveau moteur",
        "Red Bull Racing cherche un nouveau motoriste pour revenir au sommet.",
        [
            ("🏎️", "Ricciardo gagne à Monaco", "Malgré une perte de puissance en course, Daniel Ricciardo "
             "remporte le Grand Prix le plus prestigieux."),
            ("🔧", "Accord avec Honda", "En juin, l'équipe annonce qu'elle roulera avec des moteurs Honda "
             "à partir de 2019."),
        ],
        "Le pari Honda paie dès l'été suivant.",
    ),
    _year(
        2019, "ciel", "Victoire et dernier vol",
        "Fin d'une époque dans le ciel, début d'une autre sur la piste.",
        [
            ("🏁", "Verstappen gagne en Autriche", "Le 30 juin, sur le circuit du Red Bull Ring, Verstappen "
             "offre à Honda sa première victoire de l'ère hybride."),
            ("🛩️", "Dernière saison de l'Air Race", "La Red Bull Air Race s'arrête après la saison 2019."),
        ],
        "Red Bull Racing et Honda visent désormais le titre.",
    ),
    _year(
        2020, "circuit", "Surprise à Monza",
        "Une saison raccourcie et courue sans public, en pleine pandémie.",
        [
            ("🎉", "AlphaTauri gagne à Monza", "L'ex-Toro Rosso, renommée AlphaTauri, remporte le Grand Prix "
             "d'Italie avec Pierre Gasly, douze ans après Vettel au même endroit."),
            ("⚽", "Leipzig en demi-finale", "Le RB Leipzig atteint le dernier carré de la Ligue des champions."),
        ],
        "Red Bull Racing prépare une voiture pour battre Mercedes.",
    ),
    _year(
        2021, "circuit", "Le dernier tour d'Abou Dhabi",
        "Le duel Verstappen-Hamilton tient le monde en haleine jusqu'au dernier tour de la saison.",
        [
            ("🏆", "Premier titre de Verstappen", "Le 12 décembre, Max Verstappen devient champion du monde "
             "de Formule 1 pour la première fois."),
        ],
        "Une ère de domination commence.",
    ),
    _year(
        2022, "circuit", "Retour au sommet",
        "Nouvelle réglementation : des voitures à effet de sol.",
        [
            ("🏆", "Doublé constructeurs et pilotes", "Red Bull Racing retrouve le titre des constructeurs, "
             "une première depuis 2013 ; Verstappen gagne 15 courses, un record sur une saison."),
            ("🏆", "Leipzig soulève une coupe", "Le RB Leipzig remporte la Coupe d'Allemagne, "
             "son premier grand trophée."),
        ],
        "La voiture de 2023 sera plus forte encore.",
        "15", "victoires de Verstappen en 2022",
    ),
    _year(
        2023, "circuit", "La voiture presque parfaite",
        "La RB19 devient l'une des voitures les plus dominantes de l'histoire de la F1.",
        [
            ("🚀", "21 victoires sur 22", "Red Bull Racing gagne 21 des 22 Grands Prix de la saison ; "
             "Verstappen en remporte 19, nouveau record."),
        ],
        "Les adversaires réagissent et la saison suivante sera plus disputée.",
        "21 / 22", "Grands Prix gagnés par Red Bull Racing en 2023",
    ),
    _year(
        2024, "circuit", "Quatre de suite",
        "Une saison plus serrée, où chaque point compte.",
        [
            ("🏆", "Quatrième titre de Verstappen", "Max Verstappen remporte son quatrième titre consécutif "
             "de champion du monde."),
        ],
        "Red Bull prépare en parallèle son propre moteur pour 2026.",
    ),
    _year(
        2025, "canette", "Le monde en canettes",
        "Les chiffres que Red Bull présente aux Nuitudiants dans la fiche du défi « Prends tes ailes ! ».",
        [
            ("📈", "13,969 milliards de canettes", "Vendues dans le monde en 2025."),
            ("🌍", "178 pays", "Où Red Bull est vendu à la fin de 2025."),
            ("🧑‍🤝‍🧑", "21 924 collaborateurs", "Dans l'équipe mondiale de Red Bull à la fin de 2025."),
            ("🪽", "Plus de 900 athlètes et équipes", "Soutenus dans une grande variété de disciplines."),
        ],
        "Rendez-vous à la Nuit de l'Info 2026, avec un défi sur la légèreté du code.",
        "13 969 000 000", "canettes vendues dans le monde en 2025",
    ),
    _year(
        2026, "circuit", "Prends tes ailes !",
        "Année charnière : nouveau moteur en Formule 1, et un défi lancé aux développeurs de la Nuit de l'Info.",
        [
            ("⚙️", "Red Bull Ford Powertrains", "Pour la nouvelle réglementation, Red Bull Racing court avec "
             "un moteur conçu chez elle, en partenariat avec Ford."),
            ("💻", "Le défi « Prends tes ailes ! »", "Nuit de l'Info 2026 : Red Bull met les développeurs "
             "au défi de créer des sites plus légers."),
        ],
        "Un prompt d'IA tapé au hasard ouvre une faille temporelle. La suite est faite de souvenirs du futur.",
    ),
    # ------------------------------------------------------------------ souvenirs du futur (fiction)
    _year(
        2027, "canette", "La canette qui revient",
        "Souvenir flou : on ne jette plus les canettes, on les rend.",
        [("♻️", "La boucle fermée", "Chaque canette vide revient à l'usine et redevient une canette "
          "pleine en moins de soixante jours.")],
        "L'aluminium devient la matière la plus recyclée de la planète.",
    ),
    _year(
        2028, "stratos", "Stratos II",
        "Seize ans après Baumgartner, une nouvelle capsule monte encore plus haut.",
        [("🎈", "Saut depuis 50 km", "Une athlète saute du bord de la mésosphère, sous un ballon "
          "gonflé à l'hydrogène vert.")],
        "Les combinaisons de saut servent de modèle aux tenues d'évacuation des stations spatiales.",
        "50 km", "l'altitude du saut Stratos II",
    ),
    _year(
        2029, "circuit", "Le public fait le plein",
        "Sur un circuit urbain, l'énergie vient des tribunes.",
        [("⚡", "Course alimentée par les fans", "Les dalles des tribunes récupèrent l'énergie des "
          "spectateurs qui sautent, et rechargent les batteries des stands.")],
        "Les stades suivent l'exemple, puis les gares.",
    ),
    _year(
        2030, "ciel", "L'Air Race solaire",
        "Les avions de course reviennent, sans une goutte de kérosène.",
        [("☀️", "Avions solaires", "Des monoplaces électriques, couverts de cellules solaires, "
          "slaloment entre les pylônes au-dessus d'un lac.")],
        "Les avions-taxis électriques profitent de leurs batteries.",
    ),
    _year(
        2031, "stratos", "Flugtag en apesanteur",
        "Le concours de machines volantes faites maison change de décor.",
        [("🛰️", "Premier Flugtag orbital", "Des équipes d'étudiants lancent leurs engins farfelus "
          "dans le module d'une station spatiale commerciale.")],
        "Les vidéos du concours font aimer la physique à toute une génération.",
    ),
    _year(
        2032, "montagne", "La traversée des Alpes à pied et en voile",
        "La course de parapente la plus dure du monde passe au solaire.",
        [("🪂", "Parapentes à ailes photovoltaïques", "Les athlètes rechargent leurs balises et leurs "
          "radios avec leur propre voile.")],
        "Les secours en montagne adoptent ces voiles autonomes.",
    ),
    _year(
        2033, "stade", "Le stade qui respire",
        "Un stade couvert de plantes absorbe plus de CO₂ qu'il n'en émet.",
        [("🌱", "Premier stade à bilan carbone négatif", "Toit végétal, eau de pluie et énergie des "
          "spectateurs : le stade produit plus qu'il ne consomme.")],
        "Les villes copient ses toitures vivantes.",
    ),
    _year(
        2034, "montagne", "Plongeon de la falaise de glace",
        "Le circuit de plongeon de haut vol découvre le Grand Nord.",
        [("🧊", "Cliff diving polaire", "Des plongeurs s'élancent d'une falaise de 27 mètres dans une "
          "eau protégée par une bulle d'air chaud.")],
        "Le chauffage de la bulle sert ensuite le village voisin.",
    ),
    _year(
        2035, "circuit", "Le Red Bull Ring à énergie positive",
        "Souvenir précis, celui-là : le circuit de Spielberg produit plus d'énergie qu'il n'en consomme.",
        [("☀️", "Un circuit qui alimente la vallée", "Tribunes couvertes de panneaux solaires, stockage dans "
          "les batteries des monoplaces retraitées : le surplus éclaire les villages de Styrie.")],
        "Les autres circuits du calendrier suivent l'exemple en moins de dix ans.",
    ),
    _year(
        2036, "stratos", "Le tandem stratosphérique",
        "Pour la première fois, deux personnes sautent ensemble depuis la stratosphère.",
        [("🤝", "Saut en tandem", "Une athlète et un passager en fauteuil roulant partagent le saut : "
          "la stratosphère s'ouvre à tous.")],
        "Les sauts accessibles se multiplient.",
    ),
    _year(
        2037, "circuit", "La F1 à l'hydrogène",
        "Le bruit change, la vitesse reste.",
        [("💧", "Moteurs à hydrogène", "Les monoplaces ne rejettent plus que de la vapeur d'eau sur la "
          "ligne droite.")],
        "Les camions de livraison profitent des progrès des moteurs.",
    ),
    _year(
        2038, "stratos", "Flugtag lunaire",
        "Un concours de machines volantes… là où l'on vole six fois plus loin.",
        [("🌕", "Envol sur la Lune", "Une machine faite de bambou et de toile parcourt 312 mètres "
          "en faible gravité.")],
        "Le record ne sera battu qu'en 2045.",
        "312 m", "le vol record du Flugtag lunaire",
    ),
    _year(
        2039, "canette", "La canette comestible",
        "Fin des emballages pour les boissons du stade.",
        [("🍪", "Emballage à croquer", "Une coque d'algues et de céréales remplace l'aluminium "
          "sur les grands événements.")],
        "Les déchets des stades sont divisés par dix.",
    ),
    _year(
        2040, "montagne", "Rampage sur sable martien",
        "Une épreuve de VTT extrême dans un désert d'Utah aménagé comme la planète rouge.",
        [("🚵", "Rampage Mars", "Les pilotes testent les pneus des futurs rovers habités.")],
        "Les rovers martiens de 2044 rouleront sur ces pneus.",
    ),
    _year(
        2041, "ciel", "Le planeur infini",
        "Un planeur reste en l'air pendant un mois sans se poser.",
        [("🕊️", "Trente jours de vol", "Courants ascendants, batteries solaires et pilotes relayés "
          "par une IA de météo.")],
        "Les relevés du vol améliorent les prévisions des tempêtes.",
        "30 jours", "de vol continu",
    ),
    _year(
        2042, "stade", "La Ligue des Nuitudiants",
        "Les compétitions de code entrent au stade.",
        [("🌙", "Finale de la Nuit de l'Info au stade", "Pour la 36e Nuit de l'Info, la finale est "
          "projetée sur un écran géant devant 40 000 spectateurs.")],
        "Coder la nuit devient un sport de spectateurs.",
    ),
    _year(
        2043, "circuit", "La course sur l'anneau",
        "Une piste cyclable en orbite autour d'une station spatiale.",
        [("🚴", "Vélo en orbite", "Les cyclistes font le tour de la station en 90 secondes, "
          "et produisent l'électricité de leur propre éclairage.")],
        "Le sport aide à garder les astronautes en forme pendant les longs voyages.",
    ),
    _year(
        2044, "stratos", "Ballon zéro émission",
        "Un ballon stratosphérique fait le tour de la Terre sans moteur ni carburant.",
        [("🌍", "Tour du monde en ballon solaire", "Chauffé par le soleil le jour et isolé la nuit, "
          "il boucle le tour en 19 jours.")],
        "Les ballons-relais apportent internet aux régions isolées.",
    ),
    _year(
        2045, "ciel", "Les ailes humaines",
        "Un vieux rêve, enfin à portée.",
        [("🪽", "Vol battu", "Un athlète décolle d'une falaise avec des ailes battantes légères "
          "et vole quatre minutes.")],
        "Le record lunaire de 2038 tombe la même année.",
    ),
    _year(
        2046, "montagne", "Toutes les ailes",
        "Le jour se lève sur 2046 : Red Bull a 59 ans, et la galerie arrive à son terme.",
        [("🌅", "Le grand rassemblement", "Pilotes, plongeurs, sauteurs, cyclistes et codeurs se "
          "retrouvent pour fêter quarante ans d'exploits, de 2006 à 2046.")],
        "La suite, c'est à vous de la construire. Prenez vos ailes.",
    ),
)

BY_YEAR = {entry.year: entry for entry in YEARS}
