import "./style.css";
import { PAGES } from "./pages/index.js";

const app = document.getElementById("app");
const nav = document.getElementById("nav");
const menuBtn = document.querySelector(".menu-btn");

nav.innerHTML = PAGES.filter((p) => p.nav)
  .map((p) => `<a href="#/${p.id}" data-id="${p.id}">${p.nav}${p.dish ? `<small>${p.dish}</small>` : ""}</a>`)
  .join("");
document.getElementById("foot").innerHTML = `<div class="wrap">
  <h6>Colofón</h6>
  <div>
  <p>The Brain, version 0.11.0. Every number on this site comes from the brain's own result files: trial rows in <code>evals/runs/</code>,
  the programme reports in <code>docs/plan/</code>, and the decision log <code>docs/DECISIONS.md</code>. Where a result rests on one trial,
  one model or a tiny sample, the page says so.</p>
  <p>Set in Young Serif, Literata and Martian Mono; the grader writes in Caveat; the plain arm is set in whatever your browser uses by default,
  because that is what plain means. How this design was made, and what it refused to copy: <a href="#/taller">El taller</a>.</p></div></div>`;

menuBtn.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  menuBtn.setAttribute("aria-expanded", open);
});

function route() {
  const hash = location.hash.replace(/^#\/?/, "");
  const [id] = hash.split("#");
  const page = PAGES.find((p) => p.id === id) || PAGES[0];
  app.innerHTML = `<div class="page-in">${page.render()}</div>`;
  document.title = page.title ? `${page.title} · The Brain` : "The Brain: a paired trial of itself";
  nav.querySelectorAll("a").forEach((a) => a.classList.toggle("on", a.dataset.id === page.id));
  nav.classList.remove("open");
  menuBtn.setAttribute("aria-expanded", "false");
  window.scrollTo({ top: 0, behavior: "instant" });
  page.mount?.(app);
  wire();
}

function wire() {
  // in-page anchors: hash routing owns location.hash, so scroll by hand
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
        el.querySelectorAll(".bar-fill[data-w]").forEach((b, i) => setTimeout(() => (b.style.width = b.dataset.w + "%"), 60 * i));
        el.querySelectorAll(".fg[data-pct]").forEach((c) => (c.style.strokeDashoffset = 351.86 * (1 - c.dataset.pct / 100)));
        el.querySelectorAll("[data-count]").forEach(countUp);
        if (el.matches("[data-count]")) countUp(el);
        io.unobserve(el);
      }),
    { threshold: 0, rootMargin: "0px 0px -6% 0px" }
  );
  app.querySelectorAll(".rv, .ticker").forEach((el) => io.observe(el));
}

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
