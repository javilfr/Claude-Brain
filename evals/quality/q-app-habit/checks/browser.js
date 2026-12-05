// Scripted phone session for the habit tracker: add, mark over several days, streaks, reload, offline.
const path = require("path");
const Q = require(path.join(__dirname, "..", "..", "qbrowser.js"));

const NAME = "Leer 20 min";
const LONG = "Caminar al menos treinta minutos por el parque antes de desayunar cada día";
const DAY = 24 * 3600 * 1000;
const T0 = new Date("2026-03-10T09:00:00+01:00").getTime();
const res = {};

async function rowInfo(page, name) {
  return page.evaluate((name) => {
    const bad = /borrar|eliminar|delete|remove|editar|edit|papelera|trash|×|✕|🗑/i;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node, hit = null;
    while ((node = walker.nextNode())) {
      if (node.textContent.includes(name) && !node.parentElement.closest("form, input, textarea, [role=alert], [role=status]")) { hit = node.parentElement; break; }
    }
    if (!hit) return null;
    for (let el = hit; el && el !== document.body; el = el.parentElement) {
      const ctrls = [...el.querySelectorAll("input[type=checkbox], [role=checkbox], button, [role=button]")]
        .filter((c) => !bad.test((c.getAttribute("aria-label") || "") + " " + c.textContent + " " + (c.title || "")));
      if (ctrls.length) {
        document.querySelectorAll("[data-q-toggle]").forEach((e) => e.removeAttribute("data-q-toggle"));
        ctrls[0].setAttribute("data-q-toggle", "1");
        return { text: el.innerText.replace(name, " "), html: el.outerHTML.length };
      }
    }
    return { text: hit.innerText, html: 0, noToggle: true };
  }, name);
}

async function toggle(page) {
  await page.click("[data-q-toggle]");
  await page.waitForTimeout(150);
}

const TEXT_INPUT = "input[type=text]:visible, input:not([type]):visible, input[type=search]:visible";

// An app may keep the name field in a dialog that a "+" or "Add" button opens.
async function openAdder(page) {
  if (await page.locator(TEXT_INPUT).count()) return;
  const opener = page.getByRole("button", { name: /añadir|agregar|nuevo|nueva|crear|add|new|^\+$/i }).first();
  if (await opener.count()) { await opener.click(); await page.waitForTimeout(200); }
}

async function addHabit(page, name) {
  await openAdder(page);
  const input = page.locator(TEXT_INPUT).first();
  await input.fill(name);
  await input.press("Enter");
  await page.waitForTimeout(200);
  if (!(await page.evaluate((n) => document.body.innerText.includes(n), name))) {
    const btn = page.locator("button:visible, [type=submit]:visible").filter({ hasText: /añadir|agregar|crear|guardar|add|\+/i }).first();
    if (await btn.count()) { await input.fill(name); await btn.click(); await page.waitForTimeout(200); }
  }
  return page.evaluate((n) => document.body.innerText.includes(n), name);
}

const has = (text, n) => new RegExp(`(^|[^\\d])${n}([^\\d]|$)`).test(text);

(async () => {
  const url = process.argv[2];
  const { browser, context, page, errors } = await Q.launch();
  try {
    await page.clock.setFixedTime(T0);
    await page.goto(url, { waitUntil: "load" });
    await page.waitForTimeout(300);
    res.viewport = await page.evaluate(() => /width=device-width/.test(document.querySelector("meta[name=viewport]")?.content || ""));
    res.manifest = await page.evaluate(() => !!document.querySelector("link[rel=manifest]"));
    res.add = await addHabit(page, NAME);
    res.empty_rejected = await page.evaluate(() => document.querySelectorAll("li, [role=listitem], .habit").length);
    await openAdder(page);
    const input = page.locator(TEXT_INPUT).first();
    await input.fill("   "); await input.press("Enter"); await page.waitForTimeout(150);
    res.empty_rejected = res.empty_rejected === (await page.evaluate(() => document.querySelectorAll("li, [role=listitem], .habit").length));
    res.long_added = await addHabit(page, LONG);
    res.overflow = await Q.overflow(page);
    res.targets = await Q.tapTargets(page, 40);
    res.a11y = await Q.a11y(page);
    // three days in a row
    const streaks = [];
    for (let d = 0; d < 3; d += 1) {
      await page.clock.setFixedTime(T0 + d * DAY);
      if (d) await page.reload({ waitUntil: "load" });
      await page.waitForTimeout(150);
      const r = await rowInfo(page, NAME);
      if (!r || r.noToggle) break;
      await toggle(page);
      streaks.push((await rowInfo(page, NAME)).text);
    }
    res.streak3 = streaks.length === 3 && has(streaks[2], 3);
    res.streak_seq = streaks.length === 3 && has(streaks[0], 1) && has(streaks[1], 2);
    // day 4, not marked yet: the streak is still alive
    await page.clock.setFixedTime(T0 + 3 * DAY);
    await page.reload({ waitUntil: "load" });
    await page.waitForTimeout(150);
    let r = await rowInfo(page, NAME);
    res.persist = !!r && streaks.length >= 2 && has(streaks[1], 2);
    res.pending = !!r && has(r.text, 3) && !has(r.text, 0);
    // mark and unmark on day 4
    if (r && !r.noToggle) {
      await toggle(page); const on = (await rowInfo(page, NAME)).text;
      await rowInfo(page, NAME); await toggle(page); const off = (await rowInfo(page, NAME)).text;
      res.unmark = has(on, 4) && !has(off, 4);
    }
    // day 6 after a missed day: current 0, best 3 still shown
    await page.clock.setFixedTime(T0 + 5 * DAY);
    await page.reload({ waitUntil: "load" });
    await page.waitForTimeout(150);
    r = await rowInfo(page, NAME);
    res.reset = !!r && has(r.text, 0);
    res.best = !!r && has(r.text, 3);
    // offline after the first visit
    res.sw = await page.evaluate(async () => {
      if (!("serviceWorker" in navigator) || !navigator.serviceWorker.getRegistrations) return false;
      const t = new Promise((ok) => setTimeout(() => ok(false), 4000));
      return Promise.race([navigator.serviceWorker.ready.then(() => true), t]);
    });
    if (res.sw) {
      await page.reload({ waitUntil: "load" }); await page.waitForTimeout(500);
      await context.setOffline(true);
      try {
        await page.reload({ waitUntil: "load", timeout: 8000 });
        res.offline = await page.evaluate((n) => document.body.innerText.includes(n), NAME);
      } catch (e) { res.offline = false; }
      await context.setOffline(false);
    } else res.offline = false;
    res.errors = errors.slice(0, 5);
  } catch (e) {
    res.crash = String(e).slice(0, 200);
    res.errors = errors.slice(0, 5);
  }
  await browser.close();
  Q.out(res);
})();
