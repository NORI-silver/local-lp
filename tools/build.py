"""まちの今の組み立て。使い方: python3 tools/build.py [出力先] → 既定は /tmp/local-out。確認後、リポジトリ直下へ上書きコピーする。
記事と自治体は tools/cities/ に1自治体1ファイルで置く（足し方は tools/cities/__init__.py）。テーマは tools/layout.py の THEMES。"""
import hashlib,json,os,re,shutil,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
from layout import *
import art
from cities import CITIES
import okane,ranking,machi,suii,ken
import yosoku
import shigoto,zentai,chizu,shashin,kiji
import oudan,seisan
from ken_kiji import KEN
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/local-out'
# ALLC は、まちの後に都道府県（tools/ken_kiji/）を並べたもの。記事、テーマ、さがす画面で使う
ALLC=CITIES+KEN;ALL=[a for c in ALLC for a in c['arts']];BY={c['id']:c for c in ALLC}
assert len({a['u'] for a in ALL})==len(ALL);assert all(a['theme'] in THEMES for a in ALL)
MORE='<button class="go more-btn" type="button" hidden>もっと見る</button>'
P=[]  # (path,title,desc,body,記事の確認日 or None,sitemapの日付,パンくず)
LAST=max(a['date'] for a in ALL)
# ---- トップ
# 新着は、市が片寄らないように1本ずつ交互に並べる
mixed=[a for i in range(max(len(c['arts']) for c in ALLC)) for c in ALLC for a in c['arts'][i:i+1]]
# すべての記事の並びは、まちもテーマも続かないように、まちごとに始まりをずらす
turn=lambda l,j:l[j%len(l):]+l[:j%len(l)]
spread=[a for i in range(max(len(c['arts']) for c in ALLC)) for j,c in enumerate(ALLC) for a in turn(c['arts'],j)[i:i+1]]
# 注目記事は、テーマが重ならないように選ぶ
top=[]
for a in mixed:
    if not a.get('until') and a['theme'] not in {x['theme'] for x in top}:top.append(a)
