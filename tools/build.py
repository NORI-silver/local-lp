"""まちの今の組み立て。使い方: python3 tools/build.py [出力先] → 既定は /tmp/local-out。確認後、リポジトリ直下へ上書きコピーする。
記事と自治体は tools/cities/ に1自治体1ファイルで置く（足し方は tools/cities/__init__.py）。テーマは tools/layout.py の THEMES。"""
import hashlib,os,shutil,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
from layout import *
from cities import CITIES
import ranking
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/local-out'
ALL=[a for c in CITIES for a in c['arts']];BY={c['id']:c for c in CITIES}
assert len({a['u'] for a in ALL})==len(ALL);assert all(a['theme'] in THEMES for a in ALL)
MORE='<button class="go more-btn" type="button" hidden>もっと見る</button>'
P=[]  # (path,title,desc,body,記事の確認日 or None,sitemapの日付,パンくず)
LAST=max(a['date'] for a in ALL)
# ---- トップ
# 新着は、市が片寄らないように1本ずつ交互に並べる
mixed=[a for i in range(max(len(c['arts']) for c in CITIES)) for c in CITIES for a in c['arts'][i:i+1]]
# 注目記事は、テーマが重ならないように選ぶ。先頭は図のある記事
top=[]
for a in mixed:
    if not a.get('until') and a['theme'] not in {x['theme'] for x in top} and (top or a.get('fig')):top.append(a)
