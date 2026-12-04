"""
{% versioned_static 'museum/js/gallery.js' %} : l'adresse du fichier, suivie de sa date de modification
(« …/gallery.js?v=1796355045 »).

Sans cela, le navigateur garde parfois une ancienne copie d'un script après une mise à jour (le serveur
n'envoie pas de consigne de cache) : la page neuve tourne alors avec l'ancien code. Dès qu'un fichier change,
son adresse change, et le navigateur va chercher la nouvelle version ; les autres restent en cache.
"""

import os

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()

_locations = {}


def _location(path):
    """Chemin du fichier sur le disque (mis en mémoire : on ne le cherche qu'une fois)."""
    if path not in _locations:
        found = finders.find(path)
        if not found and settings.STATIC_ROOT:
            candidate = os.path.join(settings.STATIC_ROOT, path)
            found = candidate if os.path.exists(candidate) else None
        _locations[path] = found
    return _locations[path]


@register.simple_tag
def versioned_static(path):
    url = static(path)
    location = _location(path)
    if not location:
        return url
    try:
        version = int(os.stat(location).st_mtime)
    except OSError:
        return url
    return f"{url}?v={version}"
