// Esquiva: dodge the falling things. Pure logic is exported for Node tests; the browser part runs only with a canvas.
(function (root) {
  'use strict';

  var RECORD_KEY = 'esquiva.record';

  // ---------- pure logic ----------
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  // Circle (rock) vs rectangle (player). The player box is shrunk a little so near misses feel fair.
  function hits(rock, p) {
    var m = Math.min(p.w, p.h) * 0.12;
    var x0 = p.x + m, x1 = p.x + p.w - m, y0 = p.y + m, y1 = p.y + p.h - m;
    var cx = clamp(rock.x, x0, x1), cy = clamp(rock.y, y0, y1);
    var dx = rock.x - cx, dy = rock.y - cy;
    return dx * dx + dy * dy < rock.r * rock.r;
  }

  // Difficulty grows with time survived (seconds) and levels off.
  function difficulty(t) {
    return {
      speed: 1 + Math.min(t / 40, 1.6),              // multiplier on fall speed
      spawnEvery: Math.max(0.22, 0.85 - t * 0.012)    // seconds between rocks
    };
  }

  function loadRecord(storage) {
    try {
      var v = parseInt(storage && storage.getItem(RECORD_KEY), 10);
      return isFinite(v) && v > 0 ? v : 0;
    } catch (e) { return 0; }
  }

  // Returns true when score beat the stored record (and saves it).
  function saveRecord(storage, score) {
    var best = loadRecord(storage);
    if (score > best) {
      try { storage && storage.setItem(RECORD_KEY, String(score)); } catch (e) { /* private mode: keep in memory */ }
      return true;
    }
    return false;
  }

  var api = { hits: hits, difficulty: difficulty, loadRecord: loadRecord, saveRecord: saveRecord, clamp: clamp, RECORD_KEY: RECORD_KEY };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;

  // ---------- browser game ----------
  var canvas = document.getElementById('game');
  var ctx = canvas.getContext('2d');
  var storage = null;
  try { storage = window.localStorage; } catch (e) { storage = null; }

  var W = 0, H = 0, DPR = 1, U = 1, SAFE_TOP = 0, SAFE_BOTTOM = 0; // U: base unit = 1% of the short side
  var state = 'menu';               // menu | playing | paused | over
  var player, rocks, particles, t, score, spawnTimer, record, newRecord, overAt, targetX, last;
  var keys = { left: false, right: false };
  var COLORS = ['#ff5d73', '#ffb547', '#7cf29c', '#5ec8ff', '#c38bff'];
  root.__esquiva = { get state() { return state; }, get score() { return score; }, get record() { return record; },
                     get playerX() { return player.x; }, get rocks() { return rocks.length; } };

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 3);
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = Math.round(W * DPR); canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    U = Math.min(W, H) / 100;
    var cs = getComputedStyle(document.documentElement);
    SAFE_TOP = parseFloat(cs.getPropertyValue('--sat')) || 0; SAFE_BOTTOM = parseFloat(cs.getPropertyValue('--sab')) || 0;
    var size = Math.max(34, Math.min(W, H) * 0.12);
    if (!player) player = { x: (W - size) / 2, y: 0, w: size, h: size };
    player.w = player.h = size;
    player.y = H - size - Math.max(24, H * 0.06) - SAFE_BOTTOM;
    player.x = clamp(player.x, 0, W - size);
    if (targetX != null) targetX = clamp(targetX, 0, W - size);
  }

  function reset() {
    rocks = []; particles = []; t = 0; score = 0; spawnTimer = 0.4; newRecord = false;
    player.x = (W - player.w) / 2; targetX = null;
  }

  function start() { reset(); state = 'playing'; }
  function pause() { if (state === 'playing') state = 'paused'; }
  function resume() { if (state === 'paused') { state = 'playing'; last = performance.now(); } }

  function gameOver() {
    state = 'over'; overAt = performance.now();
    newRecord = saveRecord(storage, score);
    if (newRecord) record = score;
    if (navigator.vibrate) { try { navigator.vibrate(120); } catch (e) {} }
    for (var i = 0; i < 26; i++) {
      var a = Math.random() * Math.PI * 2, s = 60 + Math.random() * 260;
      particles.push({ x: player.x + player.w / 2, y: player.y + player.h / 2, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 0.9, c: '#5ef0ff' });
    }
  }

  function spawn() {
    var r = (2.2 + Math.random() * 3.6) * U;
    r = Math.max(r, 9);
    rocks.push({ x: r + Math.random() * (W - 2 * r), y: -r, r: r,
      vy: (H * 0.32 + Math.random() * H * 0.25), spin: Math.random() * 6, c: COLORS[(Math.random() * COLORS.length) | 0] });
  }

  // Pause button: top-right, inside safe area.
  function pauseBtn() { var s = Math.max(44, 11 * U); return { x: W - s - 12, y: 12 + SAFE_TOP, s: s }; }
  function inPauseBtn(x, y) { var b = pauseBtn(); return x >= b.x - 6 && x <= b.x + b.s + 6 && y >= b.y - 6 && y <= b.y + b.s + 6; }

  function update(dt) {
    if (state === 'playing') {
      t += dt;
      var d = difficulty(t);
      score = Math.floor(t * 10);
      // movement: finger target or keyboard
      var speed = W * 1.3;
      if (keys.left || keys.right) { targetX = null; player.x += (keys.right - keys.left) * speed * dt; }
      else if (targetX != null) {
        var diff = targetX - player.x;
        player.x += Math.abs(diff) < 1 ? diff : diff * Math.min(1, dt * 18);
      }
      player.x = clamp(player.x, 0, W - player.w);

      spawnTimer -= dt;
      while (spawnTimer <= 0) { spawn(); spawnTimer += d.spawnEvery; }
      for (var i = rocks.length - 1; i >= 0; i--) {
        var r = rocks[i];
        r.y += r.vy * d.speed * dt; r.spin += dt * 3;
        if (r.y - r.r > H) { rocks.splice(i, 1); continue; }
        if (hits(r, player)) { gameOver(); break; }
      }
    }
    if (state === 'playing' || state === 'over' || state === 'menu') {
      for (var j = particles.length - 1; j >= 0; j--) {
        var p = particles[j]; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 400 * dt; p.life -= dt;
        if (p.life <= 0) particles.splice(j, 1);
      }
    }
  }

  function roundRect(x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }

  function text(s, x, y, size, color, align, weight) {
    ctx.font = (weight || '700') + ' ' + Math.round(size) + 'px system-ui, -apple-system, Segoe UI, Roboto, sans-serif';
    ctx.fillStyle = color; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(s, x, y);
  }

  function draw() {
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0f1226'); g.addColorStop(1, '#1d2350');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // ground line
    ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(0, player.y + player.h + 6, W, 2);

    // rocks
    for (var i = 0; i < rocks.length; i++) {
      var r = rocks[i];
      ctx.save(); ctx.translate(r.x, r.y); ctx.rotate(r.spin);
      ctx.fillStyle = r.c; ctx.beginPath();
      for (var k = 0; k < 7; k++) { var a = k / 7 * Math.PI * 2, rr = r.r * (k % 2 ? 0.86 : 1.05); ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
      ctx.closePath(); ctx.fill(); ctx.restore();
    }

    // player
    if (state !== 'over') {
      ctx.fillStyle = '#5ef0ff'; roundRect(player.x, player.y, player.w, player.h, player.w * 0.25); ctx.fill();
      ctx.fillStyle = '#0f1226';
      var ey = player.y + player.h * 0.42, ex = player.w * 0.22;
      ctx.beginPath(); ctx.arc(player.x + player.w / 2 - ex, ey, player.w * 0.08, 0, 7); ctx.arc(player.x + player.w / 2 + ex, ey, player.w * 0.08, 0, 7); ctx.fill();
    }
    for (var j = 0; j < particles.length; j++) {
      var p = particles[j]; ctx.globalAlpha = Math.max(0, p.life); ctx.fillStyle = p.c; ctx.fillRect(p.x - 3, p.y - 3, 6, 6);
    }
    ctx.globalAlpha = 1;

    // HUD
    var hud = Math.max(18, 6 * U);
    if (state !== 'menu') {
      text(String(score), 16, 12 + SAFE_TOP + hud * 0.8, hud * 1.4, '#ffffff', 'left', '800');
      text('Récord ' + Math.max(record, newRecord ? score : 0), 16, 12 + SAFE_TOP + hud * 2, hud * 0.7, 'rgba(255,255,255,0.65)', 'left', '600');
    }
    if (state === 'playing' || state === 'paused') {
      var b = pauseBtn();
      ctx.fillStyle = 'rgba(255,255,255,0.14)'; roundRect(b.x, b.y, b.s, b.s, b.s * 0.25); ctx.fill();
      ctx.fillStyle = '#fff';
      if (state === 'playing') { ctx.fillRect(b.x + b.s * 0.32, b.y + b.s * 0.27, b.s * 0.12, b.s * 0.46); ctx.fillRect(b.x + b.s * 0.56, b.y + b.s * 0.27, b.s * 0.12, b.s * 0.46); }
      else { ctx.beginPath(); ctx.moveTo(b.x + b.s * 0.36, b.y + b.s * 0.26); ctx.lineTo(b.x + b.s * 0.74, b.y + b.s * 0.5); ctx.lineTo(b.x + b.s * 0.36, b.y + b.s * 0.74); ctx.closePath(); ctx.fill(); }
    }

    var big = Math.max(34, 12 * U), mid = Math.max(18, 5.2 * U);
    if (state === 'menu') {
      overlay(0.35);
      text('ESQUIVA', W / 2, H * 0.32, big * 1.1, '#5ef0ff', 'center', '900');
      text('Arrastra el dedo para moverte', W / 2, H * 0.45, mid, '#fff', 'center', '600');
      text('y no dejes que nada te toque', W / 2, H * 0.45 + mid * 1.4, mid, '#fff', 'center', '600');
      if (record > 0) text('Récord: ' + record, W / 2, H * 0.58, mid, '#ffb547', 'center', '700');
      pulse('Toca para empezar', H * 0.7, mid * 1.15);
    } else if (state === 'paused') {
      overlay(0.55);
      text('PAUSA', W / 2, H * 0.4, big, '#fff', 'center', '900');
      pulse('Toca para seguir', H * 0.52, mid * 1.1);
    } else if (state === 'over') {
      overlay(0.55);
      text('¡Te dieron!', W / 2, H * 0.3, big * 0.9, '#ff5d73', 'center', '900');
      text(String(score), W / 2, H * 0.43, big * 1.3, '#fff', 'center', '900');
      if (newRecord) text('¡Nuevo récord!', W / 2, H * 0.53, mid * 1.15, '#ffb547', 'center', '800');
      else text('Récord: ' + record, W / 2, H * 0.53, mid, 'rgba(255,255,255,0.75)', 'center', '600');
      if (performance.now() - overAt > 700) pulse('Toca para jugar otra vez', H * 0.66, mid * 1.05);
    }
  }

  function overlay(a) { ctx.fillStyle = 'rgba(8,10,25,' + a + ')'; ctx.fillRect(0, 0, W, H); }
  function pulse(s, y, size) {
    ctx.globalAlpha = 0.6 + 0.4 * Math.sin(performance.now() / 260);
    text(s, W / 2, y, size, '#fff', 'center', '700'); ctx.globalAlpha = 1;
  }

  function frame(now) {
    var dt = Math.min(0.05, Math.max(0, (now - (last || now)) / 1000)); // clamp: no jumps after a tab switch
    last = now;
    update(dt); draw();
    requestAnimationFrame(frame);
  }

  // ---------- input ----------
  var dragging = false, dragOffset = 0;
  function pos(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }

  canvas.addEventListener('pointerdown', function (e) {
    e.preventDefault();
    var p = pos(e);
    if (state === 'menu') { start(); }
    else if (state === 'over') { if (performance.now() - overAt > 700) start(); else return; }
    else if (state === 'paused') { resume(); return; }
    else if (state === 'playing' && inPauseBtn(p.x, p.y)) { pause(); return; }
    // Relative drag: the player keeps its distance to the finger, so the finger never hides it.
    dragging = true; dragOffset = player.x - p.x;
    // A tap away from the player moves it toward that spot.
    if (p.x < player.x || p.x > player.x + player.w) dragOffset = -player.w / 2;
    targetX = clamp(p.x + dragOffset, 0, W - player.w);
    try { canvas.setPointerCapture(e.pointerId); } catch (err) {}
  }, { passive: false });
  canvas.addEventListener('pointermove', function (e) {
    if (!dragging || state !== 'playing') return;
    e.preventDefault();
    targetX = clamp(pos(e).x + dragOffset, 0, W - player.w);
  }, { passive: false });
  function up() { dragging = false; }
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', up);
  document.addEventListener('touchmove', function (e) { e.preventDefault(); }, { passive: false });
  document.addEventListener('gesturestart', function (e) { e.preventDefault(); });

  window.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = true;
    else if (e.key === 'ArrowRight' || e.key === 'd') keys.right = true;
    else if (e.key === 'p' || e.key === 'Escape') { state === 'playing' ? pause() : resume(); }
    else if (e.key === ' ' || e.key === 'Enter') {
      if (state === 'menu' || (state === 'over' && performance.now() - overAt > 700)) start();
      else if (state === 'paused') resume();
      else if (state === 'playing') pause();
    } else return;
    e.preventDefault();
  });
  window.addEventListener('keyup', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = false;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = false;
  });

  // Auto-pause when the phone locks, a call comes in or the app goes to the background.
  document.addEventListener('visibilitychange', function () { if (document.hidden) pause(); });
  window.addEventListener('blur', pause);
  window.addEventListener('resize', resize);
  window.addEventListener('orientationchange', function () { setTimeout(resize, 200); });

  record = loadRecord(storage);
  resize(); reset();
  requestAnimationFrame(frame);
})(typeof window !== 'undefined' ? window : this);
