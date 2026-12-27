"""ページの部品。shell の town は「番号|名前|都道府県|記事のあるまちのid」（最近見たまちと保存に使う）。見た目は tools/assets/style.css、テーマと自治体の選択は tools/assets/pick.js。"""
import datetime,html,json,re
from art import img,CITY_COLOR
import shashin
HOST='local.shiokonbu.com';NAME='まちの今'
# id: (名前, 説明)。色は style.css の .t-<id>
THEMES={
'news':('いま話題','ニュースになっている、まちの問題。決まった事実と、だれかの言い分を分け、いきさつと暮らしへの影響まで書いています。'),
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
'dx':('DX・AI','スマホでできる手続き、AIの案内や電話、役所の仕事の機械化。何が便利になり、いくら使い、効果を確かめたかを書いています。'),
}
# テーマのページと、トップの棚の見出しに使う問い。テーマを足したら、ここにも1行足す
ASK={
'news':'いま、ニュースになっている問題は？',
'zaisei':'まちのお金は足りている？','muda':'むだに使われていない？','shicho':'市長や区長は、何をしている？','gikai':'議会で何が決まった？','katsuyaku':'だれが活躍し、何を指摘された？',
'kosodate':'子育ての支援は何がある？','kenko':'休日の病院や健診は？','kotsu':'バスや電車はどう変わる？','bosai':'災害への備えは？','kurashi':'ごみ、窓口、手続きは？','dx':'AIやデジタルで、何が便利になった？','sanka':'意見やイベントに参加するには？'}
# トップに棚を出すテーマ
SHELVES=['news','zaisei','muda','kosodate','dx','katsuyaku','sanka']
def table(rows,c=''):return f'<div class="t"><table class="{c}">'+''.join('<tr>'+''.join(f'<{"th" if i==0 or j==0 else "td"}>{x}</{"th" if i==0 or j==0 else "td"}>' for j,x in enumerate(r))+'</tr>' for i,r in enumerate(rows))+'</table></div>'
def bars(rows,me,unit,mx=None):
    m=mx or max(v for _,v,*_ in rows)
    return '<div class="bs">'+''.join(f'<div{" class=me" if n==me else ""}><span>{n}</span><span><i style="width:{max(v/m*100,.5):.1f}%"></i></span><b>{x[0] if x else f"{v}{unit}"}</b></div>' for n,v,*x in rows)+'</div>'
PLS={'a':'実現した','b':'進んでいる','c':'確認できない','d':'延期'}
def pl(l,st=PLS):
    """約束や議案を1つずつ見せる。l: [(進み具合, 見出し, 説明, [(ことがら, くわしい説明)])]。最後の一覧はなくてもよい"""
    return ''.join(f'<div class="pl"><span class="st {k}">{st[k]}</span><b>{h}</b><p>{t}</p>'+(f'<dl>{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a,b in d[0])}</dl>' if d else '')+'</div>' for k,h,t,*d in l)
# ---- 記事の図（データから描く）
# 色は style.css の .art が、テーマの色に置きかえる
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
def cicon(i,n,c=''):
    """まちの小さな絵。白い絵も見えるように、まちの色の丸に置く"""
    return img('c-'+i,n,('cc '+c).strip()).replace('<img ',f'<img{citybg(i)} ')
def card(a,city=True,theme=True,ex=None):
    """画像が主役のカード。theme=False のときは、まちの写真（なければ絵）を大きく出す。city と theme の両方を出すときは、まちの絵を小さく添える。"""
    cc="c-"+a["cid"]
    pic=(f'<span class="pic">{img(a["theme"],150)}{cicon(a["cid"],44,"ci") if city else ""}' if theme else f'<span class="pic"{citybg(a["cid"])}>{shashin.pic(a["cid"]) or img(cc,150)}')+(f'<span class="when">{a["when"]}</span>' if a.get('when') else '')+'</span>'
    return (f'<li class="card t-{a["theme"]}" data-theme="{a["theme"]}" data-city="{a["cid"]}"'+(f' data-until="{a["until"]}"' if a.get('until') else '')+
      f'><a href="{a["u"]}">{pic}<span class="tx"><span class="tags">{f"<span class=ct>{a['city']}</span>" if city else ""}{tag(a["theme"]) if theme else ""}</span><b>{a["title"]}</b><span class="ex">{ex or a["lead"]}</span></span></a></li>')
