// La table de blackjack du hall : l'interface de la partie.
// Les règles vivent dans blackjack-engine.js ; ici on rejoue ses événements avec des animations
// (Web Animations, sur transform et opacity) et on garde les commandes en accord avec l'état du jeu.
// La galerie (gallery.js) demande l'ouverture avec l'événement « museum:blackjack-open » ; on lui répond
// avec « museum:blackjack-state » (shown : le couloir peut être déchargé ; leaving : le recharger ; closed).
(function () {
  "use strict";

  var dialog = document.querySelector("[data-bj-dialog]");
  var BJ = window.MuseumBlackjack;
  if (!dialog || !BJ || typeof dialog.showModal !== "function") return;

  var RULES = BJ.RULES;
  var room = dialog.querySelector("[data-bj-room]");
  var shoe = dialog.querySelector("[data-bj-shoe]");
  var dealerEl = dialog.querySelector("[data-bj-dealer]");
  var dealerTotal = dialog.querySelector("[data-bj-dealer-total]");
  var handsEl = dialog.querySelector("[data-bj-hands]");
  var messageEl = dialog.querySelector("[data-bj-message]");
  var balanceEl = dialog.querySelector("[data-bj-balance]");
  var betEl = dialog.querySelector("[data-bj-bet]");
  var bettingPanel = dialog.querySelector("[data-bj-betting]");
  var actionsPanel = dialog.querySelector("[data-bj-actions]");
  var insurancePanel = dialog.querySelector("[data-bj-insurance]");
  var insuranceCost = dialog.querySelector("[data-bj-insurance-cost]");
  var brokePanel = dialog.querySelector("[data-bj-broke]");
  var dealButton = dialog.querySelector("[data-bj-deal]");
  var clearButton = dialog.querySelector("[data-bj-clear]");
  var chipButtons = Array.prototype.slice.call(dialog.querySelectorAll("[data-bj-chip]"));
  var actionButtons = {};
  Array.prototype.forEach.call(dialog.querySelectorAll("[data-bj-action]"), function (button) {
    actionButtons[button.getAttribute("data-bj-action")] = button;
  });
  var rules = dialog.querySelector("[data-bj-rules]");
  var helpButton = dialog.querySelector("[data-bj-help-open]");
  var spot = dialog.querySelector("[data-bj-spot]");
  var stackButton = dialog.querySelector("[data-bj-stack]");
  var soundButton = dialog.querySelector("[data-bj-sound]");
  var soundLabel = dialog.querySelector("[data-bj-sound-label]");
  // Bruitages (blackjack-sound.js) ; sans lui, la table reste muette mais fonctionne.
  var SFX = window.MuseumBlackjackSound || { play: function () {}, isEnabled: function () { return false; }, setEnabled: function () {} };
  var CHIP_VALUES = [100, 50, 25, 10];
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  var SUITS = {
    S: { glyph: "♠︎", name: "pique", red: false },
    H: { glyph: "♥︎", name: "cœur", red: true },
    D: { glyph: "♦︎", name: "carreau", red: true },
    C: { glyph: "♣︎", name: "trèfle", red: false }
  };
  var RANK_NAMES = { A: "As", J: "Valet", Q: "Dame", K: "Roi" };

  var game = null;
  var bet = 0;
  var betChips = [];          // la pile de la mise, du bas vers le haut (une valeur par jeton)
  var animating = false;
  var leaving = false;
  var shownBalance = 0;
  var balanceFrame = 0;
  var openedFrom = null;
  // Ce que le joueur voit (en retard sur le moteur pendant les animations).
  var view = { dealer: [], hands: [] };

  function motion() {
    return !reduceMotion.matches && !document.documentElement.classList.contains("pref-no-motion");
  }

  function wait(ms) {
    return new Promise(function (resolve) { window.setTimeout(resolve, motion() ? ms : 0); });
  }

  function format(n) {
    return Math.max(0, Math.round(n)).toLocaleString("fr-FR");
  }

  function emit(phase) {
    document.dispatchEvent(new CustomEvent("museum:blackjack-state", { detail: { phase: phase } }));
  }

  // ------------------------------------------------------------ cartes
  function cardLabel(card) {
    return (RANK_NAMES[card.rank] || card.rank) + " de " + SUITS[card.suit].name;
  }

  function makeCard(card, hidden) {
    var suit = SUITS[card.suit];
    var el = document.createElement("div");
    el.className = "bj-card" + (suit.red ? " is-red" : "") + (hidden ? " is-down" : "");
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", hidden ? "Carte cachée" : cardLabel(card));
    var inner = document.createElement("div");
    inner.className = "bj-card-inner";
    var front = document.createElement("div");
    front.className = "bj-face bj-front";
    var corner = function () {
      var b = document.createElement("b");
      b.textContent = card.rank;
      var small = document.createElement("small");
      small.textContent = suit.glyph;
      b.appendChild(small);
      return b;
    };
    var middle = document.createElement("i");
    middle.textContent = suit.glyph;
    front.append(corner(), middle, corner());
    var back = document.createElement("div");
    back.className = "bj-face bj-back";
    inner.append(front, back);
    el.appendChild(inner);
    return el;
  }

  // FLIP : on note la place de toutes les cartes, on modifie la table, puis chaque carte déjà posée
  // glisse en douceur de son ancienne place à la nouvelle (plutôt que de sauter).
  function rearrange(change) {
    var cards = Array.prototype.slice.call(dialog.querySelectorAll(".bj-card"));
    var before = new Map();
    cards.forEach(function (card) { before.set(card, card.getBoundingClientRect()); });
    change();
    if (!motion()) return;
    cards.forEach(function (card) {
      if (!card.isConnected) return;
      var old = before.get(card);
      var now = card.getBoundingClientRect();
      var dx = old.left - now.left;
      var dy = old.top - now.top;
      if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) return;
      card.animate([
        { transform: "translate(" + dx + "px, " + dy + "px)" },
        { transform: "translate(0, 0)" }
      ], { duration: 320, easing: "cubic-bezier(.2, .8, .2, 1)" });
    });
  }

  // Une carte part du sabot, tourne un peu et vient se poser.
  function slideFromShoe(el) {
    if (!motion()) return Promise.resolve();
    var from = (shoe.offsetParent ? shoe : dealerEl).getBoundingClientRect();
    var to = el.getBoundingClientRect();
    var dx = from.left + from.width / 2 - (to.left + to.width / 2);
    var dy = from.top + from.height / 2 - (to.top + to.height / 2);
    return el.animate([
      { transform: "translate(" + dx + "px, " + dy + "px) rotate(-20deg) scale(.75)", opacity: 0 },
      { opacity: 1, offset: 0.12 },
      { transform: "translate(0, 0) rotate(0deg) scale(1)", opacity: 1 }
    ], { duration: 440, easing: "cubic-bezier(.2, .8, .2, 1)" }).finished;
  }

  // ------------------------------------------------------------ affichage
  function totalText(cards) {
    var visible = cards.filter(function (c) { return !c.hidden; }).map(function (c) { return c.card; });
    if (!visible.length) return "";
    var value = BJ.handValue(visible);
    // « 7/17 » pour une main souple ; une carte seule ou un 21 s'affichent simplement.
    var soft = value.soft && value.total < 21 && visible.length > 1;
    return soft ? (value.total - 10) + "/" + value.total : String(value.total);
  }

  function makeHand(stake) {
    var el = document.createElement("div");
    el.className = "bj-hand";
    var cards = document.createElement("div");
    cards.className = "bj-cards";
    var meta = document.createElement("p");
    meta.className = "bj-hand-meta";
    var chip = document.createElement("span");
    chip.className = "bj-stake";
    chip.textContent = format(stake);
    var total = document.createElement("span");
    total.className = "bj-total";
    meta.append(chip, total);
    var result = document.createElement("p");
    result.className = "bj-result";
    el.append(cards, meta, result);
    return { el: el, cardsEl: cards, chip: chip, total: total, result: result, cards: [], bet: stake };
  }

  function refreshTotals() {
    dealerTotal.textContent = totalText(view.dealer);
    view.hands.forEach(function (hand) { hand.total.textContent = totalText(hand.cards); });
  }

  function setActive(index) {
    view.hands.forEach(function (hand, i) { hand.el.classList.toggle("is-active", i === index); });
    handsEl.classList.toggle("has-several", view.hands.length > 1);
  }

  function setMessage(text) {
    messageEl.textContent = text;
    if (motion() && text) {
      messageEl.animate([
        { opacity: 0, transform: "translateY(6px)" },
        { opacity: 1, transform: "translateY(0)" }
      ], { duration: 260, easing: "ease-out" });
    }
  }

  function showBalance(target) {
    window.cancelAnimationFrame(balanceFrame);
    var from = shownBalance;
    if (!motion() || from === target) {
      shownBalance = target;
      balanceEl.textContent = format(target);
      return;
    }
    var start = null;
    var step = function (now) {
      if (start === null) start = now;
      var t = Math.min(1, (now - start) / 600);
      shownBalance = from + (target - from) * (1 - Math.pow(1 - t, 3));
      balanceEl.textContent = format(shownBalance);
      if (t < 1) balanceFrame = window.requestAnimationFrame(step);
      else shownBalance = target;
    };
    balanceFrame = window.requestAnimationFrame(step);
  }

  function pop(el) {
    if (!motion()) return;
    el.animate([
      { transform: "scale(1.25)", easing: "cubic-bezier(.3, 1.6, .5, 1)" },
      { transform: "scale(1)" }
    ], { duration: 380 });
  }

  // Mise affichée, et ce qu'on peut faire maintenant.
  function refreshControls() {
    var phase = game.phase;
    var can = game.can();
    var betting = (phase === "betting" || phase === "done") && !animating;
    bettingPanel.hidden = !(phase === "betting" || phase === "done");
    actionsPanel.hidden = phase !== "playing";
    insurancePanel.hidden = phase !== "insurance";
    brokePanel.hidden = phase !== "broke";

    var max = game.maxBet();
    betEl.textContent = format(bet);
    spot.hidden = bettingPanel.hidden;
    renderStack(betting);
    chipButtons.forEach(function (chip) {
      chip.disabled = !betting || bet + Number(chip.getAttribute("data-bj-chip")) > max;
    });
    clearButton.disabled = !betting || bet === 0;
    dealButton.disabled = !betting || bet < RULES.minBet || bet > max;
    ["hit", "stand", "double", "split"].forEach(function (name) {
      actionButtons[name].disabled = animating || !can[name];
    });
    dialog.querySelectorAll("[data-bj-insure]").forEach(function (button) { button.disabled = animating; });
  }

  // ------------------------------------------------------------ rejouer les événements du moteur
  async function play(events) {
    animating = true;
    refreshControls();
    for (var i = 0; i < events.length; i += 1) {
      if (leaving) break;
      await playOne(events[i]);
    }
    animating = false;
    refreshTotals();
    refreshControls();
    focusControls();
  }

  async function playOne(event) {
    switch (event.type) {
      case "shuffle":
        setMessage("Le sabot est remélangé.");
        SFX.play("shuffle");
        if (motion()) shoe.animate([
          { transform: "rotate(8deg)" }, { transform: "rotate(-4deg) scale(1.08)" }, { transform: "rotate(8deg)" }
        ], { duration: 500, easing: "ease-in-out" });
        await wait(500);
        break;

      case "card": {
        var hidden = Boolean(event.hidden);
        var el = makeCard(event.card, hidden);
        var entry = { card: event.card, hidden: hidden, el: el };
        var target = event.to === "dealer" ? dealerEl : view.hands[event.hand].cardsEl;
        rearrange(function () { target.appendChild(el); });
        if (event.to === "dealer") view.dealer.push(entry);
        else view.hands[event.hand].cards.push(entry);
        SFX.play("deal");
        await slideFromShoe(el);
        refreshTotals();
        await wait(90);
        break;
      }

      case "reveal": {
        var hole = view.dealer.filter(function (c) { return c.hidden; })[0];
        if (hole) {
          hole.hidden = false;
          hole.el.classList.remove("is-down");
          SFX.play("flip");
          hole.el.setAttribute("aria-label", cardLabel(hole.card));
          await wait(520);
          refreshTotals();
        }
        break;
      }

      case "insurance-offer":
        insuranceCost.textContent = format(Math.floor(view.hands[0].bet / 2));
        setMessage("Le croupier montre un As.");
        break;

      case "insurance-paid":
        setMessage("Assurance payée : +" + format(event.amount));
        showBalance(game.balance);
        await wait(700);
        break;

      case "insurance-lost":
        setMessage("Pas de blackjack pour le croupier : l'assurance est perdue.");
        await wait(700);
        break;

      case "turn":
        setActive(event.hand);
        setMessage(view.hands.length > 1 ? "Main " + (event.hand + 1) + " : à vous de jouer." : "À vous de jouer.");
        break;

      case "double": {
        var doubled = view.hands[event.hand];
        doubled.bet = event.bet;
        doubled.chip.textContent = format(event.bet);
        SFX.play("chip");
        pop(doubled.chip);
        showBalance(game.balance);
        await wait(200);
        break;
      }

      case "split": {
        var source = view.hands[event.hand];
        var moved = source.cards.pop();
        var fresh = makeHand(source.bet);
        rearrange(function () {
          source.el.after(fresh.el);
          fresh.cardsEl.appendChild(moved.el);
        });
        fresh.cards.push(moved);
        view.hands.splice(event.hand + 1, 0, fresh);
        SFX.play("chip");
        setActive(event.hand);
        showBalance(game.balance);
        refreshTotals();
        await wait(380);
        break;
      }

      case "bust": {
        var busted = view.hands[event.hand];
        busted.result.textContent = "Dépassé";
        busted.result.className = "bj-result is-bust";
        busted.el.classList.add("is-settled");
        pop(busted.result);
        await wait(350);
        break;
      }

      case "results":
        await wait(250);
        settle(event);
        break;

      case "broke":
        setMessage("Plus assez de jetons pour une mise.");
        break;

      default:
        break;
    }
  }

  // Résultats de la donne : un badge par main, le solde qui défile, un message.
  function settle(event) {
    setActive(-1);
    var parts = [];
    event.hands.forEach(function (result, i) {
      var hand = view.hands[i];
      if (!hand) return;
      hand.result.textContent = result.label;
      hand.result.className = "bj-result is-" + result.outcome;
      hand.el.classList.add("is-settled");
      pop(hand.result);
      parts.push((view.hands.length > 1 ? "Main " + (i + 1) + " : " : "") + result.label);
    });
    var net = game.balance - roundStartBalance;
    var summary = net > 0 ? "Vous gagnez " + format(net) + " jetons." : net < 0 ? "Vous perdez " + format(-net) + " jetons." : "Mise rendue.";
    setMessage(parts.join(" · ") + " — " + summary);
    showBalance(game.balance);
    if (net > 0) {
      SFX.play("win", event.hands.some(function (result) { return result.outcome === "blackjack"; }));
    }
    // Prochaine mise : la même, si on peut encore se la permettre.
    setBet(Math.min(game.lastBet, game.maxBet()));
  }

  var roundStartBalance = 0;

  // ------------------------------------------------------------ actions du joueur
  async function deal() {
    if (animating || !game.can().deal || bet < RULES.minBet || bet > game.maxBet()) return;
    roundStartBalance = game.balance;
    // On débarrasse la donne précédente.
    var old = Array.prototype.slice.call(dialog.querySelectorAll(".bj-card, .bj-hand"));
    if (old.length && motion()) {
      animating = true;
      refreshControls();
      await Promise.all(Array.prototype.slice.call(dialog.querySelectorAll(".bj-card")).map(function (card) {
        return card.animate([
          { transform: "translate(0, 0)", opacity: 1 },
          { transform: "translate(40px, -30px) rotate(12deg) scale(.85)", opacity: 0 }
        ], { duration: 260, easing: "ease-in", fill: "forwards" }).finished;
      }));
    }
    dealerEl.replaceChildren();
    handsEl.replaceChildren();
    view.dealer = [];
    var first = makeHand(bet);
    view.hands = [first];
    handsEl.appendChild(first.el);
    refreshTotals();
    var events = game.deal(bet);
    showBalance(game.balance);
    setMessage("");
    await play(events);
  }

  function act(name) {
    if (animating || !game.can()[name]) return;
    var events = name === "hit" ? game.hit() : name === "stand" ? game.stand() : name === "double" ? game.double() : game.split();
    play(events);
  }

  // ------------------------------------------------------------ la pile de la mise
  // Une mise donnée, en jetons : les plus gros d'abord (100, 50, 25, 10).
  function setBet(amount) {
    betChips = [];
    var rest = amount >= RULES.minBet ? amount : 0;
    CHIP_VALUES.forEach(function (value) {
      while (rest >= value) {
        betChips.push(value);
        rest -= value;
      }
    });
    betChips.reverse(); // les gros jetons en bas de la pile
    bet = betChips.reduce(function (sum, value) { return sum + value; }, 0);
  }

  function renderStack(enabled) {
    var signature = betChips.join(",");
    if (stackButton.getAttribute("data-signature") !== signature) {
      stackButton.setAttribute("data-signature", signature);
      var nodes = betChips.slice(-14).map(function (value, i) {
        var chip = document.createElement("span");
        chip.className = "bj-stack-chip bj-v" + value;
        chip.style.setProperty("--i", String(i));
        return chip;
      });
      var label = document.createElement("b");
      label.className = "bj-stack-total";
      label.textContent = bet ? format(bet) : "Misez";
      nodes.push(label);
      stackButton.replaceChildren.apply(stackButton, nodes);
    }
    stackButton.disabled = !enabled || !betChips.length;
    stackButton.setAttribute("aria-label", betChips.length
      ? "Mise : " + format(bet) + " jetons. Reprendre le jeton du dessus"
      : "Mise vide");
  }

  // Le jeton part du rack et vole jusqu'au sommet de la pile ; il tinte en se posant.
  function flyChip(fromButton, value, done) {
    if (!motion()) {
      done();
      return;
    }
    var from = fromButton.getBoundingClientRect();
    var chips = stackButton.querySelectorAll(".bj-stack-chip");
    var top = chips.length ? chips[chips.length - 1].getBoundingClientRect() : stackButton.getBoundingClientRect();
    var flyer = document.createElement("span");
    flyer.className = "bj-fly-chip bj-v" + value;
    flyer.style.left = from.left + from.width / 2 + "px";
    flyer.style.top = from.top + from.height / 2 + "px";
    dialog.appendChild(flyer);
    var dx = top.left + top.width / 2 - (from.left + from.width / 2);
    var dy = top.top + top.height / 2 - 6 - (from.top + from.height / 2);
    flyer.animate([
      { transform: "translate(-50%, -50%) scale(1) rotate(0deg)" },
      { transform: "translate(calc(-50% + " + dx * 0.5 + "px), calc(-50% + " + (dy * 0.5 - 40) + "px)) scale(.9) rotate(140deg)", offset: 0.5 },
      { transform: "translate(calc(-50% + " + dx + "px), calc(-50% + " + dy + "px)) scale(.8, .3) rotate(0deg)" }
    ], { duration: 320, easing: "cubic-bezier(.3, .6, .4, 1)" }).finished.then(function () {
      flyer.remove();
      done();
    }, function () {
      flyer.remove();
      done();
    });
  }

  function addChip(value, fromButton) {
    if (animating) return;
    if (bet + value > game.maxBet()) return;
    betChips.push(value);
    bet += value;
    flyChip(fromButton, value, function () {
      SFX.play("chip");
      refreshControls();
      var chips = stackButton.querySelectorAll(".bj-stack-chip");
      if (chips.length && motion()) {
        chips[chips.length - 1].animate([
          { transform: "translateY(calc(var(--i) * -5px - 10px))", opacity: 0.6 },
          { transform: "translateY(calc(var(--i) * -5px))", opacity: 1 }
        ], { duration: 160, easing: "cubic-bezier(.3, 1.5, .5, 1)" });
      }
      pop(betEl);
    });
    // (La pile n'est redessinée qu'à l'atterrissage : le jeton n'apparaît pas deux fois.)
  }

  // Reprendre le jeton du dessus (clic sur la pile).
  function removeTopChip() {
    if (animating || !betChips.length) return;
    var value = betChips.pop();
    bet -= value;
    var chips = stackButton.querySelectorAll(".bj-stack-chip");
    var topChip = chips[chips.length - 1];
    SFX.play("chipOff");
    var finish = function () { refreshControls(); };
    if (topChip && motion()) {
      topChip.animate([
        { transform: "translateY(calc(var(--i) * -5px))", opacity: 1 },
        { transform: "translateY(calc(var(--i) * -5px - 26px)) scale(.9)", opacity: 0 }
      ], { duration: 200, easing: "ease-in", fill: "forwards" }).finished.then(finish, finish);
    } else {
      finish();
    }
    pop(betEl);
  }

  // Après chaque étape, le focus va sur la commande la plus probable (au clavier, on enchaîne sans chercher).
  function focusControls() {
    if (!dialog.open || rules.classList.contains("is-open")) return;
    if (dialog.contains(document.activeElement) && !document.activeElement.disabled
      && document.activeElement.offsetParent !== null && document.activeElement !== dialog) return;
    var target = !actionsPanel.hidden ? actionButtons.hit
      : !insurancePanel.hidden ? insurancePanel.querySelector("[data-bj-insure='no']")
        : !brokePanel.hidden ? brokePanel.querySelector("[data-bj-leave]")
          : !dealButton.disabled ? dealButton : chipButtons[0];
    if (target && !target.disabled) target.focus({ preventScroll: true });
  }

  chipButtons.forEach(function (chip) {
    chip.addEventListener("click", function () { addChip(Number(chip.getAttribute("data-bj-chip")), chip); });
  });
  stackButton.addEventListener("click", removeTopChip);
  clearButton.addEventListener("click", function () {
    if (animating || !betChips.length) return;
    SFX.play("chipsOff", betChips.length);
    betChips = [];
    bet = 0;
    refreshControls();
  });

  // Son : coupé ou rétabli, et mémorisé.
  function refreshSound() {
    var on = SFX.isEnabled();
    soundButton.setAttribute("aria-pressed", String(on));
    soundLabel.textContent = on ? "Son" : "Muet";
  }
  soundButton.addEventListener("click", function () {
    SFX.setEnabled(!SFX.isEnabled());
    refreshSound();
    if (SFX.isEnabled()) SFX.play("chip");
  });
  dealButton.addEventListener("click", deal);
  Object.keys(actionButtons).forEach(function (name) {
    actionButtons[name].addEventListener("click", function () { act(name); });
  });
  dialog.querySelectorAll("[data-bj-insure]").forEach(function (button) {
    button.addEventListener("click", function () {
      if (animating || game.phase !== "insurance") return;
      var take = button.getAttribute("data-bj-insure") === "yes";
      if (take) SFX.play("chip");
      var events = game.answerInsurance(take);
      showBalance(game.balance);
      play(events);
    });
  });

  // ------------------------------------------------------------ fiche d'aide
  function openRules() {
    rules.classList.add("is-open");
    helpButton.setAttribute("aria-expanded", "true");
    rules.focus({ preventScroll: true });
  }
  function closeRules() {
    if (!rules.classList.contains("is-open")) return;
    rules.classList.remove("is-open");
    helpButton.setAttribute("aria-expanded", "false");
    helpButton.focus({ preventScroll: true });
  }
  helpButton.addEventListener("click", function () {
    if (rules.classList.contains("is-open")) closeRules();
    else openRules();
  });
  dialog.querySelector("[data-bj-help-close]").addEventListener("click", closeRules);

  // ------------------------------------------------------------ clavier
  dialog.addEventListener("keydown", function (event) {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (rules.classList.contains("is-open")) return;
    var key = event.key.toLowerCase();
    var map = { t: "hit", r: "stand", d: "double", s: "split" };
    if (map[key] && !actionsPanel.hidden) {
      event.preventDefault();
      act(map[key]);
    } else if (event.key === "Enter" && !event.target.closest("button") && !bettingPanel.hidden) {
      event.preventDefault();
      deal();
    }
  });

  // Échap : d'abord fermer l'aide, sinon quitter la table.
  dialog.addEventListener("cancel", function (event) {
    event.preventDefault();
    if (rules.classList.contains("is-open")) closeRules();
    else leave();
  });
  dialog.querySelectorAll("[data-bj-leave]").forEach(function (button) {
    button.addEventListener("click", leave);
  });

  // ------------------------------------------------------------ s'asseoir, se lever
  // S'asseoir : nouvelle partie à 1 000 jetons (quitter puis revenir remet donc le compteur à zéro).
  function open(fromRect) {
    if (dialog.open) return;
    leaving = false;
    animating = false;
    openedFrom = fromRect || null;
    game = new BJ.Game();
    setBet(Math.min(50, game.maxBet()));
    refreshSound();
    view = { dealer: [], hands: [] };
    dealerEl.replaceChildren();
    handsEl.replaceChildren();
    dealerTotal.textContent = "";
    rules.classList.remove("is-open");
    helpButton.setAttribute("aria-expanded", "false");
    shownBalance = game.balance;
    balanceEl.textContent = format(game.balance);
    messageEl.textContent = "Bienvenue à la table ! Choisissez votre mise, puis distribuez.";
    refreshControls();

    dialog.showModal();
    // showModal donne le focus au premier bouton (« Aide ») : on le place plutôt sur « Distribuer ».
    (dealButton.disabled ? chipButtons[0] : dealButton).focus({ preventScroll: true });
    var shown = false;
    var done = function () {
      if (shown || !dialog.open) return;
      shown = true;
      emit("shown");
    };
    if (!motion()) {
      done();
      return;
    }
    room.animate(fromTable(), { duration: 560, easing: "cubic-bezier(.2, .8, .2, 1)" }).finished.then(done, done);
    // Filet de sécurité : un onglet en arrière-plan peut geler l'animation ; on n'attend pas plus.
    window.setTimeout(done, 800);
    try {
      dialog.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 400, pseudoElement: "::backdrop" });
    } catch (error) { /* navigateur sans animation du fond : tant pis */ }
  }

  // La salle de jeu « sort » de la table du hall : elle part de la taille et de la place de la table.
  function fromTable() {
    var box = room.getBoundingClientRect();
    if (!openedFrom || !box.width) {
      return [{ transform: "scale(.9)", opacity: 0 }, { transform: "none", opacity: 1 }];
    }
    var scale = Math.max(0.08, openedFrom.width / box.width);
    var dx = openedFrom.left + openedFrom.width / 2 - (box.left + box.width / 2);
    var dy = openedFrom.top + openedFrom.height / 2 - (box.top + box.height / 2);
    return [
      { transform: "translate(" + dx + "px, " + dy + "px) scale(" + scale + ")", opacity: 0.2 },
      { opacity: 1, offset: 0.35 },
      { transform: "none", opacity: 1 }
    ];
  }

  function leave() {
    if (!dialog.open || leaving) return;
    leaving = true;
    emit("leaving");
    var finished = false;
    var finish = function () {
      if (finished) return;
      finished = true;
      dialog.close();
      window.cancelAnimationFrame(balanceFrame);
      room.getAnimations().forEach(function (animation) { animation.cancel(); });
      emit("closed");
    };
    if (!motion()) {
      finish();
      return;
    }
    var keyframes = fromTable().reverse().map(function (frame) {
      var copy = Object.assign({}, frame);
      delete copy.offset;
      return copy;
    });
    room.animate(keyframes, { duration: 380, easing: "cubic-bezier(.5, 0, .75, 0)", fill: "forwards" }).finished.then(finish, finish);
    // Filet de sécurité : si l'animation est gelée (onglet en arrière-plan), on se lève quand même.
    window.setTimeout(finish, 600);
  }

  // Filet de sécurité : si le dialogue se ferme autrement, la galerie retrouve la main.
  dialog.addEventListener("close", function () {
    if (!leaving) {
      leaving = true;
      emit("leaving");
      emit("closed");
    }
  });

  document.addEventListener("museum:blackjack-open", function (event) {
    open(event.detail && event.detail.from);
  });
})();
