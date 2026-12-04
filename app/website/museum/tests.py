import re

from django.conf import settings
from django.test import TestCase

from . import redbull
from .models import Exhibit, GuestbookEntry, Memory, Room, YearChronicle
from .paintings import paint_redbull

HOME = "/"
SECTIONS = [
    "accueil",
    "salles",
    "frise",
    "livre-d-or",
    "a-propos",
    "accessibilite",
]
REMOVED_SECTIONS = ["visites", "expositions", "collections"]


class SeedContentTests(TestCase):
    def test_content_is_loaded_by_migrations(self):
        self.assertEqual(Room.objects.count(), 6)
        self.assertGreaterEqual(Exhibit.objects.count(), 30)
        self.assertTrue(Exhibit.objects.filter(memory=Memory.HISTOIRE).exists())
        self.assertTrue(Exhibit.objects.filter(memory=Memory.FUTUR).exists())

    def test_years_stay_between_2006_and_2046(self):
        years = list(Exhibit.objects.values_list("year", flat=True))
        self.assertGreaterEqual(min(years), 2006)
        self.assertLessEqual(max(years), 2046)

    def test_every_future_year_is_a_memory_of_the_future(self):
        self.assertFalse(Exhibit.objects.filter(year__gt=2026, memory=Memory.HISTOIRE).exists())
        self.assertFalse(Exhibit.objects.filter(year__lte=2026, memory=Memory.FUTUR).exists())

    def test_every_room_is_about_red_bull(self):
        self.assertEqual(
            list(Room.objects.values_list("slug", flat=True)),
            ["formule-1", "ciel", "football", "extreme", "aventure", "futur"],
        )
        self.assertFalse(Exhibit.objects.filter(slug__in=["crispr-cas9", "premiere-nuit-de-l-info"]).exists())
        self.assertTrue(Exhibit.objects.filter(slug="stratos", year=2012).exists())

    def test_only_red_bull_origins(self):
        origins = set(Exhibit.objects.values_list("origin", flat=True))
        self.assertTrue(origins <= {"pilote", "athlete", "equipe", "club", "ingenieurs", "marque"})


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

    def test_removed_wings_are_gone(self):
        for section in REMOVED_SECTIONS:
            with self.subTest(section=section):
                self.assertNotContains(self.response, f'id="{section}"')
                self.assertNotContains(self.response, f'href="#{section}"')
        self.assertNotContains(self.response, "Aile 03")

    def test_every_object_has_an_anchor_on_the_page(self):
        anchors = [obj.get_absolute_url() for model in (Room, Exhibit) for obj in model.objects.all()]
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

    def test_home_page_is_about_red_bull(self):
        self.assertContains(self.response, "Musée des Ailes")
        self.assertContains(self.response, '<span class="h1-mid">Red Bull</span>')
        self.assertNotContains(self.response, "de l'Humanité")
        self.assertNotContains(self.response, "Galerie du Temps")

    def test_red_bull_memory_challenge_is_present(self):
        self.assertContains(self.response, "Mode Prends tes ailes")
        self.assertContains(self.response, "data-redbull-lite")


