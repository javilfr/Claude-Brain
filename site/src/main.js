import "./style.css";
import { PAGES } from "./pages/index.js";
import { esc } from "./ui.js";

const app = document.getElementById("app");
const nav = document.getElementById("nav");
const menuBtn = document.querySelector(".menu-btn");
const ctx = document.querySelector(".ctx");
const memEl = document.querySelector(".mem");
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ── technique 03, "the site remembers": what you read survives the tab ── */
const KEY = "brain.memory.v1";
const mem = (() => {
  try { return JSON.parse(localStorage.getItem(KEY)) || { read: {}, last: null }; } catch { return { read: {}, last: null }; }
})();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch { /* private mode: forget quietly */ } };
const startMem = mem.last ? { ...mem.last } : null;

nav.innerHTML = PAGES.filter((p) => p.nav)
  .map((p) => `<a href="#/${p.id}" data-id="${p.id}"><span class="t">${p.nav}</span><span class="rd" aria-hidden="true"></span>${p.line ? `<small>${p.line}</small>` : ""}</a>`)
  .join("");

const paintMemory = () => {
  const n = PAGES.filter((p) => mem.read[p.id]).length;
  memEl.innerHTML = `in memory <b>${n}/${PAGES.length}</b>`;
  nav.querySelectorAll("a").forEach((a) => a.classList.toggle("read", !!mem.read[a.dataset.id]));
};

document.getElementById("foot").innerHTML = `<div class="wrap">
  <h6>Colophon</h6>
  <div>
  <p>The Brain, version 0.11.0, live in <code>main</code> since 5 December 2026. Every number on this site comes from the brain's own result files:
  trial rows in <code>evals/runs/</code>, the quality programme in <code>docs/plan/</code>, and the decision log <code>docs/DECISIONS.md</code>.</p>
  <p>Set in Archivo, one variable typeface whose weight and width carry the idea: what is lost is thin and grey, what persists is heavy and blue.
  The blue is Yves Klein's. Data in IBM Plex Mono. How this design was made, and what it refused to copy: <a href="#/process">the process</a>.</p></div></div>`;

menuBtn.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  menuBtn.setAttribute("aria-expanded", open);
});

/* ── the sixth sense: see this very site as plain, with every stylesheet off ── */
const viewBtns = document.querySelectorAll(".view button");
viewBtns.forEach((b) =>
  b.addEventListener("click", () => {
    const plain = b.dataset.view === "plain";
    document.querySelectorAll('style, link[rel="stylesheet"]').forEach((s) => (s.disabled = plain));
    document.documentElement.classList.toggle("plain-view", plain);
    viewBtns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  })
);

let current = null;
function route() {
  const hash = location.hash.replace(/^#\/?/, "");
  const [id, anchor] = hash.split("#");
  const page = PAGES.find((p) => p.id === id) || PAGES[0];
  current = page;
  app.innerHTML = `<div class="page-in">${page.render()}</div>`;
  document.title = page.title ? `${page.title} · The Brain` : "The Brain: what persists when every chat forgets";
  nav.querySelectorAll("a").forEach((a) => a.classList.toggle("on", a.dataset.id === page.id));
  nav.classList.remove("open");
  menuBtn.setAttribute("aria-expanded", "false");
  window.scrollTo({ top: 0, behavior: "instant" });
  mem.read[page.id] = Date.now();
  mem.last = { id: page.id, title: page.nav, section: null, label: null };
  save();
  paintMemory();
  page.mount?.(app);
  wire();
  if (anchor) requestAnimationFrame(() => document.getElementById(anchor)?.scrollIntoView({ block: "start" }));
}

function wire() {
  app.querySelectorAll("a[data-anchor]").forEach((a) =>
    a.addEventListener("click", (e) => {
      e.preventDefault();
      document.getElementById(a.getAttribute("href").slice(1))?.scrollIntoView({ behavior: "smooth", block: "start" });
    })
  );
  const io = new IntersectionObserver(
    (entries) =>
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const el = en.target;
        el.classList.add("in");
        el.querySelectorAll(".bar-fill[data-w]").forEach((b, i) => setTimeout(() => (b.style.width = b.dataset.w + "%"), 70 * i));
        el.querySelectorAll("[data-count]").forEach(countUp);
        if (el.matches("[data-count]")) countUp(el);
        io.unobserve(el);
      }),
    { threshold: 0, rootMargin: "0px 0px -6% 0px" }
  );
  app.querySelectorAll(".rv, .figs").forEach((el) => io.observe(el));
  onScroll();
}