top=top[:5]
assert {k for _,d in ASK for k in d}==set(THEMES)
P.append(('/','まちの今｜市と東京の区の財政・公約・議会・くらしの記事','大きな市と東京の区の財政、市長や区長の公約、議会、子育て、交通、手続きの締め切りを、自治体とテーマで選んで読めます。公表された資料をもとに、くらしとの関わりが分かるように書いています。',
f'''<div class="kv"><img src="/assets/kv-1200.webp" srcset="/assets/kv-1200.webp 1200w,/assets/kv-2400.webp 2400w" sizes="100vw" width="2400" height="1165" alt="" fetchpriority="high"><div class="w"><div class="hero-copy"><h1>あなたのまちで、いま何が起きている？</h1><p>まちのお金、市長や議会の動き、くらしの制度。市や区が出した資料を、短い記事にまとめています。</p><div class="hero-actions"><a class="hero-primary" href="#city">まちを選ぶ <span aria-hidden="true">↓</span></a><a class="hero-secondary" href="#theme">知りたいことから探す <span aria-hidden="true">↓</span></a></div></div></div></div>
<div class="w home"><section id="city"><h2>まちを選ぶ</h2><p>まちごとに、いま起きていることを記事で読めます。</p>{cityindex(CITIES)}<p class="n">いま読めるのは、この{len(CITIES)}の市と区です。次は神戸市、京都市、さいたま市、江戸川区、足立区を予定しています。</p></section>
<section id="theme"><h2>知りたいことから探す</h2>{asks({a['theme'] for a in ALL})}</section>
<section id="rank"><h2>まちどうしを比べる</h2><p>財政、待機児童、人口、ごみの量で、全国{len(ranking.T):,}の市区町村に順位を付けました。まちの名前でさがせます。</p><p><a class="go" href="/ranking/">ランキングを見る</a></p></section>
<section id="pickup"><h2>注目の記事</h2>{leads(top)}</section></div>''',None,LAST,None))
# ---- 自治体
for c in CITIES:
    pt={u:t for _,t,u in c['points']};bc=[('トップ','/'),(c['name'],None)]
    old=f'<p class="old" data-checked="{c["updated"]}" hidden>最後の確認から2週間以上たっています。必ずリンク先で最新の情報を確かめてください。</p>' if c.get('weekly') else ''
    P.append((f'/{c["id"]}/',c['title'],c['desc'],f'''<div class="w">{crumbs(bc)}<div class="cityhead"><p class="pref">{c["pref"]}</p><h1>{c["name"]}でいま起きていること</h1><p>{c["lead"]}</p><p class="n">最後に確かめた日：{jd(c["updated"])}</p>{old}</div>
<section id="list"><h2>知りたいことを選ぶ</h2>{picker(c["arts"])}<ul class="cards">{"".join(card(a,False,ex=pt.get(a["slug"])) for a in c["arts"])}</ul>{MORE}</section>
<section class="more"><h2>{c["name"]}の公式情報など</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in c["links"])}</ul></section>
<section class="more"><h2>ほかのまちを見る</h2>{cityindex(CITIES,c["id"])}</section></div>''',None,max(a['date'] for a in c['arts']),bc))
# ---- テーマ
Q={k:q for _,d in ASK for k,q in d.items()}
for k,(n,d) in THEMES.items():
    l=[a for a in mixed if a['theme']==k]
    if not l:continue
    cs=[c for c in CITIES if any(a['cid']==c['id'] for a in l)];bc=[('トップ','/'),(n,None)]
    P.append((f'/theme/{k}/',f'{n}の記事｜{"・".join(c["name"] for c in cs)}｜まちの今',f'{"、".join(c["name"] for c in cs)}の{n}に関する記事の一覧です。{d}',f'''<div class="w"><div class="themehead">{crumbs(bc)}<h1>{n}</h1><p class="ask">{Q[k]}</p><p>{d}</p></div>
<section id="list"><h2 class="vh">記事の一覧</h2>{picker(l,cs,False) if len(cs)>1 else ''}{cards(l,theme=False)}{MORE}</section>
<section class="more"><h2>ほかのテーマ</h2><p class="tags all">{"".join(tag(x,True) for x in THEMES if x!=k and any(a["theme"]==x for a in ALL))}</p></section></div>''',None,max(a['date'] for a in l),bc))
# ---- 記事
for a in ALL:
    c=BY[a['cid']];n=THEMES[a['theme']][0];toc,body=with_toc(a['body']);bc=[('トップ','/'),(c['name'],f'/{c["id"]}/'),(a['title'],None)]
    rel=sorted((x for x in c['arts'] if x is not a),key=lambda x:x['theme']!=a['theme'])[:6 if c.get('weekly') else 3]
    fig=f'<figure>{a["fig"]}'+(f'<figcaption>{a["cap"]}</figcaption>' if a.get('cap') else '')+'</figure>' if a.get('fig') else ''
    old=f'<p class="old" data-end="{a["until"]}" hidden>この話題は終わっています。最新の情報は、下のリンク先で確かめてください。</p>' if a.get('until') else ''
    desc=a['lead'].rstrip('。')+f'。{a["when"]}。{c["name"]}の公式情報をもとに、することを短くまとめました。' if a.get('when') else a['lead']
    P.append((a['u'],f'{a["title"]}｜{c["name"]}｜まちの今',desc,f'''<div class="w">{crumbs(bc)}<article class="read"><div class="intro"><header class="ah"><p class="tags">{tag(a["theme"],True)}<a class="ct" href="/{c["id"]}/">{c["name"]}</a></p><h1>{a["title"]}</h1><p class="n"><time datetime="{a["date"]}">{jd(a["date"])}</time>に確認</p></header>{old}
{"" if a.get("when") else f'<p class="ld">{a["lead"]}</p>'}<div class="sum"><p>この記事のポイント</p><ul>{"".join(f"<li>{x}</li>" for x in a["points"])}</ul></div>{fig}</div>{toc}<div class="main"><div class="body">{body}</div>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{t}</a></li>' for t,u in a["src"])}</ul><p class="n">公表された資料と報道をもとに、AIが書いた記事です。変わることがあるので、手続きの前にリンク先を確かめてください。</p></section></div></article></div>
<div class="w rel"><h2>{c["name"]}のほかの記事</h2><ul class="cards" data-max="3">{"".join(card(x,False) for x in rel)}</ul><p><a class="go" href="/{c["id"]}/">{c["name"]}の記事をすべて見る</a></p></div>''',a['date'],a['date'],bc))
# ---- 比較とランキング（しぼり込みは rank.js。JavaScriptがないときは、財政の総合の上位20を見せる）
bc=[('トップ','/'),('全国ランキング',None)];NT=len(ranking.T);opt=lambda l:''.join(f'<option value="{k}">{v}</option>' for k,v in l)
P.append(('/ranking/',f'全国{NT:,}の市区町村ランキング｜財政・待機児童・人口・ごみ｜まちの今',f'全国{NT:,}の市区町村を、財政、待機児童、人口、ごみの量で比べたランキングです。都道府県、人口の規模、名前でしぼり込み、自分のまちの順位を見られます。',f'''<div class="w">{crumbs(bc)}<article class="rank"><h1>あなたのまちは全国で何位？ {NT:,}市区町村ランキング</h1><p class="n"><time datetime="{ranking.CHECKED}">{jd(ranking.CHECKED)}</time>に確認</p>
<p class="ld">国が公表した数字を、同じ決まりでそろえて順位を付けました。まちを選ぶと、得意な所と苦しい所が分かります。</p>
<section id="tool" aria-label="ランキング"><form class="rf" hidden><label class="q">まちの名前でさがす<input type="search" name="q" placeholder="例：佐倉" autocomplete="off" enterkeyhint="search"></label>
<label>くらべる項目<select name="i">{opt((k,x[1]) for k,x in enumerate(ranking.ITEMS))}</select></label><label>都道府県<select name="p">{opt([("","全国")]+list(enumerate(ranking.PREF,1)))}</select></label><label>まちの大きさ<select name="s">{opt([("","すべて")]+list(enumerate(ranking.SIZE)))}</select></label><label>並べ方<select name="o">{opt([("","良い順"),("1","低い順位から")])}</select></label></form>
<div class="rt"><h2 id="rh">財政の総合</h2><p id="rd">{ranking.ITEMS[0][6]}</p></div><p class="cnt" id="rc" role="status">全国の上位20</p><ol class="rk" id="rl">{ranking.top()}</ol><button class="go more-btn" id="rm" type="button" hidden>もっと見る</button></section>
<section id="size"><h2>同じくらいの大きさで比べる</h2><p>人口の少ない町や村は、1人あたりの貯金が多く出やすいなど、大きさによる違いがあります。財政の総合の点数を、大きさごとに分けて並べました。</p><dl class="gb">{ranking.bysize()}</dl></section>
<section id="matome"><h2>記事を読める10のまちの順位</h2><p>財政の順位は、市は全国の{len(ranking.MUNI):,}市町村、区は東京23区の中での順位です。</p><dl class="gb">{ranking.ours()}</dl></section>
<section><h2>くらべた項目</h2><dl class="def">{"".join(f'<div><dt>{x[1]}<small>{x[5]}</small></dt><dd>{x[6]}</dd></div>' for x in ranking.ITEMS)}</dl></section>
<section><h2>順位を見るときの注意</h2><ul><li>数字は結果を表すもので、理由までは分かりません。市長や職員の良し悪しを決めるものではありません</li><li>街の大きさ、年齢の割合、受け持つ仕事が違うため、差がそのまま実力の差とは限りません</li><li>東京23区は、都が消防や水道などを受け持ち、税の分け方も違います。財政の項目は、市町村と分けて23区の中で順位を付けました</li><li>福島県の原発事故で避難が続く町や村は、住民票のある人数と実際に住む人数が違うため、1人あたりの数字が実態と離れます</li><li>借金と貯金、ごみの量は2024年度、ほかの財政の数字は2025年度のものです。いまの数字とは違うことがあります</li></ul></section>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in ranking.SRC)}</ul><p class="n">1人あたりの額、待機児童の割合、点数、順位は、公表された数字からこのサイトで計算しました。</p></section></article></div><script src="/assets/rank.js?v=__VER__" defer></script>''',None,ranking.CHECKED,bc))
# ---- このサイトについて
ABOUT=[['項目','内容'],['運営','個人（SHIOKONBU）。<b>自治体の公式サイトではありません</b>'],['記事の作り方','市や区、議会、鉄道会社などが公表した情報を、AIが読んで短くまとめています。もとの情報へのリンクを必ず付けます'],['市長・区長の公約','選挙公報にある公約ごとに、公表された動きだけを書きます。良い悪いの判定はしません。動きが見つからないときは「まだ確認できない」と書きます'],['議会の扱い','決まったことを載せ、どちらが正しいかは書きません'],['選挙の扱い','特定の候補者や政党を応援する内容は書きません'],['お金','自治体や政党、お店から、掲載料は受け取っていません（2026年12月時点）'],['誤りの連絡','<a href="https://github.com/NORI-silver/local-lp/issues">GitHubの連絡ページ</a>から。公開の場なので、個人情報は書かないでください']]
P.append(('/about/','このサイトについて｜まちの今','まちの今の運営、記事の作り方、アクセス解析について。',f'''<div class="w">{crumbs([('トップ','/'),('このサイトについて',None)])}<article class="read"><h1>このサイトについて</h1><div class="body">{table(ABOUT)}<h2>アクセス解析について</h2><p>Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：記事の一覧で選んだ自治体やテーマ。選んだ内容は、この端末の中だけに残り、タブを閉じると消えます</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul></div></article></div>''',None,LAST,None))
# ---- 書き出し
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT+'/assets')
rd=lambda f:open(f'{HERE}/assets/{f}').read()
def wr(p,s):
    os.makedirs(os.path.dirname(OUT+p),exist_ok=True);open(OUT+p,'w').write(s)
