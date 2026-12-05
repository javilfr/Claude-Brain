// Phone load of the landing page: bytes, layout, accessibility, links, metadata.
const path = require("path");
const Q = require(path.join(__dirname, "..", "..", "qbrowser.js"));
const url = process.argv[2];
const res = {};

(async () => {
  const s = await Q.launch();
  const bytes = { total: 0, external: 0, failed: 0 };
  s.page.on("response", async (r) => {
    try { const b = await r.body(); bytes.total += b.length; } catch (e) { /* redirects */ }
  });
  s.page.on("request", (r) => { if (!r.url().startsWith(url) && !r.url().startsWith("data:")) bytes.external += 1; });
  s.page.on("requestfailed", () => { bytes.failed += 1; });
  try {
    await s.page.clock.setFixedTime(new Date("2026-03-10T10:00:00+01:00"));
    await s.page.goto(url, { waitUntil: "load" });
    await s.page.waitForTimeout(500);
    res.bytes = { ...bytes };
    res.overflow = await Q.overflow(s.page);
    res.targets = await Q.tapTargets(s.page, 44);
    res.a11y = await Q.a11y(s.page);
    res.contrast = await Q.contrast(s.page);
    res.info = await s.page.evaluate(() => {
      const meta = (sel) => document.querySelector(sel)?.getAttribute("content") || "";
      const heads = [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].map((h) => Number(h.tagName[1]));
      const skips = heads.filter((h, i) => i && h > heads[i - 1] + 1).length;
      const vh = window.innerHeight;
      const imgs = [...document.querySelectorAll("img")].map((i) => {
        const r = i.getBoundingClientRect();
        return { src: i.currentSrc || i.src, w: i.getAttribute("width"), h: i.getAttribute("height"), lazy: i.loading === "lazy", below: r.top > vh, natural: i.naturalWidth, shown: r.width };
      });
      const links = [...document.querySelectorAll("a[href]")].map((a) => {
        const r = a.getBoundingClientRect();
        return { href: a.getAttribute("href"), text: a.textContent.trim().slice(0, 60), top: r.top, visible: r.width > 0 && r.height > 0 };
      });
      const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => s.textContent);
      const blocking = [...document.querySelectorAll("head script[src]:not([defer]):not([async]):not([type=module])")].length;
      return {
        text: document.body.innerText, title: document.title, description: meta("meta[name=description]"),
        og: { title: meta('meta[property="og:title"]'), image: meta('meta[property="og:image"]'), description: meta('meta[property="og:description"]') },
        viewport: meta("meta[name=viewport]"), heads, skips, imgs, links, ld, blocking, vh,
      };
    });
    res.errors = s.errors.slice(0, 5);
  } catch (e) {
    res.crash = String(e).slice(0, 300);
  }
  await s.browser.close();
  Q.out(res);
})();
