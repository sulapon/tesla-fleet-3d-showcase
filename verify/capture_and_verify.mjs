import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';

const ROOT = '/home/ken/桌面/專案作品/Tesla_全車系3D展示_20261223';
const SHOT_DIR = path.join(ROOT, 'screenshots');
fs.mkdirSync(SHOT_DIR, { recursive: true });

// Minimal static server to avoid file:// quirks
const htmlBuf = fs.readFileSync(path.join(ROOT, 'index.html'));
const server = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(htmlBuf);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const url = `http://127.0.0.1:${port}/`;

const debugPort = 9223;
const chrome = spawn('google-chrome', [
  '--headless=new',
  '--no-sandbox',
  '--disable-gpu-sandbox',
  '--use-gl=angle',
  '--use-angle=swiftshader',
  '--enable-webgl',
  '--ignore-gpu-blocklist',
  '--window-size=1280,720',
  `--remote-debugging-port=${debugPort}`,
  'about:blank',
], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let wsUrl = null;
for (let i = 0; i < 40; i++) {
  try {
    const resp = await fetch(`http://127.0.0.1:${debugPort}/json/list`);
    const list = await resp.json();
    const page = list.find((t) => t.type === 'page');
    if (page?.webSocketDebuggerUrl) {
      wsUrl = page.webSocketDebuggerUrl;
      break;
    }
  } catch {}
  await sleep(200);
}
if (!wsUrl) throw new Error('Chrome CDP not ready');

const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

let msgId = 0;
const pending = new Map();
const jsErrors = [];
const consoleErrors = [];

ws.onmessage = (ev) => {
  const data = JSON.parse(ev.data);
  if (data.id && pending.has(data.id)) {
    const { res, rej } = pending.get(data.id);
    pending.delete(data.id);
    if (data.error) rej(new Error(data.error.message));
    else res(data.result);
  } else if (data.method === 'Runtime.exceptionThrown') {
    jsErrors.push(data.params.exceptionDetails?.text || 'exception');
  } else if (data.method === 'Runtime.consoleAPICalled' && data.params.type === 'error') {
    consoleErrors.push(data.params.args.map((a) => a.value || a.description).join(' '));
  }
};

function send(method, params = {}) {
  const id = ++msgId;
  return new Promise((res, rej) => {
    pending.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params }));
  });
}

async function evalJs(expression) {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ': ' + (r.exceptionDetails.exception?.description || ''));
  return r.result?.value;
}

async function setViewport(w, h, mobile = false) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile });
  await sleep(250);
}

async function shot(name) {
  await sleep(700);
  const { data } = await send('Page.captureScreenshot', { format: 'png' });
  const fp = path.join(SHOT_DIR, name);
  fs.writeFileSync(fp, Buffer.from(data, 'base64'));
  console.log(`saved ${name} (${fs.statSync(fp).size.toLocaleString()} B)`);
}

await send('Runtime.enable');
await send('Page.enable');
await send('Page.navigate', { url });

// Wait until app ready & cybertruck loaded
for (let i = 0; i < 60; i++) {
  const ready = await evalJs(`Boolean(window.__TESLA_APP__ && window.__TESLA_APP__.getActive() === 'cybertruck' && document.getElementById('loading').classList.contains('hidden'))`);
  if (ready) break;
  await sleep(300);
}

// 1. Desktop viewport check & default screenshot
await setViewport(1280, 720, false);
await sleep(900);
const initInfo = await evalJs(`({
  active: window.__TESLA_APP__.getActive(),
  title: document.getElementById('vehicleTitle').textContent,
  overflowX: document.documentElement.scrollWidth - window.innerWidth,
  hasFullscreenBtn: Boolean(document.getElementById('btnFullscreen')),
  topTools: [...document.querySelectorAll('#topRightTools button')].map(b => b.textContent),
  ambientState: {
    on: window.__TESLA_APP__.getState().ambientOn,
    mode: window.__TESLA_APP__.getState().ambientMode,
    intensity: window.__TESLA_APP__.getState().ambientIntensity,
  }
})`);
console.log('INIT:', JSON.stringify(initInfo));
await shot('01_cybertruck_default.png');

// 2. Test Fullscreen button toggle
await evalJs(`document.getElementById('btnFullscreen').click()`);
await sleep(250);
const fsAfterOn = await evalJs(`({ active: window.__TESLA_APP__.getState().fullscreen, label: document.getElementById('btnFullscreen').textContent })`);
await evalJs(`document.getElementById('btnFullscreen').click()`);
await sleep(250);
const fsAfterOff = await evalJs(`({ active: window.__TESLA_APP__.getState().fullscreen, label: document.getElementById('btnFullscreen').textContent })`);
console.log('FULLSCREEN:', JSON.stringify({ on: fsAfterOn, off: fsAfterOff }));

