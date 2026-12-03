from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

FIRST_YEAR = 2006
LAST_YEAR = 2046


def landing_anchor(anchor):
    """Tout le musée tient sur une seule page : chaque objet y a son ancre."""
    return f"{reverse('museum:home')}#{anchor}"


class Theme(models.TextChoices):
    COSMOS = "cosmos", "Cosmos"
    VIVANT = "vivant", "Vivant"
    PLANETE = "planete", "Planète"
    NUMERIQUE = "numerique", "Numérique"
    ENSEMBLE = "ensemble", "Vivre ensemble"
    CURIOSITES = "curiosites", "Curiosités"


class Origin(models.TextChoices):
    """D'où viennent les réussites, d'après le sujet de la Nuit de l'Info 2026."""

    SAVANT = "savant", "Savant un peu fou"
    LEPINE = "lepine", "Inventeur du concours Lépine"
    COLLECTIF = "collectif", "Collectif passionné"
    EQUIPE = "equipe", "Équipe engagée"
    HASARD = "hasard", "Hasard heureux"


class Memory(models.TextChoices):
    HISTOIRE = "histoire", "Histoire vérifiée"
    FUTUR = "futur", "Souvenir du futur"


class Room(models.Model):
    """Une salle thématique du musée."""

    name = models.CharField("nom", max_length=80)
    slug = models.SlugField(unique=True)
    tagline = models.CharField("accroche", max_length=120)
    description = models.TextField()
    theme = models.CharField("thème visuel", max_length=20, choices=Theme.choices)
    icon = models.CharField("icône (emoji)", max_length=8)
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "salle thématique"
        verbose_name_plural = "salles thématiques"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return landing_anchor(f"salle-{self.slug}")


class Exhibit(models.Model):
    """Une réussite de l'Humanité exposée dans le musée."""

    title = models.CharField("titre", max_length=120)
    slug = models.SlugField(unique=True)
    year = models.PositiveSmallIntegerField(
        "année",
        validators=[MinValueValidator(FIRST_YEAR), MaxValueValidator(LAST_YEAR)],
    )
    room = models.ForeignKey(
        Room, on_delete=models.PROTECT, related_name="exhibits", verbose_name="salle"
    )
    origin = models.CharField("origine", max_length=20, choices=Origin.choices)
    memory = models.CharField(
        "nature",
        max_length=20,
        choices=Memory.choices,
        help_text="« Histoire vérifiée » pour les faits réels, « Souvenir du futur » pour la fiction.",
    )
    icon = models.CharField("icône (emoji)", max_length=8)
    who = models.CharField("qui ?", max_length=200)
    place = models.CharField("où ?", max_length=120, blank=True)
    summary = models.CharField("résumé", max_length=300)
    description = models.TextField()
    impact = models.TextField("ce que ça a changé")
    is_featured = models.BooleanField("à la une", default=False)

    class Meta:
        ordering = ["year", "title"]
        verbose_name = "réussite"
        verbose_name_plural = "réussites"

    def __str__(self):
        return f"{self.year} — {self.title}"

    def get_absolute_url(self):
        return landing_anchor(f"reussite-{self.slug}")

    @property
    def is_future(self):
        return self.memory == Memory.FUTUR


