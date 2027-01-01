"""記事ごとの絵と写真。同じ絵や写真を、2つの記事で使わない（使うと組み立てが止まる）。
数字の絵：tools/data/icon.json の num に {記事: [数字, 何の数字か]}。給与、財政、効果、議会など、どのまちにもある記事は、まちの名前と絵を付けた数字で見せる。
絵：tools/data/icon.json の kiji に {記事: 絵の名前}。絵は Fluent Emoji（MIT License）で、足し方は README「記事の絵と写真」。
写真：tools/data/kiji_shashin.json に {記事: [{f, alt, cap, by, lic, licurl, page, title, year, after}]}。1枚目は記事の頭とカードに、2枚目からは after の見出しの下に出す。
記事の名前は、URLの前後の / を取ったもの（例 chiyoda/akihabara）。写真のない記事があってもよい。"""
import html,json,os,re,shutil,unicodedata
import art
HERE=os.path.dirname(os.path.abspath(__file__))
_I=json.load(open(HERE+'/data/icon.json'));ICON=_I['kiji'];NUM=_I['num'];BODY=_I['e'];P=json.load(open(HERE+'/data/kiji_shashin.json'))
e=html.escape
def key(u):return u.strip('/')
def fn(u):return key(u).replace('/','-')
def icon(u,n):
    w,h,c=(n*4//3,n,'nm') if key(u) in NUM else (n,n,'ic')
    return f'<img class="{c}" src="/assets/icon/{fn(u)}.svg" width="{w}" height="{h}" alt="" loading="lazy">'
def num(a):
    """数字の絵。まちの色と絵、テーマの絵、数字を1枚にする"""
    k=key(a['u']);t,s=NUM[k];cid=a.get('cid','');i=sorted(NUM).index(k);f='font-family="Hiragino Maru Gothic ProN,Hiragino Sans,Noto Sans JP,Yu Gothic,Meiryo,sans-serif" fill="#17233f"'
    w=sum(1 if unicodedata.east_asian_width(c) in 'WFA' else .6 for c in t);z=min(66,272/w);bg=art.CITY_COLOR.get(cid) or ('#ffe0ea','#d5ecc2','#cfe6f7','#ffe88a','#e2d6f7','#ffd7a8')[i%6]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240"><rect width="320" height="240" fill="{bg}"/><text x="20" y="42" font-size="20" font-weight="700" {f}>{a.get("city","全国のまち")}</text>'
      f'<text x="20" y="{86+z*.5:.0f}" font-size="{z:.0f}" font-weight="800" {f}>{t}</text><text x="20" y="{122+z*.5:.0f}" font-size="19" font-weight="600" {f}>{s}</text>'
      f'<svg x="20" y="172" width="54" height="54" viewBox="0 0 96 96">{art.THEME[a.get("theme","zaisei")]}</svg>'+(f'<svg x="216" y="146" width="86" height="86" viewBox="0 0 96 96">{art.CITY[cid]}</svg>' if cid in art.CITY else '')+'</svg>')
def thumb(u):
    """カードの画像。写真がなければ、その記事だけの絵"""
    return f'<img class="ph" src="/assets/kiji/{P[key(u)][0]["f"]}-s.webp" width="480" height="360" alt="" loading="lazy">' if key(u) in P else icon(u,150)
def cap(x):
    y=f'{x["year"]}年撮影。' if x.get('year') else ''
    return f'{e(x.get("cap") or x["alt"])}。{y}<small>写真：<a href="{e(x["page"])}">{e(x["by"])}</a>（<a href="{e(x["licurl"])}">{e(x["lic"])}</a>）</small>'
def hero(u):
    """記事の頭。写真がなければ絵"""
    if key(u) not in P:return icon(u,150)
    x=P[key(u)][0];return f'<figure class="hp"><img src="/assets/kiji/{x["f"]}.webp" width="960" height="720" alt="{e(x["alt"])}" fetchpriority="high"><figcaption>{cap(x)}</figcaption></figure>'
def inside(u,body):
    """2枚目からの写真を、決めた見出しのすぐ下に入れる"""
    for x in P.get(key(u),[])[1:]:
        h=f'<h2>{x["after"]}</h2>';assert body.count(h)==1,(u,x['after'])
        body=body.replace(h,h+f'<figure class="kp"><img src="/assets/kiji/{x["f"]}.webp" width="960" height="720" alt="{e(x["alt"])}" loading="lazy"><figcaption>{cap(x)}</figcaption></figure>')
    return body
def check(arts,towns):
    """絵と写真の重なり、足し忘れ、使ってよい条件を確かめる"""
    k=[key(a['u']) for a in arts];no=[x for x in k if x not in ICON and x not in NUM];assert not no,f'tools/data/icon.json に絵がない記事: {no}'
    assert not set(P)-set(k),f'記事のない写真: {set(P)-set(k)}'
    for n,l in (('絵',[ICON[x] for x in k if x in ICON]+[num(a) for a in arts if key(a['u']) in NUM]),('写真',[x['title'] for v in P.values() for x in v]+[x['title'] for x in towns.values()])):
        d={x for x in l if l.count(x)>1};assert not d,f'同じ{n}を2回使っている: {d}'
    for v in P.values():
        for x in v:assert re.match(r'CC0|CC BY(-SA)? \d|Public domain',x['lic']) and x['by'] and x['page'],x
def write(out,arts):
    os.makedirs(out+'/assets/icon');os.makedirs(out+'/assets/kiji')
    for a in arts:
        u=a['u'];open(f'{out}/assets/icon/{fn(u)}.svg','w').write(num(a) if key(u) in NUM else f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><!-- Fluent Emoji, MIT License, (c) Microsoft Corporation -->{BODY[ICON[key(u)]]}</svg>')
    shutil.copy(HERE+'/data/icon-LICENSE.txt',out+'/assets/icon/LICENSE.txt')
    for v in P.values():
        for x in v:
            shutil.copy(f'{HERE}/assets/kiji/{x["f"]}.webp',out+'/assets/kiji/')
            if x is v[0]:shutil.copy(f'{HERE}/assets/kiji/{x["f"]}-s.webp',out+'/assets/kiji/')
