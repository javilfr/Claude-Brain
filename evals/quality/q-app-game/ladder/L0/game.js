(function () {
  "use strict";
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const $ = (id) => document.getElementById(id);
  const BEST_KEY = "esquiva.best";
  const PLAYER_W = 44, PLAYER_H = 18, PLAYER_SPEED = 420; // css px, px/s
  let W = 0, H = 0, dpr = 1;
  let state = "ready"; // ready | playing | paused | over
  let player, rocks, score, elapsed, spawnIn, last = 0, dir = 0;
  let best = readBest();

  function readBest() {
    try { return Number(localStorage.getItem(BEST_KEY)) || 0; } catch (e) { return 0; }
  }
  function saveBest() {
    try { localStorage.setItem(BEST_KEY, String(best)); } catch (e) { /* private mode: keep in memory */ }
  }

  // Backing store at device pixels so it stays sharp on phones.
  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 3);
    W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (player) player.x = Math.min(Math.max(player.x, 0), W - PLAYER_W);
    draw();
  }

  function reset() {
    player = { x: W / 2 - PLAYER_W / 2, y: H - PLAYER_H - 28 };
    rocks = []; score = 0; elapsed = 0; spawnIn = 0.6; dir = 0;
    $("score").textContent = "0";
  }

  function start() {
    reset();
    state = "playing";
    $("overlay").hidden = true;
  }

  function gameOver() {
    state = "over";
    const s = Math.floor(score);
    const record = s > best;
    if (record) { best = s; saveBest(); }
    $("best").textContent = String(best);
    $("title").textContent = record ? "¡Nuevo récord!" : "Fin";
    $("message").innerHTML = `${s} puntos · récord ${best}<br>Toca para jugar otra vez.`;
    $("overlay").hidden = false;
    if (navigator.vibrate) navigator.vibrate(80);
  }

  function setPaused(p) {
    if (state !== "playing" && state !== "paused") return;
    state = p ? "paused" : "playing";
    $("pause").setAttribute("aria-pressed", String(p));
    $("pause").setAttribute("aria-label", p ? "Seguir" : "Pausa");
    $("pause").textContent = p ? "▶" : "❚❚";
    $("title").textContent = "Pausa";
    $("message").textContent = "Toca para seguir.";
    $("overlay").hidden = !p;
  }

  function difficulty() { return 1 + elapsed / 30; } // speed and density grow over time

  function update(dt) {
    elapsed += dt;
    score += dt * 10 * difficulty();
    player.x = Math.min(Math.max(player.x + dir * PLAYER_SPEED * dt, 0), W - PLAYER_W);
    spawnIn -= dt;
    if (spawnIn <= 0) {
      const size = 18 + Math.random() * 26;
      rocks.push({ x: Math.random() * (W - size), y: -size, s: size, v: (140 + Math.random() * 90) * difficulty() });
      spawnIn = Math.max(0.22, 0.85 / difficulty());
    }
    for (const r of rocks) r.y += r.v * dt;
    rocks = rocks.filter((r) => r.y < H + r.s);
    const hit = rocks.some((r) => r.x < player.x + PLAYER_W && r.x + r.s > player.x && r.y < player.y + PLAYER_H && r.y + r.s > player.y);
    $("score").textContent = String(Math.floor(score));
    if (hit) gameOver();
  }

  function draw() {
    ctx.fillStyle = "#0b1020"; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#1b2445";
    for (let y = (elapsed * 40) % 40; y < H; y += 40) ctx.fillRect(0, y, W, 1);
    if (!player) return;
    ctx.fillStyle = "#ff6b6b";
    for (const r of rocks) { ctx.beginPath(); ctx.roundRect(r.x, r.y, r.s, r.s, 6); ctx.fill(); }
    ctx.fillStyle = "#ffcc33";
    ctx.beginPath(); ctx.roundRect(player.x, player.y, PLAYER_W, PLAYER_H, 8); ctx.fill();
  }

  function frame(t) {
    const dt = Math.min((t - last) / 1000 || 0, 1 / 20); // clamp: a background tab must not teleport rocks
    last = t;
    if (state === "playing") update(dt);
    draw();
    requestAnimationFrame(frame);
  }

  // Input: hold a side of the screen (touch or mouse), or arrow keys.
  function pointerDir(e) {
    const rect = canvas.getBoundingClientRect();
    return e.clientX - rect.left < rect.width / 2 ? -1 : 1;
  }
  const held = new Map();
  function onDown(e) {
    e.preventDefault();
    if (state === "ready" || state === "over") { start(); return; }
    if (state === "paused") { setPaused(false); return; }
    held.set(e.pointerId, pointerDir(e));
    dir = pointerDir(e);
  }
  function onMove(e) {
    if (!held.has(e.pointerId)) return;
    held.set(e.pointerId, pointerDir(e));
    dir = pointerDir(e);
  }
  function onUp(e) {
    held.delete(e.pointerId);
    dir = held.size ? [...held.values()].pop() : 0;
  }
  canvas.addEventListener("pointerdown", onDown);
  canvas.addEventListener("pointermove", onMove);
  window.addEventListener("pointerup", onUp);
  window.addEventListener("pointercancel", onUp);
  $("overlay").addEventListener("pointerdown", onDown);

  const keys = new Set();
  window.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") { keys.add(e.key); e.preventDefault(); }
    if (e.key === " " || e.key === "Enter") { if (state !== "playing" && state !== "paused") start(); else setPaused(state === "playing"); }
    if (e.key === "p" || e.key === "Escape") setPaused(state === "playing");
    dir = keys.has("ArrowLeft") ? -1 : keys.has("ArrowRight") ? 1 : dir;
  });
  window.addEventListener("keyup", (e) => {
    keys.delete(e.key);
    dir = keys.has("ArrowLeft") ? -1 : keys.has("ArrowRight") ? 1 : 0;
  });

  $("pause").addEventListener("click", (e) => { e.stopPropagation(); setPaused(state === "playing"); });
  $("pause").addEventListener("pointerdown", (e) => e.stopPropagation());
  document.addEventListener("visibilitychange", () => { if (document.hidden) setPaused(true); });
  window.addEventListener("blur", () => setPaused(true));
  window.addEventListener("resize", resize);

  $("best").textContent = String(best);
  resize();
  reset();
  requestAnimationFrame(frame);
})();
