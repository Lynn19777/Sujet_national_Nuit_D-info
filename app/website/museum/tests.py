from datetime import datetime
from unittest import mock
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from .models import (
    Collection,
    Exhibit,
    Exhibition,
    GuestbookEntry,
    GuidedTour,
    Memory,
    Room,
    TourStop,
)

PARIS = ZoneInfo("Europe/Paris")
HOME = "/"
SECTIONS = [
    "accueil",
    "salles",
    "frise",
    "visites",
    "expositions",
    "collections",
    "livre-d-or",
    "a-propos",
    "accessibilite",
]


class SeedContentTests(TestCase):
    def test_content_is_loaded_by_migrations(self):
        self.assertEqual(Room.objects.count(), 6)
        self.assertGreaterEqual(Exhibit.objects.count(), 30)
        self.assertTrue(Exhibit.objects.filter(memory=Memory.HISTOIRE).exists())
        self.assertTrue(Exhibit.objects.filter(memory=Memory.FUTUR).exists())
        self.assertEqual(Collection.objects.count(), 3)
        self.assertEqual(Exhibition.objects.count(), 5)
        self.assertEqual(GuidedTour.objects.count(), 3)

    def test_years_stay_between_2006_and_2046(self):
        years = list(Exhibit.objects.values_list("year", flat=True))
        self.assertGreaterEqual(min(years), 2006)
        self.assertLessEqual(max(years), 2046)

    def test_every_future_year_is_a_memory_of_the_future(self):
        self.assertFalse(Exhibit.objects.filter(year__gt=2026, memory=Memory.HISTOIRE).exists())

    def test_tour_stops_are_numbered_from_one(self):
        for tour in GuidedTour.objects.all():
            positions = list(tour.stops.values_list("position", flat=True))
            self.assertEqual(positions, list(range(1, len(positions) + 1)), tour.slug)


