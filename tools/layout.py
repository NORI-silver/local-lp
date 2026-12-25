"""ページの部品。見た目は tools/assets/style.css、テーマと自治体の選択は tools/assets/pick.js。"""
import datetime,html,json,re
HOST='local.shiokonbu.com';NAME='まちの今'
# id: (名前, 説明)。色は style.css の .t-<id>
THEMES={
'zaisei':('財政','市や区の収入、借金、これから足りなくなるお金。家計に置きかえて読めるように書いています。'),
'shicho':('市長・区長','市長や区長の公約、選挙の日程、公表された動き。良い悪いの判定はしません。'),
'gikai':('議会','市議会や区議会で決まったこと、意見が分かれたこと。'),
'muda':('むだ・非効率','監査委員や外部の監査人などが指摘した、お金の使い方と仕事の進め方。だれの指摘かと、市や区の説明を並べます。'),
'katsuyaku':('活躍と指摘','市長・区長と議員がしたこと、受けた指摘。だれが言ったかを書き、本人や自治体の説明があれば並べます。'),
'sanka':('参加できる','意見募集、説明会、委員の公募、イベントなど、住んでいる人が加われるもの。'),
'kosodate':('子育て','医療費、給食、給付金など、子どもと家庭に関わること。'),
'kenko':('医療・健康','休日や夜の診療、健診の補助など。'),
'kotsu':('交通','バス、鉄道、免許の返納など、毎日の移動に関わること。'),
'bosai':('防災・災害','災害への備えと、被害を受けた人への支援。'),
'kurashi':('くらし','ごみ、窓口、手続き、地域の予定。'),
}
# トップの「知りたいことから探す」の見出しと問い。テーマを足したら、ここにも1行足す
ASK=[('お金と政治',{
'zaisei':'まちのお金は足りている？','muda':'むだに使われていない？','shicho':'市長や区長は、何をしている？','gikai':'議会で何が決まった？','katsuyaku':'だれが活躍し、何を指摘された？'}),
('くらしと参加',{
'kosodate':'子育ての支援は何がある？','kenko':'休日の病院や健診は？','kotsu':'バスや電車はどう変わる？','bosai':'災害への備えは？','kurashi':'ごみ、窓口、手続きは？','sanka':'意見やイベントに参加するには？'})]
def table(rows,c=''):return f'<div class="t"><table class="{c}">'+''.join('<tr>'+''.join(f'<{"th" if i==0 or j==0 else "td"}>{x}</{"th" if i==0 or j==0 else "td"}>' for j,x in enumerate(r))+'</tr>' for i,r in enumerate(rows))+'</table></div>'
def bars(rows,me,unit,mx=None):
    m=mx or max(v for _,v,*_ in rows)
    return '<div class="bs">'+''.join(f'<div{" class=me" if n==me else ""}><span>{n}</span><span><i style="width:{max(v/m*100,.5):.1f}%"></i></span><b>{x[0] if x else f"{v}{unit}"}</b></div>' for n,v,*x in rows)+'</div>'
# ---- 記事の図（データから描く）
B,G,K='#0b3bd9','#c3cbdb','#0d1a3a'
def svg(b,l,h=200):return f'<svg class="art" viewBox="0 0 320 {h}" role="img" aria-label="{l}">{b}</svg>'
def _t(x,y,t,s,f=K,a='middle'):return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" fill="{f}" text-anchor="{a}" font-weight="700">{t}</text>'
def fig_cols(rows,label,me=-1):
    """棒グラフ。rows: [(下の名前, 値, 棒の上の文字)]。高さは0からの比例。me: 青くする棒"""
    n=len(rows);w=320/n;m=max(r[1] for r in rows);me%=n;s=14 if n<5 else 12
    return svg(''.join(f'<rect x="{i*w+w*.1:.1f}" y="{176-v/m*146:.1f}" width="{w*.8:.1f}" height="{v/m*146:.1f}" rx="3" fill="{B if i==me else G}"/>'+_t(i*w+w/2,168-v/m*146,t,s+1)+_t(i*w+w/2,195,k,s-1) for i,(k,v,t) in enumerate(rows)),label)
def fig_big(num,unit,label):
    """1つの数字を大きく見せる図"""
    return svg(_t(160,82,num,min(84,int(300/max(len(num)*.62,1))),B)+_t(160,120,unit,17),label,136)
def maker(cid,date):
    """記事を作る関数を返す。u は /<自治体>/<slug>/"""
    def art(slug,theme,title,lead,points,body,src,fig='',cap=''):return dict(slug=slug,u=f'/{cid}/{slug}/',theme=theme,title=title,lead=lead,points=points,body=body,src=src,fig=fig,cap=cap,date=date)
    return art
def jd(s):
    d=datetime.date.fromisoformat(s);return f"{d.year}年{d.month}月{d.day}日（{'月火水木金土日'[d.weekday()]}）"
def tag(k,link=False):
    n=THEMES[k][0];return f'<a class="tag t-{k}" href="/theme/{k}/">{n}</a>' if link else f'<span class="tag t-{k}">{n}</span>'
def crumbs(l):
    return '<nav class="crumbs" aria-label="パンくず"><ol>'+''.join(f'<li><a href="{u}">{n}</a></li>' if u else f'<li><span aria-current="page">{n}</span></li>' for n,u in l)+'</ol></nav>'
