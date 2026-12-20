// Replace one manuscript PDF on www.mindattic.com/dissertations/ (owner request 2026-12-11).
// Usage: node publish-web.js <local file> <remote file name> [old remote name ...]
// Deletes the remote file of the same name (and any old names given), uploads the new one, and
// checks the uploaded size. FTP credentials and the basic-ftp package come from MindAttic.Deploy
// (secrets/ftp.json or the MINDATTIC_FTP_JSON env var); nothing is stored here.
const fs = require('fs');
const path = require('path');
const deployRoot = process.env.MINDATTIC_DEPLOY || 'D:\\Projects\\MindAttic\\MindAttic.Deploy';
const ftp = require(path.join(deployRoot, 'node_modules', 'basic-ftp'));
const cfg = process.env.MINDATTIC_FTP_JSON
  ? JSON.parse(process.env.MINDATTIC_FTP_JSON)
  : JSON.parse(fs.readFileSync(path.join(deployRoot, 'secrets', 'ftp.json'), 'utf8'));
const remoteDir = '/mindattic.com/dissertations';
const [local, remoteName, ...oldNames] = process.argv.slice(2);
if (!local || !remoteName) { console.error('usage: node publish-web.js <local file> <remote name> [old names]'); process.exit(2); }
const size = fs.statSync(local).size;
(async () => {
  const c = new ftp.Client(60000);
  try {
    await c.access({ host: cfg.host, port: cfg.port || 21, user: cfg.user || cfg.username, password: cfg.password,
      secure: cfg.secure ?? true, secureOptions: cfg.servername ? { servername: cfg.servername } : undefined });
    await c.ensureDir(remoteDir);
    const present = new Set((await c.list()).map(f => f.name));
    for (const name of [remoteName, ...oldNames]) {
      if (present.has(name)) { await c.remove(name); console.log(`deleted ${remoteDir}/${name}`); }
    }
    await c.uploadFrom(local, remoteName);
    const up = (await c.list()).find(f => f.name === remoteName);
    if (!up || up.size !== size) throw new Error(`size check failed: local ${size}, remote ${up ? up.size : 'missing'}`);
    console.log(`uploaded ${remoteDir}/${remoteName} (${size} bytes)`);
  } finally { c.close(); }
})().catch(e => { console.error('publish-web: ' + e.message); process.exit(1); });
