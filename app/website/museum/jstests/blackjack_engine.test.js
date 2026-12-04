// Tests du moteur de blackjack. Depuis app/website : node --test "museum/jstests/*.test.js"
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { Game, handValue, isBlackjack, RULES } = require("../static/museum/js/blackjack-engine.js");

// c("A", "S") -> carte ; shoe("PD PD ...") : l'ordre de distribution est joueur, croupier, joueur, croupier, puis tirages.
const c = (rank, suit = "S") => ({ rank, suit });
const cards = (text) => text.split(" ").map((rank) => c(rank));

test("valeur des mains, As souples et durs", () => {
  assert.deepEqual(handValue(cards("A 6")), { total: 17, soft: true });
  assert.deepEqual(handValue(cards("A 6 10")), { total: 17, soft: false });
  assert.deepEqual(handValue(cards("A A 9")), { total: 21, soft: true });
  assert.deepEqual(handValue(cards("K Q 5")), { total: 25, soft: false });
  assert.ok(isBlackjack(cards("A K")));
  assert.ok(!isBlackjack(cards("7 7 7")));
});

test("le blackjack du joueur paie 3 pour 2", () => {
  const game = new Game({ shoe: cards("A 9 K 7") });
  game.deal(100);
  assert.equal(game.phase, "done");
  assert.equal(game.hands[0].result.outcome, "blackjack");
  assert.equal(game.balance, 1150);
});

test("gagner, perdre et égalité contre le croupier qui reste à 17", () => {
  let game = new Game({ shoe: cards("10 10 9 7") }); // 19 contre 17
  game.deal(50);
  game.stand();
  assert.equal(game.hands[0].result.outcome, "win");
  assert.equal(game.balance, 1050);

  game = new Game({ shoe: cards("10 10 6 9") }); // 16 contre 19 : on reste et on perd
  game.deal(50);
  game.stand();
  assert.equal(game.balance, 950);

  game = new Game({ shoe: cards("10 10 8 8") }); // 18 partout
  game.deal(50);
  game.stand();
  assert.equal(game.hands[0].result.outcome, "push");
  assert.equal(game.balance, 1000);
});

test("le croupier reste sur un 17 souple et tire sur 16", () => {
  let game = new Game({ shoe: cards("10 A 8 6 5") }); // croupier A+6 = 17 souple : il reste
  game.deal(10);
  assert.equal(game.phase, "insurance"); // il montre un As : l'assurance est proposée d'abord
  game.answerInsurance(false);
  game.stand();
  assert.equal(game.dealer.length, 2);
  assert.equal(game.hands[0].result.outcome, "win"); // 18 > 17

  game = new Game({ shoe: cards("10 10 8 6 9") }); // croupier 16 : il tire et dépasse
  game.deal(10);
  game.stand();
  assert.equal(game.dealer.length, 3);
  assert.equal(game.hands[0].result.label.startsWith("Croupier dépassé"), true);
});

test("dépasser 21 fait perdre tout de suite, même si le croupier dépasse ensuite", () => {
  const game = new Game({ shoe: cards("10 10 6 6 K") });
  game.deal(100);
  const events = game.hit();
  assert.ok(events.some((e) => e.type === "bust"));
  assert.equal(game.phase, "done");
  assert.equal(game.balance, 900);
  assert.equal(game.dealer.length, 2); // le croupier ne tire pas quand toutes les mains ont dépassé
});

test("doubler : mise doublée, une seule carte", () => {
  const game = new Game({ shoe: cards("6 10 5 7 10") }); // 11, on double, on reçoit 10 = 21 ; croupier 17
  game.deal(100);
  assert.ok(game.can().double);
  game.double();
  assert.equal(game.hands[0].cards.length, 3);
  assert.equal(game.hands[0].bet, 200);
  assert.equal(game.balance, 1200);
});

test("séparer une paire joue deux mains avec la même mise", () => {
  // joueur 8 8, croupier 10 7 ; main 1 reçoit 3 (11) puis 10 (21) ; main 2 reçoit 10 (18)
  const game = new Game({ shoe: cards("8 10 8 7 3 10 10") });
  game.deal(50);
  assert.ok(game.can().split);
  game.split();
  assert.equal(game.hands.length, 2);
  assert.equal(game.balance, 900);
  game.hit(); // 8 3 10 = 21 : la main s'arrête seule, la deuxième reçoit sa carte
  assert.equal(game.active, 1);
  game.stand(); // 8 10 = 18 contre 17
  assert.equal(game.phase, "done");
  assert.deepEqual(game.hands.map((h) => h.result.outcome), ["win", "win"]);
  assert.equal(game.balance, 1100);
});

test("les As séparés ne reçoivent qu'une carte et 21 n'est pas un blackjack", () => {
  const game = new Game({ shoe: cards("A 9 A 9 K 5") }); // croupier 18
  game.deal(100);
  game.split();
  assert.equal(game.phase, "done");
  assert.equal(game.hands[0].cards.length, 2);
  assert.equal(game.hands[1].cards.length, 2);
  // A+K = 21 gagne 1 pour 1 (pas 3 pour 2) ; A+5 = 16 perd contre 18
  assert.deepEqual(game.hands.map((h) => h.result.outcome), ["win", "lose"]);
  assert.equal(game.balance, 1000);
});

test("assurance : payée 2 pour 1 quand le croupier a un blackjack", () => {
  const game = new Game({ shoe: cards("10 A 9 K") });
  const events = game.deal(100);
  assert.equal(game.phase, "insurance");
  assert.ok(events.some((e) => e.type === "insurance-offer"));
  game.answerInsurance(true);
  assert.equal(game.phase, "done");
  // mise perdue (-100), assurance de 50 payée 2 pour 1 (+100) : on retrouve 1 000
  assert.equal(game.balance, 1000);
});

test("assurance perdue quand le croupier n'a pas de blackjack, puis on joue", () => {
  const game = new Game({ shoe: cards("10 A 9 5 9") });
  game.deal(100);
  game.answerInsurance(true);
  assert.equal(game.phase, "playing");
  assert.equal(game.balance, 850);
  game.stand(); // croupier A 5 = 16 souple, tire 9 -> A 5 9 = 15, tire...
  assert.equal(game.phase, "done");
});

test("le croupier vérifie son blackjack quand il montre un 10", () => {
  const game = new Game({ shoe: cards("9 K 9 A") });
  game.deal(100);
  assert.equal(game.phase, "done");
  assert.equal(game.hands[0].result.outcome, "lose");
  assert.equal(game.balance, 900);
});

test("mises refusées hors des limites et partie finie sans jetons", () => {
  const game = new Game({ balance: 30, shoe: cards("10 10 6 10 10") });
  assert.throws(() => game.deal(5));
  assert.throws(() => game.deal(40));
  game.deal(30);
  game.hit(); // 26 : dépassé, solde 0
  assert.equal(game.phase, "broke");
  assert.ok(!game.can().deal);
});

test("on ne double ni ne sépare sans assez de jetons", () => {
  const game = new Game({ balance: 100, shoe: cards("8 10 8 7") });
  game.deal(60);
  assert.equal(game.can().double, false);
  assert.equal(game.can().split, false);
});

test("un sabot complet compte 6 jeux de 52 cartes", () => {
  const game = new Game({ random: () => 0.5 });
  assert.equal(game.shoe.length, RULES.decks * 52);
});