def card(a,city=True,fig=False,theme=True,ex=None):
    w=f'<span class="when">{a["when"]}</span>' if a.get('when') else ''
    return (f'<li class="card" data-theme="{a["theme"]}" data-city="{a["cid"]}"'+(f' data-until="{a["until"]}"' if a.get('until') else '')+
      f'><a href="{a["u"]}">{f"""<span class="fig">{a["fig"]}<small>{a["cap"]}</small></span>""" if fig else ""}<span class="tags">{tag(a["theme"]) if theme else ""}{f"<span class=ct>{a["city"]}</span>" if city else ""}</span><b>{a["title"]}</b>{w}<span class="ex">{ex or a["lead"]}</span></a></li>')
def cards(l,city=True,theme=True):return f'<ul class="cards">{"".join(card(a,city,theme=theme) for a in l)}</ul>'
def leads(l):
    """トップの注目記事。先頭の1本は図つきで大きく、残りは見出しだけを並べる。"""
    return f'<ul class="leads">{"".join(card(a,fig=i==0) for i,a in enumerate(l))}</ul>'
def cityindex(cities,cur=None):
    """まちを選ぶボタン。cur のまちは出さない。"""
    return '<ul class="cities">'+''.join(f'<li><a href="/{c["id"]}/">{c["name"]}</a></li>' for c in cities if c['id']!=cur)+'</ul>'
def asks(themes):
    """知りたいことから探す。問いの形で、テーマのページへ案内する。"""
    return '<div class="asks">'+''.join(f'<div><h3>{g}</h3><ul>'+''.join(f'<li><a href="/theme/{k}/"><b>{q}</b><small>{THEMES[k][0]}</small></a></li>' for k,q in d.items() if k in themes)+'</ul></div>' for g,d in ASK)+'</div>'
def picker(arts,cities=None,themes=True):
    """選ぶ欄。まちは数が増えるので選択リスト（JSが動くときだけ出す）、テーマは全部見えるように並べる。
    テーマは、JSが動かないときはテーマのページへのリンクとして働く。"""
    o=''
    if themes:
        ts=[(k,v[0]) for k,v in THEMES.items() if any(a['theme']==k for a in arts)]
        o+=f'<div class="ops" data-key="theme" role="group" aria-label="テーマを選ぶ"><a href="#list" data-v="" aria-current="true">すべて<small>{len(arts)}</small></a>'+''.join(f'<a href="/theme/{k}/" data-v="{k}">{n}<small>{sum(a["theme"]==k for a in arts)}</small></a>' for k,n in ts)+'</div>'
    if cities:
        o+=f'<label class="sel" hidden>まち<select id="pick-city" data-key="city"><option value="">すべて</option>'+''.join(f'<option value="{c["id"]}">{c["name"]}</option>' for c in cities if any(a['cid']==c['id'] for a in arts))+'</select></label>'
    return f'<div class="pick">{o}</div><p class="cnt" role="status"></p>'
def with_toc(body):
    hs=[]
    def f(m):hs.append(m[1]);return f'<h2 id="s{len(hs)}">{m[1]}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',f,body)
    toc='<details class="toc"><summary>目次</summary><ol>'+''.join(f'<li><a href="#s{i}">{h}</a></li>' for i,h in enumerate(hs,1))+'</ol></details>' if len(hs)>2 else ''
    return toc,body
LOGO='<img src="/assets/icon-64.png" width="32" height="32" alt="">'
FOOT='<p>自治体の公式サイトではありません。公表された情報を短くまとめています。申し込みや受診の前に、リンク先で確かめてください。</p><p><a href="/about/">このサイトについて・アクセス解析</a></p>'
def shell(p,title,desc,body,date=None,ver='',bc=None):
    e=html.escape;u=f'https://{HOST}{p}';h1=re.sub('<.*?>','',re.search(r'<h1[^>]*>(.*?)</h1>',body)[1])
    ty='WebSite' if p=='/' else 'Article' if date else 'WebPage' if p=='/about/' else 'CollectionPage'
    ld={'@type':ty,'headline' if ty=='Article' else 'name':NAME if p=='/' else h1,'url':u,'inLanguage':'ja'}
    if p!='/':ld['description']=desc
    if date:ld['dateModified']=date
    g=[ld]
    if bc:g.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':re.sub('<.*?>','',n),'item':f'https://{HOST}{x or p}'} for i,(n,x) in enumerate(bc,1)]})
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{u}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}"><meta property="og:site_name" content="{NAME}"><meta property="og:type" content="{'article' if date else 'website'}">
<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<link rel="stylesheet" href="/assets/style.css?v={ver}"><script src="/assets/ga.js" defer></script><script src="/assets/pick.js?v={ver}" defer></script>
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False)}</script></head>
<body><header class="site"><div class="w"><a class="brand" href="/">{LOGO}{NAME}</a><nav aria-label="メインメニュー"><a href="/#city">まち</a><a href="/#theme">テーマ</a><a href="/ranking/">ランキング</a></nav></div></header>
<main>{body}</main><footer><div class="w">{FOOT}</div></footer></body></html>'''
