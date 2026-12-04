from functools import lru_cache

from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.urls import reverse

# Le logo officiel Red Bull n'est pas redessiné ici : il suffit de déposer le fichier fourni par la marque
# dans museum/static/museum/img/ sous l'un de ces noms. Sans fichier, le site affiche un titre typographique.
LOGO_FILES = ("museum/img/redbull-logo.svg", "museum/img/redbull-logo.png", "museum/img/redbull-logo.webp")


@lru_cache(maxsize=1)
def brand_logo():
    for name in LOGO_FILES:
        if finders.find(name):
            return static(name)
    return ""


def museum(request):
    """Données communes : fenêtre des souvenirs du futur, base des liens d'ancre et logo."""
    home = reverse("museum:home")
    return {
        "memory_start": settings.MUSEUM_MEMORY_START.isoformat(),
        "memory_end": settings.MUSEUM_MEMORY_END.isoformat(),
        # Sur la page d'accueil, « #salles » suffit ; ailleurs (page 404), il faut « /#salles ».
        "anchor_base": "" if request.path == home else home,
        "brand_logo": brand_logo(),
    }