class LandingPageTests(TestCase):
    def setUp(self):
        self.response = self.client.get(HOME)

    def test_single_page_contains_every_section(self):
        self.assertEqual(self.response.status_code, 200)
        self.assertContains(self.response, '<html lang="fr">')
        self.assertContains(self.response, 'href="#contenu"')
        for section in SECTIONS:
            with self.subTest(section=section):
                self.assertContains(self.response, f'id="{section}"')
                if section != "accueil":
                    self.assertContains(self.response, f'href="#{section}"')

    def test_every_object_has_an_anchor_on_the_page(self):
        anchors = [obj.get_absolute_url() for model in (Room, Exhibit, Collection, Exhibition, GuidedTour)
                   for obj in model.objects.all()]
        anchors += [stop.get_absolute_url() for stop in TourStop.objects.select_related("tour")]
        for url in anchors:
            with self.subTest(url=url):
                path, anchor = url.split("#")
                self.assertEqual(path, HOME)
                self.assertContains(self.response, f'id="{anchor}"', count=1)

    def test_in_page_links_all_point_to_existing_anchors(self):
        html = self.response.content.decode()
        targets = set(part.split('"')[0] for part in html.split('href="#')[1:])
        for target in targets:
            with self.subTest(anchor=target):
                self.assertIn(f'id="{target}"', html)

    def test_future_exhibits_are_labelled_as_fiction(self):
        exhibit = Exhibit.objects.filter(memory=Memory.FUTUR).first()
        self.assertContains(self.response, f'data-revive="{exhibit.slug}"')
        self.assertContains(self.response, "Souvenir du futur")

    def test_tours_show_every_stop_and_conclusion(self):
        for tour in GuidedTour.objects.all():
            with self.subTest(tour=tour.slug):
                self.assertContains(self.response, escape(tour.outro))
                for stop in tour.stops.all():
                    self.assertContains(self.response, escape(stop.narration))

    def test_old_separate_pages_are_gone(self):
        for url in ["/salles/", "/frise/", "/visites/", "/reussites/crispr-cas9/", "/livre-d-or/"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_404_page_links_back_to_the_landing_sections(self):
        response = self.client.get("/page-perdue-en-2046/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'href="/#frise"', status_code=404)

    def test_favicon_ico_redirects_to_svg_icon(self):
        response = self.client.get("/favicon.ico")
        self.assertRedirects(
            response, "/static/museum/img/favicon.svg", status_code=301, fetch_redirect_response=False
        )

    def test_security_headers(self):
        self.assertIn("default-src 'self'", self.response["Content-Security-Policy"])
        self.assertEqual(self.response["X-Frame-Options"], "DENY")


class TimelineTests(TestCase):
    def exhibits_in(self, response):
        return [exhibit for group in response.context["years"] for exhibit in group["exhibits"]]

    def test_filter_by_memory(self):
        response = self.client.get(HOME, {"nature": "histoire"})
        exhibits = self.exhibits_in(response)
        self.assertTrue(exhibits)
        self.assertTrue(all(exhibit.memory == "histoire" for exhibit in exhibits))

    def test_filter_by_room_and_origin(self):
        response = self.client.get(HOME, {"salle": "cabinet-des-curiosites", "origine": "lepine"})
        exhibits = self.exhibits_in(response)
        self.assertTrue(exhibits)
        self.assertTrue(
            all(e.room.slug == "cabinet-des-curiosites" and e.origin == "lepine" for e in exhibits)
        )

    def test_filters_leave_the_rooms_untouched(self):
        response = self.client.get(HOME, {"nature": "histoire"})
        shown_in_rooms = sum(len(room.exhibit_list) for room in response.context["rooms"])
        self.assertEqual(shown_in_rooms, Exhibit.objects.count())

    def test_invalid_filters_are_ignored(self):
        response = self.client.get(HOME, {"nature": "inconnue", "salle": "<script>"})
        self.assertEqual(response.context["timeline_count"], Exhibit.objects.count())
        self.assertFalse(response.context["is_filtered"])

    def test_present_marker_appears_once_before_the_future(self):
        years = self.client.get(HOME).context["years"]
        markers = [group for group in years if group["now_marker"]]
        self.assertEqual(len(markers), 1)
        self.assertEqual(markers[0]["year"], min(g["year"] for g in years if g["year"] > 2026))


class ExhibitionStatusTests(TestCase):
    def setUp(self):
        self.night = Exhibition.objects.get(slug="la-nuit-des-20-ans")

    def test_night_exhibition_follows_the_night(self):
        self.assertEqual(self.night.status_at(datetime(2026, 12, 3, 12, 0, tzinfo=PARIS)), "a_venir")
        self.assertEqual(self.night.status_at(datetime(2026, 12, 3, 23, 0, tzinfo=PARIS)), "ouverte")
        self.assertEqual(self.night.status_at(datetime(2026, 12, 4, 8, 1, tzinfo=PARIS)), "terminee")

    def test_permanent_exhibitions_are_always_open(self):
        permanent = Exhibition.objects.filter(kind="permanente").first()
        self.assertEqual(permanent.status_at(datetime(2050, 1, 1, tzinfo=PARIS)), "ouverte")

    def test_landing_groups_exhibitions_by_status(self):
        during_the_night = datetime(2026, 12, 3, 23, 0, tzinfo=PARIS)
        with mock.patch("django.utils.timezone.now", return_value=during_the_night):
            response = self.client.get(HOME)
        slugs = {
            key: {e.slug for e in response.context[key]}
            for key in ("open_exhibitions", "upcoming_exhibitions", "past_exhibitions")
        }
        self.assertIn("la-nuit-des-20-ans", slugs["open_exhibitions"])
        self.assertIn("2046-l-annee-d-apres", slugs["upcoming_exhibitions"])
        self.assertIn("retrospective-annees-2010", slugs["past_exhibitions"])


class SearchTests(TestCase):
    def test_search_section_only_appears_when_searching(self):
        self.assertNotContains(self.client.get(HOME), 'id="recherche"')

    def test_search_finds_an_exhibit_and_links_to_its_card(self):
        response = self.client.get(HOME, {"q": "crispr"})
        self.assertContains(response, 'id="recherche"')
        self.assertContains(response, 'href="#reussite-crispr-cas9"')

    def test_search_ignores_case_with_accents(self):
        results = self.client.get(HOME, {"q": "LÉPINE"}).context["results"]
        self.assertTrue(results)
        self.assertTrue(all("lépine" in (e.who + e.title + e.summary + e.description).casefold() for e in results))

    def test_search_without_results(self):
        response = self.client.get(HOME, {"q": "zzzzzz"})
        self.assertEqual(response.context["results"], [])
        self.assertContains(response, "Aucune réussite ne correspond")


class GuestbookTests(TestCase):
    def test_post_creates_an_entry_and_returns_to_the_guestbook_section(self):
        response = self.client.post(HOME, {"name": "Ada", "message": "Un vaccin contre le paludisme !"})
        self.assertRedirects(response, "/#livre-d-or", fetch_redirect_response=False)
        page = self.client.get(HOME)
        self.assertContains(page, "Un vaccin contre le paludisme")
        self.assertContains(page, "Merci !")
        self.assertEqual(GuestbookEntry.objects.count(), 1)

    def test_anonymous_entries_get_a_default_signature(self):
        self.client.post(HOME, {"message": "Des forêts partout."})
        self.assertContains(self.client.get(HOME), "Anonyme du futur")

    def test_honeypot_blocks_bots(self):
        response = self.client.post(HOME, {"message": "Achetez maintenant", "website": "http://spam.example"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(GuestbookEntry.objects.count(), 0)

    def test_invalid_message_redisplays_the_whole_page_with_the_error(self):
        response = self.client.post(HOME, {"message": "a"})
        self.assertContains(response, "3 caractères minimum")
        self.assertContains(response, 'id="salles"')
        self.assertEqual(GuestbookEntry.objects.count(), 0)

    def test_hidden_entries_are_not_shown(self):
        GuestbookEntry.objects.create(message="Message masqué par la modération", is_visible=False)
        self.assertNotContains(self.client.get(HOME), "Message masqué par la modération")

    def test_messages_are_escaped(self):
        self.client.post(HOME, {"message": "<script>alert(1)</script>"})
        response = self.client.get(HOME)
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