class Collection(models.Model):
    """Une collection insolite qui traverse les salles."""

    name = models.CharField("nom", max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField("icône (emoji)", max_length=8)
    description = models.TextField()
    exhibits = models.ManyToManyField(
        Exhibit, related_name="collections", blank=True, verbose_name="réussites"
    )
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "collection insolite"
        verbose_name_plural = "collections insolites"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return landing_anchor(f"collection-{self.slug}")


class Exhibition(models.Model):
    """Une exposition, permanente ou éphémère."""

    class Kind(models.TextChoices):
        PERMANENTE = "permanente", "Exposition permanente"
        EPHEMERE = "ephemere", "Exposition éphémère"

    class Status(models.TextChoices):
        OUVERTE = "ouverte", "Ouverte"
        A_VENIR = "a_venir", "À venir"
        TERMINEE = "terminee", "Terminée"

    title = models.CharField("titre", max_length=120)
    slug = models.SlugField(unique=True)
    kind = models.CharField("type", max_length=20, choices=Kind.choices)
    summary = models.CharField("résumé", max_length=300)
    description = models.TextField()
    starts_at = models.DateTimeField("ouverture", null=True, blank=True)
    ends_at = models.DateTimeField("fermeture", null=True, blank=True)
    exhibits = models.ManyToManyField(
        Exhibit, related_name="exhibitions", blank=True, verbose_name="réussites"
    )
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "exposition"
        verbose_name_plural = "expositions"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return landing_anchor(f"exposition-{self.slug}")

    def status_at(self, moment):
        if self.kind == self.Kind.PERMANENTE:
            return self.Status.OUVERTE
        if self.starts_at and moment < self.starts_at:
            return self.Status.A_VENIR
        if self.ends_at and moment >= self.ends_at:
            return self.Status.TERMINEE
        return self.Status.OUVERTE

    @property
    def status(self):
        return self.status_at(timezone.now())

    @property
    def status_label(self):
        return self.Status(self.status).label


class GuidedTour(models.Model):
    """Une visite guidée, commentée par Mémo, le guide qui se souvient du futur."""

    title = models.CharField("titre", max_length=120)
    slug = models.SlugField(unique=True)
    audience = models.CharField("public", max_length=60)
    duration_minutes = models.PositiveSmallIntegerField("durée (minutes)")
    summary = models.CharField("résumé", max_length=300)
    intro = models.TextField("introduction du guide")
    outro = models.TextField("conclusion du guide")
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "visite guidée"
        verbose_name_plural = "visites guidées"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return landing_anchor(f"visite-{self.slug}")


class TourStop(models.Model):
    tour = models.ForeignKey(
        GuidedTour, on_delete=models.CASCADE, related_name="stops", verbose_name="visite"
    )
    exhibit = models.ForeignKey(
        Exhibit, on_delete=models.CASCADE, related_name="tour_stops", verbose_name="réussite"
    )
    position = models.PositiveSmallIntegerField("étape n°")
    narration = models.TextField("commentaire du guide")

    class Meta:
        ordering = ["tour", "position"]
        constraints = [
            models.UniqueConstraint(fields=["tour", "position"], name="unique_stop_position"),
        ]
        verbose_name = "étape"
        verbose_name_plural = "étapes"

    def __str__(self):
        return f"{self.tour} — étape {self.position}"

    def get_absolute_url(self):
        return landing_anchor(f"etape-{self.tour.slug}-{self.position}")


class GuestbookEntry(models.Model):
    """Un message laissé par une visiteuse ou un visiteur dans le livre d'or."""

    name = models.CharField("signature", max_length=60, blank=True)
    message = models.TextField(max_length=500)
    created_at = models.DateTimeField("date", auto_now_add=True)
    is_visible = models.BooleanField("visible", default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "message du livre d'or"
        verbose_name_plural = "livre d'or"

    def __str__(self):
        return f"{self.display_name} : {self.message[:40]}"

    @property
    def display_name(self):
        return self.name or "Anonyme du futur"


FIRST_NIGHT = 2007  # première Nuit de l'Info : 6-7 décembre 2007
PRESENT_YEAR = 2026  # l'année d'où partent les Nuitudiants


class YearChronicle(models.Model):
    """
    La chronique d'une année, lue au dos de son tableau dans la Galerie du Temps :
    ce qui se passait, ce qui allait suivre, et la Nuit de l'Info de cette année-là.
    Les chiffres des éditions 2007-2025 viennent des archives officielles (nuitdelinfo.com/archives).
    """

    year = models.PositiveSmallIntegerField(
        "année", unique=True, validators=[MinValueValidator(FIRST_YEAR), MaxValueValidator(LAST_YEAR)]
    )
    context = models.TextField("ce qui se passait")
    outlook = models.TextField("ce qui allait suivre / ce qui est attendu")
    night_subject = models.CharField("sujet de la Nuit", max_length=300, blank=True)
    night_partner = models.CharField("sujet lié à", max_length=200, blank=True)
    night_dates = models.CharField("dates de la Nuit", max_length=200, blank=True)
    night_icon = models.CharField("icône de la Nuit (emoji)", max_length=8, blank=True)
    participants = models.PositiveIntegerField(null=True, blank=True)
    teams = models.PositiveIntegerField("équipes", null=True, blank=True)
    sites = models.PositiveIntegerField("sites participants", null=True, blank=True)
    schools = models.PositiveIntegerField("écoles", null=True, blank=True)
    challenges = models.PositiveIntegerField("défis", null=True, blank=True)
    night_note = models.TextField("à retenir de cette Nuit", blank=True)

    class Meta:
        ordering = ["year"]
        verbose_name = "chronique d'une année"
        verbose_name_plural = "chroniques des années"

    def __str__(self):
        return f"Chronique {self.year}"

    @property
    def is_future(self):
        return self.year > PRESENT_YEAR

    @property
    def edition(self):
        """Numéro de l'édition de la Nuit de l'Info, annuelle depuis 2007 (2026 = 20e)."""
        return self.year - FIRST_NIGHT + 1 if self.year >= FIRST_NIGHT else None

    @property
    def edition_label(self):
        number = self.edition
        if number is None:
            return ""
        return f"{number}{'re' if number == 1 else 'e'} Nuit de l'Info"

    @property
    def has_night_record(self):
        return bool(self.night_subject)
