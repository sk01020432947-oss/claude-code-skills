#!/usr/bin/env python3
"""R4. 폴더 → 오프라인 HTML 트리맵 (읽기 전용, 외부 전송 없음).

사용: python3 -I r4_treemap.py <대상폴더> <출력.html> [--depth 4]
클릭하면 하위 폴더로 들어가고, 위쪽 경로를 누르면 돌아온다. 파일은 건드리지 않는다.
"""
import json, os, sys, unicodedata, html

def scan(path, depth):
    name = unicodedata.normalize('NFC', os.path.basename(path.rstrip('/')) or path)
    if os.path.islink(path):
        return None
    if os.path.isfile(path):
        try:
            return {"n": name, "s": os.path.getsize(path)}
        except OSError:
            return None
    kids, total = [], 0
    try:
        entries = list(os.scandir(path))
    except OSError:
        return {"n": name, "s": 0}
    for e in entries:
        k = scan(e.path, depth - 1) if depth > 0 else None
        if k is None and depth <= 0:
            # 깊이 한도: 크기만 합산하고 자식은 펼치지 않는다
            k = {"n": unicodedata.normalize('NFC', e.name), "s": du(e.path)}
        if k:
            kids.append(k); total += k["s"]
    kids.sort(key=lambda k: -k["s"])
    return {"n": name, "s": total, "c": kids}

def du(p):
    if os.path.islink(p): return 0
    if os.path.isfile(p):
        try: return os.path.getsize(p)
        except OSError: return 0
    t = 0
    for dp, _, fs in os.walk(p):
        for f in fs:
            fp = os.path.join(dp, f)
            if not os.path.islink(fp):
                try: t += os.path.getsize(fp)
                except OSError: pass
    return t

PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>폴더 트리맵</title><style>
body{margin:0;font:14px system-ui,sans-serif;background:#f6f5f2;color:#222}
header{padding:10px 14px}#path span{cursor:pointer;color:#2457a6}#map{position:relative;height:calc(100vh - 90px);margin:0 14px 14px}
.b{position:absolute;box-sizing:border-box;border:1px solid #fff;overflow:hidden;padding:3px 5px;font-size:12px;cursor:pointer;color:#111}
.b small{display:block;opacity:.7}</style>
<header><b>__ROOT__</b> · 전체 <span id="tot"></span><div id="path"></div></header><div id="map"></div>
<script>const T=__DATA__;let stack=[T];
const fmt=b=>b>1e9?(b/1e9).toFixed(1)+' GB':b>1e6?(b/1e6).toFixed(1)+' MB':(b/1e3).toFixed(0)+' KB';
function sq(items,x,y,w,h,out){if(!items.length)return;const sum=items.reduce((a,b)=>a+b.v,0);if(items.length==1){out.push([items[0],x,y,w,h]);return}
let side=Math.min(w,h),row=[],rs=0,best=1e18;
for(const it of items){const s=rs+it.v,len=s/sum*(w*h)/side;const worst=Math.max(...[...row,it].map(r=>{const a=r.v/sum*w*h,l=a/len;return Math.max(l/len,len/l)}));if(row.length&&worst>best)break;row.push(it);rs=s;best=worst}
const thick=rs/sum*(w*h)/side;let o=0;for(const r of row){const l=r.v/rs*side;if(w>=h)out.push([r,x,y+o,thick,l]);else out.push([r,x+o,y,l,thick]);o+=l}
const rest=items.slice(row.length);if(w>=h)sq(rest,x+thick,y,w-thick,h,out);else sq(rest,x,y+thick,w,h-thick,out)}
function draw(){const n=stack[stack.length-1],m=document.getElementById('map');m.innerHTML='';
document.getElementById('tot').textContent=fmt(T.s);
document.getElementById('path').innerHTML=stack.map((s,i)=>'<span data-i="'+i+'">'+s.n.replace(/</g,'&lt;')+'</span>').join(' / ')+' · '+fmt(n.s);
document.querySelectorAll('#path span').forEach(e=>e.onclick=()=>{stack=stack.slice(0,+e.dataset.i+1);draw()});
const W=m.clientWidth,H=m.clientHeight,items=(n.c||[]).filter(k=>k.s>0).map(k=>({k,v:k.s})),out=[];sq(items,0,0,W,H,out);
out.forEach(([it,x,y,w,h],i)=>{const d=document.createElement('div');d.className='b';Object.assign(d.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px',background:'hsl('+(i*47%360)+' 55% '+(it.k.c?78:86)+'%)'});
d.title=it.k.n+' — '+fmt(it.k.s);if(w>40&&h>22)d.innerHTML=it.k.n.replace(/</g,'&lt;')+'<small>'+fmt(it.k.s)+(it.k.c?' · 폴더':'')+'</small>';
if(it.k.c)d.onclick=()=>{stack.push(it.k);draw()};m.appendChild(d)})}
addEventListener('resize',draw);draw();</script></html>"""

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    depth = int(a[a.index('--depth') + 1]) if '--depth' in a else 4
    root = os.path.abspath(os.path.expanduser(a[0]))
    tree = scan(root, depth)
    open(a[1], 'w', encoding='utf-8').write(
        PAGE.replace('__ROOT__', html.escape(tree['n']))
            .replace('__DATA__', json.dumps(tree, ensure_ascii=False).replace('</', '<\\/')))
    print(f"{a[1]} · 합계 {tree['s']:,} bytes · 최상위 항목 {len(tree.get('c', []))}개")
    return tree

if __name__ == '__main__':
    t = main()
    # 자기 점검: 각 폴더 크기 = 자식 합
    def ok(n): return 'c' not in n or (n['s'] == sum(k['s'] for k in n['c']) and all(ok(k) for k in n['c']))
    assert ok(t), '크기 합계 불일치'