due=sorted((a for a in ALL if a.get('until') and a.get('when')),key=lambda a:a['until'])
assert set(ASK)==set(THEMES)
P.append(('/','まちの今｜市と東京の区の財政・公約・議会・くらしの記事','大きな市と東京の区の財政、市長や区長の公約、議会、子育て、交通、手続きの締め切りを、自治体とテーマで選んで読めます。公表された資料をもとに、くらしとの関わりが分かるように書いています。',
f'''<div class="kv"><div class="ph"><img src="/assets/kv-1200.webp" srcset="/assets/kv-1200.webp 1200w,/assets/kv-2400.webp 2400w" sizes="100vw" width="2400" height="1165" alt="" fetchpriority="high"></div><div class="w"><div class="hero-copy"><h1>あなたのまちで、いま何が起きている？</h1><p>まちのお金、市長や議会の動き、くらしの制度。市や区が出した資料を、短い記事にまとめています。</p>{bar(True)}</div></div></div>
<div class="home">{strip(ALL)}<div class="w">{chizu.recent()}<section id="city"><h2>まちを選ぶ</h2><p>全国{len(ranking.T):,}の市区町村の、人口とお金の10年を読めます。</p><div class="how"><div>{machi.picker()}</div>{chizu.entry()}</div>
<h3>都道府県から選ぶ</h3>{machi.prefs()}
{towncards([dict(c,town=machi.town(c["name"])) for c in sorted(CITIES,key=lambda c:c["id"] not in shashin.S)])}</section>
<section id="ken"><div class="mbox"><h2>都道府県のことも読めます</h2><p>高校、警察、大きな道や川は、都道府県の仕事です。人口とお金の10年、犯罪や医師の数を比べられます。</p><p><a class="go" href="/ken/">47の都道府県を見る</a></p></div></section>
{shelf("注目の記事",top[:8])}
{shelf("締め切りや日程が近い",due[:12])}
{"".join(shelf(ASK[k],[a for a in mixed if a["theme"]==k and not a.get("until")][:10],f"/theme/{k}/",theme=False) for k in SHELVES[:3])}
<section id="oudan"><h2>全国のまちを見わたす</h2><p>1つのまちだけでは見えない、全国に共通する動きと、考えたい問いです。</p>{oudan.cards([],4)}<p><a class="go" href="/oudan/">一覧を見る</a></p></section>
<section id="rank"><div class="rankbox">{img("rank",150)}<div><h2>まちどうしを比べる</h2><p>財政、待機児童、人口、ごみの量で、全国{len(ranking.T):,}の市区町村に順位を付けました。まちの名前でさがせます。</p><p><a class="go" href="/ranking/">ランキングを見る</a></p></div></div></section>
{"".join(shelf(ASK[k],[a for a in mixed if a["theme"]==k and not a.get("until")][:10],f"/theme/{k}/",theme=False) for k in SHELVES[3:])}
<p class="all"><a class="go" href="/search/">{len(ALL)}本の記事をすべて見る</a></p></div></div><script src="/assets/machi.js?v=__VER__" defer></script>''',None,LAST,None))
# ---- さがす
bc=[('トップ','/'),('記事をさがす',None)]
P.append(('/search/','記事をさがす｜まちの今',f'{len(ALL)}本の記事を、まち、テーマ、言葉でしぼり込んで探せます。',f'''<div class="w">{crumbs(bc)}<h1 class="st1">記事をさがす</h1></div>
<section id="list" class="pick">{strip(ALL,'',True)}<div class="w"><div class="on"><button class="flt" type="button" hidden>しぼり込み</button></div>{CNT}{cards(spread)}{NONE}{MORE}</div></section>''',None,LAST,bc))
# ---- 自治体
for c in CITIES:
    pt={u:t for _,t,u in c['points']};bc=[('トップ','/'),(c['name'],None)]
    old=f'<p class="old" data-checked="{c["updated"]}" hidden>最後の確認から2週間以上たっています。必ずリンク先で最新の情報を確かめてください。</p>' if c.get('weekly') else ''
    P.append((f'/{c["id"]}/',c['title'],c['desc'],f'''<div class="head"{citybg(c["id"])}><div class="w">{crumbs(bc)}<div class="in">{shashin.hero(c["id"],img("c-"+c["id"],200))}<div class="cityhead"><p class="pref"><a href="{ken.url(ranking.PREF.index(c["pref"])+1)}">{c["pref"]}</a></p><h1>{c["name"]}でいま起きていること</h1><p>{c["lead"]}</p><p><a class="go" href="#data">人口とお金の10年を見る</a></p><p class="n">最後に確かめた日：{jd(c["updated"])}</p>{old}</div></div></div></div>
{zentai.city(c["id"],{a["slug"]:a for a in c["arts"]})}<section id="list" class="pick">{strip(c["arts"],'',True)}<div class="w"><h2 class="vh">記事の一覧</h2>{CNT}<ul class="cards">{"".join(card(a,False,ex=pt.get(a["slug"])) for a in c["arts"])}</ul>{MORE}</div></section>
<div class="w" id="data"><div class="body data">{machi.city(c["name"])}</div><p><a class="go" href="{machi.link(c["name"])}">1人あたりの額や、聞いてみたい所も見る</a></p>
<section class="more"><h2>数字のもとの情報</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in zentai.src(c["id"])+suii.SRC+okane.SRC)}</ul></section>
<section class="more"><h2>{c["name"]}の公式情報など</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in c["links"])}</ul></section>
<section class="more"><h2>ほかのまちを見る</h2>{cityindex(CITIES,c["id"],8)}<p><a class="go" href="/machi/">全国のまちからさがす</a></p></section></div>''',None,max(a['date'] for a in c['arts']),bc))
# ---- テーマ
for k,(n,d) in THEMES.items():
    l=[a for a in mixed if a['theme']==k]
    if not l:continue
    cs=[c for c in ALLC if any(a['cid']==c['id'] for a in l)];bc=[('トップ','/'),(n,None)]
    P.append((f'/theme/{k}/',f'{n}の記事｜{"・".join(c["name"] for c in cs)}｜まちの今',f'{"、".join(c["name"] for c in cs)}の{n}に関する記事の一覧です。{d}',f'''<div class="head t-{k}"><div class="w">{crumbs(bc)}<div class="in">{img(k,200)}<div class="themehead"><h1>{n}</h1><p class="ask">{ASK[k]}</p><p>{d}</p></div></div></div></div>
{strip(ALL,k)}<section id="list" class="pick"><div class="w"><h2 class="vh">記事の一覧</h2>{citypick(l,ALLC) if len(cs)>1 else ''}{CNT}{cards(l,theme=False)}{MORE}</div></section>''',None,max(a['date'] for a in l),bc))
# ---- 記事
KURABERU=f'<p><a class="go" href="/kyuyo/">{len(shigoto.D)}のまちの給与と仕事を比べる</a></p><p><a href="/oudan/giin-kyuyo/">議員の給料は、全国で上がっている？</a></p>'
for a in ALL:
    c=BY[a['cid']];n=THEMES[a['theme']][0];zb={x['slug']:x for x in c['arts']};toc,body=with_toc(kiji.inside(a['u'],a['body'])+zentai.tail(c['id'],a['slug'],zb));bc=[('トップ','/'),(c['name'],f'/{c["id"]}/'),(a['title'],None)]
    rel=sorted((x for x in c['arts'] if x is not a),key=lambda x:x['theme']!=a['theme'])[:8 if c.get('weekly') else 4]
    fig=f'<figure>{a["fig"]}'+(f'<figcaption>{a["cap"]}</figcaption>' if a.get('cap') else '')+'</figure>' if a.get('fig') else ''
    old=f'<p class="old" data-end="{a["until"]}" hidden>この話題は終わっています。最新の情報は、下のリンク先で確かめてください。</p>' if a.get('until') else ''
    desc=a['lead'].rstrip('。')+f'。{a["when"]}。{c["name"]}の公式情報をもとに、することを短くまとめました。' if a.get('when') else a['lead']
    P.append((a['u'],f'{a["title"]}｜{c["name"]}｜まちの今',desc,f'''<article class="t-{a["theme"]}"><div class="head"><div class="w">{crumbs(bc)}<div class="in">{kiji.hero(a["u"])}<header class="ah"><p class="tags">{tag(a["theme"],True)}<a class="ct" href="/{c["id"]}/">{c["name"]}</a></p><h1>{a["title"]}</h1><p class="n"><time datetime="{a["date"]}">{jd(a["date"])}</time>に確認</p></header></div></div></div>
<div class="w read"><div class="intro">{old}{"" if a.get("when") else f'<p class="ld">{a["lead"]}</p>'}<div class="sum"><p>この記事のポイント</p><ul>{"".join(f"<li>{x}</li>" for x in a["points"])}</ul></div>{fig}{zentai.head(c["id"],a["slug"],c["name"])}</div>{toc}<div class="main"><div class="body">{body}{KURABERU if a["slug"]=="kyuyo" and c["id"] in shigoto.D else ""}</div>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{t}</a></li>' for t,u in [*a["src"],*zentai.src(c["id"],a["slug"])])}</ul><p class="n">公表された資料と報道をもとに、AIが書いた記事です。変わることがあるので、手続きの前にリンク先を確かめてください。</p></section></div></div></article>
<div class="w rel"><h2>{c["name"]}のほかの記事</h2><ul class="cards" data-max="4">{"".join(card(x,False) for x in rel)}</ul><p><a class="go" href="/{c["id"]}/">{c["name"]}の記事をすべて見る</a></p></div>''',a['date'],a['date'],bc))
# ---- 比較とランキング（しぼり込みは rank.js。JavaScriptがないときは、財政の総合の上位20を見せる）
bc=[('トップ','/'),('全国ランキング',None)];NT=len(ranking.T);opt=lambda l:''.join(f'<option value="{k}">{v}</option>' for k,v in l)
P.append(('/ranking/',f'全国{NT:,}の市区町村ランキング｜財政・待機児童・人口・ごみ｜まちの今',f'全国{NT:,}の市区町村を、財政、待機児童、人口、ごみの量で比べたランキングです。都道府県、人口の規模、名前でしぼり込み、自分のまちの順位を見られます。',f'''<article><div class="head hr"><div class="w">{crumbs(bc)}<div class="in">{img("rank",200)}<div class="themehead"><h1>あなたのまちは全国で何位？ {NT:,}市区町村ランキング</h1><p class="n"><time datetime="{ranking.CHECKED}">{jd(ranking.CHECKED)}</time>に確認</p>
<p class="ld">国が公表した数字を、同じ決まりでそろえて順位を付けました。まちを選ぶと、得意な所と苦しい所が分かります。</p></div></div></div></div>
<div class="w rank"><section id="tool" aria-label="ランキング"><form class="rf" hidden><label class="q">まちの名前でさがす<input type="search" name="q" placeholder="例：佐倉" autocomplete="off" enterkeyhint="search"></label>
<label>くらべる項目<select name="i">{opt((k,x[1]) for k,x in enumerate(ranking.ITEMS))}</select></label><label>都道府県<select name="p">{opt([("","全国")]+list(enumerate(ranking.PREF,1)))}</select></label><label>まちの大きさ<select name="s">{opt([("","すべて")]+list(enumerate(ranking.SIZE)))}</select></label><label>並べ方<select name="o">{opt([("","良い順"),("1","低い順位から")])}</select></label></form>
<div class="rt"><h2 id="rh">財政の総合</h2><p id="rd">{ranking.ITEMS[0][6]}</p></div><p class="cnt" id="rc" role="status">全国の上位20</p><ol class="rk" id="rl">{ranking.top()}</ol><button class="go more-btn" id="rm" type="button" hidden>もっと見る</button></section>
<section id="size"><h2>同じくらいの大きさで比べる</h2><p>人口の少ない町や村は、1人あたりの貯金が多く出やすいなど、大きさによる違いがあります。財政の総合の点数を、大きさごとに分けて並べました。</p><dl class="gb">{ranking.bysize()}</dl></section>
<section id="matome"><h2>記事を読める{len(CITIES)}のまちの順位</h2><p>財政の順位は、市は全国の{len(ranking.MUNI):,}市町村、区は東京23区の中での順位です。</p><dl class="gb">{ranking.ours()}</dl></section>
<section><h2>くらべた項目</h2><dl class="def">{"".join(f'<div><dt>{x[1]}<small>{x[5]}</small></dt><dd>{x[6]}</dd></div>' for x in ranking.ITEMS)}</dl></section>
<section><h2>順位を見るときの注意</h2><ul><li>数字は結果を表すもので、理由までは分かりません。市長や職員の良し悪しを決めるものではありません</li><li>街の大きさ、年齢の割合、受け持つ仕事が違うため、差がそのまま実力の差とは限りません</li><li>東京23区は、都が消防や水道などを受け持ち、税の分け方も違います。財政の項目は、市町村と分けて23区の中で順位を付けました</li><li>福島県の原発事故で避難が続く町や村は、住民票のある人数と実際に住む人数が違うため、1人あたりの数字が実態と離れます</li><li>借金と貯金、ごみの量は2024年度、ほかの財政の数字は2025年度のものです。いまの数字とは違うことがあります</li></ul></section>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in ranking.SRC)}</ul><p class="n">1人あたりの額、待機児童の割合、点数、順位は、公表された数字からこのサイトで計算しました。</p></section></div></article><script src="/assets/rank.js?v=__VER__" defer></script>''',None,ranking.CHECKED,bc))
# ---- 未来予測の答え合わせ
P.append(yosoku.page())
# ---- 市長と議員の給与と仕事の比較
P.append(shigoto.page())
# ---- 地図と、保存したもの
P+=[chizu.page(LAST),chizu.saved(LAST)]
# ---- まちを横断して見る記事
P+=oudan.pages()
# ---- このサイトについて
ABOUT=[['項目','内容'],['運営','個人（SHIOKONBU）。<b>自治体の公式サイトではありません</b>'],['記事の作り方','市や区、議会、鉄道会社などが公表した情報を、AIが読んで短くまとめています。もとの情報へのリンクを必ず付けます'],['市長・区長の公約','選挙公報にある公約ごとに、公表された動きだけを書きます。良い悪いの判定はしません。動きが見つからないときは「まだ確認できない」と書きます'],['議会の扱い','決まったことを載せ、どちらが正しいかは書きません'],['疑いや争いの扱い','決まった事実、報道、本人や自治体の説明を分けて書きます。逮捕や起訴、証言だけで、罪や不正があったとは書きません'],['選挙の扱い','特定の候補者や政党を応援する内容は書きません'],['お金','自治体や政党、お店から、掲載料は受け取っていません（2026年12月時点）'],['誤りの連絡','<a href="https://github.com/NORI-silver/local-lp/issues">GitHubの連絡ページ</a>から。公開の場なので、個人情報は書かないでください']]
P.append(('/about/','このサイトについて｜まちの今','まちの今の運営、記事の作り方、アクセス解析について。',f'''<div class="w">{crumbs([('トップ','/'),('このサイトについて',None)])}<article class="read"><h1>このサイトについて</h1><div class="body">{table(ABOUT)}<h2>アクセス解析について</h2><p>Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：さがす欄に入れた言葉と、選んだまちやテーマ。これらは、この端末の中だけに残り、タブを閉じると消えます。地図で見ている場所と、選んだ色分けも同じです</li><li><b>保存したものと、最近見たまち</b>：ハートを押して保存したまちと記事、最近見たまち（12まで）は、このブラウザの中だけに残り、Googleにも運営者にも送りません。タブを閉じても残ります。<a href="/hozon/">保存したもの</a>のページで、いつでも消せます。家族などと同じ端末を使うときは、見えることに気をつけてください</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>{shashin.credits({c["id"]:c["name"] for c in CITIES}) if shashin.S else ""}</div></article></div>''',None,LAST,None))
# ---- 書き出し
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT+'/assets')
rd=lambda f:open(f'{HERE}/assets/{f}').read()
def wr(p,s):
    os.makedirs(os.path.dirname(OUT+p),exist_ok=True);open(OUT+p,'w').write(s)