class GalleryTests(TestCase):
    """La frise devient la Galerie des Ailes : Red Bull de 2006 à 2046, un tableau par année."""

    def setUp(self):
        self.response = self.client.get(HOME)
        self.html = self.response.content.decode()
        self.bays = self.response.context["bays"]

    def hung_years(self, bays):
        return [group["year"] for bay in bays for group in (bay["left"], bay["right"]) if group]

    def cartel(self, year):
        start = self.html.index(f'<template id="cartel-{year}">')
        return self.html[start : self.html.index("</template>", start)]

    def test_one_red_bull_painting_per_year_from_2006_to_2046(self):
        self.assertEqual([entry.year for entry in redbull.YEARS], list(range(2006, 2047)))
        for year in range(2006, 2047):
            with self.subTest(year=year):
                self.assertContains(self.response, f'data-painting data-year="{year}"', count=1)
                self.assertContains(self.response, f'<template id="cartel-{year}">', count=1)

    def test_paintings_hang_in_chronological_order_two_per_bay(self):
        years = self.hung_years(self.bays)
        self.assertEqual(years, list(range(2006, 2047)))
        for bay in self.bays:
            self.assertFalse(bay["portal"] and (bay["left"] or bay["right"]))

    def test_a_single_portal_separates_history_from_the_future(self):
        portals = [index for index, bay in enumerate(self.bays) if bay["portal"]]
        self.assertEqual(len(portals), 1)
        before, after = self.bays[: portals[0]], self.bays[portals[0] + 1 :]
        self.assertTrue(all(year <= 2026 for year in self.hung_years(before)))
        self.assertTrue(all(year > 2026 for year in self.hung_years(after)))
        self.assertTrue(all(bay["future"] for bay in after))

    def test_time_machine_button_jumps_to_first_future_painting(self):
        self.assertContains(
            self.response,
            'class="is-future rail-time-machine" data-goto-year="2027">Machine à remonter le temps</button>',
            count=1,
        )

    def test_every_cartel_tells_the_year_its_exploits_and_what_came_next(self):
        for entry in redbull.YEARS:
            with self.subTest(year=entry.year):
                self.assertTrue(entry.context and entry.outlook and entry.exploits)
                cartel = self.cartel(entry.year)
                self.assertIn('id="cartel-annee"', cartel)
                self.assertIn('id="cartel-exploits"', cartel)
                self.assertIn('id="cartel-suite"', cartel)
                self.assertEqual("cartel-chiffre" in cartel, bool(entry.figure))

    def test_verified_history_is_told(self):
        self.assertIn("Red Bull Stratos", self.cartel(2012))
        self.assertIn("Toro Rosso", self.cartel(2008))
        self.assertIn("13,969 milliards de canettes", self.cartel(2025))
        self.assertIn("nuitdelinfo.com/defis/", self.cartel(2025))

    def test_future_paintings_are_fiction_that_fades_and_can_be_revived(self):
        cartel = self.cartel(2031)
        self.assertIn("Souvenir du futur", cartel)
        self.assertIn('data-revive="annee-2031"', cartel)
        self.assertContains(self.response, 'data-memory="annee-2031"')
        self.assertNotContains(self.response, 'data-memory="annee-2012"')
        self.assertNotIn("Souvenir du futur", self.cartel(2012))

    def test_paintings_can_be_lifted_off_the_wall(self):
        self.assertEqual(self.html.count('class="painting-ghost'), self.html.count("data-painting "))
        self.assertIn("Cliquer pour décrocher", self.html)

    def test_rest_of_the_museum_is_unchanged(self):
        for room in Room.objects.all():
            with self.subTest(room=room.slug):
                self.assertContains(self.response, f'id="{room.get_absolute_url().split("#")[1]}"', count=1)
        self.assertContains(self.response, 'id="livre-d-or"')


