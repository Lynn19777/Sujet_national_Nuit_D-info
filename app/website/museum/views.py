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
    Room,
    TourStop,
)

# L'année d'où partent les Nuitudiants : au-delà, ce sont des souvenirs du futur.
PRESENT_YEAR = 2026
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

    years, seen_future = [], False
    for year, items in groupby(selected, key=lambda exhibit: exhibit.year):
        is_future = year > PRESENT_YEAR
        years.append(
            {
                "year": year,
                "exhibits": list(items),
                "is_future": is_future,
                "now_marker": is_future and not seen_future,
            }
        )
        seen_future = seen_future or is_future

    return {
        "years": years,
        "timeline_count": len(selected),
        "memories": Memory.choices,
        "origins": Origin.choices,
        "selected": {"nature": memory, "origine": origin, "salle": room_slug},
        "is_filtered": bool(memory or origin or room_slug),
    }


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
