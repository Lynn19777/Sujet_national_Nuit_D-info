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
  var popup = section.querySelector("[data-casino-popup]");
  var popupTitle = section.querySelector("[data-casino-popup-title]");
  var popupTag = section.querySelector("[data-casino-popup-tag]");
  var popupStatus = section.querySelector("[data-casino-popup-status]");
  var popupCountdown = section.querySelector("[data-casino-popup-countdown]");
  var popupGames = Array.prototype.slice.call(section.querySelectorAll("[data-casino-popup-game]"));
  var popupSkip = section.querySelector("[data-casino-popup-skip]");
  var captchaImageStage = section.querySelector('[data-captcha-stage="images"]');
  var captchaPlinkoStage = section.querySelector('[data-captcha-stage="plinko"]');
  var captchaCells = Array.prototype.slice.call(section.querySelectorAll("[data-captcha-cell]"));
  var captchaVerify = section.querySelector("[data-captcha-verify]");
  var captchaField = section.querySelector("[data-captcha-plinko-field]");
  var captchaBalanceOutput = section.querySelector("[data-captcha-balance]");
  var captchaProgress = section.querySelector("[data-captcha-progress]");
  var captchaBet = section.querySelector("[data-captcha-bet]");
  var captchaDrop = section.querySelector("[data-captcha-drop]");
  var captchaRestart = section.querySelector("[data-captcha-restart]");
  var captchaPockets = Array.prototype.slice.call(section.querySelectorAll("[data-captcha-pocket]"));
  var cookieChoiceButtons = Array.prototype.slice.call(section.querySelectorAll("[data-cookie-choice]"));
  var cookieTossDialog = section.querySelector("[data-cookie-toss-dialog]");
  var cookieGuessButtons = Array.prototype.slice.call(section.querySelectorAll("[data-cookie-guess]"));
  var cookieCoinMotion = section.querySelector("[data-cookie-coin-motion]");
  var cookieCoinRotor = section.querySelector("[data-cookie-coin-rotor]");
  var cookieCoinShadow = section.querySelector("[data-cookie-coin-shadow]");
  var cookieTossStatus = section.querySelector("[data-cookie-toss-status]");
  var cookieFlipButton = section.querySelector("[data-cookie-flip]");
  var cookieContinueButton = section.querySelector("[data-cookie-continue]");
  var cookieTossCancelButtons = Array.prototype.slice.call(section.querySelectorAll("[data-cookie-toss-cancel]"));
  var plinkoButton = section.querySelector("[data-plinko-drop]");
  var plinkoField = section.querySelector("[data-plinko-board] .plinko-peg-field");
  var plinkoPockets = Array.prototype.slice.call(section.querySelectorAll("[data-plinko-pocket]"));
  var result = section.querySelector("[data-casino-result]");
  var roomLabel = section.querySelector("[data-casino-room]");
  var art = section.querySelector("[data-casino-art]");
  var title = section.querySelector("[data-casino-title]");
  var summary = section.querySelector("[data-casino-summary]");
  var reason = section.querySelector("[data-casino-reason]");
  var link = section.querySelector("[data-casino-link]");
  var ratingButtons = Array.prototype.slice.call(section.querySelectorAll("[data-casino-rating]"));
  // Keep the non-modal dialog outside the clipped casino section.
  if (popup) document.body.appendChild(popup);
  var wheelAngle = 0;
  var slotAngle = 360 / exhibits.length;
  var state = readState();
  var currentPick = null;
  var currentChance = 0;
  var ratingGiven = true;
  var isSpinning = false;
  var spinFallback = null;
  var spinEndHandler = null;
  var popupTimer = null;
  var popupIndex = 0;
  var nextPopupAt = 0;
  var popupInterval = 5 * 60 * 1000;
  var popupTypes = ["captcha", "cookies", "plinko"];
  var cookieActionChoice = null;
  var cookieGuess = null;
  var cookieTossRunning = false;
  var cookieTossFrame = 0;
  var cookieTossResult = null;
  var captchaTimer = null;
  var captchaBalance = 10;
  var captchaTarget = 100;
  var captchaBallsInFlight = 0;
  var captchaWon = false;
  var captchaFailed = false;
  var plinkoBallsInFlight = 0;
  var activePlinkoBalls = [];
  var maxConcurrentBalls = 8;
  var plinkoDismissTimer = null;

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

  function schedulePopup() {
    window.clearTimeout(popupTimer);
    nextPopupAt = Date.now() + popupInterval;
    updatePopupCountdown();
  }

  function formatCredits(amount) {
    return amount.toLocaleString("fr-FR", { maximumFractionDigits: 2 });
  }

  function updateCaptchaDisplay() {
    captchaBalanceOutput.textContent = formatCredits(captchaBalance);
    captchaProgress.value = Math.min(captchaBalance, captchaTarget);
    captchaBet.max = String(Math.floor(captchaBalance));
    captchaBet.disabled = captchaFailed || captchaWon || captchaBalance < 1;
    if (Number(captchaBet.value) > Math.floor(captchaBalance) && Math.floor(captchaBalance) >= 1) {
      captchaBet.value = String(Math.floor(captchaBalance));
    }
    captchaDrop.disabled = captchaFailed || captchaWon || captchaBalance < 1
      || captchaBallsInFlight >= maxConcurrentBalls;
  }

  function resetCaptcha() {
    window.clearTimeout(captchaTimer);
    cancelPlinkoBalls();
    captchaBalance = 10;
    captchaBallsInFlight = 0;
    captchaWon = false;
    captchaFailed = false;
    captchaBet.value = "1";
    captchaBet.disabled = false;
    captchaRestart.hidden = true;
    captchaImageStage.hidden = false;
    captchaPlinkoStage.hidden = true;
    captchaImageStage.classList.remove("is-incorrect", "is-complete");
    captchaVerify.disabled = false;
    captchaCells.forEach(function (cell) {
      cell.setAttribute("aria-pressed", "false");
      cell.disabled = false;
    });
    captchaPockets.forEach(function (pocket) { pocket.classList.remove("is-winning"); });
    updateCaptchaDisplay();
  }

  function failCaptcha() {
    captchaFailed = true;
    captchaBet.disabled = true;
    captchaDrop.disabled = true;
    captchaRestart.hidden = false;
    popupStatus.textContent = "Solde insuffisant pour miser. Recommencez avec 10 crédits.";
  }

  function verifyImageCaptcha() {
    if (!popup.open || captchaImageStage.hidden) return;
    var selected = captchaCells.filter(function (cell) {
      return cell.getAttribute("aria-pressed") === "true";
    }).map(function (cell) {
      return Number(cell.getAttribute("data-captcha-cell"));
    }).sort();

    captchaVerify.disabled = true;
    captchaCells.forEach(function (cell) { cell.disabled = true; });
    if (selected.length !== 2 || selected[0] !== 2 || selected[1] !== 4) {
      captchaImageStage.classList.remove("is-incorrect");
      captchaImageStage.offsetWidth;
      captchaImageStage.classList.add("is-incorrect");
      popupStatus.textContent = "Sélection incorrecte. Réessayez.";
      captchaTimer = window.setTimeout(function () {
        captchaImageStage.classList.remove("is-incorrect");
        captchaVerify.disabled = false;
        captchaCells.forEach(function (cell) { cell.disabled = false; });
      }, 450);
      return;
    }

    popupStatus.textContent = "Sélection validée.";
    captchaImageStage.classList.add("is-complete");
    captchaTimer = window.setTimeout(function () {
      if (!popup.open) return;
      captchaImageStage.hidden = true;
      captchaPlinkoStage.hidden = false;
      captchaVerify.disabled = false;
      captchaImageStage.classList.remove("is-complete");
      updateCaptchaDisplay();
      popupStatus.textContent = "";
    }, 260);
  }

  function cancelCookieToss() {
    if (cookieTossFrame) window.cancelAnimationFrame(cookieTossFrame);
    cookieTossFrame = 0;
    cookieTossRunning = false;
    cookieTossDialog.classList.remove("is-flipping");
    cookieGuessButtons.forEach(function (button) { button.disabled = false; });
    cookieFlipButton.disabled = !cookieGuess;
  }

  function resetCookieToss() {
    cancelCookieToss();
    cookieActionChoice = null;
    cookieGuess = null;
    cookieTossResult = null;
    cookieGuessButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", "false");
      button.disabled = false;
    });
    cookieFlipButton.disabled = true;
    cookieContinueButton.hidden = true;
    cookieTossStatus.textContent = "Choisissez pile ou face pour commencer.";
    cookieTossDialog.classList.remove("is-revealing");
    cookieCoinMotion.style.transform = "translate3d(0, 0, 0)";
    cookieCoinRotor.style.transform = "rotateX(0deg) rotateY(0deg)";
    cookieCoinShadow.style.transform = "translateX(-50%) scaleX(1)";
    cookieCoinShadow.style.opacity = "";
  }

  function openCookieToss(button) {
    if (!popup.open || cookieTossDialog.open) return;
    resetCookieToss();
    cookieActionChoice = button.getAttribute("data-cookie-choice");
    cookieTossDialog.showModal();
    cookieGuessButtons[0].focus();
  }

  function finishCookieToss(result, rotation) {
    cookieTossRunning = false;
    cookieTossFrame = 0;
    cookieTossResult = result;
    cookieTossDialog.classList.remove("is-flipping");
    cookieTossDialog.classList.add("is-revealing");
    cookieCoinMotion.style.transform = "translate3d(0, 0, 0) rotateZ(0deg)";
    cookieCoinRotor.style.transform = "rotateX(" + rotation + "deg) rotateY(0deg)";
    cookieCoinShadow.style.transform = "translateX(-50%) scaleX(1)";
    cookieCoinShadow.style.opacity = ".58";

    var guessedCorrectly = result === cookieGuess;
    cookieGuessButtons.forEach(function (button) { button.disabled = guessedCorrectly; });
    cookieFlipButton.disabled = guessedCorrectly;
    cookieContinueButton.hidden = !guessedCorrectly;
    var resultLabel = result === "pile" ? "Pile" : "Face";
    if (guessedCorrectly) {
      var actionLabel = cookieActionChoice === "accept" ? "Tout accepter" : "Tout refuser";
      cookieTossStatus.textContent = "Bien vu, " + resultLabel + " ! « " + actionLabel
        + " » est validé pour cette démonstration.";
    } else {
      cookieTossStatus.textContent = "La pièce indique " + resultLabel
        + ". Choisissez à nouveau ou retentez votre chance.";
    }
  }

  function flipCookieToss() {
    if (!cookieTossDialog.open || cookieTossRunning || !cookieGuess) return;
    cookieTossRunning = true;
    cookieGuessButtons.forEach(function (button) { button.disabled = true; });
    cookieFlipButton.disabled = true;
    cookieContinueButton.hidden = true;
    cookieTossDialog.classList.remove("is-revealing");
    cookieTossDialog.classList.add("is-flipping");
    cookieCoinMotion.style.transform = "translate3d(0, 0, 0) rotateZ(0deg)";
    cookieCoinRotor.style.transform = "rotateX(0deg) rotateY(0deg)";
    cookieTossStatus.textContent = "La pièce s'élève, tourne et retombe…";

    var result = randomUnit() < 0.5 ? "pile" : "face";
    var finalRotation = 360 * (4 + Math.floor(randomUnit() * 3)) + (result === "face" ? 180 : 0);
    var rotationDuration = 1.35;
    var elapsed = 0;
    var previousTime = 0;
    var verticalPosition = 0;
    var verticalVelocity = -850;
    var bounceCount = 0;
    var settled = false;
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches
      || document.documentElement.classList.contains("pref-no-motion");

    if (reduceMotion) {
      finishCookieToss(result, finalRotation);
      return;
    }

    function animateToss(time) {
      if (!cookieTossDialog.open || !cookieTossRunning) return;
      var delta = previousTime ? Math.min((time - previousTime) / 1000, 0.035) : 1 / 60;
      previousTime = time;
      elapsed += delta;
      verticalVelocity += 1850 * delta;
      verticalPosition += verticalVelocity * delta;

      if (verticalPosition >= 0 && verticalVelocity > 0) {
        verticalPosition = 0;
        if (verticalVelocity > 105 && bounceCount < 3) {
          verticalVelocity *= -0.27;
          bounceCount += 1;
        } else {
          verticalVelocity = 0;
          settled = true;
        }
      }

      var progress = Math.min(1, elapsed / rotationDuration);
      var easedProgress = 1 - Math.pow(1 - progress, 3);
      var wobble = Math.sin(elapsed * 17) * (1 - progress) * 7;
      var tilt = Math.sin(elapsed * 12) * (1 - progress) * 9;
      var height = Math.max(0, -verticalPosition);
      cookieCoinMotion.style.transform = "translate3d(0, " + verticalPosition + "px, 0) rotateZ(" + wobble + "deg)";
      cookieCoinRotor.style.transform = "rotateX(" + (finalRotation * easedProgress)
        + "deg) rotateY(" + tilt + "deg)";
      cookieCoinShadow.style.transform = "translateX(-50%) scaleX(" + (1 - Math.min(height / 340, .5)) + ")";
      cookieCoinShadow.style.opacity = String(.58 - Math.min(height / 500, .4));

      if (settled && elapsed >= rotationDuration) {
        finishCookieToss(result, finalRotation);
        return;
      }
      cookieTossFrame = window.requestAnimationFrame(animateToss);
    }

    cookieTossFrame = window.requestAnimationFrame(animateToss);
  }

  function updatePopupCountdown() {
    window.clearTimeout(popupTimer);
    var secondsLeft = Math.max(0, Math.ceil((nextPopupAt - Date.now()) / 1000));
    var minutes = String(Math.floor(secondsLeft / 60)).padStart(2, "0");
    var seconds = String(secondsLeft % 60).padStart(2, "0");
    popupCountdown.textContent = "Prochain mini-jeu dans " + minutes + ":" + seconds;
    if (secondsLeft === 0) {
      if (!document.hidden) {
        openPopup();
        return;
      }
    }
    popupTimer = window.setTimeout(updatePopupCountdown, 1000);
  }

  function openPopup() {
    if (!popup || typeof popup.show !== "function" || popup.open) return;
    if (document.hidden) {
      popupTimer = window.setTimeout(openPopup, 1000);
      return;
    }

    var gameId = popupTypes[popupIndex % popupTypes.length];
    popupIndex += 1;
    popupGames.forEach(function (game) {
      game.hidden = game.getAttribute("data-casino-popup-game") !== gameId;
    });
    popup.classList.remove("is-captcha", "is-cookies", "is-plinko");
    popup.classList.add("is-" + gameId);
    popupTitle.textContent = {
      captcha: "Vérification anti-robot",
      cookies: "Vos préférences de confidentialité",
      plinko: "Le défi publicitaire"
    }[gameId];
    popupTag.textContent = {
      captcha: "Vérification du musée",
      cookies: "Confidentialité · simulation",
      plinko: "Mini-jeu publicitaire · démo"
    }[gameId];
    popupStatus.textContent = "";
    popup.show();

    if (gameId === "captcha") {
      resetCaptcha();
    } else if (gameId === "cookies") {
      resetCookieToss();
    } else {
      plinkoBallsInFlight = 0;
      plinkoPockets.forEach(function (pocket) { pocket.classList.remove("is-winning"); });
      plinkoButton.disabled = false;
    }
  }

  function dismissPopup() {
    if (popup.open) popup.close();
  }

  function cancelGameAnimations() {
    window.clearTimeout(captchaTimer);
    window.clearTimeout(plinkoDismissTimer);
    if (cookieTossDialog.open) cookieTossDialog.close();
    else cancelCookieToss();
    cancelPlinkoBalls();
    captchaBallsInFlight = 0;
    plinkoBallsInFlight = 0;
    captchaWon = false;
    captchaBet.disabled = false;
    captchaDrop.disabled = false;
    captchaRestart.hidden = true;
    plinkoButton.disabled = false;
  }

  function removePlinkoBall(ball) {
    if (!ball || ball.finished) return;
    ball.finished = true;
    if (ball.frameId) window.cancelAnimationFrame(ball.frameId);
    if (ball.element.parentNode) ball.element.parentNode.removeChild(ball.element);
    var index = activePlinkoBalls.indexOf(ball);
    if (index !== -1) activePlinkoBalls.splice(index, 1);
  }

  function cancelPlinkoBalls() {
    activePlinkoBalls.slice().forEach(removePlinkoBall);
  }

  function launchPlinkoBall(field, pockets, onLand) {
    var ball = document.createElement("span");
    ball.className = "plinko-ball is-dropping";
    ball.setAttribute("aria-hidden", "true");
    field.appendChild(ball);

    var radius = ball.getBoundingClientRect().width / 2;
    var fieldBounds = field.getBoundingClientRect();
    var width = field.clientWidth;
    var height = field.clientHeight;
    var pegs = Array.prototype.slice.call(field.querySelectorAll(".plinko-peg-row i")).map(function (peg) {
      var bounds = peg.getBoundingClientRect();
      return {
        x: bounds.left - fieldBounds.left + bounds.width / 2,
        y: bounds.top - fieldBounds.top + bounds.height / 2,
        radius: Math.max(bounds.width, bounds.height) / 2 + radius
      };
    });
    var state = {
      element: ball,
      field: field,
      frameId: 0,
      finished: false
    };
    var x = width / 2 + (randomUnit() - 0.5) * 5;
    var y = radius + 1;
    var vx = (randomUnit() - 0.5) * 45;
    var vy = 8;
    var previousTime = 0;
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches
      || document.documentElement.classList.contains("pref-no-motion");

    ball.style.left = x + "px";
    ball.style.top = y + "px";
    activePlinkoBalls.push(state);

    function animate(time, instant) {
      if (state.finished) return;
      if (!popup.open) {
        removePlinkoBall(state);
        return;
      }

      var delta = previousTime ? Math.min((time - previousTime) / 1000, 0.035) : 1 / 60;
      previousTime = time;
      var substeps = Math.max(1, Math.ceil(Math.max(Math.abs(vx), Math.abs(vy)) * delta / 4));
      var step = delta / substeps;

      for (var stepIndex = 0; stepIndex < substeps; stepIndex += 1) {
        vy += 820 * step;
        x += vx * step;
        y += vy * step;

        if (x < radius || x > width - radius) {
          x = Math.max(radius, Math.min(width - radius, x));
          vx *= -0.68;
        }

        pegs.forEach(function (peg) {
          var dx = x - peg.x;
          var dy = y - peg.y;
          var distance = Math.sqrt(dx * dx + dy * dy);
          if (distance >= peg.radius) return;
          if (distance === 0) {
            dx = (randomUnit() - 0.5) * 0.02;
            dy = -1;
            distance = Math.sqrt(dx * dx + dy * dy);
          }
          var normalX = dx / distance;
          var normalY = dy / distance;
          x = peg.x + normalX * peg.radius;
          y = peg.y + normalY * peg.radius;
          var approachSpeed = vx * normalX + vy * normalY;
          if (approachSpeed < 0) {
            vx -= 1.68 * approachSpeed * normalX;
            vy -= 1.68 * approachSpeed * normalY;
            vx += normalX * 28 + (randomUnit() - 0.5) * 45;
          }
        });
      }

      if (!instant) {
        ball.style.left = x + "px";
        ball.style.top = y + "px";
      }
      if (y >= height - radius) {
        var pocketIndex = Math.max(0, Math.min(pockets.length - 1, Math.floor(x / width * pockets.length)));
        removePlinkoBall(state);
        onLand(pocketIndex);
        return;
      }
      if (instant) return;
      state.frameId = window.requestAnimationFrame(animate);
    }

    if (reduceMotion) {
      for (var simulationTime = 16; !state.finished && simulationTime <= 5000; simulationTime += 16) {
        animate(simulationTime, true);
      }
      if (!state.finished) {
        var finalPocket = Math.max(0, Math.min(pockets.length - 1, Math.floor(x / width * pockets.length)));
        removePlinkoBall(state);
        onLand(finalPocket);
      }
    } else {
      state.frameId = window.requestAnimationFrame(animate);
    }
    return state;
  }

  function runCaptchaPlinko() {
    if (!popup.open || captchaImageStage.hidden === false || captchaFailed || captchaWon) return;
    if (captchaBallsInFlight >= maxConcurrentBalls) {
      popupStatus.textContent = "Attendez qu'une bille termine avant d'en lancer davantage.";
      return;
    }
    var wager = Number(captchaBet.value);
    if (!Number.isInteger(wager) || wager < 1 || wager > captchaBalance) {
      popupStatus.textContent = "Choisissez une mise entière entre 1 et votre solde.";
      return;
    }

    captchaBallsInFlight += 1;
    captchaRestart.hidden = true;
    captchaBalance = Math.round((captchaBalance - wager) * 100) / 100;
    updateCaptchaDisplay();
    popupStatus.textContent = captchaBallsInFlight + " bille" + (captchaBallsInFlight === 1 ? "" : "s")
      + " en cours ; mise de " + formatCredits(wager) + " crédit" + (wager === 1 ? "" : "s") + " engagée.";
    if (captchaBallsInFlight === 1) {
      captchaPockets.forEach(function (pocket) { pocket.classList.remove("is-winning"); });
    }
    launchPlinkoBall(captchaField, captchaPockets, function (pocketIndex) {
      var pocket = captchaPockets[pocketIndex];
      var multiplier = Number(pocket.getAttribute("data-captcha-pocket"));
      var payout = Math.round(wager * multiplier * 100) / 100;
      pocket.classList.add("is-winning");
      captchaBalance = Math.round((captchaBalance + payout) * 100) / 100;
      captchaBallsInFlight -= 1;
      captchaWon = captchaBalance >= captchaTarget;
      updateCaptchaDisplay();
      if (captchaWon && captchaBallsInFlight === 0) {
        popupStatus.textContent = "Vérification réussie : 100 crédits atteints.";
        captchaDrop.disabled = true;
        captchaBet.disabled = true;
        captchaTimer = window.setTimeout(dismissPopup, 750);
      } else if (captchaBalance < 1 && captchaBallsInFlight === 0) {
        failCaptcha();
      } else if (captchaWon) {
        popupStatus.textContent = "Solde cible atteint ; les billes lancées terminent leur parcours.";
      } else {
        popupStatus.textContent = "Case " + formatCredits(multiplier) + "× : retour de "
          + formatCredits(payout) + " crédits. Solde : " + formatCredits(captchaBalance) + ".";
      }
    });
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

  captchaCells.forEach(function (cell) {
    cell.addEventListener("click", function () {
      if (captchaImageStage.hidden) return;
      var selected = cell.getAttribute("aria-pressed") !== "true";
      cell.setAttribute("aria-pressed", selected ? "true" : "false");
      captchaImageStage.classList.remove("is-incorrect");
      popupStatus.textContent = "";
      captchaVerify.disabled = false;
    });
  });
  captchaVerify.addEventListener("click", verifyImageCaptcha);
  captchaDrop.addEventListener("click", runCaptchaPlinko);
  captchaBet.addEventListener("input", function () {
    if (!captchaFailed && !captchaWon) popupStatus.textContent = "";
  });
  captchaRestart.addEventListener("click", function () {
    resetCaptcha();
    popupStatus.textContent = "Solde réinitialisé à 10 crédits.";
  });

  cookieChoiceButtons.forEach(function (button) {
    button.addEventListener("click", function () { openCookieToss(button); });
  });
  cookieGuessButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      if (!cookieTossDialog.open || cookieTossRunning) return;
      cookieGuess = button.getAttribute("data-cookie-guess");
      cookieGuessButtons.forEach(function (guessButton) {
        guessButton.setAttribute("aria-pressed", String(guessButton === button));
      });
      cookieFlipButton.disabled = false;
      cookieContinueButton.hidden = true;
      cookieTossStatus.textContent = "Vous avez choisi " + (cookieGuess === "pile" ? "Pile" : "Face")
        + ". Lancez la pièce.";
    });
  });
  cookieFlipButton.addEventListener("click", flipCookieToss);
  cookieContinueButton.addEventListener("click", function () {
    if (!cookieTossDialog.open || cookieTossResult !== cookieGuess) return;
    cookieTossDialog.close();
    dismissPopup();
  });
  cookieTossCancelButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      if (cookieTossDialog.open) cookieTossDialog.close();
    });
  });
  cookieTossDialog.addEventListener("close", resetCookieToss);

  plinkoButton.addEventListener("click", function () {
    if (plinkoBallsInFlight >= maxConcurrentBalls) {
      popupStatus.textContent = "Attendez qu'une bille termine avant d'en lancer davantage.";
      return;
    }
    plinkoBallsInFlight += 1;
    plinkoButton.disabled = plinkoBallsInFlight >= maxConcurrentBalls;
    popupStatus.textContent = plinkoBallsInFlight + " bille" + (plinkoBallsInFlight === 1 ? "" : "s") + " en cours…";
    if (plinkoBallsInFlight === 1) {
      plinkoPockets.forEach(function (pocket) { pocket.classList.remove("is-winning"); });
    }
    launchPlinkoBall(plinkoField, plinkoPockets, function (pocketIndex) {
      plinkoBallsInFlight -= 1;
      var pocketNumber = pocketIndex + 1;
      plinkoPockets[pocketIndex].classList.add("is-winning");
      if (pocketNumber === 5) {
        popupStatus.textContent = "Case 5 ! Vous avez gagné le passage (démo).";
        plinkoButton.disabled = true;
        plinkoDismissTimer = window.setTimeout(dismissPopup, 650);
      } else {
        popupStatus.textContent = "La bille tombe dans la case " + pocketNumber
          + ". " + plinkoBallsInFlight + " bille" + (plinkoBallsInFlight === 1 ? "" : "s")
          + " restante" + (plinkoBallsInFlight === 1 ? "" : "s") + ".";
        plinkoButton.disabled = plinkoBallsInFlight >= maxConcurrentBalls;
      }
    });
  });

  popupSkip.addEventListener("click", function (event) {
    event.preventDefault();
    dismissPopup();
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && popup.open && !cookieTossDialog.open) dismissPopup();
  });
  popup.addEventListener("close", function () {
    cancelGameAnimations();
    schedulePopup();
  });
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && !popup.open) updatePopupCountdown();
  });

  ratingButtons.forEach(function (button) { button.disabled = true; });
  buildWheel();
  popupCountdown.textContent = "Un mini-jeu va s'ouvrir à votre arrivée.";
  popupTimer = window.setTimeout(openPopup, 500);
})();