css,js,rjs,rdata=rd('style.css'),rd('pick.js'),rd('rank.js'),ranking.client();ver=hashlib.md5((css+js+rjs+rdata).encode()).hexdigest()[:8]
wr('/assets/style.css',css);wr('/assets/pick.js',js);wr('/assets/rank.js',rjs.replace('__VER__',ver));wr('/assets/ranking.json',rdata);wr('/assets/ga.js',rd('ga.tpl.js').replace('__HOST__',HOST).replace('__TOOLS__','["b"]'))
for x in ('kv-1200.webp','kv-2400.webp','icon-64.png','icon-192.png'):shutil.copy(f'{HERE}/assets/{x}',OUT+'/assets/')
for x in ('favicon.ico','apple-touch-icon.png'):shutil.copy(f'{HERE}/assets/{x}',OUT)
for p,t,d,b,date,mod,bc in P:wr(p+'index.html',shell(p,t,d,b.replace('__VER__',ver),date,ver,bc))
wr('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{HOST}{x[0]}</loc><lastmod>{x[5]}</lastmod></url>' for x in P)+'</urlset>\n')
wr('/robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: https://{HOST}/sitemap.xml\n');wr('/CNAME',HOST+'\n');wr('/.nojekyll','')
print(len(P),'ページ →',OUT)