def cards(l,city=True,theme=True):return f'<ul class="cards">{"".join(card(a,city,theme) for a in l)}</ul>'
def shelf(title,l,u=None,**k):
    """横に送って見る棚。PCでは左右のボタンも出す（pick.js）。"""
    h=f'<a href="{u}">{title}<span class="ar" aria-hidden="true"></span></a>' if u else title
    return f'<section class="shelf"><div class="sh"><h2>{h}</h2><div class="mv" hidden><button type="button" data-d="-1" aria-label="前へ"></button><button type="button" data-d="1" aria-label="次へ"></button></div></div><ul class="cards row">{"".join(card(a,**k) for a in l)}</ul></section>'
def towncards(cities,top=12):
    """まちを写真のカードで横に並べる棚。top の数だけを出し、最後に全部の一覧へのリンクを付ける"""
    li=''.join(f'<li class="card town" data-town="{c["town"]}"><a href="/{c["id"]}/"><span class="pic"{citybg(c["id"])}>{shashin.pic(c["id"]) or img("c-"+c["id"],150)}</span><span class="tx"><b>{c["name"]}</b><span class="ex">{c["pref"]}・記事{len(c["arts"])}本</span></span></a></li>' for c in cities[:top])
    return f'<section class="shelf"><div class="sh"><h3><a href="/machi/#kiji">記事も読めるまち<span class="ar" aria-hidden="true"></span></a></h3><div class="mv" hidden><button type="button" data-d="-1" aria-label="前へ"></button><button type="button" data-d="1" aria-label="次へ"></button></div></div><ul class="cards row">{li}</ul><p class="tm"><a href="/machi/#kiji">{len(cities)}のまちをすべて見る</a></p></section>'
def citybg(i):return f' style="--cb:{CITY_COLOR[i]}"' if i in CITY_COLOR else ''
def cityindex(cities,cur=None,top=0):
    """記事のあるまちの小さなボタン。絵と地の色は art.py。cur のまちは出さず、同じ都道府県のまちを先に出す。top を入れると、その数だけを横に送る1行にして、最後に全部の一覧へのリンクを付ける。"""
    p=next((c['pref'] for c in cities if c['id']==cur),None);l=sorted((c for c in cities if c['id']!=cur),key=lambda c:c['pref']!=p)
    li=''.join(f'<li><a href="/{c["id"]}/"{citybg(c["id"])}>{img("c-"+c["id"],40)}<b>{c["name"]}</b></a></li>' for c in (l[:top] if top else l))
    return f'<ul class="cities{" one" if top else ""}">{li}'+(f'<li><a class="al" href="/machi/#kiji"><b>{len(cities)}のまちをすべて見る</b></a></li>' if top else '')+'</ul>'
def strip(arts,cur=None,pick=False):
    """横に並ぶテーマのアイコン。pick=True はその場でしぼり込む（JSが動かないときはテーマのページへのリンク）。"""
    now=lambda k:' aria-current="true"' if (cur or '')==k and cur is not None else ''
    n=lambda k:f'<small>{sum(a["theme"]==k or not k for a in arts)}</small>' if pick else ''
    li=[('','すべて','#list' if pick else '/search/','all')]+[(k,v[0],f'/theme/{k}/',k) for k,v in THEMES.items() if any(a['theme']==k for a in arts)]
    return f'<nav class="strip" aria-label="テーマを選ぶ"><div class="w"{" data-key=theme" if pick else ""}>'+''.join(f'<a href="{u}" data-v="{k}"{now(k)}>{img(i,34)}<span>{t}{n(k)}</span></a>' for k,t,u,i in li)+'</div></nav>'
def citypick(arts,cities):
    """まちでしぼり込む欄（JSが動くときだけ出す）"""
    cs=[c for c in cities if any(a['cid']==c['id'] for a in arts)]
    return '<div class="ops" data-key="city" role="group" aria-label="まちを選ぶ" hidden><a href="#list" data-v="">すべて<small></small></a>'+''.join(f'<a href="/{c["id"]}/" data-v="{c["id"]}">{cicon(c["id"],30)}{c["name"]}<small></small></a>' for c in cs)+'</div>'