css,js,rjs,rdata=rd('style.css'),rd('pick.js'),rd('rank.js'),ranking.client();mjs,mdata=rd('machi.js'),machi.client();ver=hashlib.md5((css+js+rjs+rdata+mjs+mdata+rd('hoshu.js')+rd('mine.js')+oudan.client()+str(len(ALL))).encode()).hexdigest()[:8]
os.makedirs(OUT+'/assets/art')
yjs,ydata=rd('yosoku.js'),yosoku.client();yver=hashlib.md5((yjs+ydata).encode()).hexdigest()[:8];wr('/assets/yosoku.js',yjs.replace('__VER__',yver));wr('/assets/yosoku.json',ydata)
wr('/assets/hoshu.js',rd('hoshu.js').replace('__VER__',ver));wr('/assets/hoshu.json',oudan.client());sver=hashlib.md5((rd('suido.js')+oudan.sclient()).encode()).hexdigest()[:8];wr('/assets/suido.js',rd('suido.js').replace('__VER__',sver));wr('/assets/suido.json',oudan.sclient());fver=hashlib.md5((rd('furusato.js')+oudan.fclient()).encode()).hexdigest()[:8];wr('/assets/furusato.js',rd('furusato.js').replace('__VER__',fver));wr('/assets/furusato.json',oudan.fclient())
zver=hashlib.md5((rd('seisan.js')+seisan.zclient()).encode()).hexdigest()[:8];wr('/assets/seisan.js',rd('seisan.js').replace('__VER__',zver));wr('/assets/seisan.json',seisan.zclient())
for k,v in art.files().items():wr(f'/assets/art/{k}.svg',v)
shver=hashlib.md5(chizu.shapes().encode()).hexdigest()[:8];cver=hashlib.md5((rd('chizu.js')+chizu.client()+shver).encode()).hexdigest()[:8];wr('/assets/chizu.js',rd('chizu.js').replace('__CVER__',cver).replace('__SHVER__',shver));wr('/assets/chizu.json',chizu.shapes());wr('/assets/chizu-v.json',chizu.client());wr('/assets/nihon.svg',rd('nihon.svg'));wr('/assets/mine.js',rd('mine.js'))
os.makedirs(OUT+'/assets/photo')
KU=ALL+[dict(u=f'/oudan/{a["slug"]}/') for a in oudan.ARTS];kiji.check(KU,shashin.S);kiji.write(OUT,KU)
for i in shashin.S:
    for x in (i,i+'-s'):shutil.copy(f'{HERE}/assets/photo/{x}.webp',OUT+'/assets/photo/')
