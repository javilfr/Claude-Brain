// One photograph: as large as the screen on a touch, the neighbours by a stroke or the arrow keys, Back to its place on the wall.
import { leaf, layer, wayBack } from './leaf.js';
const { slug, prev, next } = document.body.dataset, photo = document.querySelector('.closer img'), main = document.querySelector('main');
const turn = () => leaf({ page: main, prev, next });
turn();
const seen = () => { try { sessionStorage.setItem('last', JSON.stringify(slug)); } catch { /* a private window */ } };
seen(); addEventListener('pageshow', seen);
wayBack(document.querySelector('.me'));

document.querySelector('.closer').addEventListener('click', () => {
  const d = document.createElement('dialog'), big = photo.cloneNode();
  d.className = 'near'; d.setAttribute('aria-label', photo.alt); d.tabIndex = -1;
  big.sizes = innerWidth > innerHeight ? '100vw' : '150vh'; big.removeAttribute('style'); big.style.background = photo.style.background;
  d.append(big); document.body.append(d); leaf(); d.showModal();
  document.documentElement.style.overflow = 'hidden';
  d.scrollLeft = (d.scrollWidth - d.clientWidth) / 2;
  const closed = layer(() => { d.remove(); document.documentElement.style.overflow = ''; turn(); });
  d.addEventListener('cancel', (ev) => { ev.preventDefault(); closed(); });
  d.addEventListener('click', () => closed());
});

// going to or from the wall the photograph itself moves; from one photograph to the next the page simply changes
const wall = (url) => !url || /(\/|index\.html|index)$/.test(url.split(/[?#]/)[0]);
photo.style.viewTransitionName = 'photo';
addEventListener('pageswap', (ev) => { if (ev.activation && !wall(ev.activation.entry.url)) photo.style.viewTransitionName = 'none'; });
addEventListener('pagereveal', (ev) => { if (ev.viewTransition && !wall(window.navigation?.activation?.from?.url)) { photo.style.viewTransitionName = 'none'; ev.viewTransition.finished.catch(() => {}).then(() => { photo.style.viewTransitionName = 'photo'; }); } });