/* ── scroll-linked techniques: context meter, scrubbed numbers, exploded layers ── */
const clamp = (v) => Math.max(0, Math.min(1, v));
let ticking = false;
let lastSave = 0;
function onScroll() {
  ticking = false;
  const vh = innerHeight;
  const max = document.documentElement.scrollHeight - vh;
  ctx.style.width = (max > 0 ? (scrollY / max) * 100 : 0) + "%";

  // technique 06: a number scrubbed by the scroll, gaining weight as it grows
  app.querySelectorAll("[data-scrub]").forEach((el) => {
    const r = el.getBoundingClientRect();
    const p = reduce ? 1 : clamp((vh * 0.95 - r.top) / (vh * 0.5));
    const [a, b] = el.dataset.scrub.split(",").map(Number);
    el.textContent = (a + (b - a) * p).toFixed(1);
    el.style.fontWeight = Math.round(100 + 760 * p);
    el.style.fontStretch = 62 + 38 * p + "%";
    el.style.opacity = 0.45 + 0.55 * p;
  });

  // technique 04: layers separate as the block crosses the screen
  app.querySelectorAll("[data-explode]").forEach((el) => {
    const r = el.getBoundingClientRect();
    const p = reduce ? 1 : clamp((vh * 0.85 - r.top) / (vh * 0.7));
    el.style.setProperty("--gap", 8 + 62 * p + "px");
    const planes = el.querySelectorAll(".plane");
    const lit = Math.min(planes.length - 1, Math.floor(p * planes.length));
    planes.forEach((pl, i) => pl.classList.toggle("lit", p > 0.05 && planes.length - 1 - i === lit));
    el.closest("section")?.querySelectorAll(".parts > div").forEach((d, i) => d.classList.toggle("lit", p > 0.05 && i <= lit));
  });

  // remember the section being read
  const now = Date.now();
  if (now - lastSave > 600 && current) {
    lastSave = now;
    const at = [...app.querySelectorAll("section[id]")].filter((s) => s.getBoundingClientRect().top < vh * 0.4).pop();
    if (at) {
      mem.last = { id: current.id, title: current.nav, section: at.id, label: at.querySelector(".sec-h")?.textContent.trim() || null };
      save();
    }
  }
}
addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
addEventListener("resize", () => requestAnimationFrame(onScroll));

function countUp(el) {
  if (el.dataset.done) return;
  el.dataset.done = 1;
  const target = parseFloat(el.dataset.count);
  const text = el.textContent;
  const dec = (text.match(/\.(\d+)/) || [, ""])[1].length;
  const pre = text.match(/^[^\d]*/)[0];
  const post = text.match(/[^\d.]*$/)[0];
  const t0 = performance.now();
  const step = (t) => {
    const k = Math.min(1, (t - t0) / 1400);
    const e = 1 - Math.pow(1 - k, 3);
    el.textContent = pre + (target * e).toFixed(dec) + post;
    if (k < 1) requestAnimationFrame(step);
    else el.textContent = text;
  };
  requestAnimationFrame(step);
}

addEventListener("hashchange", route);
route();

/* the memory toast: offered once, when you come back to something you were reading */
if (startMem && startMem.id !== current.id && startMem.title) {
  const t = document.createElement("div");
  t.className = "toast";
  t.setAttribute("role", "status");
  const where = esc(startMem.label ? `${startMem.title} · ${startMem.label}` : startMem.title);
  t.innerHTML = `<div><span class="k">Restored from memory</span>You were reading ${where}.</div>
    <a href="#/${startMem.id}${startMem.section ? "#" + startMem.section : ""}">Continue</a><button aria-label="Dismiss">×</button>`;
  document.body.append(t);
  const close = () => { t.classList.remove("show"); setTimeout(() => t.remove(), 600); };
  t.querySelector("button").addEventListener("click", close);
  t.querySelector("a").addEventListener("click", close);
  setTimeout(() => t.classList.add("show"), 1200);
  setTimeout(close, 14000);
}