wr('/assets/style.css',css);wr('/assets/pick.js',js.replace('__VER__',ver));wr('/assets/rank.js',rjs.replace('__VER__',ver));wr('/assets/ranking.json',rdata);wr('/assets/ga.js',rd('ga.tpl.js').replace('__HOST__',HOST).replace('__TOOLS__','["b"]'))
for x in ('kv-1200.webp','kv-2400.webp','icon-64.png','icon-192.png'):shutil.copy(f'{HERE}/assets/{x}',OUT+'/assets/')
for x in ('favicon.ico','apple-touch-icon.png'):shutil.copy(f'{HERE}/assets/{x}',OUT)
find=finder(ALLC,ALL)
# さがす画面で本数を数えるための一覧
wr('/assets/arts.json',json.dumps([[a['cid'],a['theme'],a.get('until',''),int(bool(a.get('until') and a.get('when'))),a['title']+a['lead']+''.join(a['points'])+a['city']+THEMES[a['theme']][0]+re.sub(r'<[^>]*>|\s+',' ',a['body']),a['u']] for a in ALL],ensure_ascii=False,separators=(',',':')))
def ctx(p): # 検索バーに出す、いまのまちとテーマ
    q=p.strip('/').split('/');return (BY[q[0]]['name'],'') if q[0] in BY else ('',q[1]) if q[0]=='theme' else ('','')
