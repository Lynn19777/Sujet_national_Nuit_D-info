from collections import defaultdict
from itertools import groupby

from django.contrib import messages
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import GuestbookForm
from .models import (
    Collection,
    Exhibit,
    Exhibition,
    GuestbookEntry,
    GuidedTour,
    Memory,
    Origin,
    PRESENT_YEAR,
    Room,
    TourStop,
    YearChronicle,
)
from .paintings import paint_cached

GUESTBOOK_SIZE = 12
SEARCH_FIELDS = ("title", "summary", "description", "who", "place")


def landing(request):
    """La page unique du musée : toutes les sections, de l'accueil au livre d'or."""
    if request.method == "POST":
        form = GuestbookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Merci ! Votre message a rejoint le livre d'or du futur.")
            return redirect(reverse("museum:home") + "#livre-d-or")
    else:
        form = GuestbookForm()

    exhibits = list(
        Exhibit.objects.select_related("room").prefetch_related(
            "collections",
            "exhibitions",
            Prefetch("tour_stops", queryset=TourStop.objects.select_related("tour")),
        )
    )
    rooms = list(Room.objects.all())
    by_room = defaultdict(list)
    for exhibit in exhibits:
        by_room[exhibit.room_id].append(exhibit)
    for room in rooms:
        room.exhibit_list = by_room[room.pk]

    query = request.GET.get("q", "").strip()[:100]

    context = {
        "is_landing": True,
        "rooms": rooms,
        "count_total": len(exhibits),
        "count_history": sum(1 for e in exhibits if e.memory == Memory.HISTOIRE),
        "count_future": sum(1 for e in exhibits if e.memory == Memory.FUTUR),
        "query": query,
        "results": search_exhibits(exhibits, query),
        "tours": GuidedTour.objects.prefetch_related(
            Prefetch("stops", queryset=TourStop.objects.select_related("exhibit"))
        ),
        "collections": Collection.objects.prefetch_related("exhibits"),
        "form": form,
        "entries": GuestbookEntry.objects.filter(is_visible=True)[:GUESTBOOK_SIZE],
        **timeline_context(exhibits, rooms, request.GET),
        **exhibitions_context(),
    }
    return render(request, "museum/landing.html", context)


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


def timeline_context(exhibits, rooms, params):
    memory = params.get("nature", "")
    origin = params.get("origine", "")
    room_slug = params.get("salle", "")
    if memory not in Memory.values:
        memory = ""
    if origin not in Origin.values:
        origin = ""
    if room_slug not in {room.slug for room in rooms}:
        room_slug = ""

    selected = [
        exhibit
        for exhibit in exhibits
        if (not memory or exhibit.memory == memory)
        and (not origin or exhibit.origin == origin)
        and (not room_slug or exhibit.room.slug == room_slug)
    ]

    is_filtered = bool(memory or origin or room_slug)
    chronicles = {chronicle.year: chronicle for chronicle in YearChronicle.objects.all()}
    by_year = {year: list(items) for year, items in groupby(selected, key=lambda e: e.year)}
    painted_years = set(by_year)
    if not is_filtered:
        # Chaque Nuit de l'Info a son tableau, même les années sans pièce exposée.
        painted_years |= {year for year, chronicle in chronicles.items() if chronicle.has_night_record}

    years, seen_future = [], False
    for number, year in enumerate(sorted(painted_years), start=1):
        items = by_year.get(year, [])
        chronicle = chronicles.get(year)
        is_future = year > PRESENT_YEAR
        years.append(
            {
                "year": year,
                "number": number,
                "exhibits": items,
                "chronicle": chronicle,
                "is_future": is_future,
                "now_marker": is_future and not seen_future,
                "painting": paint_cached(year, items, is_future, chronicle),
            }
        )
        seen_future = seen_future or is_future

    return {
        "years": years,
        "bays": build_gallery(years),
        "night_chart": night_chart(chronicles.values()),
        "timeline_count": len(selected),
        "memories": Memory.choices,
        "origins": Origin.choices,
        "selected": {"nature": memory, "origine": origin, "salle": room_slug},
        "is_filtered": is_filtered,
    }


def night_chart(chronicles):
    """Participants de chaque édition, pour le petit histogramme des cartels (hauteurs en unités SVG)."""
    editions = [chronicle for chronicle in chronicles if chronicle.participants]
    if not editions:
        return []
    record = max(chronicle.participants for chronicle in editions)
    bars = []
    for index, chronicle in enumerate(editions):
        height = round(4 + 56 * chronicle.participants / record, 1)
        bars.append(
            {
                "year": chronicle.year,
                "participants": chronicle.participants,
                "x": index * 12,
                "y": round(64 - height, 1),
                "height": height,
            }
        )
    return bars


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


def exhibitions_context():
    now = timezone.now()
    groups = {status: [] for status in Exhibition.Status.values}
    for exhibition in Exhibition.objects.prefetch_related("exhibits"):
        groups[exhibition.status_at(now)].append(exhibition)
    return {
        "open_exhibitions": groups[Exhibition.Status.OUVERTE],
        "upcoming_exhibitions": groups[Exhibition.Status.A_VENIR],
        "past_exhibitions": groups[Exhibition.Status.TERMINEE],
    }
