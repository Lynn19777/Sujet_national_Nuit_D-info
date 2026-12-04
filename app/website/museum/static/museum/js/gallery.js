// La Galerie du Temps : marcher dans un couloir de musée en CSS 3D, et décrocher ses tableaux.
// Sans JavaScript, la frise s'affiche en liste ; ce script construit la visite.
(function () {
  "use strict";

  var gallery = document.querySelector("[data-gallery]");
  if (!gallery) return;

  var DEPTH = 900;          // profondeur d'une travée
  var VIEW = 450;           // distance entre l'œil et les tableaux de la travée courante
  var WALK_MS = 1150;       // durée d'un pas (voir .gallery-world dans gallery.css)
  var FLIGHT_MS = 950;      // durée du vol d'un tableau jusqu'à la caméra (voir .painting.is-lifted)
  var FLIP_MS = 600;        // durée du passage du tableau 3D au cartel (voir .painting-frame-large)
  var LOGICAL_W = 1100;
  var MIN_LOGICAL_W = 820;
  // Budget de rendu : on ne dessine que la travée courante et les WINDOW suivantes ;
  // à partir de FAR, elles passent en version « lointaine » aux couleurs unies, bien moins coûteuse.
  var WINDOW = 3;
  var FAR = 2;
  var FAR_BAYS = 2;         // longueur, en travées, de la suite du couloir esquissée au-delà


  var section = gallery.closest("[data-frise]");
  var frame = gallery.querySelector("[data-gallery-frame]");
  var viewport = gallery.querySelector("[data-gallery-viewport]");
  var head = gallery.querySelector("[data-gallery-head]");
  var world = gallery.querySelector("[data-gallery-world]");
  var fog = gallery.querySelector("[data-gallery-fog]");
  var collar = gallery.querySelector("[data-gallery-collar]");
  var bays = Array.prototype.slice.call(world.querySelectorAll(".bay[data-kind]"));
  var bayAt = {};
  bays.forEach(function (bay) { bayAt[bay.getAttribute("data-bay")] = bay; });
  var END = Number(bays[bays.length - 1].getAttribute("data-bay"));
  var paintings = Array.prototype.slice.call(world.querySelectorAll("[data-painting]"));
  var statusEl = gallery.querySelector("[data-gallery-status]");
  var progressEl = gallery.querySelector("[data-gallery-progress]");
  var prevButton = gallery.querySelector("[data-gallery-prev]");
  var nextButton = gallery.querySelector("[data-gallery-next]");
  var railButtons = Array.prototype.slice.call(gallery.querySelectorAll("[data-goto-year]"));
  var dialog = gallery.querySelector("[data-cartel]");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  var MIN = -1;
  var MAX = END;             // on s'arrête dans la dernière salle, face à l'aube
  var position = MIN;
  var walking = false;       // les tableaux ne sont pas sélectionnables pendant un déplacement de caméra
  var busy = false;          // un tableau est en vol ou décroché : la caméra ne bouge plus

  function motionAllowed() {
    return !reduceMotion.matches && !document.documentElement.classList.contains("pref-no-motion");
  }

  function wait(ms) {
    return new Promise(function (resolve) { window.setTimeout(resolve, ms); });
  }

  function nextFrames() {
    return new Promise(function (resolve) {
      window.requestAnimationFrame(function () { window.requestAnimationFrame(resolve); });
    });
  }

  // Attend la fin de la transition de transformation d'un élément (avec un filet de sécurité).
  function afterTransform(element, ms) {
    if (!motionAllowed()) return Promise.resolve();
    return new Promise(function (resolve) {
      var done = false;
      function finish() {
        if (done) return;
        done = true;
        element.removeEventListener("transitionend", onEnd);
        resolve();
      }
      function onEnd(event) {
        if (event.target === element && event.propertyName === "transform") finish();
      }
      element.addEventListener("transitionend", onEnd);
      window.setTimeout(finish, ms + 100);
    });
  }

  bays.forEach(function (bay) {
    bay.style.setProperty("--k", bay.getAttribute("data-bay"));
  });

  function hidePassedBays() {
    bays.forEach(function (bay) {
      var behind = Number(bay.getAttribute("data-bay")) < position;
      // Le focus clavier ne doit pas disparaître avec la travée : il revient à la galerie.
      if (behind && bay.contains(document.activeElement)) viewport.focus({ preventScroll: true });
      bay.classList.toggle("is-behind", behind);
    });
  }

  // Une fois arrivé : on retire les travées franchies et on ramène le décor au budget normal.
  function settle() {
    walking = false;
    render();
    hidePassedBays();
  }
  world.addEventListener("transitionend", function (event) {
    if (event.target === world && event.propertyName === "transform") settle();
  });

  // ---------------------------------------------------------- caméra
  function cameraZ(pos) {
    return pos * DEPTH + DEPTH / 2 - VIEW;
  }

  // `from` : la position de départ d'une marche en cours. Pendant le trajet, tout ce que la caméra traverse
  // reste dessiné et la suite du couloir est posée au-delà du point le plus lointain du trajet (sinon, en
  // reculant de plusieurs travées, la caméra la traverserait). settle() ramène ensuite au budget normal.
  function render(from) {
    if (from === undefined || !motionAllowed()) from = position;
    var reach = Math.max(from, position);
    world.style.transform = "translate3d(0, 0, " + cameraZ(position) + "px)";

    bays.forEach(function (bay) {
      var k = Number(bay.getAttribute("data-bay"));
      var distance = k - position;
      if (distance >= 0) bay.classList.remove("is-behind"); // en reculant, la travée réapparaît tout de suite
      bay.classList.toggle("is-out", k - reach > WINDOW);
      // Tout le détail seulement autour du départ et de l'arrivée : les travées qu'on ne fait que survoler
      // pendant un long trajet restent en aplats (sinon la première image du trajet doit tout peindre).
      var nearStart = k - from >= -1 && k - from < FAR;
      var nearEnd = distance >= -1 && distance < FAR;
      bay.classList.toggle("is-far", !nearStart && !nearEnd);
    });

    // Le col se pose à l'entrée de la travée la plus proche du trajet : derrière lui, les travées franchies
    // sont retirées ; lui reste, pour border l'écran quand le regard suit la souris.
    var near = Math.min(from, position);
    var nearBay = bayAt[String(near)];
    collar.style.transform = "translateZ(" + -near * DEPTH + "px)";
    collar.classList.toggle("is-future", Boolean(nearBay && nearBay.classList.contains("is-future")));

    // Au-delà des travées dessinées, le couloir continue en quelques plans unis qui s'assombrissent,
    // jusqu'à une porte éclairée : deux travées de long au plus, jamais plus loin que le bout du musée.
    var lastVisible = reach + WINDOW;
    if (lastVisible >= END) {
      fog.classList.add("is-hidden");
    } else {
      var ahead = bayAt[String(lastVisible + 1)];
      var kind = ahead.getAttribute("data-kind");
      fog.classList.remove("is-hidden");
      fog.setAttribute("data-ahead", kind === "bay" ? (ahead.classList.contains("is-future") ? "future" : "past") : kind);
      fog.style.transform = "translateZ(" + -(lastVisible + 1) * DEPTH + "px)";
      fog.style.setProperty("--far-len", Math.min(FAR_BAYS, END - lastVisible) * DEPTH + "px");
    }
    if (!motionAllowed()) hidePassedBays();

    var current = bayAt[String(position)];
    statusEl.textContent = current ? current.getAttribute("data-label") : "";
    progressEl.style.width = ((position - MIN) / (MAX - MIN) * 100).toFixed(1) + "%";
    prevButton.disabled = position <= MIN;
    nextButton.disabled = position >= MAX;
    gallery.toggleAttribute("data-at-end", position >= MAX);

    railButtons.forEach(function (button) {
      var painting = paintingFor(button.getAttribute("data-goto-year"));
      var here = painting && Number(painting.getAttribute("data-bay")) === position;
      if (here) button.setAttribute("aria-current", "true");
      else button.removeAttribute("aria-current");
    });
  }

  function go(target) {
    if (busy) return;
    var next = Math.max(MIN, Math.min(MAX, target));
    if (next === position) return;
    var from = position;
    position = next;
    walking = motionAllowed();
    render(from);
  }

  function paintingFor(year) {
    return paintings.filter(function (p) { return p.getAttribute("data-year") === String(year); })[0];
  }

  // ---------------------------------------------------------- adapter la scène à l'écran
  function fit() {
    var width = frame.clientWidth;
    var logical = Math.max(MIN_LOGICAL_W, Math.min(LOGICAL_W, width));
    frame.style.setProperty("--fit", Math.min(width / logical, 1.3).toFixed(4));
  }
  fit();
  if ("ResizeObserver" in window) new ResizeObserver(fit).observe(frame);
  else window.addEventListener("resize", fit);

  // Le focus clavier ne doit jamais faire défiler la scène elle-même.
  viewport.addEventListener("scroll", function () {
    viewport.scrollTop = 0;
    viewport.scrollLeft = 0;
  });

  // ---------------------------------------------------------- marcher
  // ---------------------------------------------------------- viser un tableau
  // Le navigateur ne sait pas « toucher » un plan presque de profil (les tableaux pendus aux murs) :
  // on fait le test nous-mêmes avec le rectangle à l'écran de chaque tableau visible, le plus proche gagnant.
  // Un tableau survolé se décolle du mur et glisse vers le centre : on teste aussi son empreinte restée
  // au mur, sinon le bord extérieur du cadre « fuirait » sous la souris (clignotement, clic perdu).
  var hovered = null;

  function contains(box, x, y) {
    return x >= box.left && x <= box.right && y >= box.top && y <= box.bottom;
  }

  function paintingAt(x, y) {
    if (walking || busy) return null;
    var best = null;
    var bestArea = 0;
    paintings.forEach(function (painting) {
      var bay = painting.parentElement;
      if (painting.classList.contains("is-landing") || painting.hasAttribute("data-hover-suppressed")
        || bay.classList.contains("is-behind") || bay.classList.contains("is-out")) return;
      var box = painting.getBoundingClientRect();
      var ghost = painting.nextElementSibling;
      if (!contains(box, x, y) && !(ghost && contains(ghost.getBoundingClientRect(), x, y))) return;
      var area = box.width * box.height;
      if (area > bestArea) {
        best = painting;
        bestArea = area;
      }
    });
    return best;
  }

  // La table de blackjack du hall : même principe, on teste les rectangles à l'écran de ses parties visibles.
  var table = world.querySelector("[data-bj-table]");
  var tableParts = table ? Array.prototype.slice.call(table.querySelectorAll("[data-bj-hit]")) : [];

  function tableAt(x, y) {
    if (!table || walking || busy) return null;
    var bay = table.parentElement;
    if (bay.classList.contains("is-behind") || bay.classList.contains("is-out")) return null;
    return tableParts.some(function (part) { return contains(part.getBoundingClientRect(), x, y); }) ? table : null;
  }

  function targetAt(x, y) {
    return paintingAt(x, y) || tableAt(x, y);
  }

  function releaseLandingHover(x, y) {
    paintings.forEach(function (painting) {
      if (!painting.hasAttribute("data-hover-suppressed") || painting.classList.contains("is-landing")) return;
      var box = painting.getBoundingClientRect();
      var ghost = painting.nextElementSibling;
      if (!contains(box, x, y) && !(ghost && contains(ghost.getBoundingClientRect(), x, y))) {
        painting.removeAttribute("data-hover-suppressed");
      }
    });
  }

  function setHovered(painting) {
    if (painting && (painting.classList.contains("is-landing") || painting.hasAttribute("data-hover-suppressed"))) {
      painting = null;
    }
    if (painting === hovered) return;
    if (hovered) hovered.removeAttribute("data-hover");
    hovered = painting;
    if (painting) painting.setAttribute("data-hover", "");
    viewport.classList.toggle("is-over-painting", Boolean(painting) && painting !== table);
    viewport.classList.toggle("is-over-table", Boolean(painting) && painting === table);
  }

  viewport.addEventListener("click", function (event) {
    if (event.target.closest("[data-painting], [data-bj-table]")) return;
    var painting = paintingAt(event.clientX, event.clientY);
    if (painting) {
      inspect(painting);
      return;
    }
    if (tableAt(event.clientX, event.clientY)) {
      openTable();
      return;
    }
    go(position + (event.shiftKey ? -1 : 1));
  });
  prevButton.addEventListener("click", function () { go(position - 1); });
  nextButton.addEventListener("click", function () { go(position + 1); });

  viewport.addEventListener("keydown", function (event) {
    var onButton = event.target.closest("button");
    var keys = {
      ArrowUp: 1, ArrowRight: 1, PageDown: 1, w: 1, z: 1,
      ArrowDown: -1, ArrowLeft: -1, PageUp: -1, s: -1
    };
    if (event.key in keys) {
      event.preventDefault();
      go(position + keys[event.key]);
    } else if (event.key === " " && !onButton) {
      event.preventDefault();
      go(position + 1);
    } else if (event.key === "Home") {
      event.preventDefault();
      go(MIN);
    } else if (event.key === "End") {
      event.preventDefault();
      go(MAX);
    }
  });

  // Regard qui suit la souris : la tête bouge un peu, comme dans un vrai couloir.
  // Une seule mise à jour par image affichée, quel que soit le nombre d'événements souris.
  var lookBox = null;
  var lookTarget = null;
  var lookFrame = 0;
  viewport.addEventListener("pointerenter", function () { lookBox = viewport.getBoundingClientRect(); });
  viewport.addEventListener("pointermove", function (event) {
    if (event.pointerType === "touch") return;
    lookTarget = [event.clientX, event.clientY];
    if (lookFrame) return;
    lookFrame = window.requestAnimationFrame(function () {
      lookFrame = 0;
      if (busy || !lookTarget) return;
      releaseLandingHover(lookTarget[0], lookTarget[1]);
      setHovered(targetAt(lookTarget[0], lookTarget[1]));
      if (!motionAllowed()) return;
      lookBox = lookBox || viewport.getBoundingClientRect();
      var x = (lookTarget[0] - lookBox.left) / lookBox.width - 0.5;
      var y = (lookTarget[1] - lookBox.top) / lookBox.height - 0.5;
      head.style.transform = "rotateX(" + (y * -3.5).toFixed(2) + "deg) rotateY(" + (x * 5).toFixed(2) + "deg)";
    });
  });
  viewport.addEventListener("pointerleave", function () {
    lookBox = null;
    lookTarget = null;
    paintings.forEach(function (painting) { painting.removeAttribute("data-hover-suppressed"); });
    setHovered(null);
    if (!busy) head.style.transform = "";
  });
  // Après un pas, le tableau sous la souris a changé même si la souris n'a pas bougé.
  world.addEventListener("transitionend", function (event) {
    if (event.target === world && lookTarget && !busy) setHovered(targetAt(lookTarget[0], lookTarget[1]));
  });
  window.addEventListener("scroll", function () { lookBox = null; }, { passive: true });

  // Hors de l'écran, la galerie dort : la scène 3D est retirée du rendu de la page.
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { gallery.toggleAttribute("data-asleep", !entry.isIntersecting); });
    }, { rootMargin: "150px 0px" }).observe(frame);
  }

  // Tab sur un tableau lointain : on marche jusqu'à lui. (Au clic, c'est inspect() qui marche,
  // puis décroche : les deux mouvements ne doivent pas se chevaucher.)
  paintings.forEach(function (painting) {
    painting.addEventListener("focus", function () {
      if (!painting.matches(":focus-visible")) return;
      var k = Number(painting.getAttribute("data-bay"));
      if (k !== position) go(k);
    });
    painting.addEventListener("click", function (event) {
      event.stopPropagation();
      inspect(painting);
    });
  });

  // ---------------------------------------------------------- s'asseoir à la table de blackjack
  // La partie elle-même est dans blackjack.js. Ici : la caméra se fige, et le couloir est déchargé
  // tant que la table de jeu couvre l'écran, puis rechargé quand on se lève.
  function openTable() {
    if (!table || busy || dialog.open) return;
    if (!document.querySelector("[data-bj-dialog]") || !window.MuseumBlackjack) return;
    busy = true;
    gallery.setAttribute("data-busy", "");
    head.style.transform = "";
    var felt = table.querySelector(".bj-felt");
    var from = (felt || table).getBoundingClientRect();
    setHovered(null);
    document.dispatchEvent(new CustomEvent("museum:blackjack-open", { detail: { from: from } }));
  }

  if (table) {
    table.addEventListener("click", function (event) {
      event.stopPropagation();
      openTable();
    });
    table.addEventListener("focus", function () {
      if (!table.matches(":focus-visible")) return;
      var k = Number(table.parentElement.getAttribute("data-bay"));
      if (k !== position) go(k);
    });
    document.addEventListener("museum:blackjack-state", function (event) {
      var phase = event.detail && event.detail.phase;
      if (phase === "shown") {
        gallery.setAttribute("data-inspecting", "");
      } else if (phase === "leaving") {
        gallery.removeAttribute("data-inspecting");
      } else if (phase === "closed") {
        busy = false;
        gallery.removeAttribute("data-busy");
        table.focus({ preventScroll: true });
      }
    });
  }

  railButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var painting = paintingFor(button.getAttribute("data-goto-year"));
      if (!painting) return;
      go(Number(painting.getAttribute("data-bay")));
      var box = frame.getBoundingClientRect();
      if (box.top < 0 || box.bottom > window.innerHeight) {
        frame.scrollIntoView({ block: "center", behavior: motionAllowed() ? "smooth" : "auto" });
      }
    });
  });

  // ---------------------------------------------------------- décrocher un tableau
  // 1. le tableau quitte le mur et vient remplir la caméra (transformation 3D, sur la carte graphique) ;
  // 2. le cartel s'ouvre : son cadre part exactement de la position du tableau 3D (FLIP), le fond s'assombrit ;
  // 3. une fois le fond opaque, le couloir est déchargé ; il est rechargé à la sortie,
  //    puis le tableau repart vers son mur.
  var cartelFrame = dialog.querySelector("[data-cartel-frame]");
  var cartelCanvas = dialog.querySelector("[data-cartel-canvas]");
  var plaque = dialog.querySelector("[data-cartel-plaque]");
  var text = dialog.querySelector("[data-cartel-text]");
  var dialogPrev = dialog.querySelector("[data-cartel-prev]");
  var dialogNext = dialog.querySelector("[data-cartel-next]");
  var jumpButtons = Array.prototype.slice.call(dialog.querySelectorAll("[data-cartel-jump]"));
  var lifted = null;          // le tableau 3D actuellement décroché
  var closing = false;
  var unloadTimer = null;

  function frameRect(painting) {
    return painting.querySelector(".painting-frame").getBoundingClientRect();
  }

  // Place le cadre du cartel sur un rectangle d'écran donné, sans animation, ou l'y envoie en douceur.
  function placeCartelFrame(rect, animate) {
    var box = cartelFrame.getBoundingClientRect();
    if (!box.width) return;
    var dx = rect.left + rect.width / 2 - (box.left + box.width / 2);
    var dy = rect.top + rect.height / 2 - (box.top + box.height / 2);
    var scale = rect.width / box.width;
    if (!animate) cartelFrame.style.transition = "none";
    cartelFrame.style.transform = "translate(" + dx.toFixed(1) + "px, " + dy.toFixed(1) + "px) scale(" + scale.toFixed(4) + ")";
    if (!animate) {
      void cartelFrame.offsetWidth; // applique la position de départ avant de réactiver la transition
      cartelFrame.style.transition = "";
    }
  }

  function fillCartel(painting) {
    var template = document.getElementById("cartel-" + painting.getAttribute("data-year"));
    var source = painting.querySelector(".painting-canvas");

    cartelCanvas.replaceChildren(painting.querySelector(".painting-svg").cloneNode(true));
    cartelCanvas.className = source.className;
    if (source.hasAttribute("data-memory")) cartelCanvas.setAttribute("data-memory", source.getAttribute("data-memory"));
    else cartelCanvas.removeAttribute("data-memory");
    plaque.textContent = painting.getAttribute("data-year") + " · " + painting.getAttribute("data-title");
    dialog.classList.toggle("is-future", painting.classList.contains("is-future"));

    text.replaceChildren(template.content.cloneNode(true));
    text.scrollTop = 0;

    // L'histogramme des participants, commun à tous les cartels, avec l'année du tableau en jaune.
    var slot = text.querySelector("[data-night-chart-slot]");
    var chart = document.getElementById("night-chart");
    if (slot && chart) {
      var figure = chart.content.cloneNode(true);
      var bar = figure.querySelector('rect[data-year="' + painting.getAttribute("data-year") + '"]');
      if (bar) bar.classList.add("is-current");
      slot.replaceWith(figure);
    }
    jumpButtons.forEach(function (button) {
      button.hidden = !text.querySelector("#" + button.getAttribute("data-cartel-jump"));
    });

    var index = paintings.indexOf(painting);
    dialogPrev.disabled = index <= 0;
    dialogNext.disabled = index >= paintings.length - 1;
    document.dispatchEvent(new CustomEvent("museum:content"));
  }

  async function inspect(painting) {
    if (walking || busy || dialog.open) return;
    // Occupé dès maintenant : un double-clic pendant la marche ne doit pas décrocher deux fois.
    busy = true;
    gallery.setAttribute("data-busy", "");
    head.style.transform = "";
    setHovered(null);
    var k = Number(painting.getAttribute("data-bay"));
    painting.removeAttribute("data-hover-suppressed");
    if (k !== position) {
      // Tableau plus loin dans le couloir : on marche d'abord jusqu'à lui.
      var from = position;
      position = k;
      render(from);
      await afterTransform(world, WALK_MS);
      settle();
    }

    lifted = painting;
    painting.classList.remove("is-landing");
    painting.classList.add("is-lifted");
    await afterTransform(painting, FLIGHT_MS);

    var from = frameRect(painting);
    fillCartel(painting);
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
    if (motionAllowed()) placeCartelFrame(from, false);
    await nextFrames();
    dialog.classList.add("is-shown");
    cartelFrame.style.transform = "";
    text.focus({ preventScroll: true });

    // Le fond est opaque : on décharge le couloir tant que le tableau est devant vous.
    window.clearTimeout(unloadTimer);
    unloadTimer = window.setTimeout(function () {
      if (dialog.open && !closing) gallery.setAttribute("data-inspecting", "");
    }, motionAllowed() ? 500 : 0);
  }

  async function exitInspect(options) {
    options = options || {};
    if (!dialog.open || closing) return;
    closing = true;
    var painting = lifted;
    var animate = motionAllowed() && painting && !options.instant;

    // On recharge le couloir derrière le fond encore opaque (le gros du travail de rendu se fait là,
    // invisible), puis le fond s'estompe pendant que le tableau repart.
    window.clearTimeout(unloadTimer);
    gallery.removeAttribute("data-inspecting");
    if (animate) await nextFrames();
    dialog.classList.remove("is-shown");
    if (animate) {
      await nextFrames();
      placeCartelFrame(frameRect(painting), true);
      await wait(FLIP_MS);
    }

    dialog.close();
    cartelFrame.style.transform = "";

    if (painting) {
      if (animate) {
        painting.setAttribute("data-hover-suppressed", "");
        painting.classList.add("is-landing");
        painting.classList.remove("is-lifted");
        afterTransform(painting, FLIGHT_MS).then(function () { painting.classList.remove("is-landing"); });
      } else {
        painting.classList.remove("is-lifted", "is-landing");
        painting.removeAttribute("data-hover-suppressed");
      }
      if (!options.leaving) painting.focus({ preventScroll: true });
    }
    lifted = null;
    busy = false;
    closing = false;
    gallery.removeAttribute("data-busy");
  }

  // Année précédente ou suivante : le couloir est déchargé, on raccroche et décroche sans animation.
  function step(delta) {
    if (!lifted || closing) return;
    var next = paintings[paintings.indexOf(lifted) + delta];
    if (!next) return;
    gallery.setAttribute("data-instant", "");
    lifted.classList.remove("is-lifted", "is-landing");
    position = Number(next.getAttribute("data-bay"));
    render();
    hidePassedBays();
    next.classList.add("is-lifted");
    lifted = next;
    void world.offsetWidth;
    gallery.removeAttribute("data-instant");
    fillCartel(next);
    text.focus({ preventScroll: true });
  }

  dialogPrev.addEventListener("click", function () { step(-1); });
  dialogNext.addEventListener("click", function () { step(1); });
  dialog.querySelector("[data-cartel-close]").addEventListener("click", function () { exitInspect(); });
  dialog.querySelector("[data-cartel-bg]").addEventListener("click", function () { exitInspect(); });

  // La molette ou le doigt posés sur le fond ne font pas défiler la page cachée derrière le cartel.
  // (On évite de bloquer le défilement via une classe sur <html> : cela forcerait à recalculer
  // le style des milliers d'éléments de la page à l'ouverture et à la fermeture.)
  ["wheel", "touchmove"].forEach(function (type) {
    dialog.querySelector("[data-cartel-bg]").addEventListener(type, function (event) {
      event.preventDefault();
    }, { passive: false });
  });

  // Échap : on raccroche le tableau avec son animation plutôt que de fermer sèchement.
  dialog.addEventListener("cancel", function (event) {
    event.preventDefault();
    exitInspect();
  });

  dialog.addEventListener("click", function (event) {
    // Lien « Retrouver la pièce dans sa salle » : on sort tout de suite et on laisse l'ancre faire.
    if (event.target.closest("[data-cartel-leave]")) {
      exitInspect({ instant: true, leaving: true });
      return;
    }
    var jump = event.target.closest("[data-cartel-jump]");
    if (jump) {
      var target = text.querySelector("#" + jump.getAttribute("data-cartel-jump"));
      if (target) jumpTo(target);
    }
  });

  // Saut vers une partie du cartel. Le défilement « doux » n'est pas fiable dans un dialogue plein écran :
  // on fait défiler directement le bon conteneur (le texte sur grand écran, toute la mise en page sur mobile),
  // puis la partie visée clignote brièvement pour qu'on voie où l'on est arrivé.
  function jumpTo(target) {
    var scroller = target.parentElement;
    while (scroller && scroller !== dialog) {
      var overflow = window.getComputedStyle(scroller).overflowY;
      if ((overflow === "auto" || overflow === "scroll") && scroller.scrollHeight > scroller.clientHeight) break;
      scroller = scroller.parentElement;
    }
    if (scroller && scroller !== dialog) {
      scroller.scrollTop += target.getBoundingClientRect().top - scroller.getBoundingClientRect().top - 12;
    }
    target.classList.remove("is-target");
    void target.offsetWidth;
    target.classList.add("is-target");
  }

  // Filet de sécurité : si le cartel se ferme autrement, on remet la galerie dans un état propre.
  dialog.addEventListener("close", function () {
    if (!closing && lifted) {
      gallery.removeAttribute("data-inspecting");
      lifted.classList.remove("is-lifted", "is-landing");
      lifted.removeAttribute("data-hover-suppressed");
      lifted = null;
      busy = false;
      gallery.removeAttribute("data-busy");
    }
  });

  // ---------------------------------------------------------- vue liste
  var toggle = document.querySelector("[data-view-toggle]");
  if (toggle && section) {
    toggle.addEventListener("click", function () {
      var toList = section.getAttribute("data-view") !== "list";
      section.setAttribute("data-view", toList ? "list" : "gallery");
      toggle.setAttribute("aria-pressed", String(toList));
      toggle.textContent = toList ? "Revenir dans la galerie 3D" : "Voir la frise en liste";
    });
  }

  render();
  hidePassedBays();
})();