TOWN={f'/{c["id"]}/':machi.town(c['name']) for c in CITIES}
for p,t,d,b,date,mod,bc in P:wr(p+'index.html',shell(p,t,d,b.replace('__VER__',ver).replace('__YVER__',yver).replace('__FVER__',fver).replace('__SVER__',sver).replace('__CVER__',cver),date,ver,bc,find,ctx(p),TOWN.get(p[:p.find('/',1)+1],'')).replace('<link rel="canonical"','<meta name="robots" content="noindex"><link rel="canonical"' if p=='/hozon/' else '<link rel="canonical"'))
# 全国のまちのページは、記事が増えても書き変わらないように、番号（mver）を分け、さがす画面を付けない（検索バーは /search/ へのリンクになる）
mver=hashlib.md5((css+js+rd('mine.js')+mjs+machi.client(False)+rd('ken.js')).encode()).hexdigest()[:8];wr('/assets/ken.js',rd('ken.js'));wr('/assets/machi.js',mjs.replace('__VER__',mver));wr('/assets/machi.json',mdata);M=[]
for u,t,d,h,*b,bc,mod in (*machi.pages(),*ken.pages()):
    if b:toc,x=with_toc(b[0]);h=h.replace('@@TOC@@',toc).replace('@@BODY@@',x)
    wr(u+'index.html',shell(u,t,d,h.replace('__VER__',mver),None,mver,bc,town=machi.TOWNS.get(u,'')));M.append((u,0,0,0,0,mod))
wr('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{HOST}{x[0]}</loc><lastmod>{x[5]}</lastmod></url>' for x in P+M if x[0]!='/hozon/')+'</urlset>\n')
wr('/robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: https://{HOST}/sitemap.xml\n');wr('/CNAME',HOST+'\n');wr('/.nojekyll','')
print(len(P)+len(M),'ページ →',OUT)
