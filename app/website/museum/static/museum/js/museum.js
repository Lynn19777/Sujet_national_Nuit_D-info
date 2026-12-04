// Musée des Ailes (exploits Red Bull) : petites améliorations progressives.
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
  var bar = document.getElementById("memory-bar");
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

  function formatTime(date) {
    return date.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Paris" })
      .replace(":", " h ");
  }

  function updateMemory() {
    if (!bar) return;
    var start = new Date(bar.getAttribute("data-start"));
    var end = new Date(bar.getAttribute("data-end"));
    var now = new Date();
    var remaining;
    var status;

    if (now < start) {
      remaining = 1;
      status = "intacts : la Nuit de l'Info n'a pas encore commencé.";
    } else if (now >= end) {
      remaining = 0;
      status = "effacés au lever du jour… heureusement, le musée les a conservés.";
    } else {
      remaining = (end - now) / (end - start);
      status = "ils s'effacent peu à peu, jusqu'à " + formatTime(end) + ".";
    }

    // Le compte à rebours bouge chaque seconde, mais l'effacement ne change que d'un pour cent toutes
    // les neuf minutes environ : on ne touche à la page entière que lorsque la valeur change vraiment.
    var percent = Math.round(remaining * 100);
    if (percent !== lastPercent) {
      lastPercent = percent;
      bar.querySelector("[data-memory-percent]").textContent = percent + " %";
      bar.querySelector("[data-memory-status]").textContent = status;
      bar.querySelector("[data-memory-progress]").value = percent;
      root.style.setProperty("--memory", (percent / 100).toFixed(2));
    }
    updateClocks(start, end, now);
  }
  var lastPercent = null;

  // Compte à rebours façon « craie », comme sur le site de la Nuit de l'Info : 04h26min22.
  var since = bar && bar.querySelector("[data-night-elapsed]");
  var until = bar && bar.querySelector("[data-night-remaining]");
  var sinceLabel = bar && bar.querySelector("[data-night-since]");
  var untilLabel = bar && bar.querySelector("[data-night-until]");

  function chalk(element, milliseconds) {
    var total = Math.max(0, Math.floor(milliseconds / 1000));
    var parts = [
      [Math.floor(total / 3600), "h"],
      [Math.floor(total / 60) % 60, "min"],
      [total % 60, ""]
    ];
    var nodes = [];
    parts.forEach(function (part) {
      nodes.push(document.createTextNode(String(part[0]).padStart(2, "0")));
      if (part[1]) {
        var unit = document.createElement("span");
        unit.className = "u";
        unit.textContent = part[1];
        nodes.push(unit);
      }
    });
    element.replaceChildren.apply(element, nodes);
  }

  function updateClocks(start, end, now) {
    if (!since || !until || !barShown()) return; // barre masquée : inutile de reconstruire les chiffres
    if (now < start) {
      sinceLabel.textContent = "La Nuit commence dans";
      chalk(since, start - now);
      untilLabel.textContent = "Elle durera";
      chalk(until, end - start);
    } else if (now < end) {
      sinceLabel.textContent = "La Nuit a commencé depuis";
      chalk(since, now - start);
      untilLabel.textContent = "Plus que";
      chalk(until, end - now);
    } else {
      sinceLabel.textContent = "La Nuit a duré";
      chalk(since, end - start);
      untilLabel.textContent = "Terminée depuis";
      chalk(until, now - end);
    }
  }

  // Défi « Prends tes ailes ! » : pas de minuterie inutile. La barre du compte à rebours n'est mise à jour
  // chaque seconde que si elle est affichée ; sinon, une fois par minute suffit pour l'effacement des souvenirs
  // (1 % toutes les neuf minutes). Onglet caché : plus rien ne tourne.
  var memoryTimer = 0;
  function barShown() {
    return Boolean(bar && bar.getClientRects().length);
  }
  function tickMemory() {
    memoryTimer = 0;
    updateMemory();
    if (!document.hidden) memoryTimer = window.setTimeout(tickMemory, barShown() ? 1000 : 60000);
  }
  document.addEventListener("visibilitychange", function () {
    window.clearTimeout(memoryTimer);
    memoryTimer = 0;
    if (!document.hidden) tickMemory();
  });
  tickMemory();

  // Les décors animés (ciel du héros, aube du pied de page) s'arrêtent dès qu'ils quittent l'écran.
  if ("IntersectionObserver" in window) {
    var resting = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { entry.target.classList.toggle("is-resting", !entry.isIntersecting); });
    });
    document.querySelectorAll(".hero, .site-footer").forEach(function (element) { resting.observe(element); });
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

  // ---------- Défi Red Bull : mode Prends tes ailes ----------
  var liteButton = document.querySelector("[data-redbull-lite]");
  var liteStatus = document.querySelector("[data-redbull-status]");
  var liteLabel = document.querySelector("[data-redbull-label]");

  function memoryReport() {
    return "Vol léger actif : décorations 3D réduites et animations suspendues.";
  }

  function setLiteMode(enabled, announceChange) {
    root.classList.toggle("redbull-lite", enabled);
    root.classList.toggle("pref-no-motion", enabled);
    root.classList.toggle("pref-no-fade", enabled);
    if (liteButton) {
      liteButton.setAttribute("aria-pressed", enabled ? "true" : "false");
      if (liteLabel) liteLabel.textContent = enabled ? "Désactiver le mode léger" : "Mode Prends tes ailes";
    }
    if (liteStatus) liteStatus.textContent = enabled ? memoryReport() : "Vol léger : la galerie s'allège encore pour les appareils modestes.";
    writeStore("musee-redbull-lite", enabled);
    if (announceChange) announce(enabled ? "Mode Prends tes ailes activé." : "Mode Prends tes ailes désactivé.");
  }

  if (liteButton) {
    setLiteMode(readStore("musee-redbull-lite", false), false);
    liteButton.addEventListener("click", function () {
      setLiteMode(!root.classList.contains("redbull-lite"), true);
    });
  }
})();
