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

  document.querySelectorAll("[data-revive]").forEach(function (button) {
    button.addEventListener("click", function () {
      var slug = button.getAttribute("data-revive");
      if (revived.indexOf(slug) === -1) {
        revived.push(slug);
        writeStore("musee-souvenirs-ravives", revived);
      }
      markRevived(slug);
      announce("Souvenir ravivé : il ne s'effacera plus.");
    });
  });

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

    var percent = Math.round(remaining * 100);
    bar.querySelector("[data-memory-percent]").textContent = percent + " %";
    bar.querySelector("[data-memory-status]").textContent = status;
    bar.querySelector("[data-memory-progress]").value = percent;
    root.style.setProperty("--memory", remaining.toFixed(3));
  }

  updateMemory();
  window.setInterval(updateMemory, 30000);

  // ---------- Audioguide (synthèse vocale du navigateur) ----------
  var speakButtons = document.querySelectorAll("[data-speak]");
  if ("speechSynthesis" in window && speakButtons.length) {
    var activeButton = null;

    var restoreSpeakButton = function (button) {
      button.textContent = button.getAttribute("data-label");
      button.setAttribute("aria-pressed", "false");
    };

    speakButtons.forEach(function (button) {
      button.setAttribute("data-label", button.textContent);
      button.setAttribute("aria-pressed", "false");
      button.closest(".speech-controls").hidden = false;

      button.addEventListener("click", function () {
        var wasActive = activeButton === button;
        window.speechSynthesis.cancel();
        if (activeButton) restoreSpeakButton(activeButton);
        activeButton = null;
        if (wasActive) return;

        var text = button.getAttribute("data-speak").split(" ").map(function (id) {
          var element = document.getElementById(id);
          return element ? element.textContent.trim() : "";
        }).join(" ");

        var utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = "fr-FR";
        utterance.rate = 0.95;
        utterance.onend = function () {
          if (activeButton === button) {
            restoreSpeakButton(button);
            activeButton = null;
          }
        };
        activeButton = button;
        button.textContent = "Arrêter la lecture";
        button.setAttribute("aria-pressed", "true");
        window.speechSynthesis.speak(utterance);
      });
    });

    window.addEventListener("pagehide", function () { window.speechSynthesis.cancel(); });
  }

  // ---------- Page unique : ouvrir le bloc visé par une ancre ----------
  // Un lien vers une pièce ou une étape rangée dans un <details> fermé l'ouvre avant d'y défiler.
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
    var linkFor = {};
    spyLinks.forEach(function (link) { linkFor[link.getAttribute("data-spy")] = link; });

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        spyLinks.forEach(function (link) {
          link.classList.remove("is-active");
          link.removeAttribute("aria-current");
        });
        var active = linkFor[entry.target.id];
        if (active) {
          active.classList.add("is-active");
          active.setAttribute("aria-current", "location");
        }
      });
    }, { rootMargin: "-35% 0px -60% 0px" });

    // L'accueil et la recherche n'ont pas d'entrée de menu : y revenir efface la surbrillance.
    Object.keys(linkFor).concat(["accueil", "recherche"]).forEach(function (id) {
      var section = document.getElementById(id);
      if (section) observer.observe(section);
    });
  }
})();
