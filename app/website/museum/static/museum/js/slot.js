// Mini machine à sous : un jouet à tripoter, en haut à droite de la page.
// Un clic tire le levier, le meuble s'écrase, les rouleaux tournent et s'arrêtent un à un sur des couleurs de cartes.
// Toutes les animations passent par l'API Web Animations, sur transform et opacity uniquement (fluides, sans
// repeindre la page), avec des courbes en ressort plutôt que des arrêts secs.
(function () {
  "use strict";

  var dock = document.querySelector("[data-slot]");
  if (!dock || !dock.animate) return;

  var button = dock.querySelector("[data-slot-pull]");
  var body = dock.querySelector("[data-slot-body]");
  var lever = dock.querySelector("[data-slot-lever]");
  var strips = Array.prototype.slice.call(dock.querySelectorAll("[data-slot-strip]"));
  var reels = strips.map(function (strip) { return strip.parentElement; });
  var scoreEl = dock.querySelector("[data-slot-score]");
  var toast = dock.querySelector("[data-slot-toast]");
  var liveRegion = document.getElementById("live-region");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  // Couleurs des cartes, forcées en version texte (U+FE0E) pour ne pas devenir des emojis.
  var SUITS = [
    { glyph: "♠︎", name: "pique", red: false },
    { glyph: "♥︎", name: "cœur", red: true },
    { glyph: "♦︎", name: "carreau", red: true },
    { glyph: "♣︎", name: "trèfle", red: false }
  ];
  var STORE = "musee-mini-slot";

  var state = readStore();
  var shown = strips.map(function () { return randomSuit(); });
  var spinning = false;
  var slammed = false;
  var running = [];
  var displayedScore = state.coins;
  var streak = 0;

  function motionAllowed() {
    return !reduceMotion.matches && !document.documentElement.classList.contains("pref-no-motion");
  }

  function readStore() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORE));
      if (saved && typeof saved.coins === "number") return saved;
    } catch (error) { /* stockage indisponible */ }
    return { coins: 0, spins: 0, jackpots: 0 };
  }

  function writeStore() {
    try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (error) { /* tant pis */ }
  }

  function randomSuit() {
    return Math.floor(Math.random() * SUITS.length);
  }

  function symbol(index) {
    var span = document.createElement("span");
    span.textContent = SUITS[index].glyph;
    if (SUITS[index].red) span.className = "is-red";
    return span;
  }

  function symbolHeight() {
    return strips[0].firstElementChild ? strips[0].firstElementChild.offsetHeight : 22;
  }

  // Un rouleau au repos montre son symbole, avec un voisin au-dessus et au-dessous (visibles pendant le rebond).
  function rest(i, index) {
    var strip = strips[i];
    strip.replaceChildren(symbol(randomSuit()), symbol(index), symbol(randomSuit()));
    strip.style.transform = "translateY(" + -symbolHeight() + "px)";
  }

  strips.forEach(function (strip, i) { rest(i, shown[i]); });
  scoreEl.textContent = String(state.coins);

  // ------------------------------------------------------------ tirer le levier
  button.addEventListener("click", function () {
    if (spinning) {
      slam();
      return;
    }
    pull();
  });

  // Un second clic pendant la rotation « tape » la machine : les rouleaux finissent leur course bien plus vite.
  function slam() {
    if (slammed) return;
    slammed = true;
    running.forEach(function (animation) { animation.updatePlaybackRate(2.8); });
    bump(body, 1.03, 0.97, 180);
  }

  function pull() {
    spinning = true;
    slammed = false;
    running = [];
    state.spins += 1;
    dock.classList.remove("is-win", "is-teasing");
    reels.forEach(function (reel) { reel.classList.remove("is-winner"); });
    dock.classList.add("is-spinning");

    var results = strips.map(function () { return randomSuit(); });
    var animate = motionAllowed();

    if (animate) {
      // Le levier : descend en accélérant, marque un temps en bas, puis remonte en ressort.
      lever.animate([
        { transform: "rotate(0deg) scaleY(1)", easing: "cubic-bezier(.55, 0, .8, .2)" },
        { transform: "rotate(-5deg) scaleY(-.62)", offset: .3, easing: "linear" },
        { transform: "rotate(-5deg) scaleY(-.62)", offset: .4, easing: "cubic-bezier(.25, .9, .35, 1.2)" },
        { transform: "rotate(4deg) scaleY(1.07)", offset: .74, easing: "cubic-bezier(.45, 0, .55, 1)" },
        { transform: "rotate(0deg) scaleY(1)" }
      ], { duration: 760 });

      // Le meuble encaisse le coup : écrasé, puis il rebondit et oscille avant de se poser.
      body.animate([
        { transform: "scale(1, 1)", easing: "cubic-bezier(.3, 0, .2, 1)" },
        { transform: "scale(1.1, .85)", offset: .2, easing: "cubic-bezier(.3, 0, .3, 1)" },
        { transform: "scale(.94, 1.07)", offset: .48, easing: "cubic-bezier(.4, 0, .4, 1)" },
        { transform: "scale(1.025, .98)", offset: .72, easing: "cubic-bezier(.4, 0, .4, 1)" },
        { transform: "scale(1, 1)" }
      ], { duration: 620, delay: 170 });
    }

    var teasing = results[0] === results[1];
    var finished = strips.map(function (strip, i) {
      var duration = 1050 + i * 430 + (teasing && i === 2 ? 750 : 0);
      return spinReel(i, results[i], animate ? duration : 0, animate ? 200 : 0).then(function () {
        if (i === 1 && teasing) dock.classList.add("is-teasing");
      });
    });

    Promise.all(finished).then(function () {
      shown = results;
      spinning = false;
      dock.classList.remove("is-spinning", "is-teasing");
      score(results, teasing);
    });
  }

  // ------------------------------------------------------------ un rouleau
  function spinReel(i, finalIndex, duration, delay) {
    var strip = strips[i];
    var h = symbolHeight();

    if (!duration) {
      rest(i, finalIndex);
      return Promise.resolve();
    }

    // La bande : [voisin, symbole actuel, …symboles qui défilent…, symbole final, voisin].
    var count = Math.max(8, Math.round(duration / 42));
    var nodes = [symbol(randomSuit()), symbol(shown[i])];
    for (var n = 0; n < count; n += 1) nodes.push(symbol(randomSuit()));
    nodes.push(symbol(finalIndex), symbol(randomSuit()));
    strip.replaceChildren.apply(strip, nodes);

    var start = -h;
    var end = -(nodes.length - 2) * h;
    strip.style.transform = "translateY(" + start + "px)";

    // Petit recul vers le haut, longue course qui ralentit en douceur, léger dépassement puis retour.
    var animation = strip.animate([
      { transform: "translateY(" + start + "px)", easing: "cubic-bezier(.45, 0, .55, 1)" },
      { transform: "translateY(" + (start + h * 0.32) + "px)", offset: 0.06, easing: "cubic-bezier(.32, .06, .16, 1)" },
      { transform: "translateY(" + (end - h * 0.3) + "px)", offset: 0.9, easing: "cubic-bezier(.35, 0, .3, 1)" },
      { transform: "translateY(" + end + "px)" }
    ], { duration: duration, delay: delay, fill: "forwards" });
    if (slammed) animation.updatePlaybackRate(2.8);
    running.push(animation);

    return animation.finished.then(function () {
      rest(i, finalIndex);
      animation.cancel();
      land(i);
    }, function () { /* animation annulée */ });
  }

  // Le rouleau qui s'arrête « claque » : le symbole gonfle un instant, le meuble tressaille.
  function land(i) {
    if (!motionAllowed()) return;
    var middle = strips[i].children[1];
    middle.animate([
      { transform: "scale(1.45)", easing: "cubic-bezier(.3, 1.6, .5, 1)" },
      { transform: "scale(1)" }
    ], { duration: 360 });
    reels[i].animate([
      { transform: "translateY(2px)", easing: "cubic-bezier(.3, 1.5, .5, 1)" },
      { transform: "translateY(0)" }
    ], { duration: 260 });
    bump(body, 1.015, 0.985, 200);
  }

  function bump(element, sx, sy, duration) {
    if (!motionAllowed()) return;
    element.animate([
      { transform: "scale(1, 1)", easing: "cubic-bezier(.3, 0, .3, 1)" },
      { transform: "scale(" + sx + ", " + sy + ")", offset: 0.35, easing: "cubic-bezier(.3, 1.4, .5, 1)" },
      { transform: "scale(1, 1)" }
    ], { duration: duration });
  }

  // ------------------------------------------------------------ gains
  function score(results, teased) {
    var triple = results[0] === results[1] && results[1] === results[2];
    var pairIndex = results[0] === results[1] || results[0] === results[2] ? results[0]
      : results[1] === results[2] ? results[1] : -1;
    var gain = 0;
    var message = "";

    if (triple) {
      streak += 1;
      state.jackpots += 1;
      gain = (SUITS[results[0]].red ? 15 : 10) + (streak - 1) * 2;
      message = "Jackpot " + SUITS[results[0]].glyph.repeat(3) + " +" + gain;
      reels.forEach(function (reel) { reel.classList.add("is-winner"); });
      dock.classList.add("is-win");
      burst(16);
    } else if (pairIndex >= 0) {
      streak += 1;
      gain = 2 + (streak - 1);
      message = (streak > 1 ? "Série ×" + streak + " +" : "Paire +") + gain;
      results.forEach(function (index, i) { if (index === pairIndex) reels[i].classList.add("is-winner"); });
      burst(4 + Math.min(streak, 6));
    } else {
      streak = 0;
      if (teased) message = "Presque…";
    }

    if (gain) {
      state.coins += gain;
      countUp(state.coins);
      if (triple && liveRegion) liveRegion.textContent = "Jackpot ! " + gain + " pièces gagnées à la mini machine à sous.";
    }
    writeStore();
    if (message) showToast(message, triple);
  }

  // Les pièces jaillissent du bac en arc, retombent et s'effacent.
  function burst(count) {
    if (!motionAllowed()) return;
    for (var c = 0; c < count; c += 1) {
      var coin = document.createElement("span");
      coin.className = "slot-coin";
      dock.appendChild(coin);
      var x = (Math.random() - 0.6) * 110;
      var up = -(30 + Math.random() * 55);
      var spin = (Math.random() - 0.5) * 540;
      coin.animate([
        { transform: "translate(0, 0) scale(.5) rotate(0deg)", opacity: 1, easing: "cubic-bezier(.2, .7, .4, 1)" },
        { transform: "translate(" + x * 0.55 + "px, " + up + "px) scale(1) rotate(" + spin * 0.5 + "deg)", opacity: 1, offset: 0.42, easing: "cubic-bezier(.5, 0, .85, .5)" },
        { transform: "translate(" + x + "px, " + (up + 95) + "px) scale(.85) rotate(" + spin + "deg)", opacity: 0 }
      ], { duration: 850 + Math.random() * 350, delay: c * 35, fill: "forwards" }).finished.then(removeCoin(coin), removeCoin(coin));
    }
  }

  function removeCoin(coin) {
    return function () { coin.remove(); };
  }

  // Le compteur défile jusqu'au nouveau total et la pastille gonfle.
  function countUp(target) {
    var from = displayedScore;
    var startTime = null;
    var duration = motionAllowed() ? 650 : 0;
    function frame(now) {
      if (startTime === null) startTime = now;
      var t = duration ? Math.min(1, (now - startTime) / duration) : 1;
      var eased = 1 - Math.pow(1 - t, 3);
      displayedScore = Math.round(from + (target - from) * eased);
      scoreEl.textContent = String(displayedScore);
      if (t < 1) window.requestAnimationFrame(frame);
    }
    window.requestAnimationFrame(frame);
    if (motionAllowed()) {
      scoreEl.parentElement.animate([
        { transform: "scale(1.3)", easing: "cubic-bezier(.3, 1.6, .5, 1)" },
        { transform: "scale(1)" }
      ], { duration: 480 });
    }
  }

  var toastAnimation = null;
  function showToast(text, big) {
    toast.textContent = text;
    if (toastAnimation) toastAnimation.cancel();
    toastAnimation = toast.animate([
      { opacity: 0, transform: "translateY(-6px) scale(.7)", easing: "cubic-bezier(.3, 1.6, .5, 1)" },
      { opacity: 1, transform: "translateY(0) scale(" + (big ? 1.15 : 1) + ")", offset: 0.14, easing: "ease-out" },
      { opacity: 1, transform: "translateY(0) scale(1)", offset: 0.25 },
      { opacity: 1, transform: "translateY(0) scale(1)", offset: 0.8, easing: "ease-in" },
      { opacity: 0, transform: "translateY(4px) scale(.95)" }
    ], { duration: big ? 2200 : 1500, fill: "forwards" });
  }
})();
