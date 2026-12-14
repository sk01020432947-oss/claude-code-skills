#!/usr/bin/env python3
"""HTML을 휴대폰 390px·PC 1440px로 열어 점검표 수치를 잰다. 사용: check9.py 파일.html [--json] | --selftest"""
import glob, html, json, os, re, subprocess, sys, tempfile
from pathlib import Path

JS = r"""
(() => {
 const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!=='hidden'&&+s.opacity>0.05};
 const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
 const rgb=c=>{cv.clearRect(0,0,1,1);cv.fillStyle='#000';cv.fillStyle=c;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;return [d[0],d[1],d[2],d[3]/255]};
 const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
 const lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
 const bg=e=>{const st=[];for(let n=e;n;n=n.parentElement){const s=getComputedStyle(n);if(s.backgroundImage!=='none')return null;const c=rgb(s.backgroundColor);if(c[3]>0)st.push(c);if(c[3]===1)break}
   return st.reverse().reduce((b,c)=>over(c,b),[255,255,255,1])};
 const lab=e=>(e.tagName.toLowerCase()+(e.id?'#'+e.id:e.classList[0]?'.'+e.classList[0]:'')+' "'+(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,18)+'"');
 const texts=[...document.body.querySelectorAll('*')].filter(e=>!/^(SCRIPT|STYLE|NOSCRIPT|SVG|OPTION)$/i.test(e.tagName)&&vis(e)&&[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim()));
 const own=e=>[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.data).join('').trim();
 const W=innerWidth,H=innerHeight,de=document.documentElement;
 const small=texts.filter(e=>e.closest('p,li,dd,td,blockquote')&&own(e).length>=15&&parseFloat(getComputedStyle(e).fontSize)<16);
 let unk=0;const low=[];
 for(const e of texts){const s=getComputedStyle(e),b=bg(e);if(!b){unk++;continue}const f=over(rgb(s.color),b),a=lum(f),c=lum(b),r=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);
   const px=parseFloat(s.fontSize),big=px>=24||(px>=18.66&&+s.fontWeight>=700);if(r<(big?3:4.5)-.005)low.push([lab(e),+r.toFixed(2)])}
 const tg=[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button]')].filter(vis).filter(e=>!(getComputedStyle(e).display==='inline'&&e.closest('p,li,dd,td')&&e.closest('p,li,dd,td').innerText.trim().length>e.innerText.trim().length+3));
 const sz=e=>{const l=/^(checkbox|radio)$/.test(e.type)&&e.closest('label');const r=(l||e).getBoundingClientRect();return Math.min(r.width,r.height)};
 const wide=[...document.body.querySelectorAll('*')].filter(e=>vis(e)&&e.getBoundingClientRect().right>W+1).slice(0,3).map(lab);
 const ov=Math.max(0,Math.max(de.scrollWidth,document.body.scrollWidth)-W);
 const col=new Set();texts.forEach(e=>col.add(rgb(getComputedStyle(e).color).join()));document.querySelectorAll('body,body *').forEach(e=>{if(vis(e)){const c=rgb(getComputedStyle(e).backgroundColor);if(c[3]>0)col.add(c.join())}});
 const un=[...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea')].filter(e=>vis(e)&&!(e.labels&&e.labels.length)&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')&&!e.title);
 const R={width:W,screens:+(de.scrollHeight/H).toFixed(1),overflow_px:ov,overflow_who:ov?wide:[],
  small_text:small.length,small_ex:small.slice(0,3).map(e=>[lab(e),getComputedStyle(e).fontSize]),
  low_contrast:low.length,low_ex:low.sort((a,b)=>a[1]-b[1]).slice(0,3),contrast_unknown:unk,
  targets:tg.length,under44:tg.filter(e=>sz(e)<43.5).length,under24:tg.filter(e=>sz(e)<23.5).length,
  no_alt:[...document.images].filter(i=>!i.hasAttribute('alt')).length,no_label:un.length,
  colors:col.size,font_sizes:new Set(texts.map(e=>Math.round(parseFloat(getComputedStyle(e).fontSize)))).size,
  text_chars:document.body.textContent.replace(/\s+/g,'').length};
 const p=document.createElement('pre');p.id='check9out';p.textContent=JSON.stringify(R);document.body.appendChild(p);
})()
"""

def browser():
    c = sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    c += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    for p in c[-2::-1] + c[-1:]:
        if os.path.exists(p): return p
    sys.exit('크롬을 찾지 못했습니다.')

