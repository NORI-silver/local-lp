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
# 注目記事は、テーマが重ならないように選ぶ。先頭は図のある記事。下の一覧では後ろに回す
top=[]
for a in mixed:
    if not a.get('until') and a['theme'] not in {x['theme'] for x in top} and (top or a.get('fig')):top.append(a)
top=top[:5];rest=[a for a in mixed if a not in top]+top
P.append(('/','まちの今｜市と東京の区の財政・公約・議会・くらしの記事','大きな市と東京の区の財政、市長や区長の公約、議会、子育て、交通、手続きの締め切りを、自治体とテーマで選んで読めます。公表された資料をもとに、くらしとの関わりが分かるように書いています。',
f'''<div class="kv"><img src="/assets/kv-1200.webp" srcset="/assets/kv-1200.webp 1200w,/assets/kv-2400.webp 2400w" sizes="100vw" width="2400" height="1165" alt="" fetchpriority="high"><div class="w"><div class="hero-copy"><p class="hero-kicker">地域の情報を、暮らしの目線で。</p><h1>自分のまちの今を知る</h1><p>財政、公約、むだの指摘、議会、参加できる機会、子育て。公表された資料をもとに、自治体ごとに記事にしています。</p><div class="hero-actions"><a class="hero-primary" href="#city">自治体を選ぶ <span aria-hidden="true">↓</span></a><a class="hero-secondary" href="#list">テーマから探す <span aria-hidden="true">↓</span></a></div></div></div></div>
<div class="w hero"><section id="city" aria-label="自治体を選ぶ">{cityindex(CITIES)}</section></div>
<div class="w"><section class="top"><h2 class="vh">注目の記事</h2>{leads(top)}</section>
<section class="torank"><h2>比較とランキング</h2><p>財政、待機児童、人口、ごみの量。10の市と区を同じ年度の数字で並べ、うまくいっている所と苦しい所をまとめました。</p><p><a href="/ranking/">ランキングを見る</a></p></section>
<section id="list"><h2>すべての記事</h2>{picker(ALL,CITIES)}{cards(rest)}{MORE}</section>
<p class="n next">大きな都市から順に増やしています。次は神戸市、京都市、さいたま市と、東京の江戸川区、足立区の予定です。</p></div>''',None,LAST,None))
# ---- 自治体
for c in CITIES:
    m={a['slug']:a for a in c['arts']};bc=[('トップ','/'),(c['name'],None)]
    pts=''.join(f'<li{f" data-until={m[s]["until"]}" if m[s].get("until") else ""}><span>{k}</span><a href="{m[s]["u"]}">{t}</a></li>' for k,t,s in c['points'])
    old=f'<p class="old" data-checked="{c["updated"]}" hidden>最後の確認から2週間以上たっています。必ずリンク先で最新の情報を確かめてください。</p>' if c.get('weekly') else ''
    pk=picker(c['arts']) if len(c['arts'])>5 else ''
    P.append((f'/{c["id"]}/',c['title'],c['desc'],f'''<div class="w">{crumbs(bc)}<div class="cityhead"><div><p class="pref">{c["pref"]}</p><h1>{c["name"]}</h1><p>{c["lead"]}</p><p class="n">最後に確かめた日：{jd(c["updated"])}</p>{old}</div>
<section class="points" aria-labelledby="ph"><h2 id="ph">いまのポイント</h2><ul>{pts}</ul></section></div>
<section id="list"><h2>{c["name"]}の記事</h2>{pk}{cards(c["arts"],False)}{MORE}</section>
<section class="more"><h2>{c["name"]}の公式情報など</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in c["links"])}</ul></section>
<section class="more"><h2>自治体を選ぶ</h2>{cityindex(CITIES,c["id"])}</section></div>''',None,max(a['date'] for a in c['arts']),bc))
# ---- テーマ
for k,(n,d) in THEMES.items():
    l=[a for a in mixed if a['theme']==k]
    if not l:continue
    cs=[c for c in CITIES if any(a['cid']==c['id'] for a in l)];bc=[('トップ','/'),(n,None)]
    P.append((f'/theme/{k}/',f'{n}の記事｜{"・".join(c["name"] for c in cs)}｜まちの今',f'{"、".join(c["name"] for c in cs)}の{n}に関する記事の一覧です。{d}',f'''<div class="w"><div class="themehead">{crumbs(bc)}<h1>{n}</h1><p>{d}</p></div>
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
# ---- 比較とランキング
total,items,avg,pos,cn=ranking.page(CITIES);bc=[('トップ','/'),('比較とランキング',None)]
RL=[('sogo','財政の総合')]+[(x[1],x[2]) for x in ranking.ITEMS]+[('taiki','待機児童の少なさ'),('jinko','人口の増え方'),('gomi','ごみの少なさ')]
P.append(('/ranking/','市と東京の区のランキング｜財政・待機児童・人口・ごみの比較｜まちの今','横浜、大阪、名古屋、札幌、福岡、川崎、佐倉と、世田谷、練馬、大田の10の自治体を、財政、待機児童、人口、ごみの量で比べたランキングです。',f'''<div class="w">{crumbs(bc)}<article class="rank"><h1>どこがうまくいっている？ 10の自治体ランキング</h1><p class="n"><time datetime="{LAST}">{jd(LAST)}</time>に確認</p>
<p class="ld">公表された数字を、同じ年度、同じ決まりでそろえて順位を付けました。財政でいちばん余裕があるのは{cn[min(avg,key=avg.get)]}、いちばん苦しいのは{cn[max(avg,key=avg.get)]}です。</p>
<section id="sogo"><h2>財政の総合ランキング</h2><p>下にある財政の6項目の順位を、7つの市で平均しました。数字が小さいほど、全体に余裕があります。</p>{total}<p class="n">2024年度の決算。6項目を同じ重さで平均した、このサイト独自の順位です。東京の区は、都が消防や水道などを受け持ち、税の分け方も違うため、市とは分けて並べています。</p></section>
<section id="matome"><h2>うまくいっている所、苦しい所</h2><dl class="gb">{"".join(f'<div><dt><a href="{u}">{cn[i]}</a></dt><dd><b>良い</b>{g}</dd><dd class="bad"><b>課題</b>{b}</dd></div>' for i,g,b,u in ranking.VOICE)}</dl></section>
<nav class="jump" aria-label="項目"><p>項目から選ぶ</p><ol>{"".join(f'<li><a href="#{i}">{h}</a></li>' for i,h in RL[1:])}</ol></nav>
<h2>財政の項目ごとの順位</h2><p>2024年度の決算です。</p>{items}
<h2>くらしの項目ごとの順位</h2>
<section id="taiki"><h3>待機児童の少なさ</h3><p>保育所などに申し込み、条件を満たしているのに入れなかった子どもの数です。2026年4月1日の時点です。希望の園に入れず待っている子の一部は、国の決まりで数に入りません。ゼロでも、だれもが希望どおりに入れたという意味ではありません。</p>{ranking.rows(ranking.TAIKI,True,"{}人",cn)}</section>
<section id="jinko"><h3>人口の増え方</h3><p>2025年1月1日から2026年1月1日までの、住民の数の増減です。増えている街は選ばれているとも言えますが、保育所や学校が足りなくなる課題も出ます。</p>{ranking.rows(ranking.POP,False,"",cn,f=lambda v:"横ばい" if v==0 else f"{v:+.2f}%")}</section>
<section id="gomi"><h3>ごみの少なさ</h3><p>2024年度に、1人が1日に出したごみの量です。お店や会社のごみも含むため、働く人や観光客が多い街は多くなります。20の政令指定都市の平均は852グラムです。</p>{ranking.rows(ranking.GOMI,True,"{}g",cn)}<p class="n">東京の区は23区をまとめて集計しているため、佐倉市は同じ形の数字を確認できていないため、入れていません。</p></section>
<section><h2>順位を見るときの注意</h2><ul><li>順位は、この10の自治体の中だけのものです。全国の順位ではありません</li><li>数字は結果を表すもので、理由までは分かりません。市長や職員の良し悪しを決めるものではありません</li><li>街の大きさ、年齢の割合、受け持つ仕事が違うため、差がそのまま実力の差とは限りません</li></ul></section>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in ranking.SRC)}</ul><p class="n">順位、平均、まとめの文は、公表された数字をもとにAIが作りました。</p></section></article></div>''',None,LAST,bc))
# ---- このサイトについて
ABOUT=[['項目','内容'],['運営','個人（SHIOKONBU）。<b>自治体の公式サイトではありません</b>'],['記事の作り方','市や区、議会、鉄道会社などが公表した情報を、AIが読んで短くまとめています。もとの情報へのリンクを必ず付けます'],['市長・区長の公約','選挙公報にある公約ごとに、公表された動きだけを書きます。良い悪いの判定はしません。動きが見つからないときは「まだ確認できない」と書きます'],['議会の扱い','決まったことを載せ、どちらが正しいかは書きません'],['選挙の扱い','特定の候補者や政党を応援する内容は書きません'],['お金','自治体や政党、お店から、掲載料は受け取っていません（2026年12月時点）'],['誤りの連絡','<a href="https://github.com/NORI-silver/local-lp/issues">GitHubの連絡ページ</a>から。公開の場なので、個人情報は書かないでください']]
P.append(('/about/','このサイトについて｜まちの今','まちの今の運営、記事の作り方、アクセス解析について。',f'''<div class="w">{crumbs([('トップ','/'),('このサイトについて',None)])}<article class="read"><h1>このサイトについて</h1><div class="body">{table(ABOUT)}<h2>アクセス解析について</h2><p>Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：記事の一覧で選んだ自治体やテーマ。選んだ内容は、この端末の中だけに残り、タブを閉じると消えます</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul></div></article></div>''',None,LAST,None))
# ---- 書き出し
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT+'/assets')
rd=lambda f:open(f'{HERE}/assets/{f}').read()
def wr(p,s):
    os.makedirs(os.path.dirname(OUT+p),exist_ok=True);open(OUT+p,'w').write(s)
css,js=rd('style.css'),rd('pick.js');ver=hashlib.md5((css+js).encode()).hexdigest()[:8]
wr('/assets/style.css',css);wr('/assets/pick.js',js);wr('/assets/ga.js',rd('ga.tpl.js').replace('__HOST__',HOST).replace('__TOOLS__','["b"]'))
for x in ('kv-1200.webp','kv-2400.webp','icon-64.png','icon-192.png'):shutil.copy(f'{HERE}/assets/{x}',OUT+'/assets/')
for x in ('favicon.ico','apple-touch-icon.png'):shutil.copy(f'{HERE}/assets/{x}',OUT)
for p,t,d,b,date,mod,bc in P:wr(p+'index.html',shell(p,t,d,b,date,ver,bc))
wr('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{HOST}{x[0]}</loc><lastmod>{x[5]}</lastmod></url>' for x in P)+'</urlset>\n')
wr('/robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: https://{HOST}/sitemap.xml\n');wr('/CNAME',HOST+'\n');wr('/.nojekyll','')
print(len(P),'ページ →',OUT)
