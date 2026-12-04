// Roulette de découvertes : un bandit bayésien personnalise les tirages par peinture.
(function () {
  "use strict";

  var section = document.querySelector("[data-casino]");
  if (!section) return;

  var STORAGE_KEY = "musee-casino-v2";
  var LEGACY_STORAGE_KEY = "musee-casino-v1";
  var SVG_NS = "http://www.w3.org/2000/svg";
  var exhibits = Array.prototype.slice.call(document.querySelectorAll("[data-casino-exhibit]")).map(function (card, index) {
    return {
      index: index,
      slug: card.getAttribute("data-casino-slug"),
      theme: card.getAttribute("data-casino-theme"),
      room: card.getAttribute("data-casino-room"),
      title: card.querySelector(".card-title").textContent.trim(),
      summary: card.querySelector(".card-body > p:not(.card-meta):not(.badges)").textContent.trim(),
      icon: card.querySelector(".card-art").textContent.trim(),
      href: "#" + card.id
    };
  });
  if (!exhibits.length) return;

  var wheel = section.querySelector("[data-casino-wheel]");
  var sectors = section.querySelector("[data-casino-sectors]");
  var studs = section.querySelector("[data-casino-studs]");
  var countDisplay = section.querySelector("[data-casino-count]");
  var inventory = section.querySelector("[data-casino-inventory]");
  var inventoryLabel = section.querySelector("[data-casino-inventory-label]");
  var odds = section.querySelector("[data-casino-odds]");
  var spinButton = section.querySelector("[data-casino-spin]");
  var resetButton = section.querySelector("[data-casino-reset]");
  var status = section.querySelector("[data-casino-status]");
  var result = section.querySelector("[data-casino-result]");
  var roomLabel = section.querySelector("[data-casino-room]");
  var art = section.querySelector("[data-casino-art]");
  var title = section.querySelector("[data-casino-title]");
  var summary = section.querySelector("[data-casino-summary]");
  var reason = section.querySelector("[data-casino-reason]");
  var link = section.querySelector("[data-casino-link]");
  var ratingButtons = Array.prototype.slice.call(section.querySelectorAll("[data-casino-rating]"));
  var wheelAngle = 0;
  var slotAngle = 360 / exhibits.length;
  var state = readState();
  var currentPick = null;
  var currentChance = 0;
  var ratingGiven = true;
  var isSpinning = false;
  var spinFallback = null;
  var spinEndHandler = null;

  function emptyBelief() {
    return { liked: 0, disliked: 0 };
  }

  function initialState() {
    var beliefs = {};
    exhibits.forEach(function (exhibit) { beliefs[exhibit.slug] = emptyBelief(); });
    return { beliefs: beliefs, totalRatings: 0 };
  }

  function isBelief(belief) {
    return belief && Number.isInteger(belief.liked) && belief.liked >= 0
      && Number.isInteger(belief.disliked) && belief.disliked >= 0;
  }

  function migrateLegacyState(saved) {
    if (!saved || saved.version !== 1 || !saved.beliefs) return null;
    var migrated=initialState();
    exhibits.forEach(function (exhibit) {
      var themeBelief = saved.beliefs[exhibit.theme];
      if (isBelief(themeBelief)) migrated.beliefs[exhibit.slug] = {
        liked: themeBelief.liked,
        disliked: themeBelief.disliked
      };
    });
    migrated.totalRatings = Array.isArray(saved.rated) ? saved.rated.length : 0;
    return migrated;
  }

  function readState() {
    try {
      var saved = JSON.parse(window.localStorage.getItem(STORAGE_KEY));
      if (saved && saved.version === 2 && saved.beliefs
        && Number.isInteger(saved.totalRatings) && saved.totalRatings >= 0) {
        exhibits.forEach(function (exhibit) {
          var belief = saved.beliefs[exhibit.slug];
          if (belief && !isBelief(belief)) throw new Error("État de roulette invalide");
          if (!belief) saved.beliefs[exhibit.slug] = emptyBelief();
        });
        return { beliefs: saved.beliefs, totalRatings: saved.totalRatings };
      }
      var legacy = JSON.parse(window.localStorage.getItem(LEGACY_STORAGE_KEY));
      return migrateLegacyState(legacy) || initialState();
    } catch (error) {
      return initialState();
    }
  }

  function save() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({
        version: 2,
        beliefs: state.beliefs,
        totalRatings: state.totalRatings
      }));
    } catch (error) {
      status.textContent = "Le stockage local est indisponible : vos préférences ne seront pas conservées après cette visite.";
    }
  }

  function randomUnit() {
    if (window.crypto && window.crypto.getRandomValues) {
      var values = new Uint32Array(1);
      window.crypto.getRandomValues(values);
      return (values[0] + 1) / 4294967297;
    }
    return Math.random();
  }

  function gammaInteger(shape) {
    var product = 1;
    for (var index = 0; index < shape; index += 1) product *= randomUnit();
    return -Math.log(product);
  }

  function samplePreference(exhibit) {
    var belief = state.beliefs[exhibit.slug];
    var alpha = belief.liked + 1;
    var beta = belief.disliked + 1;
    return gammaInteger(alpha) / (gammaInteger(alpha) + gammaInteger(beta));
  }

  function weightedChoice(options, weightOf) {
    var total = options.reduce(function (sum, option) { return sum + weightOf(option); }, 0);
    var cursor = randomUnit() * total;
    for (var index = 0; index < options.length - 1; index += 1) {
      cursor -= weightOf(options[index]);
      if (cursor < 0) return options[index];
    }
    return options[options.length - 1];
  }

  function svgElement(name, attributes) {
    var element = document.createElementNS(SVG_NS, name);
    Object.keys(attributes).forEach(function (key) {
      element.setAttribute(key, attributes[key]);
    });
    return element;
  }

  function pointAt(radius, angle) {
    return {
      x: 250 + Math.cos(angle) * radius,
      y: 250 + Math.sin(angle) * radius
    };
  }

  function buildWheel() {
    var innerRadius = 70;
    var outerRadius = 225;
    var labelRadius = 190;
    var labelSize = Math.max(12, Math.min(19, 600 / exhibits.length));
    exhibits.forEach(function (exhibit, index) {
      var centerAngle = -Math.PI / 2 + index * slotAngle * Math.PI / 180;
      var halfSlot = slotAngle * Math.PI / 360;
      var start = pointAt(innerRadius, centerAngle - halfSlot);
      var outerStart = pointAt(outerRadius, centerAngle - halfSlot);
      var outerEnd = pointAt(outerRadius, centerAngle + halfSlot);
      var innerEnd = pointAt(innerRadius, centerAngle + halfSlot);
      var largeArc = slotAngle > 180 ? 1 : 0;
      var pathData = "M " + start.x + " " + start.y
        + " L " + outerStart.x + " " + outerStart.y
        + " A " + outerRadius + " " + outerRadius + " 0 " + largeArc + " 1 " + outerEnd.x + " " + outerEnd.y
        + " L " + innerEnd.x + " " + innerEnd.y
        + " A " + innerRadius + " " + innerRadius + " 0 " + largeArc + " 0 " + start.x + " " + start.y + " Z";
      var path = svgElement("path", {
        d: pathData,
        class: "casino-wheel-sector " + (index === 0 ? "is-green" : (index % 2 ? "is-red" : "is-black"))
      });
      var tooltip = svgElement("title", {});
      tooltip.textContent = "Case " + (index + 1) + " : " + exhibit.title + " — " + exhibit.room;
      path.appendChild(tooltip);
      sectors.appendChild(path);

      var labelPoint = pointAt(labelRadius, centerAngle);
      var labelRotation = index * slotAngle;
      if (labelRotation > 90 && labelRotation < 270) labelRotation += 180;
      var label = svgElement("text", {
        x: labelPoint.x,
        y: labelPoint.y,
        class: "casino-wheel-number",
        "font-size": labelSize,
        transform: "rotate(" + labelRotation + " " + labelPoint.x + " " + labelPoint.y + ")"
      });
      label.textContent = String(index + 1);
      sectors.appendChild(label);

      var item = document.createElement("li");
      item.textContent = (index + 1) + ". " + exhibit.title + " — " + exhibit.room;
      inventory.appendChild(item);
    });

    for (var studIndex = 0; studIndex < 40; studIndex += 1) {
      var angle = -Math.PI / 2 + studIndex * Math.PI / 20;
      var studPoint = pointAt(233, angle);
      studs.appendChild(svgElement("circle", {
        cx: studPoint.x,
        cy: studPoint.y,
        r: 2.4,
        class: "casino-wheel-stud"
      }));
    }

    countDisplay.textContent = exhibits.length + " peintures en jeu";
    inventoryLabel.textContent = "Voir les " + exhibits.length + " peintures en jeu";
  }

  function revealResult() {
    if (!isSpinning) return;
    isSpinning = false;
    window.clearTimeout(spinFallback);
    if (spinEndHandler) wheel.removeEventListener("transitionend", spinEndHandler);
    spinEndHandler = null;
    spinButton.disabled = false;
    spinButton.textContent = "Faire tourner la roulette";
    resetButton.disabled = false;
    wheel.setAttribute("aria-busy", "false");

    roomLabel.textContent = "CASE " + (currentPick.index + 1) + " / " + exhibits.length + " · " + currentPick.room;
    art.textContent = currentPick.icon;
    title.textContent = currentPick.title;
    summary.textContent = currentPick.summary;
    reason.textContent = "Chaque peinture possède sa propre case. Vos avis sur cette œuvre influencent ses chances lors des prochains tours.";
    link.href = currentPick.href;
    result.hidden = false;
    odds.textContent = "Sélection parmi " + exhibits.length + " peintures. Le modèle a associé à cette case un poids de tirage de " + currentChance + " % pour ce tour.";
    status.textContent = "La roulette s'arrête sur la case " + (currentPick.index + 1) + " : " + currentPick.title + ".";
    ratingButtons.forEach(function (button) { button.disabled = false; });
  }

  function spin() {
    if (isSpinning) return;
    var sampled = {};
    exhibits.forEach(function (exhibit) { sampled[exhibit.slug] = samplePreference(exhibit); });
    var selected = weightedChoice(exhibits, function (exhibit) { return sampled[exhibit.slug]; });
    var score = sampled[selected.slug];
    var sum = exhibits.reduce(function (total, exhibit) { return total + sampled[exhibit.slug]; }, 0);
    currentChance = Math.round(score / sum * 100);
    currentPick = selected;
    ratingGiven = false;
    isSpinning = true;
    result.hidden = true;
    ratingButtons.forEach(function (button) { button.disabled = true; });
    spinButton.disabled = true;
    spinButton.textContent = "La roulette tourne…";
    resetButton.disabled = true;
    wheel.setAttribute("aria-busy", "true");

    var segmentCenter = selected.index * slotAngle;
    var alignment = (360 - segmentCenter) % 360;
    var minimumAngle = wheelAngle + 4 * 360;
    wheelAngle = Math.ceil((minimumAngle - alignment) / 360) * 360 + alignment;
    spinEndHandler = function onSpinEnd(event) {
      if (event.target !== wheel || event.propertyName !== "transform") return;
      revealResult();
    };
    wheel.addEventListener("transitionend", spinEndHandler);
    wheel.style.transform = "rotate(" + wheelAngle + "deg)";
    status.textContent = "La roulette tourne… La peinture gagnante sera révélée à son arrêt.";
    odds.textContent = "La roulette tourne. Découvrez la peinture gagnante quand la roue s'arrête.";
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches
      || document.documentElement.classList.contains("pref-no-motion");
    spinFallback = window.setTimeout(revealResult, reduceMotion ? 0 : 5000);
    save();
  }

  function rate(liked) {
    if (!currentPick || ratingGiven) return;
    var belief = state.beliefs[currentPick.slug];
    if (liked) belief.liked += 1;
    else belief.disliked += 1;
    state.totalRatings += 1;
    ratingGiven = true;
    ratingButtons.forEach(function (button) { button.disabled = true; });
    status.textContent = liked
      ? "Avis enregistré. L'IA donnera plus de poids à cette peinture dans les prochains tours."
      : "Avis enregistré. L'IA donnera moins de poids à cette peinture dans les prochains tours.";
    odds.textContent = "L'IA a appris de " + state.totalRatings + " avis sur des peintures précises. Vous pouvez relancer quand vous voulez.";
    save();
  }

  spinButton.addEventListener("click", spin);
  ratingButtons.forEach(function (button) {
    button.addEventListener("click", function () { rate(button.getAttribute("data-casino-rating") === "yes"); });
  });
  resetButton.addEventListener("click", function () {
    if (isSpinning) return;
    state = initialState();
    currentPick = null;
    ratingGiven = true;
    wheelAngle = 0;
    result.hidden = true;
    wheel.style.transform = "";
    ratingButtons.forEach(function (button) { button.disabled = true; });
    odds.textContent = "Chaque numéro correspond à une peinture. Vos avis, facultatifs, aident l'IA à personnaliser les prochains tours.";
    status.textContent = "Préférences réinitialisées. Chaque peinture a une chance d'être tirée.";
    save();
  });

  ratingButtons.forEach(function (button) { button.disabled = true; });
  buildWheel();
})();
