// Copies Nora's list into the published folder and gives the offline worker the names of all files. Run after every change of data/: node tools/build.mjs
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const root = path.resolve(import.meta.dirname, '..'), site = path.join(root, 'site');
for (const f of ['jobs.json', 'places.json']) fs.copyFileSync(path.join(root, 'data', f), path.join(site, 'data', f));
// what was drawn into each job's picture; a changed fact sends that job to the page any job fits on until it is drawn again
const drawn = {}; for (const id of fs.readdirSync(path.join(site, 'img/job'))) { const f = path.join(site, 'img/job', id, 'spots.json'); if (id !== 'new' && fs.existsSync(f)) drawn[id] = JSON.parse(fs.readFileSync(f)).drawn; }
fs.writeFileSync(path.join(site, 'data/drawn.json'), JSON.stringify(drawn));
fs.rmSync(path.join(site, 'data/files.json'), { force: true });
const all = fs.readdirSync(site, { recursive: true, withFileTypes: true }).filter((e) => e.isFile()).map((e) => path.relative(site, path.join(e.parentPath, e.name))).filter((f) => f !== 'sw.js' && !f.startsWith('.')).sort();
fs.writeFileSync(path.join(site, 'data/files.json'), JSON.stringify(all.filter((f) => f.startsWith('img/')))); all.push('data/files.json');
const hash = createHash('sha1'); for (const f of all) hash.update(f).update(fs.readFileSync(path.join(site, f)));
const core = all.filter((f) => !f.startsWith('img/') || f.startsWith('img/home/')).filter((f) => !f.endsWith('.webp'));
fs.writeFileSync(path.join(site, 'sw.js'), fs.readFileSync(path.join(root, 'tools/sw.tmpl.js'), 'utf8').replace('__V__', hash.digest('hex').slice(0, 10)).replace('__ALL__', JSON.stringify(all)).replace('__CORE__', JSON.stringify(['./', ...core])));
console.log(`${all.length} files`);
