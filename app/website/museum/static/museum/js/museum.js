// Musée des réussites de l'Humanité : petites améliorations progressives.
// Tout le contenu reste accessible sans ce script.
(function () {
  "use strict";

  var root = document.documentElement;
  var liveRegion = document.getElementById("live-region");

  function announce(message) {
    if (!liveRegion) return;
    liveRegion.textContent = "";
    window.setTimeout(function () { liveRegion.textContent = message; }, 50);
  }

  function readStore(key, fallback) {
    try {
      var value = localStorage.getItem(key);
      return value ? JSON.parse(value) : fallback;
    } catch (error) {
      return fallback;
    }
  }

  function writeStore(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      // Stockage indisponible : la préférence vaut pour cette page seulement.
    }
  }

  // ---------- Préférences d'affichage ----------
  var prefs = readStore("musee-prefs", {});
  var prefInputs = document.querySelectorAll("[data-pref]");

  prefInputs.forEach(function (input) {
    var name = input.getAttribute("data-pref");
    input.checked = Boolean(prefs[name]);
    input.addEventListener("change", function () {
      prefs[name] = input.checked;
      root.classList.toggle("pref-" + name, input.checked);
      writeStore("musee-prefs", prefs);
      announce(input.parentElement.textContent.trim() + (input.checked ? " : activé" : " : désactivé"));
    });
  });

  var resetButton = document.querySelector("[data-prefs-reset]");
  if (resetButton) {
    resetButton.addEventListener("click", function () {
      prefInputs.forEach(function (input) {
        input.checked = false;
        root.classList.remove("pref-" + input.getAttribute("data-pref"));
      });
      prefs = {};
      writeStore("musee-prefs", prefs);
      announce("Préférences d'affichage réinitialisées");
    });
  }

  // ---------- Souvenirs du futur qui s'effacent ----------
  var memoryStart = document.body.getAttribute("data-memory-start");
  var memoryEnd = document.body.getAttribute("data-memory-end");
  var revived = readStore("musee-souvenirs-ravives", []);

  function markRevived(slug) {
    document.querySelectorAll('[data-memory="' + slug + '"]').forEach(function (element) {
      element.classList.add("is-revived");
    });
    document.querySelectorAll('[data-revive="' + slug + '"]').forEach(function (button) {
      button.textContent = "Souvenir ravivé";
      button.disabled = true;
    });
  }

  revived.forEach(markRevived);

  // Délégation : les boutons insérés plus tard (cartels de la galerie) fonctionnent aussi.
  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-revive]");
    if (!button) return;
    var slug = button.getAttribute("data-revive");
    if (revived.indexOf(slug) === -1) {
      revived.push(slug);
      writeStore("musee-souvenirs-ravives", revived);
    }
    markRevived(slug);
    announce("Souvenir ravivé : il ne s'effacera plus.");
  });
  document.addEventListener("museum:content", function () { revived.forEach(markRevived); });

  var lastPercent = null;
  function updateMemory() {
    if (!memoryStart || !memoryEnd) return;
    var start = new Date(memoryStart);
    var end = new Date(memoryEnd);
    var now = new Date();
    var remaining;

    if (now < start) {
      remaining = 1;
    } else if (now >= end) {
      remaining = 0;
    } else {
      remaining = (end - now) / (end - start);
    }

    var percent = Math.round(remaining * 100);
    if (percent !== lastPercent) {
      lastPercent = percent;
      root.style.setProperty("--memory", (percent / 100).toFixed(2));
    }
  }

  updateMemory();
  window.setInterval(updateMemory, 60000);

  var navigation = window.performance.getEntriesByType("navigation")[0];
  var isReload = navigation ? navigation.type === "reload"
    : window.performance.navigation && window.performance.navigation.type === 1;
  if (isReload) {
    window.history.replaceState(null, "", window.location.pathname + window.location.search);
    window.addEventListener("pageshow", function () {
      window.scrollTo(0, 0);
    }, { once: true });
  }

  // ---------- Page unique : ouvrir le bloc visé par une ancre ----------
  // Un lien vers une pièce rangée dans un <details> fermé l'ouvre avant d'y défiler.
  function revealTarget() {
    var id = decodeURIComponent(window.location.hash.slice(1));
    var target = id && document.getElementById(id);
    if (!target) return;
    var opened = false;
    var details = target.closest("details");
    while (details) {
      if (!details.open) {
        details.open = true;
        opened = true;
      }
      details = details.parentElement && details.parentElement.closest("details");
    }
    // Une pièce : déplier aussi sa fiche « En savoir plus ».
    var more = target.matches("article") && target.querySelector(":scope details.more");
    if (more && !more.open) {
      more.open = true;
      opened = true;
    }
    if (opened) target.scrollIntoView();
    // Le focus clavier suit le saut : on reprend la lecture là où le lien a mené.
    if (target !== document.activeElement && !target.contains(document.activeElement)) {
      if (!target.matches("a, button, input, select, textarea, summary, [tabindex]")) target.setAttribute("tabindex", "-1");
      target.focus({ preventScroll: true });
    }
  }

  window.addEventListener("hashchange", revealTarget);
  document.addEventListener("click", function (event) {
    var link = event.target.closest('a[href^="#"]');
    // Un clic sur l'ancre déjà active ne déclenche pas « hashchange ».
    if (link && link.getAttribute("href") === window.location.hash) window.setTimeout(revealTarget, 0);
  });
  revealTarget();

  // ---------- Menu : signaler la section en cours de lecture ----------
  var spyLinks = document.querySelectorAll("[data-spy]");
  if ("IntersectionObserver" in window && spyLinks.length) {
    // Chaque section a deux liens : le menu du haut et le point à droite de l'écran.
    var linkFor = {};
    spyLinks.forEach(function (link) {
      var id = link.getAttribute("data-spy");
      (linkFor[id] = linkFor[id] || []).push(link);
    });

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        spyLinks.forEach(function (link) {
          link.classList.remove("is-active");
          link.removeAttribute("aria-current");
        });
        (linkFor[entry.target.id] || []).forEach(function (link) {
          link.classList.add("is-active");
          if (!link.closest("[aria-hidden]")) link.setAttribute("aria-current", "location");
        });
      });
    }, { rootMargin: "-35% 0px -60% 0px" });

    // L'accueil et la recherche n'ont pas d'entrée de menu : y revenir efface la surbrillance.
    Object.keys(linkFor).concat(["accueil", "recherche"]).forEach(function (id) {
      var section = document.getElementById(id);
      if (section) observer.observe(section);
    });
  }
})();
