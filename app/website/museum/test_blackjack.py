"""La table de blackjack du hall de la Galerie du Temps (les règles du jeu sont testées avec Node : museum/jstests)."""

from django.test import TestCase

HOME = "/"


class BlackjackTableTests(TestCase):
    def setUp(self):
        self.html = self.client.get(HOME).content.decode()

    def section(self, start_marker, end_marker):
        start = self.html.index(start_marker)
        return self.html[start : self.html.index(end_marker, start)]

    def test_table_stands_in_the_entrance_hall(self):
        hall = self.section('data-kind="entrance"', 'data-kind="bay"')
        self.assertIn("data-bj-table", hall)
        self.assertIn('aria-haspopup="dialog"', hall)
        self.assertEqual(self.html.count("data-bj-table"), 1)

    def test_game_dialog_has_every_control(self):
        game = self.section("data-bj-dialog", "</dialog>")
        for hook in ("data-bj-balance", "data-bj-deal", "data-bj-clear", 'data-bj-action="hit"',
                     'data-bj-action="stand"', 'data-bj-action="double"', 'data-bj-action="split"',
                     'data-bj-insure="yes"', "data-bj-leave", "data-bj-help-open", "data-bj-stack",
                     "data-bj-sound"):
            with self.subTest(hook=hook):
                self.assertIn(hook, game)
        self.assertEqual(game.count('data-bj-chip="'), 4)

    def test_help_button_opens_a_rule_sheet(self):
        game = self.section("data-bj-dialog", "</dialog>")
        self.assertIn(">Aide</button>", game)
        self.assertIn('aria-controls="bj-rules"', game)
        rules = self.section('id="bj-rules"', "</aside>")
        for rule in ("3 pour 2", "reste sur un 17 souple", "Doubler", "Séparer", "Assurance", "1 000 jetons"):
            with self.subTest(rule=rule):
                self.assertIn(rule, rules)

    def test_scripts_and_styles_are_loaded_in_order(self):
        engine = self.html.index("museum/js/blackjack-engine.js")
        sound = self.html.index("museum/js/blackjack-sound.js")
        game = self.html.index("museum/js/blackjack.js")
        self.assertLess(engine, game)
        self.assertLess(sound, game)
        self.assertIn("museum/css/blackjack.css", self.html)

    def test_scripts_and_styles_carry_a_version_so_browsers_never_run_stale_code(self):
        # Sans version, un navigateur peut garder l'ancien gallery.js : la table ne réagit alors pas au clic.
        import re

        links = re.findall(r'(?:src|href)="(/static/museum/(?:js|css)/[^"]+)"', self.html)
        self.assertTrue(links)
        for link in links:
            with self.subTest(link=link):
                self.assertRegex(link, r"\?v=\d+$")

    def test_table_respects_the_content_security_policy(self):
        game = self.section("data-bj-dialog", "</dialog>")
        table = self.section("data-bj-table", "</button>")
        for markup in (game, table):
            self.assertNotIn("style=", markup)
            self.assertNotIn("onclick", markup)
