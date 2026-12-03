from django.conf import settings
from django.urls import reverse


def museum(request):
    """Données communes : fenêtre des souvenirs du futur et base des liens d'ancre."""
    home = reverse("museum:home")
    return {
        "memory_start": settings.MUSEUM_MEMORY_START.isoformat(),
        "memory_end": settings.MUSEUM_MEMORY_END.isoformat(),
        # Sur la page d'accueil, « #salles » suffit ; ailleurs (page 404), il faut « /#salles ».
        "anchor_base": "" if request.path == home else home,
    }
