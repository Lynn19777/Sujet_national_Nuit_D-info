// Moteur de blackjack : les règles seules, sans rien afficher. L'interface (blackjack.js) lit l'état
// et rejoue les « événements » (cartes distribuées, carte retournée, résultats) avec ses animations.
// Testé avec Node : `node --test "museum/jstests/*.test.js"` depuis app/website.
//
// Règles de la table (reprises dans la fiche d'aide) :
// sabot de 6 jeux, remélangé quand les trois quarts sont passés ; le croupier tire jusqu'à 17 et reste sur
// un 17 « souple » ; le blackjack paie 3 pour 2 ; doubler sur les deux premières cartes (aussi après une
// séparation) ; séparer deux cartes de même valeur, jusqu'à 4 mains, les As séparés ne reçoivent qu'une
// carte ; assurance proposée quand le croupier montre un As (paie 2 pour 1) ; le croupier vérifie
// s'il a un blackjack quand il montre un As ou une figure/10.
(function (root, factory) {
  var engine = factory();
  if (typeof module === "object" && module.exports) module.exports = engine;
  else root.MuseumBlackjack = engine;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var SUITS = ["S", "H", "D", "C"];
  var RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
  var RULES = {
    decks: 6,
    penetration: 0.75,
    startBalance: 1000,
    minBet: 10,
    maxBet: 500,
    maxHands: 4
  };

  function cardValue(card) {
    if (card.rank === "A") return 11;
    if (card.rank === "J" || card.rank === "Q" || card.rank === "K") return 10;
    return Number(card.rank);
  }

  // Total d'une main : un As vaut 11 tant que cela ne fait pas dépasser 21 (main « souple »), sinon 1.
  function handValue(cards) {
    var total = 0;
    var aces = 0;
    cards.forEach(function (card) {
      total += cardValue(card);
      if (card.rank === "A") aces += 1;
    });
    while (total > 21 && aces > 0) {
      total -= 10;
      aces -= 1;
    }
    return { total: total, soft: aces > 0 };
  }

  function isBlackjack(cards) {
    return cards.length === 2 && handValue(cards).total === 21;
  }

  function newShoe(decks, random) {
    var shoe = [];
    for (var d = 0; d < decks; d += 1) {
      SUITS.forEach(function (suit) {
        RANKS.forEach(function (rank) { shoe.push({ rank: rank, suit: suit }); });
      });
    }
    // Mélange de Fisher-Yates.
    for (var i = shoe.length - 1; i > 0; i -= 1) {
      var j = Math.floor(random() * (i + 1));
      var swap = shoe[i];
      shoe[i] = shoe[j];
      shoe[j] = swap;
    }
    return shoe;
  }

  // options : { balance, random, shoe } (shoe : cartes imposées, pour les tests ; tirées dans l'ordre).
  function Game(options) {
    options = options || {};
    this.random = options.random || Math.random;
    this.balance = options.balance !== undefined ? options.balance : RULES.startBalance;
    this.fixedShoe = options.shoe ? options.shoe.slice() : null;
    this.shoe = this.fixedShoe ? this.fixedShoe.slice() : newShoe(RULES.decks, this.random);
    this.shoeSize = this.shoe.length;
    this.phase = this.balance >= RULES.minBet ? "betting" : "broke";
    this.dealer = [];
    this.hands = [];
    this.active = 0;
    this.insurance = 0;
    this.holeHidden = false;
    this.lastBet = RULES.minBet;
    this.shuffled = false;
  }

  Game.RULES = RULES;

  Game.prototype.draw = function () {
    if (!this.shoe.length) {
      this.shoe = newShoe(RULES.decks, this.random);
      this.shoeSize = this.shoe.length;
    }
    return this.shoe.shift();
  };

  Game.prototype.maxBet = function () {
    return Math.min(RULES.maxBet, this.balance);
  };

  Game.prototype.currentHand = function () {
    return this.hands[this.active] || null;
  };

  // Ce que le joueur peut faire maintenant (l'interface active les boutons en conséquence).
  Game.prototype.can = function () {
    var hand = this.currentHand();
    var playing = this.phase === "playing" && hand && !hand.done;
    return {
      deal: this.phase === "betting" || this.phase === "done",
      hit: Boolean(playing),
      stand: Boolean(playing),
      double: Boolean(playing && hand.cards.length === 2 && this.balance >= hand.bet),
      split: Boolean(playing && hand.cards.length === 2 && this.hands.length < RULES.maxHands
        && cardValue(hand.cards[0]) === cardValue(hand.cards[1]) && this.balance >= hand.bet),
      insurance: this.phase === "insurance"
    };
  };

  // Distribue une nouvelle donne. Renvoie la liste d'événements à animer.
  Game.prototype.deal = function (bet) {
    if (this.phase !== "betting" && this.phase !== "done") throw new Error("Une donne est déjà en cours.");
    bet = Math.floor(bet);
    if (!(bet >= RULES.minBet) || bet > this.maxBet()) throw new Error("Mise invalide.");

    var events = [];
    // Sabot entamé aux trois quarts : on remélange avant la donne.
    if (!this.fixedShoe && this.shoe.length < this.shoeSize * (1 - RULES.penetration)) {
      this.shoe = newShoe(RULES.decks, this.random);
      this.shoeSize = this.shoe.length;
      events.push({ type: "shuffle" });
    }

    this.balance -= bet;
    this.lastBet = bet;
    this.insurance = 0;
    this.hands = [{ cards: [], bet: bet, doubled: false, done: false, fromSplit: false, splitAces: false, result: null }];
    this.active = 0;
    this.dealer = [];
    this.holeHidden = true;

    var self = this;
    [["player"], ["dealer", false], ["player"], ["dealer", true]].forEach(function (step) {
      var card = self.draw();
      if (step[0] === "player") {
        self.hands[0].cards.push(card);
        events.push({ type: "card", to: "player", hand: 0, card: card });
      } else {
        self.dealer.push(card);
        events.push({ type: "card", to: "dealer", card: card, hidden: step[1] });
      }
    });

    if (this.dealer[0].rank === "A" && this.balance >= Math.floor(bet / 2) && Math.floor(bet / 2) > 0) {
      this.phase = "insurance";
      events.push({ type: "insurance-offer" });
      return events;
    }
    return events.concat(this.afterInitialDeal());
  };

  // Le joueur répond à l'offre d'assurance (mise de la moitié de la mise : paie 2 pour 1 si le croupier a un blackjack).
  Game.prototype.answerInsurance = function (take) {
    if (this.phase !== "insurance") throw new Error("Pas d'assurance à prendre.");
    if (take) {
      this.insurance = Math.floor(this.hands[0].bet / 2);
      this.balance -= this.insurance;
    }
    return this.afterInitialDeal();
  };

  // Vérification du blackjack du croupier (As ou 10 visible), puis blackjack du joueur.
  Game.prototype.afterInitialDeal = function () {
    var events = [];
    var hand = this.hands[0];
    var upValue = cardValue(this.dealer[0]);
    var dealerBJ = isBlackjack(this.dealer);
    var playerBJ = isBlackjack(hand.cards);

    if ((upValue === 11 || upValue === 10) && dealerBJ) {
      this.holeHidden = false;
      events.push({ type: "reveal" });
      if (this.insurance) {
        this.balance += this.insurance * 3;
        events.push({ type: "insurance-paid", amount: this.insurance * 2 });
      }
      hand.done = true;
      if (playerBJ) {
        hand.result = { outcome: "push", payout: hand.bet, label: "Égalité : deux blackjacks" };
        this.balance += hand.bet;
      } else {
        hand.result = { outcome: "lose", payout: 0, label: "Blackjack du croupier" };
      }
      this.phase = "done";
      events.push({ type: "results", hands: [hand.result] });
      return events.concat(this.checkBroke());
    }
    if (this.insurance) events.push({ type: "insurance-lost" });

    if (playerBJ) {
      this.holeHidden = false;
      events.push({ type: "reveal" });
      hand.done = true;
      var win = Math.floor(hand.bet * 1.5);
      hand.result = { outcome: "blackjack", payout: hand.bet + win, label: "Blackjack ! +" + win };
      this.balance += hand.bet + win;
      this.phase = "done";
      events.push({ type: "results", hands: [hand.result] });
      return events.concat(this.checkBroke());
    }

    this.phase = "playing";
    events.push({ type: "turn", hand: 0 });
    return events;
  };

  Game.prototype.hit = function () {
    if (!this.can().hit) throw new Error("Impossible de tirer.");
    var hand = this.currentHand();
    var card = this.draw();
    hand.cards.push(card);
    var events = [{ type: "card", to: "player", hand: this.active, card: card }];
    var value = handValue(hand.cards).total;
    if (value > 21) {
      hand.done = true;
      hand.result = { outcome: "bust", payout: 0, label: "Dépassé (" + value + ")" };
      events.push({ type: "bust", hand: this.active });
      return events.concat(this.nextHand());
    }
    if (value === 21) {
      hand.done = true;
      return events.concat(this.nextHand());
    }
    return events;
  };

  Game.prototype.stand = function () {
    if (!this.can().stand) throw new Error("Impossible de rester.");
    this.currentHand().done = true;
    return this.nextHand();
  };

  // Doubler : la mise double, une seule carte, puis la main est terminée.
  Game.prototype.double = function () {
    if (!this.can().double) throw new Error("Impossible de doubler.");
    var hand = this.currentHand();
    this.balance -= hand.bet;
    hand.bet *= 2;
    hand.doubled = true;
    var card = this.draw();
    hand.cards.push(card);
    hand.done = true;
    var events = [{ type: "double", hand: this.active, bet: hand.bet }, { type: "card", to: "player", hand: this.active, card: card }];
    var value = handValue(hand.cards).total;
    if (value > 21) {
      hand.result = { outcome: "bust", payout: 0, label: "Dépassé (" + value + ")" };
      events.push({ type: "bust", hand: this.active });
    }
    return events.concat(this.nextHand());
  };

  // Séparer : deux mains d'une carte chacune, la même mise sur la seconde ; chacune reçoit une deuxième carte.
  Game.prototype.split = function () {
    if (!this.can().split) throw new Error("Impossible de séparer.");
    var hand = this.currentHand();
    var aces = hand.cards[0].rank === "A";
    this.balance -= hand.bet;
    var second = { cards: [hand.cards.pop()], bet: hand.bet, doubled: false, done: false, fromSplit: true, splitAces: aces, result: null };
    hand.fromSplit = true;
    hand.splitAces = aces;
    this.hands.splice(this.active + 1, 0, second);
    var events = [{ type: "split", hand: this.active }];

    var first = this.draw();
    hand.cards.push(first);
    events.push({ type: "card", to: "player", hand: this.active, card: first });
    if (aces) {
      // As séparés : une seule carte chacun, sans rejouer.
      var other = this.draw();
      second.cards.push(other);
      events.push({ type: "card", to: "player", hand: this.active + 1, card: other });
      hand.done = true;
      second.done = true;
      return events.concat(this.nextHand());
    }
    if (handValue(hand.cards).total === 21) {
      hand.done = true;
      return events.concat(this.nextHand());
    }
    return events;
  };

  // Passe à la main suivante, ou au tour du croupier quand toutes les mains sont jouées.
  Game.prototype.nextHand = function () {
    var events = [];
    while (this.active < this.hands.length && this.hands[this.active].done) {
      this.active += 1;
      var hand = this.hands[this.active];
      if (!hand) break;
      if (hand.cards.length === 1) {
        // Main issue d'une séparation : elle reçoit sa deuxième carte au moment d'être jouée.
        var card = this.draw();
        hand.cards.push(card);
        events.push({ type: "card", to: "player", hand: this.active, card: card });
        if (hand.splitAces || handValue(hand.cards).total === 21) hand.done = true;
      }
    }
    if (this.active < this.hands.length) {
      events.push({ type: "turn", hand: this.active });
      return events;
    }
    return events.concat(this.playDealer());
  };

  // Le croupier retourne sa carte, tire jusqu'à 17 (reste sur 17 souple), puis on règle chaque main.
  Game.prototype.playDealer = function () {
    var events = [];
    this.phase = "dealer";
    this.holeHidden = false;
    events.push({ type: "reveal" });

    var live = this.hands.some(function (hand) { return !hand.result; });
    if (live) {
      while (handValue(this.dealer).total < 17) {
        var card = this.draw();
        this.dealer.push(card);
        events.push({ type: "card", to: "dealer", card: card, hidden: false });
      }
    }

    var dealerValue = handValue(this.dealer).total;
    var dealerBust = dealerValue > 21;
    var self = this;
    var results = this.hands.map(function (hand) {
      if (hand.result) return hand.result; // dépassée
      var value = handValue(hand.cards).total;
      if (dealerBust || value > dealerValue) {
        hand.result = { outcome: "win", payout: hand.bet * 2, label: (dealerBust ? "Croupier dépassé" : "Gagné") + " +" + hand.bet };
      } else if (value === dealerValue) {
        hand.result = { outcome: "push", payout: hand.bet, label: "Égalité" };
      } else {
        hand.result = { outcome: "lose", payout: 0, label: "Perdu" };
      }
      self.balance += hand.result.payout;
      return hand.result;
    });

    this.phase = "done";
    events.push({ type: "results", hands: results, dealerBust: dealerBust });
    return events.concat(this.checkBroke());
  };

  Game.prototype.checkBroke = function () {
    if (this.balance < RULES.minBet) {
      this.phase = "broke";
      return [{ type: "broke" }];
    }
    return [];
  };

  return {
    Game: Game,
    RULES: RULES,
    handValue: handValue,
    isBlackjack: isBlackjack,
    cardValue: cardValue,
    newShoe: newShoe
  };
});
