// Bruitages de la table de blackjack, fabriqués à la volée avec la Web Audio API : aucun fichier son à
// télécharger. Des souffles de bruit filtrés pour les cartes, des tintements brefs pour les jetons d'argile.
// Le contexte audio n'est créé qu'au premier geste de la personne (règle des navigateurs), et le choix
// « son coupé » est mémorisé.
(function (root) {
  "use strict";

  var STORE = "musee-blackjack-son";
  var ctx = null;
  var master = null;
  var noise = null;
  var enabled = readEnabled();

  function readEnabled() {
    try { return localStorage.getItem(STORE) !== "off"; } catch (error) { return true; }
  }

  function audio() {
    if (!enabled) return null;
    var Context = root.AudioContext || root.webkitAudioContext;
    if (!Context) return null;
    if (!ctx) {
      ctx = new Context();
      master = ctx.createGain();
      master.gain.value = 0.55;
      // Un léger compresseur : plusieurs jetons qui tombent ensemble ne saturent pas.
      var compressor = ctx.createDynamicsCompressor();
      compressor.threshold.value = -14;
      compressor.ratio.value = 4;
      master.connect(compressor);
      compressor.connect(ctx.destination);
      // Une seconde de bruit blanc, réutilisée par tous les sons.
      noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      var data = noise.getChannelData(0);
      for (var i = 0; i < data.length; i += 1) data[i] = Math.random() * 2 - 1;
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function jitter(value, amount) {
    return value * (1 + (Math.random() - 0.5) * amount);
  }

  // Un souffle de bruit filtré, avec une enveloppe attaque/chute.
  function burst(at, options) {
    var source = ctx.createBufferSource();
    source.buffer = noise;
    source.playbackRate.value = options.rate || 1;
    var filter = ctx.createBiquadFilter();
    filter.type = options.type || "bandpass";
    filter.frequency.setValueAtTime(options.from, at);
    if (options.to) filter.frequency.exponentialRampToValueAtTime(options.to, at + options.length);
    filter.Q.value = options.q || 0.9;
    var gain = ctx.createGain();
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(options.volume, at + (options.attack || 0.006));
    gain.gain.exponentialRampToValueAtTime(0.0001, at + options.length);
    source.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    source.start(at, Math.random() * 0.5);
    source.stop(at + options.length + 0.02);
  }

  // Un tintement bref : le choc de deux jetons d'argile (deux partiels inharmoniques qui s'éteignent vite).
  function tick(at, pitch, volume) {
    [1, 2.76].forEach(function (ratio, index) {
      var osc = ctx.createOscillator();
      osc.type = index ? "sine" : "triangle";
      osc.frequency.value = pitch * ratio;
      var gain = ctx.createGain();
      var peak = volume * (index ? 0.35 : 1);
      gain.gain.setValueAtTime(0.0001, at);
      gain.gain.exponentialRampToValueAtTime(peak, at + 0.002);
      gain.gain.exponentialRampToValueAtTime(0.0001, at + (index ? 0.03 : 0.07));
      osc.connect(gain);
      gain.connect(master);
      osc.start(at);
      osc.stop(at + 0.09);
    });
    burst(at, { from: 6000, length: 0.018, volume: volume * 0.5, q: 1.4 });
  }

  var sounds = {
    // La carte glisse du sabot sur le feutre.
    deal: function () {
      var now = ctx.currentTime;
      burst(now, { from: jitter(3800, 0.2), to: 1400, length: 0.16, volume: 0.5, q: 0.7, attack: 0.01 });
      burst(now + 0.13, { from: 900, length: 0.05, volume: 0.25, q: 1.2 });
    },
    // Une carte retournée : un claquement sec.
    flip: function () {
      var now = ctx.currentTime;
      burst(now, { from: 2400, to: 900, length: 0.07, volume: 0.6, q: 1.1 });
      burst(now + 0.05, { from: 600, length: 0.04, volume: 0.35, q: 2 });
    },
    // Un jeton posé sur la mise : il tinte sur la pile.
    chip: function () {
      var now = ctx.currentTime;
      var pitch = jitter(2600, 0.15);
      tick(now, pitch, 0.42);
      tick(now + jitter(0.045, 0.3), pitch * 1.12, 0.26);
    },
    // Un jeton repris : un tintement plus grave qui s'éloigne.
    chipOff: function () {
      var now = ctx.currentTime;
      var pitch = jitter(2100, 0.15);
      tick(now, pitch, 0.34);
      tick(now + 0.06, pitch * 0.86, 0.18);
    },
    // Toute la mise reprise : une petite cascade descendante.
    chipsOff: function (count) {
      var now = ctx.currentTime;
      var n = Math.max(2, Math.min(count || 4, 7));
      for (var i = 0; i < n; i += 1) tick(now + i * 0.04, jitter(2400 - i * 120, 0.1), 0.3 - i * 0.025);
    },
    // Gains : les jetons du croupier pleuvent sur la mise.
    win: function (big) {
      var now = ctx.currentTime;
      var n = big ? 12 : 7;
      for (var i = 0; i < n; i += 1) tick(now + i * jitter(0.055, 0.4), jitter(2500 + (i % 3) * 260, 0.12), 0.32);
    },
    // Le sabot remélangé : un « riffle » de cartes.
    shuffle: function () {
      var now = ctx.currentTime;
      for (var i = 0; i < 26; i += 1) {
        burst(now + i * 0.022 + Math.random() * 0.008, { from: jitter(3000, 0.4), length: 0.03, volume: 0.22, q: 1.5 });
      }
    }
  };

  root.MuseumBlackjackSound = {
    play: function (name, arg) {
      if (!sounds[name] || !audio()) return;
      try { sounds[name](arg); } catch (error) { /* le son n'est qu'un plus */ }
    },
    isEnabled: function () { return enabled; },
    setEnabled: function (on) {
      enabled = Boolean(on);
      try { localStorage.setItem(STORE, enabled ? "on" : "off"); } catch (error) { /* tant pis */ }
      if (!enabled && ctx) ctx.suspend();
      if (enabled) audio();
    }
  };
})(window);