CNT='<p class="cnt" role="status"></p>'
NONE='<p class="zero" hidden>当てはまる記事がありません。条件を減らしてください。</p>'
def finder(cities,arts):
    """さがす画面。どのページでも、上の検索バーから開く。選んだ中身は pick.js がこの端末の中だけで受け渡す。"""
    op=lambda n,v,t,i='',on='':f'<label class="op"><input type="radio" name="{n}" value="{v}"{on}><span>{i}{t}</span></label>'
    ts=[k for k in THEMES if any(a['theme']==k for a in arts)]
    return f'''<dialog class="find" id="find" aria-labelledby="fh"><form method="dialog"><div class="fh"><h2 id="fh">記事をさがす</h2><button class="x" type="button" aria-label="閉じる"></button></div>
<div class="fb"><label class="fq">言葉でさがす<input type="search" name="q" placeholder="例：給食、ごみ、借金" autocomplete="off" enterkeyhint="search"></label>
<fieldset><legend>どのまち？</legend><div>{op("city","","すべて",on=" checked")}{"".join(op("city",c["id"],c["name"],cicon(c["id"],40)) for c in cities)}</div><p class="n"><a href="/machi/">ここにないまちを、全国からさがす</a></p></fieldset>
<fieldset><legend>何を知りたい？</legend><div>{op("theme","","すべて",on=" checked")}{"".join(op("theme",k,THEMES[k][0],img(k,40)) for k in ts)}</div></fieldset>
<label class="sw"><input type="checkbox" name="due" value="1"><span>締め切りや日程がある記事だけ</span></label></div>
<div class="ff"><button class="clr" type="button">すべて消す</button><button class="go" type="submit">記事を見る</button></div></form></dialog>'''
def with_toc(body):
    hs=[]
    def f(m):hs.append(m[1]);return f'<h2 id="s{len(hs)}">{m[1]}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',f,body)
    toc='<details class="toc"><summary>目次</summary><ol>'+''.join(f'<li><a href="#s{i}">{h}</a></li>' for i,h in enumerate(hs,1))+'</ol></details>' if len(hs)>2 else ''
    return toc,body
LOGO='<img src="/assets/icon-64.png" width="32" height="32" alt="">'
FOOT='<p>自治体の公式サイトではありません。公表された情報を短くまとめています。申し込みや受診の前に、リンク先で確かめてください。</p><p><a href="/about/">このサイトについて・アクセス解析</a></p>'
_i=lambda d:f'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
LENS=_i('<circle cx="10.5" cy="10.500" r="6.500"/><path d="m15.500 15.500 5 5"/>')
TABS=[('/','ホーム',_i('<path d="M4 11 12 4l8 7v9h-5.500v-6h-5v6H4Z"/>')),('/search/','さがす',LENS),('/chizu/','地図',_i('<path d="M12 21s7-6.200 7-11.500a7 7 0 0 0-14 0C5 14.800 12 21 12 21Z"/><circle cx="12" cy="9.500" r="2.500"/>')),('/hozon/','保存',_i('<path d="M12 20.500C6 16 3 12.700 3 9a4.700 4.700 0 0 1 9-2 4.700 4.700 0 0 1 9 2c0 3.700-3 7-9 11.500Z"/>')),('/ranking/','ランキング',_i('<path d="M4 20v-7h4.500v7M9.500 20V5h5v15M15.500 20v-10H20v10M3 20h18"/>'))]
def bar(big=False,city='',theme=''):
    """検索バー。押すと finder が開く。JSが動かないときは /search/ へのリンク。"""
    f=lambda k,h,v,d:f'<span class="sg"><small>{h}</small><b data-s="{k}"{" class=set" if v else ""}>{v or d}</b></span>'
    return f'<a class="bar{" big" if big else ""}" href="/search/" data-city="{city}" data-theme="{theme}" aria-haspopup="dialog">{f("city","まち",city,"どのまち？")}{f("theme","知りたいこと",theme and THEMES[theme][0],"何を知りたい？")}<span class="go-i">{LENS}<i>さがす</i></span></a>'
def shell(p,title,desc,body,date=None,ver='',bc=None,find='',ctx=('',''),town=''):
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
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@700;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<link rel="stylesheet" href="/assets/style.css?v={ver}"><script src="/assets/ga.js" defer></script><script src="/assets/pick.js?v={ver}" defer></script><script src="/assets/mine.js?v={ver}" defer></script>
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False)}</script></head>
<body{' class=top' if p=='/' else ''}{f' data-town="{town}"' if town else ''}><header class="site"><div class="w"><a class="brand" href="/">{LOGO}{NAME}</a>{bar(False,*ctx)}<nav aria-label="メインメニュー"><a href="/#city">まち</a><a href="/chizu/">地図</a><a href="/ken/">都道府県</a><a href="/ranking/">ランキング</a><a href="/hozon/">保存</a></nav></div></header>
<main>{body}</main><div class="sky" aria-hidden="true"></div><footer><div class="w">{FOOT}</div></footer><nav class="tabs" aria-label="下のメニュー">{"".join(f'<a href="{u}"'+(' aria-current="page"' if u==p else '')+f'>{i}{n}</a>' for u,n,i in TABS)}</nav>{find}</body></html>'''
