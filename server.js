// HTTP（静的ファイル配信）+ WebSocket サーバー
const http = require('http');
const fs = require('fs');
const path = require('path');
const { WebSocketServer } = require('ws');
const { Room } = require('./src/room');

const PORT = process.env.PORT || 3000;
const PUBLIC = path.join(__dirname, 'public');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml' };

const server = http.createServer((req, res) => {
  let p = decodeURIComponent((req.url || '/').split('?')[0]);
  if (p === '/') p = '/index.html';
  const file = path.normalize(path.join(PUBLIC, p));
  if (!file.startsWith(PUBLIC)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
});

const rooms = new Map();
function newCode() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let c;
  do { c = Array.from({ length: 4 }, () => chars[Math.floor(Math.random() * chars.length)]).join(''); } while (rooms.has(c));
  return c;
}

const wss = new WebSocketServer({ server });
wss.on('connection', ws => {
  ws.on('message', raw => {
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    if (!m || typeof m !== 'object') return;
    if (!ws.room) {
      if (m.t === 'create') {
        const code = newCode();
        const room = new Room(code, c => rooms.delete(c));
        rooms.set(code, room);
        room.addPlayer(ws, m.name);
      } else if (m.t === 'join') {
        const room = rooms.get(String(m.code || '').toUpperCase().trim());
        if (!room) return ws.send(JSON.stringify({ t: 'error', text: 'ルームが見つかりません' }));
        const err = room.addPlayer(ws, m.name);
        if (err) ws.send(JSON.stringify({ t: 'error', text: err }));
      }
      return;
    }
    ws.room.onMessage(ws.playerId, m);
  });
  ws.on('close', () => { if (ws.room) ws.room.removePlayer(ws.playerId); });
});

server.listen(PORT, () => console.log(`Abyss Raid server: http://localhost:${PORT}`));
