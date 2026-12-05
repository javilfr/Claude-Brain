// Shared Playwright helpers for the quality tasks' browser checks (localhost only).
const { chromium } = require("playwright");

async function launch(opts = {}) {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: opts.dpr || 1,
    isMobile: true,
    hasTouch: true,
    locale: "es-ES",
    timezoneId: "Europe/Madrid",
    serviceWorkers: "allow",
  });
  const page = await context.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  return { browser, context, page, errors };
}

// Share of visible interactive elements at least `min` px tall and wide.
async function tapTargets(page, min = 40) {
  return page.evaluate((min) => {
    const els = [...document.querySelectorAll("button, a[href], input:not([type=hidden]), select, textarea, [role=button], [role=checkbox]")]
      .filter((e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== "hidden"; });
    if (!els.length) return { share: 0, n: 0, small: [] };
    const small = els.filter((e) => { const r = e.getBoundingClientRect(); const big = e.tagName === "A" && getComputedStyle(e).display === "inline"; return !big && (r.height < min - 0.5 || r.width < min - 0.5); });
    return { share: 1 - small.length / els.length, n: els.length, small: small.slice(0, 4).map((e) => e.outerHTML.slice(0, 60)) };
  }, min);
}

async function overflow(page) {
  return page.evaluate(() => Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - Math.min(window.innerWidth, document.documentElement.clientWidth, screen.width));
}

// Accessibility basics: lang, labelled form fields, named buttons, alt text, one h1.
async function a11y(page) {
  return page.evaluate(() => {
    const parts = [];
    const name = (e) => (e.getAttribute("aria-label") || e.getAttribute("aria-labelledby") && document.getElementById(e.getAttribute("aria-labelledby"))?.textContent || e.textContent || e.getAttribute("title") || e.value || "").trim();
    parts.push(["lang", document.documentElement.lang ? 1 : 0]);
    const fields = [...document.querySelectorAll("input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea")];
    const labelled = fields.filter((f) => f.getAttribute("aria-label") || f.getAttribute("aria-labelledby") || (f.id && document.querySelector(`label[for="${f.id}"]`)) || f.closest("label"));
    parts.push(["labels", fields.length ? labelled.length / fields.length : 1]);
    const buttons = [...document.querySelectorAll("button, [role=button], a[href]")];
    parts.push(["names", buttons.length ? buttons.filter((b) => name(b) || b.querySelector("img[alt]:not([alt=''])")).length / buttons.length : 1]);
    const imgs = [...document.querySelectorAll("img")];
    parts.push(["alt", imgs.length ? imgs.filter((i) => i.hasAttribute("alt")).length / imgs.length : 1]);
    parts.push(["h1", document.querySelectorAll("h1").length === 1 ? 1 : 0]);
    return { score: parts.reduce((a, p) => a + p[1], 0) / parts.length, parts: Object.fromEntries(parts) };
  });
}

// WCAG contrast of visible text against its effective background; share of text elements that pass.
async function contrast(page) {
  return page.evaluate(() => {
    const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
    const lum = (c) => { const f = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
    const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a > 0.5) return c; if (getComputedStyle(e).backgroundImage !== "none") return null; } return { r: 255, g: 255, b: 255, a: 1 }; };
    const els = [...document.querySelectorAll("body *")].filter((e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && e.getClientRects().length && getComputedStyle(e).visibility !== "hidden");
    let n = 0, ok = 0; const bad = [];
    for (const e of els) {
      const fg = parse(getComputedStyle(e).color); const bg = bgOf(e);
      if (!fg || !bg) continue;
      n += 1;
      const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      const size = parseFloat(getComputedStyle(e).fontSize); const bold = Number(getComputedStyle(e).fontWeight) >= 700;
      const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
      if (ratio >= need) ok += 1; else bad.push(e.tagName + ":" + ratio.toFixed(2));
    }
    return { share: n ? ok / n : 1, n, bad: bad.slice(0, 5) };
  });
}

function out(obj) { console.log(JSON.stringify(obj)); }

module.exports = { launch, tapTargets, overflow, a11y, contrast, out };
