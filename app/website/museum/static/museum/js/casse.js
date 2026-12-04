// ===== Casse-briques =====
(() => {
  // no intro when coming back to a search result or a section link
  if (location.search || location.hash) return;

  const add = html => {
    document.body.insertAdjacentHTML("beforeend", html);
    return document.body.lastElementChild;
  };

  // ---------- Sound (generated, no audio files) ----------
  let audio, muted = false;
  function sound(freq, time = 0.12, type = "square", volume = 0.08) {
    if (muted) return;
    audio ||= new AudioContext();
    const osc = audio.createOscillator(), gain = audio.createGain(), t = audio.currentTime;
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t);
    osc.frequency.exponentialRampToValueAtTime(Math.max(30, freq / 3), t + time);
    gain.gain.setValueAtTime(volume, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + time);
    osc.connect(gain).connect(audio.destination);
    osc.start(t);
    osc.stop(t + time);
  }

  // ---------- Shake ----------
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches ||
    /no-motion/.test(document.documentElement.className + [...document.documentElement.attributes].map(a => a.name).join(" "));
  function shake(power = 6, time = 220) {
    if (still) return;
    const frames = Array.from({ length: 8 }, (_, i) => ({
      translate: i === 7 ? "0 0" : `${(Math.random() - .5) * power * 2}px ${(Math.random() - .5) * power * 2}px`
    }));
    // main and nav only, so the paddle and ball stay steady
    document.querySelectorAll("main, header, footer").forEach(el => el.animate(frames, { duration: time }));
  }
  function tremble(el) {
    if (still) return;
    el.classList.remove("tremble");
    void el.offsetWidth;
    el.classList.add("tremble");
  }

  // ---------- Intro ----------
  const intro = add(`<div id="intro">
    <div id="grow"><div id="spinWrap"><div id="ring"></div><div id="icon">🌙</div></div></div>
    <button id="click">Cliquez ici</button><button id="skip">Visiter sans jouer</button></div>`);
  document.body.style.overflow = "hidden";
  intro.querySelector("#skip").onclick = () => { intro.remove(); document.body.style.overflow = ""; };
  let clicks = 0;
  intro.querySelector("#click").onclick = e => {
    clicks++;
    sound(200 + clicks * 150, 0.25, "sawtooth");
    tremble(intro);
    if (clicks <= 3) {
      intro.querySelector("#grow").style.transform = `scale(${1 + clicks * 0.35})`;
      if (clicks === 3) e.target.textContent = "Entrer 💥";
    } else { // size stops at 3, next click enters
      intro.remove();
      document.body.style.overflow = "";
      scrollTo({ top: 0, behavior: still ? "auto" : "instant" });
      start();
    }
  };

  // ---------- Game ----------
  function start() {
    const paddle = add(`<div id="paddle"></div>`);
    const ball = add(`<div id="ball"></div>`);
    const hud = add(`<div id="hud"><span></span><button>Pause</button><button>Réparer</button><button>Son: ON</button></div>`);
    const [pause, repair, mute] = hud.querySelectorAll("button");
    mute.onclick = () => { muted = !muted; mute.textContent = muted ? "Son: OFF" : "Son: ON"; };
    const solid = [...document.querySelectorAll(".brand,.main-nav a,h1,h2,h3,.card-title,.card-art,.button,.stats li,.hero-emblem,.facade-svg,summary")];
    const soft = [...document.querySelectorAll("main p,main li,footer p")];
    const touched = new Set();
    let x = innerWidth / 2, y = innerHeight - 80, vx = 5, vy = -6;
    let px = innerWidth / 2, score = 0, paused = false, done = false, lastScroll = 0;

    const showScore = () => hud.firstChild.textContent = `Casse : ${score}`;
    showScore();
    addEventListener("pointermove", e => px = e.clientX);
    addEventListener("pointerdown", e => px = e.clientX);
    addEventListener("keydown", e => {
      if (e.key === "ArrowLeft") px -= 60;
      if (e.key === "ArrowRight") px += 60;
      px = Math.max(0, Math.min(innerWidth, px));
    });
    pause.onclick = () => { paused = !paused; pause.textContent = paused ? "Continuer" : "Pause"; };
    repair.onclick = () => location.reload();

    // cracks live in a clipped layer so they never make the page longer
    const layer = add(`<div id="cracks"></div>`);
    function crack(cx, cy) {
      sound(1400 + Math.random() * 600, 0.07, "triangle");
      shake(22, 280);
      let lines = "";
      for (let i = 0; i < 7; i++) {
        const a = i * 0.9 + Math.random() * 0.5, r = 90 + Math.random() * 160;
        lines += `M0 0L${Math.cos(a) * r / 2 + 6} ${Math.sin(a) * r / 2}L${Math.cos(a) * r} ${Math.sin(a) * r}`;
      }
      layer.insertAdjacentHTML("beforeend", `<svg class="crack" width="1" height="1"><path d="${lines}" stroke="#cdefff" stroke-width="4" fill="none" opacity=".7"/></svg>`);
      layer.lastElementChild.style.left = cx + "px";
      layer.lastElementChild.style.top = cy + scrollY + "px";
    }

    // shockwave ring where something breaks
    function impact(el) {
      if (still) return;
      const r = el.getBoundingClientRect();
      const wave = add(`<i class="wave"></i>`);
      wave.style.left = r.left + r.width / 2 + "px";
      wave.style.top = r.top + r.height / 2 + "px";
      wave.animate([{ scale: .2, opacity: 1 }, { scale: 11, opacity: 0 }], { duration: 650, easing: "ease-out" })
        .onfinish = () => wave.remove();
    }

    function explode(el) {
      sound(120, 0.6, "sawtooth", 0.25);
      sound(60, 0.7, "square", 0.2);
      sound(900, 0.1);
      shake(55, 600);
      impact(el);
      touched.add(el);
      const r = el.getBoundingClientRect();
      el.classList.add("broken");
      for (let i = 0; i < (still ? 0 : 32); i++) {
        const b = add(`<i class="bit"></i>`);
        b.style.left = r.left + Math.random() * r.width + "px";
        b.style.top = r.top + Math.random() * r.height + "px";
        b.style.background = ["#efc527cc", "#22b8c8cc", "#dff4ffcc", "#ffffff88"][i % 4];
        b.animate(
          [{ transform: "none", opacity: 1 },
           { transform: `translate(${Math.random() * 1200 - 600}px,${Math.random() * 900 - 350}px) rotate(1440deg) scale(.4)`, opacity: 0 }],
          { duration: 1200, easing: "cubic-bezier(.1,.7,.6,1)" }
        ).onfinish = () => b.remove();
      }
      score++;
      showScore();
    }

    const over = el => {
      if (touched.has(el)) return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && x + 20 > r.left && x - 20 < r.right && y + 20 > r.top && y - 20 < r.bottom;
    };

    function finale() {
      done = true;
      sound(80, 1.5, "sawtooth", 0.2);
      shake(25, 1500);
      paddle.remove();
      ball.remove();
      const rest = [...solid, ...soft, ...document.querySelectorAll("footer nav,.footer-grid > p")]
        .filter(el => {
          const r = el.getBoundingClientRect(); // only what is on screen explodes
          return !touched.has(el) && r.width > 0 && r.bottom > 0 && r.top < innerHeight;
        }).slice(0, 30);
      // everything left explodes, one after another, then the final message
      rest.forEach((el, i) => setTimeout(() => explode(el), i * 80));
      setTimeout(() => {
        const end = add(`<div id="intro"><h1>💥 TOUT CASSÉ !</h1><p></p><button id="click">Reconstruire le site</button></div>`);
        end.querySelector("p").textContent = `Éléments détruits : ${score}`;
        end.querySelector("button").onclick = () => location.reload();
      }, rest.length * 80 + 1200);
    }

    // while playing, a click only shoots: links and buttons of the museum stay inactive
    addEventListener("click", e => {
      if (!done && !e.target.closest("#hud")) { e.preventDefault(); e.stopPropagation(); }
    }, true);

    let last = performance.now();
    function loop(now) {
      const dt = Math.min((now - last) / 16.7, 2);
      last = now;
      if (done) return;
      paddle.style.left = px - 75 + "px";
      if (!paused) {
        x += vx * dt;
        y += vy * dt;
        if (x < 20 || x > innerWidth - 20) {
          vx = x < 20 ? Math.abs(vx) : -Math.abs(vx);
          crack(x, y);
        }
        if (y < 20) { vy = Math.abs(vy); crack(x, y); }

        const top = innerHeight - 36;
        if (vy > 0 && y + 20 >= top && y < top + 14 && Math.abs(x - px) < 85) {
          vy = -Math.abs(vy);
          vx = (x - px) / 10;
          sound(440, 0.09);
          tremble(paddle);
        }
        // the ball reaches the bottom: scroll down
        if (y > innerHeight - 20) {
          y = innerHeight - 20;
          vy = -Math.abs(vy);
          crack(x, y);
          const atEnd = scrollY + innerHeight >= document.documentElement.scrollHeight - 5;
          if (atEnd) return finale();
          if (now - lastScroll > 500) {
            scrollBy({ top: innerHeight * 0.8, behavior: still ? "auto" : "smooth" });
            lastScroll = now;
          }
        }

        const hit = solid.find(over);
        if (hit) { crack(x, y); explode(hit); vy = -vy; }
        const text = soft.find(over);
        if (text) { touched.add(text); crack(x, y); tremble(text); }
        ball.style.transform = `translate(${x - 20}px,${y - 20}px)`;
      }
      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
  }
})();