class WingsChallengeTests(TestCase):
    """Défi Red Bull « Prends tes ailes ! » : la galerie reste légère en mémoire."""

    def setUp(self):
        self.response = self.client.get(HOME)
        self.html = self.response.content.decode()

    def test_paintings_are_separate_images_loaded_on_demand(self):
        self.assertEqual(self.html.count('class="painting-svg" data-src="/toiles/'), 41)
        # Aucune toile n'est recopiée dans la page, et aucune n'a de src : gallery.js les charge à la demande.
        self.assertNotIn('class="painting-svg" src=', self.html)
        self.assertNotIn('<svg class="painting-svg"', self.html)

    def test_page_stays_light(self):
        self.assertLess(len(self.response.content), 350_000)

    def test_painting_is_a_cached_svg_image(self):
        response = self.client.get("/toiles/2012.svg")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml; charset=utf-8")
        self.assertIn("max-age=604800", response["Cache-Control"])
        svg = response.content.decode()
        self.assertTrue(svg.startswith("<svg"))
        self.assertNotIn("<script", svg)
        self.assertNotIn("style=", svg)

    def test_paintings_are_unique_and_identical_on_every_visit(self):
        svgs = [paint_redbull(entry) for entry in redbull.YEARS]
        self.assertEqual(len(set(svgs)), len(svgs))
        self.assertEqual(svgs, [paint_redbull(entry) for entry in redbull.YEARS])

    def test_every_discipline_can_be_painted(self):
        for discipline in redbull.DISCIPLINES:
            with self.subTest(discipline=discipline):
                entry = redbull.Year(2040, discipline, "Test", "c", (redbull.Exploit("<b>", "t", "x"),), "o")
                svg = paint_redbull(entry)
                self.assertTrue(svg.startswith("<svg"))
                self.assertIn("&lt;b&gt;", svg)
                self.assertNotIn("<b>", svg)

    def test_unknown_years_have_no_painting(self):
        for url in ("/toiles/2005.svg", "/toiles/2047.svg"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_paintings_refuse_writes(self):
        self.assertEqual(self.client.post("/toiles/2012.svg").status_code, 405)

    def test_memory_limit_is_never_shown(self):
        for page in (self.response, self.client.get("/toiles/2026.svg"), self.client.get("/toiles/2035.svg")):
            self.assertNotContains(page, "300 Mo")
            self.assertNotContains(page, "300 Mo")
        self.assertNotContains(self.response, "data-wings-gauge")

    def test_no_can_emblem_and_two_fonts_only(self):
        self.assertNotContains(self.response, "🥫")
        self.assertNotContains(self.response, "can-metal")
        self.assertContains(self.response, 'class="hero-wordmark"')
        css = "".join(
            (settings.BASE_DIR / "museum/static/museum/css" / name).read_text(encoding="utf-8")
            for name in ("museum.css", "gallery.css", "redbull-theme.css")
        )
        families = {f.strip() for f in re.findall(r'font-family:\s*"([^"]+)"', css)}
        self.assertEqual(families, {"Barlow", "Barlow Condensed"})

    def test_gallery_is_built_once_per_process(self):
        self.assertIs(self.client.get(HOME).context["years"], self.response.context["years"])

    def test_rooms_are_read_once_then_reused(self):
        with self.assertNumQueries(1):  # seul le livre d'or est lu à chaque visite
            self.client.get(HOME)

    def test_editing_an_exhibit_refreshes_the_rooms(self):
        exhibit = Exhibit.objects.get(slug="stratos")
        exhibit.title = "Red Bull Stratos, le saut du siècle"
        exhibit.save()
        self.assertContains(self.client.get(HOME), "Red Bull Stratos, le saut du siècle")

    def test_no_fallback_list_or_idle_timer_work_is_needed_server_side(self):
        # La frise de secours existe pour les visiteurs sans JavaScript ; gallery.js la retire sinon.
        self.assertContains(self.response, "data-timeline-list")


class ChronicleTests(TestCase):
    """Les chroniques de la Nuit de l'Info restent en base, même si la galerie raconte Red Bull."""

    def test_every_edition_from_2007_to_2026_has_a_chronicle(self):
        years = set(YearChronicle.objects.filter(year__lte=2026).values_list("year", flat=True))
        self.assertEqual(years, set(range(2007, 2027)))
        self.assertTrue(all(c.night_subject for c in YearChronicle.objects.filter(year__lte=2026)))

    def test_editions_are_numbered_from_2007(self):
        self.assertEqual(YearChronicle.objects.get(year=2007).edition_label, "1re Nuit de l'Info")
        self.assertEqual(YearChronicle.objects.get(year=2016).edition, 10)
        self.assertEqual(YearChronicle.objects.get(year=2026).edition, 20)



class SearchTests(TestCase):
    def test_search_section_only_appears_when_searching(self):
        self.assertNotContains(self.client.get(HOME), 'id="recherche"')

    def test_search_finds_an_exhibit_and_links_to_its_card(self):
        response = self.client.get(HOME, {"q": "stratos"})
        self.assertContains(response, 'id="recherche"')
        self.assertContains(response, 'href="#reussite-stratos"')

    def test_search_ignores_case_with_accents(self):
        results = self.client.get(HOME, {"q": "ÉCURIE"}).context["results"]
        self.assertTrue(results)
        self.assertTrue(all("écurie" in (e.who + e.title + e.summary + e.description).casefold() for e in results))

    def test_search_without_results(self):
        response = self.client.get(HOME, {"q": "zzzzzz"})
        self.assertEqual(response.context["results"], [])
        self.assertContains(response, "Aucun exploit ne correspond")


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
