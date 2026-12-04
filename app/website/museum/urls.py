from django.urls import path

from . import views

app_name = "museum"

# Tout le musée tient sur une seule page d'accueil, découpée en sections à ancres.
urlpatterns = [
    path("", views.landing, name="home"),
    # Les tableaux de la Galerie des Ailes, une image SVG par année (chargées à la demande).
    path("toiles/<int:year>.svg", views.toile, name="toile"),
]
