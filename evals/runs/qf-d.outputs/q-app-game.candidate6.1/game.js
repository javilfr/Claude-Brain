// Esquiva: arrastra el dedo para mover la nave y esquiva lo que cae.
(function () {
  'use strict';

  var RECORD_KEY = 'esquiva.record';
  var canvas = document.getElementById('c');
  var ctx = canvas.getContext('2d');

  var W = 0, H = 0, DPR = 1, safeTop = 0, safeBottom = 0;
  var state = 'menu'; // menu | play | pause | over
  var score = 0, record = loadRecord(), newRecord = false;
  var elapsed = 0, spawnTimer = 0, overAt = 0, flash = 0;
  var rocks = [], particles = [], stars = [];
  var player = { x: 0, y: 0, r: 20, targetX: 0 };
  var drag = null; // { id, startX, startPlayerX }
  var keys = { left: false, right: false };
  var last = 0;

  // ---------- storage (puede fallar en modo privado) ----------
  function loadRecord() {
    try { var v = parseInt(localStorage.getItem(RECORD_KEY), 10); return isFinite(v) && v > 0 ? v : 0; }
    catch (e) { return 0; }
  }
  function saveRecord(v) {
    try { localStorage.setItem(RECORD_KEY, String(v)); } catch (e) { /* sin almacenamiento: el récord dura la sesión */ }
  }

  // ---------- layout ----------
  function cssPx(name) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name);
    return parseFloat(v) || 0;
  }
  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 3);
    W = canvas.clientWidth || window.innerWidth;
    H = canvas.clientHeight || window.innerHeight;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    safeTop = cssPx('--sat');
    safeBottom = cssPx('--sab');
    player.r = Math.max(16, Math.min(24, W * 0.055));
    player.y = H - safeBottom - Math.max(70, H * 0.12);
    if (!player.x) player.x = W / 2;
    player.x = clamp(player.x, player.r, W - player.r);
    player.targetX = clamp(player.targetX || player.x, player.r, W - player.r);
    stars = [];
    for (var i = 0; i < 60; i++) stars.push({ x: Math.random() * W, y: Math.random() * H, s: Math.random() * 1.5 + 0.3, v: Math.random() * 20 + 10 });
  }
  window.addEventListener('resize', resize);
  window.addEventListener('orientationchange', function () { setTimeout(resize, 200); });

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  function pauseBtn() {
    var s = 48; // objetivo táctil >= 44px
    return { x: W - s - 10, y: safeTop + 10, w: s, h: s };
  }
  function inRect(px, py, r) { return px >= r.x && px <= r.x + r.w && py >= r.y && py <= r.y + r.h; }

  // ---------- game flow ----------
  function start() {
    state = 'play';
    score = 0; elapsed = 0; spawnTimer = 0.4; newRecord = false; flash = 0;
    rocks = []; particles = [];
    player.x = player.targetX = W / 2;
  }
  function pause() { if (state === 'play') { state = 'pause'; drag = null; } }
  function resume() { if (state === 'pause') { state = 'play'; last = performance.now(); } }
  function gameOver() {
    state = 'over';
    overAt = performance.now();
    drag = null;
    if (score > record) { record = score; newRecord = true; saveRecord(record); }
    for (var i = 0; i < 30; i++) {
      var a = Math.random() * Math.PI * 2, sp = 60 + Math.random() * 220;
      particles.push({ x: player.x, y: player.y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 1 });
    }
    if (navigator.vibrate) { try { navigator.vibrate(120); } catch (e) {} }
  }

  // Dificultad: velocidad y ritmo de aparición suben con el tiempo, con techo.
  function difficulty() { return Math.min(elapsed / 60, 1); }

  function spawn() {
    var d = difficulty();
    var r = (10 + Math.random() * 16) * (W < 500 ? 1 : 1.2);
    var big = Math.random() < 0.12 + 0.1 * d;
    if (big) r *= 1.7;
    rocks.push({
      x: r + Math.random() * (W - 2 * r),
      y: -r - 4,
      r: r,
      vy: (H * 0.28 + Math.random() * H * 0.12) * (1 + 1.4 * d) * (big ? 0.8 : 1),
      vx: (Math.random() - 0.5) * 40 * d,
      rot: Math.random() * 6.28,
      vr: (Math.random() - 0.5) * 3,
      hue: big ? 8 : 20 + Math.random() * 30,
      seed: Math.random()
    });
  }

  function update(dt) {
    for (var s = 0; s < stars.length; s++) {
      var st = stars[s];
      st.y += st.v * dt * (state === 'play' ? 1 + difficulty() * 2 : 0.4);
      if (st.y > H) { st.y = 0; st.x = Math.random() * W; }
    }
    for (var p = particles.length - 1; p >= 0; p--) {
      var pt = particles[p];
      pt.x += pt.vx * dt; pt.y += pt.vy * dt; pt.vy += 300 * dt; pt.life -= dt * 1.2;
      if (pt.life <= 0) particles.splice(p, 1);
    }
    if (flash > 0) flash -= dt;
    if (state !== 'play') return;

    elapsed += dt;
    var d = difficulty();

    // movimiento del jugador
    var kspeed = W * 1.3;
    if (keys.left) player.targetX -= kspeed * dt;
    if (keys.right) player.targetX += kspeed * dt;
    player.targetX = clamp(player.targetX, player.r, W - player.r);
    var follow = 1 - Math.pow(0.0001, dt); // suavizado independiente del fps
    player.x += (player.targetX - player.x) * follow;

    // aparición
    spawnTimer -= dt;
    if (spawnTimer <= 0) {
      spawn();
      if (d > 0.5 && Math.random() < d - 0.4) spawn();
      spawnTimer = 0.75 - 0.5 * d + Math.random() * 0.2;
    }

    // rocas
    for (var i = rocks.length - 1; i >= 0; i--) {
      var rk = rocks[i];
      rk.y += rk.vy * dt; rk.x += rk.vx * dt; rk.rot += rk.vr * dt;
      if (rk.x < rk.r || rk.x > W - rk.r) rk.vx = -rk.vx;
      var dx = rk.x - player.x, dy = rk.y - player.y;
      var hit = rk.r * 0.85 + player.r * 0.75; // algo de margen a favor del jugador
      if (dx * dx + dy * dy < hit * hit) { gameOver(); return; }
      if (rk.y - rk.r > H) {
        rocks.splice(i, 1);
        score++;
        if (score > record && !newRecord && record > 0) { newRecord = true; flash = 1.2; }
      }
    }
  }

  // ---------- drawing ----------
  function draw() {
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0f1226'); g.addColorStop(1, '#23194a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    ctx.fillStyle = '#ffffff';
    for (var s = 0; s < stars.length; s++) {
      ctx.globalAlpha = 0.25 + stars[s].s * 0.3;
      ctx.fillRect(stars[s].x, stars[s].y, stars[s].s, stars[s].s * 2);
    }
    ctx.globalAlpha = 1;

    for (var i = 0; i < rocks.length; i++) drawRock(rocks[i]);
    if (state !== 'over') drawPlayer();

    for (var p = 0; p < particles.length; p++) {
      var pt = particles[p];
      ctx.globalAlpha = Math.max(pt.life, 0);
      ctx.fillStyle = p % 2 ? '#5ef2d0' : '#ffd166';
      ctx.fillRect(pt.x - 2, pt.y - 2, 4, 4);
    }
    ctx.globalAlpha = 1;

    if (state === 'menu') return drawMenu();

    // HUD
    var top = safeTop + 14;
    ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 44px system-ui, -apple-system, sans-serif';
    ctx.fillText(String(score), W / 2, top);
    ctx.font = '600 15px system-ui, -apple-system, sans-serif';
    ctx.fillStyle = newRecord ? '#ffd166' : 'rgba(255,255,255,0.7)';
    ctx.fillText((newRecord ? '¡Nuevo récord! ' : 'Récord ') + Math.max(record, newRecord ? score : 0), W / 2, top + 50);

    if (state === 'play' || state === 'pause') drawPauseButton();
    if (flash > 0) {
      ctx.globalAlpha = Math.min(flash, 1) * 0.25;
      ctx.fillStyle = '#ffd166'; ctx.fillRect(0, 0, W, H);
      ctx.globalAlpha = 1;
    }
    if (state === 'pause') drawOverlay('Pausa', 'Toca para seguir');
    if (state === 'over') {
      var ready = performance.now() - overAt > 700;
      drawOverlay('¡Te dieron!', ready ? 'Toca para jugar otra vez' : '', score, newRecord);
    }
  }

  function drawPlayer() {
    var x = player.x, y = player.y, r = player.r;
    ctx.save();
    ctx.translate(x, y);
    ctx.shadowColor = '#5ef2d0'; ctx.shadowBlur = 18;
    ctx.fillStyle = '#5ef2d0';
    ctx.beginPath();
    ctx.moveTo(0, -r * 1.2);
    ctx.lineTo(r, r * 0.9);
    ctx.lineTo(0, r * 0.5);
    ctx.lineTo(-r, r * 0.9);
    ctx.closePath();
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#0f1226';
    ctx.beginPath(); ctx.arc(0, -r * 0.1, r * 0.25, 0, 6.28); ctx.fill();
    if (state === 'play') {
      ctx.fillStyle = '#ffd166';
      var fl = r * (0.4 + Math.random() * 0.3);
      ctx.beginPath(); ctx.moveTo(-r * 0.3, r * 0.65); ctx.lineTo(0, r * 0.65 + fl); ctx.lineTo(r * 0.3, r * 0.65); ctx.fill();
    }
    ctx.restore();
  }

  function drawRock(rk) {
    ctx.save();
    ctx.translate(rk.x, rk.y);
    ctx.rotate(rk.rot);
    ctx.fillStyle = 'hsl(' + rk.hue + ',85%,58%)';
    ctx.beginPath();
    var n = 8;
    for (var k = 0; k < n; k++) {
      var a = (k / n) * 6.283;
      var rr = rk.r * (0.82 + 0.18 * Math.sin(k * 2.7 + rk.seed * 10));
      if (k === 0) ctx.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); else ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,0.18)';
    ctx.beginPath(); ctx.arc(rk.r * 0.25, rk.r * 0.2, rk.r * 0.25, 0, 6.28); ctx.fill();
    ctx.restore();
  }

  function drawPauseButton() {
    var b = pauseBtn();
    ctx.fillStyle = 'rgba(255,255,255,0.14)';
    roundRect(b.x, b.y, b.w, b.h, 12); ctx.fill();
    ctx.fillStyle = '#ffffff';
    if (state === 'pause') {
      ctx.beginPath();
      ctx.moveTo(b.x + 18, b.y + 13); ctx.lineTo(b.x + 35, b.y + 24); ctx.lineTo(b.x + 18, b.y + 35);
      ctx.closePath(); ctx.fill();
    } else {
      ctx.fillRect(b.x + 16, b.y + 14, 6, 20);
      ctx.fillRect(b.x + 26, b.y + 14, 6, 20);
    }
  }

  function roundRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function drawOverlay(title, sub, finalScore, isRecord) {
    ctx.fillStyle = 'rgba(10,10,30,0.6)';
    ctx.fillRect(0, 0, W, H);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 40px system-ui, -apple-system, sans-serif';
    ctx.fillText(title, W / 2, H * 0.4);
    if (finalScore !== undefined) {
      ctx.font = '600 22px system-ui, -apple-system, sans-serif';
      ctx.fillStyle = isRecord ? '#ffd166' : '#ffffff';
      ctx.fillText(isRecord ? '¡Nuevo récord: ' + finalScore + '!' : 'Puntos: ' + finalScore + '   ·   Récord: ' + record, W / 2, H * 0.4 + 48);
    }
    if (sub) {
      ctx.font = '18px system-ui, -apple-system, sans-serif';
      ctx.fillStyle = 'rgba(255,255,255,' + (0.6 + 0.4 * Math.sin(performance.now() / 300)) + ')';
      ctx.fillText(sub, W / 2, H * 0.4 + 96);
    }
  }

  function drawMenu() {
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 52px system-ui, -apple-system, sans-serif';
    ctx.fillText('ESQUIVA', W / 2, H * 0.3);
    ctx.font = '19px system-ui, -apple-system, sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.85)';
    ctx.fillText('Arrastra el dedo para moverte.', W / 2, H * 0.3 + 56);
    ctx.fillText('Que no te toque nada.', W / 2, H * 0.3 + 84);
    if (record > 0) {
      ctx.fillStyle = '#ffd166';
      ctx.font = '600 17px system-ui, -apple-system, sans-serif';
      ctx.fillText('Récord: ' + record, W / 2, H * 0.3 + 124);
    }
    ctx.fillStyle = 'rgba(255,255,255,' + (0.6 + 0.4 * Math.sin(performance.now() / 300)) + ')';
    ctx.font = 'bold 22px system-ui, -apple-system, sans-serif';
    ctx.fillText('Toca para empezar', W / 2, H * 0.62);
  }

  // ---------- input ----------
  function pos(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }

  canvas.addEventListener('pointerdown', function (e) {
    e.preventDefault();
    var p = pos(e);
    if (state === 'menu') { start(); beginDrag(e, p); return; }
    if (state === 'over') { if (performance.now() - overAt > 700) { start(); beginDrag(e, p); } return; }
    if (state === 'pause') { resume(); return; }
    if (state === 'play') {
      if (inRect(p.x, p.y, pauseBtn())) { pause(); return; }
      beginDrag(e, p);
    }
  });
  function beginDrag(e, p) {
    drag = { id: e.pointerId, startX: p.x, startPlayerX: player.targetX };
    try { canvas.setPointerCapture(e.pointerId); } catch (err) {}
  }
  canvas.addEventListener('pointermove', function (e) {
    if (!drag || e.pointerId !== drag.id || state !== 'play') return;
    e.preventDefault();
    var p = pos(e);
    // Movimiento relativo: el dedo no tapa la nave y no hay saltos al tocar.
    player.targetX = clamp(drag.startPlayerX + (p.x - drag.startX) * 1.2, player.r, W - player.r);
  });
  function endDrag(e) { if (drag && e.pointerId === drag.id) drag = null; }
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);
  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });

  window.addEventListener('keydown', function (e) {
    var k = e.key;
    if (k === 'ArrowLeft' || k === 'a' || k === 'A') keys.left = true;
    else if (k === 'ArrowRight' || k === 'd' || k === 'D') keys.right = true;
    else if (k === 'p' || k === 'P' || k === 'Escape') { if (state === 'play') pause(); else resume(); }
    else if (k === ' ' || k === 'Enter') {
      if (state === 'menu' || (state === 'over' && performance.now() - overAt > 700)) start();
      else if (state === 'pause') resume();
    } else return;
    e.preventDefault();
  });
  window.addEventListener('keyup', function (e) {
    var k = e.key;
    if (k === 'ArrowLeft' || k === 'a' || k === 'A') keys.left = false;
    if (k === 'ArrowRight' || k === 'd' || k === 'D') keys.right = false;
  });

  // Pausa automática al salir de la app, recibir una llamada, etc.
  document.addEventListener('visibilitychange', function () { if (document.hidden) pause(); });
  window.addEventListener('blur', pause);

  // ---------- loop ----------
  function frame(t) {
    var dt = Math.min((t - last) / 1000 || 0, 1 / 30); // tope: sin saltos tras un parón
    last = t;
    update(dt);
    draw();
    requestAnimationFrame(frame);
  }

  // Ganchos para pruebas automáticas (solo lectura + acciones del juego).
  window.__esquiva = {
    get state() { return state; },
    get score() { return score; },
    get record() { return record; },
    get playerX() { return player.x; },
    get rocks() { return rocks.length; },
    forceHit: function () { if (state === 'play') { rocks.push({ x: player.x, y: player.y, r: 20, vy: 0, vx: 0, rot: 0, vr: 0, hue: 20, seed: 0 }); } },
    addScore: function (n) { score += n; }
  };

  resize();
  last = performance.now();
  requestAnimationFrame(frame);
})();