def measure(path, width, height):
    src = Path(path).resolve()
    s = src.read_text(encoding='utf-8')
    if '<base' not in s.lower():
        base = f'<base href="{html.escape(src.parent.as_uri())}/">'
        s, n = re.subn(r'(<head[^>]*>)', lambda m: m[1] + base, s, count=1, flags=re.I)
        # <head>가 없는 조각은 doctype을 붙여 표준 모드로 연다
        if not n: s = '<!doctype html><meta charset="utf-8">' + base + s
    tag = "<script>addEventListener('load',()=>setTimeout(()=>{" + JS + "},600))</script>"
    i = s.lower().rfind('</body>')
    s = s[:i] + tag + s[i:] if i >= 0 else s + tag
    with tempfile.TemporaryDirectory() as d:
        f = Path(d, 'p.html'); f.write_text(s, encoding='utf-8')
        out = subprocess.run([browser(), '--headless', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                              f'--user-data-dir={d}/u', f'--window-size={width},{height}', '--virtual-time-budget=6000',
                              '--dump-dom', f.as_uri()], capture_output=True, text=True, timeout=90).stdout
    m = re.search(r'<pre id="check9out">(.*?)</pre>', out, re.S)
    if not m: sys.exit(f'측정 실패: {path} ({width}px)')
    r = json.loads(html.unescape(m[1]))
    assert r['width'] == width, f"창 폭이 {r['width']}px로 열렸습니다"
    return r

def run(path): return {'phone': measure(path, 390, 844), 'desktop': measure(path, 1440, 900)}

def show(path):
    r = run(path); p, d = r['phone'], r['desktop']; ok = lambda n: '통과' if not n else '확인'
    print(f'# {path}')
    for name, n, more in [('390px 가로 넘침(px)', p['overflow_px'], p['overflow_who']), ('16px 미만 본문', p['small_text'], p['small_ex']),
                          ('대비 부족', p['low_contrast'], p['low_ex']), ('44px 미만 누를 곳', p['under44'], f"전체 {p['targets']}, 24px 미만 {p['under24']}"),
                          ('alt 없는 그림', p['no_alt'], ''), ('이름표 없는 입력 칸', p['no_label'], '')]:
        print(f'{ok(n)}\t{name}\t{n}\t{more or ""}')
    print(f"참고\t대비를 못 잰 글(그림·그라데이션 위)\t{p['contrast_unknown']}")
    print(f"참고\t길이(화면 수) 휴대폰/PC\t{p['screens']} / {d['screens']}")
    print(f"참고\tPC 색·글자 크기 가짓수\t{d['colors']} / {d['font_sizes']}")
    print('사람이 볼 것: 햄버거 메뉴 동작, 한 화면에 진한 단추 하나, 입력 오류 문구')

def selftest():
    bad = '''<!doctype html><html><head><meta charset=utf-8></head><body style="margin:0"><p style="font-size:12px;color:#bbb">대비가 낮고 아주 작은 본문 문장입니다 확인용</p>
<div style="width:980px">넓은 칸</div><img src="data:,"><input><button style="width:20px;height:20px;padding:0">x</button></body></html>'''
    good = '''<!doctype html><html><head><meta charset=utf-8></head><body style="margin:0;background:#fff"><p style="font-size:17px;color:#222">충분히 크고 진한 본문 문장입니다 확인용으로 씁니다</p>
<img alt="설명" src="data:,"><label>이름<input style="height:48px;width:200px"></label><button style="width:120px;height:48px;background:#1a3d8f;color:#fff">보내기</button></body></html>'''
    with tempfile.TemporaryDirectory() as d:
        b, g = Path(d, 'b.html'), Path(d, 'g.html'); b.write_text(bad); g.write_text(good)
        B, G = measure(b, 390, 844), measure(g, 390, 844)
    assert B['overflow_px'] == 590 and B['small_text'] == 1 and B['low_contrast'] == 1 and B['no_alt'] == 1 and B['no_label'] == 1 and B['under44'] >= 1, B
    assert not any(G[k] for k in ('overflow_px', 'small_text', 'low_contrast', 'no_alt', 'no_label', 'under44')), G
    print('selftest 통과')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--selftest']: selftest()
    elif not a: sys.exit(__doc__)
    elif '--json' in a: print(json.dumps({f: run(f) for f in a if f != '--json'}, ensure_ascii=False, indent=1))
    else: [show(f) for f in a]
