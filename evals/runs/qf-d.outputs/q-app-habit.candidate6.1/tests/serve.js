// Minimal static server for app/ (tests and local preview).
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '../app');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
function start(port) {
  return new Promise(r => {
    const s = http.createServer((req, res) => {
      let p = decodeURIComponent(req.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(root, path.normalize(p));
      if (!f.startsWith(root)) { res.writeHead(403); return res.end(); }
      fs.readFile(f, (err, data) => {
        if (err) { res.writeHead(404); return res.end('not found'); }
        res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); res.end(data);
      });
    }).listen(port, () => r(s));
  });
}
module.exports = start;
if (require.main === module) start(+process.argv[2] || 8080).then(() => console.log('http://localhost:' + (+process.argv[2] || 8080)));