// 3. Ambient lighting tests + night screenshot with doors open
await evalJs(`
  window.__TESLA_APP__.setLight('night', 1.0);
  window.__TESLA_APP__.onAction('doors');
  window.__TESLA_APP__.onAction('ambient');
  window.__TESLA_APP__.setAmbient({ on: true, idx: 0, mode: 'static', intensity: 2.6 });
`);
await sleep(1100);
const ambTest = await evalJs(`({
  barVisible: !document.getElementById('ambientBar').classList.contains('hidden'),
  name: document.getElementById('ambientName').textContent,
  val: document.getElementById('ambientVal').textContent,
  state: window.__TESLA_APP__.getState().ambientIntensity,
})`);
console.log('AMBIENT:', JSON.stringify(ambTest));
await shot('02_cybertruck_ambient_night.png');

// Verify breathe, rainbow, and off toggle
await evalJs(`window.__TESLA_APP__.setAmbient({ mode: 'breathe' })`);
const breatheOk = await evalJs(`window.__TESLA_APP__.getState().ambientMode === 'breathe'`);
await evalJs(`window.__TESLA_APP__.setAmbient({ mode: 'rainbow' })`);
const rainbowOk = await evalJs(`window.__TESLA_APP__.getState().ambientMode === 'rainbow'`);
await evalJs(`window.__TESLA_APP__.setAmbient({ on: false })`);
const offOk = await evalJs(`window.__TESLA_APP__.getState().ambientOn === false`);
console.log('AMBIENT_MODES:', JSON.stringify({ breatheOk, rainbowOk, offOk }));

// 4. Cybertruck X-ray + Explode screenshot
await evalJs(`
  window.__TESLA_APP__.setAmbient({ on: true, idx: 0, mode: 'static', intensity: 1.6 });
  window.__TESLA_APP__.onAction('ambient');
  window.__TESLA_APP__.setLight('soft', 1.2);
  window.__TESLA_APP__.onAction('doors');
  window.__TESLA_APP__.onAction('xray');
  window.__TESLA_APP__.setExplode(0.45);
`);
await sleep(1100);
await shot('03_cybertruck_xray_explode.png');

// 5. Model X Plaid Falcon Wing Doors open
await evalJs(`(async () => { await window.__TESLA_APP__.selectVehicle('modelx'); window.__TESLA_APP__.onAction('doors'); })()`);
await sleep(1400);
await shot('04_modelx_falcon_doors.png');

// 6. Model Y Juniper in Red with Paint bar + Finish toggle verification
await evalJs(`(async () => { await window.__TESLA_APP__.selectVehicle('modely'); window.__TESLA_APP__.setPaint('red', 'auto'); window.__TESLA_APP__.onAction('paint'); })()`);
await sleep(1000);
const paintCheck = await evalJs(`({
  name: document.getElementById('paintName').textContent,
  finishes: [...document.querySelectorAll('#paintFinishes button')].map(b => b.textContent),
  barVisible: !document.getElementById('paintBar').classList.contains('hidden'),
})`);
console.log('PAINT:', JSON.stringify(paintCheck));
await shot('05_modely_red_paint.png');

await evalJs(`window.__TESLA_APP__.setPaint('blue', 'metallic')`);
const paintMeta = await evalJs(`({ name: document.getElementById('paintName').textContent, finish: window.__TESLA_APP__.getState().paintFinish })`);
await evalJs(`window.__TESLA_APP__.setPaint('green', 'satin')`);
const paintSatin = await evalJs(`({ name: document.getElementById('paintName').textContent, finish: window.__TESLA_APP__.getState().paintFinish })`);
await evalJs(`window.__TESLA_APP__.setPaint('black', 'matte')`);
const paintMatte = await evalJs(`({ name: document.getElementById('paintName').textContent, finish: window.__TESLA_APP__.getState().paintFinish })`);
await evalJs(`window.__TESLA_APP__.setPaint('stock', 'auto')`);
console.log('PAINT_FINISHES:', JSON.stringify({ paintMeta, paintSatin, paintMatte }));

// 7. Mobile viewport checks + screenshot
const mobileChecks = [];
for (const [w, h] of [[360, 800], [390, 844], [430, 932]]) {
  await setViewport(w, h, true);
  const ov = await evalJs(`document.documentElement.scrollWidth - window.innerWidth`);
  mobileChecks.push({ w, h, overflowX: ov });
}
console.log('MOBILE_OVERFLOW:', JSON.stringify(mobileChecks));

await setViewport(390, 844, true);
await evalJs(`(async () => { await window.__TESLA_APP__.selectVehicle('cybertruck'); })()`);
await sleep(1000);
await shot('06_mobile_cybertruck.png');

console.log('JS_ERRORS:', JSON.stringify(jsErrors));
console.log('CONSOLE_ERRORS:', JSON.stringify(consoleErrors));

ws.close();
chrome.kill();
server.close();
if (jsErrors.length || consoleErrors.length) process.exit(1);
