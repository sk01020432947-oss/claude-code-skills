#!/usr/bin/env node
// 폴리오 덱 화면 검수: node check.mjs 발표.html 사진폴더 [폭x높이 ...]   (Node 22+, 크롬만 필요)
// 화면마다 PNG를 남기고, 오류·가로 넘침·한 화면을 넘는 높이를 알린다.
import { spawn } from 'node:child_process';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
const [file, dir, ...sizes] = process.argv.slice(2);
if (!dir) { console.error('사용: node check.mjs 발표.html 사진폴더 [1440x810 1920x1080 390x844]'); process.exit(1); }
mkdirSync(dir, { recursive: true });
const prof = mkdtempSync(join(tmpdir(), 'folio-')), port = 9400 + Math.floor(Math.random() * 400), sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--hide-scrollbars', '--no-first-run', 'about:blank'], { stdio: 'ignore' });
let list; for (let i = 0; i < 100 && !list; i++) { await sleep(150); list = await fetch(`http://127.0.0.1:${port}/json/list`).then(r => r.json()).catch(() => null); }
const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0, bad = 0, loaded; const wait = new Map(), say = m => { bad++; console.log('✗ ' + m); };
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) return wait.get(d.id)(d); if (d.method === 'Page.loadEventFired') loaded = 1;
  if (d.method === 'Runtime.exceptionThrown') say(d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text);
  if (d.method === 'Runtime.consoleAPICalled' && ['error', 'assert'].includes(d.params.type)) say(d.params.args.map(x => x.value ?? x.description).join(' ')); };
const cdp = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, d => d.error ? no(Error(d.error.message)) : ok(d.result)); ws.send(JSON.stringify({ id, method, params })); });
const ev = async e => (await cdp('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result.value;
await cdp('Page.enable'); await cdp('Runtime.enable');
for (const z of sizes.length ? sizes : ['1440x810', '1920x1080', '390x844']) {
  const [width, height] = z.split('x').map(Number); loaded = 0;
  await cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 821 });
  await cdp('Page.navigate', { url: 'about:blank' }); await sleep(100); loaded = 0;
  await cdp('Page.navigate', { url: pathToFileURL(resolve(file)).href }); while (!loaded) await sleep(50);
  await ev('document.fonts.ready.then(()=>new Promise(r=>setTimeout(r,300)))');
  const n = await ev('document.querySelectorAll(".spread").length'); if (!n) say('펼침면이 없습니다');
  for (let i = 1; i <= n; i++) {
    const s = `s${String(i).padStart(2, '0')}`;
    await ev(`document.querySelector('#pager').children[${i - 1}].click()`); await ev('Promise.all(document.getAnimations().map(a=>(a.finish(),0)))'); await sleep(60);
    const r = await ev(`(()=>{const e=document.getElementById('${s}'),b=document.getElementById('band').offsetHeight,W=innerWidth;
      return {h:e.offsetHeight-(innerHeight-b),x:document.documentElement.scrollWidth-W,out:[...e.querySelectorAll('svg text,.kpis b,h1,h2,.ctl>*')].filter(t=>{const q=t.getBoundingClientRect();return q.width&&(q.right>W+1||q.left<-1)&&!t.closest('.scroll,.heatw')}).map(t=>t.textContent.slice(0,20))}})()`);
    if (width > 820 && r.h > 2) say(`${z} ${s}: 한 화면보다 ${r.h}px 김`);
    if (r.x > 0) say(`${z} ${s}: 가로로 ${r.x}px 넘침`); if (r.out.length) say(`${z} ${s}: 화면 밖 글자 ${r.out.join(' | ')}`);
    writeFileSync(join(dir, `${z}_${s}.png`), Buffer.from((await cdp('Page.captureScreenshot', width > 820 ? {} : { captureBeyondViewport: true, clip: await ev(`(()=>{const q=document.getElementById('${s}').getBoundingClientRect();return{x:0,y:q.top+scrollY,width:innerWidth,height:q.height,scale:1}})()`) })).data, 'base64'));
  }
  console.log(`${z}: ${n}장`);
}
ws.close(); chrome.kill(); await sleep(300); try { rmSync(prof, { recursive: true, force: true }); } catch {}
console.log(bad ? `문제 ${bad}건` : '문제 없음'); process.exit(bad ? 1 : 0);
