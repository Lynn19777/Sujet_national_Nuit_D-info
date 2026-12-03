// Chargé de façon synchrone dans <head> : applique les préférences d'affichage
// avant le premier rendu, pour éviter tout clignotement.
(function () {
  var root = document.documentElement;
  root.classList.add("js");
  try {
    var prefs = JSON.parse(localStorage.getItem("musee-prefs") || "{}");
    Object.keys(prefs).forEach(function (name) {
      if (prefs[name]) root.classList.add("pref-" + name);
    });
  } catch (error) {
    // Stockage indisponible (navigation privée stricte) : on garde l'affichage par défaut.
  }
})();
