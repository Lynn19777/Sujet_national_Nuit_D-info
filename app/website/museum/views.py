from collections import defaultdict
from functools import lru_cache

from django.contrib import messages
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_safe

from . import redbull
from .forms import GuestbookForm
from .models import Exhibit, GuestbookEntry, Memory, Room
from .paintings import paint_redbull

GUESTBOOK_SIZE = 12
SEARCH_FIELDS = ("title", "summary", "description", "who", "place")


def landing(request):
    """La page unique du musée : toutes les sections, de l'accueil au livre d'or."""
    if request.method == "POST":
        form = GuestbookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Merci ! Votre message a rejoint le livre d'or des ailes.")
            return redirect(reverse("museum:home") + "#livre-d-or")
    else:
        form = GuestbookForm()

    rooms_context = collection()
    query = request.GET.get("q", "").strip()[:100]

    context = {
        "is_landing": True,
        **rooms_context,
        "query": query,
        "results": search_exhibits(rooms_context["exhibits"], query),
        "form": form,
        "entries": GuestbookEntry.objects.filter(is_visible=True)[:GUESTBOOK_SIZE],
        **gallery_context(),
    }
    return render(request, "museum/landing.html", context)


_COLLECTION = {}


def collection():
    """
    Les salles et leurs exploits, lus en base une seule fois puis réutilisés à chaque visite
    (défi « Prends tes ailes ! » : ni requête ni objets recréés pour rien). Toute modification
    d'une salle ou d'un exploit, depuis l'administration par exemple, vide ce cache.
    """
    if "data" not in _COLLECTION:
        exhibits = list(Exhibit.objects.select_related("room"))
        rooms = list(Room.objects.all())
        by_room = defaultdict(list)
        for exhibit in exhibits:
            by_room[exhibit.room_id].append(exhibit)
        for room in rooms:
            room.exhibit_list = by_room[room.pk]
        _COLLECTION["data"] = {
            "rooms": rooms,
            "exhibits": exhibits,
            "count_total": len(exhibits),
            "count_history": sum(1 for e in exhibits if e.memory == Memory.HISTOIRE),
            "count_future": sum(1 for e in exhibits if e.memory == Memory.FUTUR),
        }
    return _COLLECTION["data"]


@receiver([post_save, post_delete], sender=Room)
@receiver([post_save, post_delete], sender=Exhibit)
def forget_collection(**kwargs):
    _COLLECTION.clear()


def search_exhibits(exhibits, query):
    """Recherche insensible à la casse, accents compris (« lépine » trouve « Lépine »)."""
    if not query:
        return []
    needle = query.casefold()
    return [
        exhibit
        for exhibit in exhibits
        if any(needle in getattr(exhibit, field).casefold() for field in SEARCH_FIELDS)
    ]


@lru_cache(maxsize=1)
def gallery_context():
    """
    La Galerie des Ailes : Red Bull de 2006 à 2046, un tableau par année.
    Son contenu est une constante (museum/redbull.py) : la galerie est rangée une seule fois par
    processus, puis la même structure sert à toutes les visites (rien à recalculer ni à allouer).
    """
    years, seen_future = [], False
    for number, entry in enumerate(redbull.YEARS, start=1):
        years.append(
            {
                "year": entry.year,
                "number": number,
                "entry": entry,
                "is_future": entry.is_future,
                "now_marker": entry.is_future and not seen_future,
            }
        )
        seen_future = seen_future or entry.is_future
    return {"years": years, "bays": build_gallery(years)}


@require_safe
def toile(request, year):
    """
    Le tableau d'une année, servi comme une image SVG à part plutôt que recopié dans la page :
    la page reste légère, le navigateur ne décode que les toiles des travées visibles et peut
    les libérer ensuite, et chaque toile reste en cache une semaine.
    """
    if year not in redbull.BY_YEAR:
        raise Http404("Aucun tableau pour cette année.")
    response = HttpResponse(_toile_svg(year), content_type="image/svg+xml; charset=utf-8")
    response["Cache-Control"] = "public, max-age=604800, immutable"
    return response


@lru_cache(maxsize=48)
def _toile_svg(year):
    return paint_redbull(redbull.BY_YEAR[year]).encode()


def build_gallery(years):
    """
    Range les tableaux dans les travées de la Galerie du Temps : deux années par
    travée (mur de gauche, mur de droite), l'histoire vérifiée d'abord, puis une
    faille temporelle, puis l'aile des souvenirs du futur.
    """
    past = [group for group in years if not group["is_future"]]
    future = [group for group in years if group["is_future"]]
    bays = []
    for wing, groups in (("past", past), ("future", future)):
        if wing == "future" and past and future:
            bays.append({"portal": True, "future": True, "left": None, "right": None, "label": "2026 ⟶ 2046"})
        for start in range(0, len(groups), 2):
            left, *rest = groups[start : start + 2]
            right = rest[0] if rest else None
            label = f"{left['year']} · {right['year']}" if right else str(left["year"])
            bays.append({"portal": False, "future": wing == "future", "left": left, "right": right, "label": label})
    for index, bay in enumerate(bays):
        bay["index"] = index
        for side in ("left", "right"):
            if bay[side]:
                bay[side]["bay"] = index
                bay[side]["side"] = side
    return bays
