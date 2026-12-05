// Gate visual: carga el juego a 390 px en modo móvil táctil y juega.
// Uso: node tests/game.spec.js   (sale con código != 0 si algo falla)
const { chromium } = require('playwright');
const path = require('path');
const http = require('http');
const fs = require('fs');

const root = path.resolve(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]) === '/' ? 'index.html' : decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

let failures = 0;
function ok(cond, msg) { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) failures++; }
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  await new Promise((r) => server.listen(0, r));
  const url = 'http://127.0.0.1:' + server.address().port + '/';
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(url);
  await wait(400);
  fs.mkdirSync(path.join(root, 'docs/evidence'), { recursive: true });
  await page.screenshot({ path: path.join(root, 'docs/evidence/menu.png') });

  // 1. No está en blanco y no hay scroll lateral
  const pixels = await page.evaluate(() => {
    const c = document.getElementById('c');
    const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    const seen = new Set();
    for (let i = 0; i < d.length; i += 4 * 997) seen.add(d[i] + ',' + d[i + 1] + ',' + d[i + 2]);
    return seen.size;
  });
  ok(pixels > 20, 'canvas no está en blanco (' + pixels + ' colores distintos)');
  const sw = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  ok(sw[0] <= sw[1], 'sin scroll lateral (' + sw[0] + ' <= ' + sw[1] + ')');
  ok(await page.evaluate(() => window.__esquiva.state) === 'menu', 'arranca en la pantalla de inicio');

  // 2. Un toque empieza la partida
  await page.touchscreen.tap(195, 500);
  await wait(150);
  ok(await page.evaluate(() => window.__esquiva.state) === 'play', 'un toque empieza la partida');

  // 3. Arrastrar el dedo mueve la nave (eventos táctiles reales vía CDP)
  const cdp = await ctx.newCDPSession(page);
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  const x0 = await page.evaluate(() => window.__esquiva.playerX);
  await touch('touchStart', 200, 600);
  for (let x = 200; x >= 80; x -= 20) { await touch('touchMove', x, 600); await wait(16); }
  await wait(300);
  const xLeft = await page.evaluate(() => window.__esquiva.playerX);
  ok(xLeft < x0 - 80, 'arrastrar a la izquierda mueve la nave (' + Math.round(x0) + ' -> ' + Math.round(xLeft) + ')');
  for (let x = 80; x <= 380; x += 20) { await touch('touchMove', x, 600); await wait(16); }
  await touch('touchEnd');
  await wait(300);
  const xRight = await page.evaluate(() => window.__esquiva.playerX);
  ok(xRight > xLeft + 150 && xRight <= 390, 'arrastrar a la derecha la mueve y no se sale (' + Math.round(xRight) + ')');

  // 4. Caen cosas y la puntuación sube sola al esquivarlas (sin trucos)
  let scored = false, sawRocks = false;
  for (let i = 0; i < 80 && !scored; i++) {
    await wait(200);
    const s = await page.evaluate(() => ({ st: window.__esquiva.state, sc: window.__esquiva.score, r: window.__esquiva.rocks }));
    if (s.r > 0) sawRocks = true;
    if (s.st === 'over') { await wait(800); await page.touchscreen.tap(195, 500); continue; }
    scored = s.sc > 0;
  }
  ok(sawRocks, 'caen objetos');
  ok(scored, 'la puntuación sube al esquivar');
  if (await page.evaluate(() => window.__esquiva.state) === 'over') { await wait(800); await page.touchscreen.tap(195, 500); }
  await page.evaluate(() => window.__esquiva.addScore(7));
  await page.screenshot({ path: path.join(root, 'docs/evidence/playing.png') });

  // 5. Pausa con el botón y se congela
  await page.touchscreen.tap(390 - 10 - 24, 10 + 24);
  await wait(150);
  ok(await page.evaluate(() => window.__esquiva.state) === 'pause', 'el botón de pausa pausa');
  const frozen1 = await page.evaluate(() => [window.__esquiva.score, window.__esquiva.rocks]);
  await wait(700);
  const frozen2 = await page.evaluate(() => [window.__esquiva.score, window.__esquiva.rocks]);
  ok(JSON.stringify(frozen1) === JSON.stringify(frozen2), 'en pausa el juego está congelado');
  await page.screenshot({ path: path.join(root, 'docs/evidence/pause.png') });
  await page.touchscreen.tap(195, 400);
  await wait(150);
  ok(await page.evaluate(() => window.__esquiva.state) === 'play', 'tocar reanuda');

  // 6. Pausa automática al salir de la app
  await page.evaluate(() => { Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
  ok(await page.evaluate(() => window.__esquiva.state) === 'pause', 'se pausa sola al salir de la app');
  await page.evaluate(() => { Object.defineProperty(document, 'hidden', { value: false, configurable: true }); });
  await page.touchscreen.tap(195, 400);
  await wait(100);

  // 7. Choque -> fin, récord guardado
  const finalScore = await page.evaluate(() => window.__esquiva.score);
  await page.evaluate(() => window.__esquiva.forceHit());
  await wait(150);
  ok(await page.evaluate(() => window.__esquiva.state) === 'over', 'un choque termina la partida');
  const stored = await page.evaluate(() => localStorage.getItem('esquiva.record'));
  ok(Number(stored) === finalScore && finalScore > 0, 'récord guardado en el teléfono (' + stored + ')');
  await page.screenshot({ path: path.join(root, 'docs/evidence/gameover.png') });

  // 8. Toque inmediato no reinicia (evita reinicios sin querer); tras una pausa corta sí
  await page.touchscreen.tap(195, 500);
  await wait(50);
  ok(await page.evaluate(() => window.__esquiva.state) === 'over', 'un toque accidental justo al morir no reinicia');
  await wait(800);
  await page.touchscreen.tap(195, 500);
  await wait(100);
  ok(await page.evaluate(() => window.__esquiva.state === 'play' && window.__esquiva.score === 0), 'tocar otra vez empieza de cero');

  // 9. Una partida peor no pisa el récord, y el récord sobrevive a recargar
  await page.evaluate(() => window.__esquiva.forceHit());
  await wait(100);
  ok(Number(await page.evaluate(() => localStorage.getItem('esquiva.record'))) === finalScore, 'una partida peor no baja el récord');
  await page.reload();
  await wait(300);
  ok(await page.evaluate(() => window.__esquiva.record) === finalScore, 'el récord sigue tras recargar');

  // 10. Sin localStorage (modo privado) el juego no rompe
  const p2 = await ctx.newPage();
  await p2.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); });
  const errs2 = [];
  p2.on('pageerror', (e) => errs2.push(e.message));
  await p2.goto(url);
  await p2.touchscreen.tap(195, 500);
  await wait(100);
  await p2.evaluate(() => { window.__esquiva.addScore(3); window.__esquiva.forceHit(); });
  await wait(100);
  ok(errs2.length === 0 && await p2.evaluate(() => window.__esquiva.state) === 'over', 'sin almacenamiento sigue funcionando');

  // 11. Girar el teléfono
  await page.setViewportSize({ width: 844, height: 390 });
  await wait(300);
  const sw2 = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  ok(sw2[0] <= sw2[1], 'en horizontal tampoco hay scroll lateral');

  ok(errors.length === 0, 'sin errores en la consola' + (errors.length ? ': ' + errors.join(' | ') : ''));
  await browser.close();
  server.close();
  console.log(failures ? failures + ' fallo(s)' : 'TODO OK');
  process.exit(failures ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
