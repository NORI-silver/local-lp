"""まちの今（市ごとのページと、今週の佐倉）の組み立て。市のページは tools/cities.py に足す。使い方: python3 tools/build.py → /tmp/sakura-out に出力。確認後、リポジトリ直下へ上書きコピーする。
毎週すること: UPDATED を確認日に変える / N に話題を足す・直す / 確かめ直した話題の id と日付を CHECKED に書く。"""
import sys,datetime
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/sakura-out'
FIRST='2026-12-24'      # CHECKED にない話題の確認日
UPDATED='2026-12-24'    # トップに出る「最後に確かめた日」
CHECKED={}              # 例: {'nenmatsu-gomi':'2026-12-31'}
def jd(s):
    d=datetime.date.fromisoformat(s);return f"{d.year}年{d.month}月{d.day}日（{'月火水木金土日'[d.weekday()]}）"
import json,html,os,shutil,re
CSS='''*{box-sizing:border-box}html{color-scheme:only light;background:#fff}body{margin:0;color:#1d2326;background:#fff;font:400 17px/1.9 "Noto Sans JP","Hiragino Sans",system-ui,sans-serif}
:lang(en) body,body:lang(en){font-family:Inter,system-ui,sans-serif;line-height:1.7}
a{color:var(--ac)}.w{max-width:760px;margin:0 auto;padding:0 20px}header{border-bottom:1px solid #dfe4e4}header .w{display:flex;flex-wrap:wrap;gap:4px 22px;align-items:center;padding-top:12px;padding-bottom:12px}
header a{color:inherit;text-decoration:none;font-size:15px;display:inline-flex;align-items:center;min-height:44px}header .b{font-weight:700;font-size:18px;margin-right:auto}
h1{font-size:clamp(27px,6.4vw,40px);line-height:1.4;margin:36px 0 14px;text-wrap:balance;word-break:auto-phrase}h2{font-size:23px;line-height:1.5;margin:48px 0 12px;text-wrap:balance;word-break:auto-phrase}h3{font-size:18px;margin:26px 0 4px}p{margin:0 0 16px}
ul,ol{padding-left:1.4em;margin:0 0 18px}li{margin:6px 0}.t{overflow-x:auto;margin:0 0 20px}table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.7}th,td{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-bottom:1px solid #dfe4e4}th{font-weight:700}
.k{border:2px solid var(--ac);padding:18px 20px 4px;margin:24px 0}.k p:first-child{font-weight:700}.n{font-size:15px;color:#59646a}.go{display:inline-flex;align-items:center;min-height:50px;padding:0 24px;background:var(--ac);color:#fff;text-decoration:none;font-weight:700;margin:4px 0 18px}
.cards a{display:block;border-top:1px solid #dfe4e4;padding:18px 0;text-decoration:none;color:inherit}.cards a:last-child{border-bottom:1px solid #dfe4e4}.cards b{display:block;font-size:19px;line-height:1.5;color:var(--ac)}
label.c{display:grid;grid-template-columns:26px 1fr;gap:12px;padding:12px 0;border-bottom:1px solid #dfe4e4;cursor:pointer}label.c input{width:22px;height:22px;margin:5px 0 0;accent-color:var(--ac)}button,input[type=date]{font:inherit;min-height:50px;padding:0 20px;border:1px solid var(--ac);background:#fff;color:var(--ac);font-weight:700;border-radius:0}#o{white-space:pre-wrap;background:#f4f7f6;padding:18px 20px;margin:20px 0}
footer{border-top:1px solid #dfe4e4;margin-top:64px;padding:26px 0 44px;font-size:15px;color:#59646a}:focus-visible{outline:3px solid var(--ac);outline-offset:3px}'''
def site(out,host,lang,name,ac,nav,foot,pages):
    shutil.rmtree(out,ignore_errors=True);e=html.escape
    for p,t,d,body in pages:
        u=f'https://{host}{p}';h1=re.search(r'<h1>(.*?)</h1>',body)[1]
        ld={'@context':'https://schema.org','@type':'WebSite' if p=='/' else 'Article','name' if p=='/' else 'headline':name if p=='/' else re.sub('<.*?>','',h1),'url':u,'inLanguage':lang}
        if p!='/':ld|={'dateModified':CHECKED.get(p.strip('/').split('/')[-1],FIRST),'description':d}
        os.makedirs(out+p,exist_ok=True)
        open(out+p+'index.html','w').write(f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title><meta name="description" content="{e(d)}"><link rel="canonical" href="{u}">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:site_name" content="{e(name)}"><meta property="og:type" content="{'website' if p=='/' else 'article'}">
<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">
<script src="/assets/ga.js" defer></script>
<style>:root{{--ac:{ac}}}{CSS}</style><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head>
<body><header><div class="w"><a class="b" href="/">{name}</a>{''.join(f'<a href="{a}">{b}</a>' for a,b in nav)}</div></header><main class="w">{body}</main><footer><div class="w">{foot}</div></footer></body></html>''')
    open(out+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{host}{p[0]}</loc><lastmod>{UPDATED if p[0]=="/" else CHECKED.get(p[0].strip("/").split("/")[-1],FIRST)}</lastmod></url>' for p in pages)+'</urlset>\n')
    open(out+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: https://{host}/sitemap.xml\n');open(out+'/CNAME','w').write(host+'\n');open(out+'/.nojekyll','w').close()
    os.makedirs(out+'/assets');open(out+'/assets/ga.js','w').write(open(HERE+'/ga.tpl.js').read().replace('__HOST__',host).replace('__TOOLS__','["b"]'))
    open(out+'/README.md','w').write(f'# {name}\n\nhttps://{host} の公開用ファイル。`CNAME` と `.nojekyll` は消さない。\n\n事実でない説明（取材、提携、紹介、料金など）は、実際に始めるまで書かない。\n')
T=lambda rows:'<div class="t"><table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 or j==0 else "td"}>{c}</{"th" if i==0 or j==0 else "td"}>' for j,c in enumerate(r))+'</tr>' for i,r in enumerate(rows))+'</table></div>'
L=lambda xs,o='ul':f'<{o}>'+''.join(f'<li>{x}</li>' for x in xs)+f'</{o}>'
JA='<h2>アクセス解析について</h2><p>サイトをよくするために、Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、道具を使った回数、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：入力した文字や、選んだ項目の中身</li><li><b>使う目的</b>：見られたページや回数を集計し、内容を直すため</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>'
EN='<h2>Analytics and cookies</h2><p>We use Google Analytics (Google LLC, USA) to see which pages help readers.</p><ul><li><b>Sent</b>: page address, previous page, how often a tool is used, browser and device type, IP address, and an ID stored in a cookie</li><li><b>Not sent</b>: your ticks and the dates you enter</li><li><b>EU, EEA, UK and Switzerland</b>: analytics cookies are turned off by default</li><li><b>Opt out</b>: use the <a href="https://tools.google.com/dlpage/gaoptout">Google opt-out add-on</a> or block cookies in your browser</li></ul>'
CSS=CSS+'''
header .b{font-size:20px}.d{color:#59646a;margin-bottom:22px}.old{border:2px solid #b3261e;padding:12px 16px;margin:0 0 20px}
fieldset{border:0;padding:0;margin:0 0 10px}legend{font-weight:700;padding:0;margin-bottom:8px}.ch{display:flex;flex-wrap:wrap;gap:8px}.ch label{cursor:pointer}.ch input{position:absolute;opacity:0}.ch span{display:inline-flex;align-items:center;min-height:44px;padding:0 15px;border:1px solid #9fb0bd;font-size:15px}.ch input:checked+span{background:var(--ac);color:#fff;border-color:var(--ac);font-weight:700}.ch input:focus-visible+span{outline:3px solid var(--ac);outline-offset:2px}
.it{display:grid;grid-template-columns:6.4em minmax(0,1fr);gap:4px 18px;padding:20px 0;border-top:1px solid #dfe4e4;text-decoration:none;color:inherit}.it:last-child{border-bottom:1px solid #dfe4e4}.it .w1{font-size:15px;font-weight:700;color:var(--ac);line-height:1.6;padding-top:3px}.it b{font-size:20px;line-height:1.5;display:block;text-wrap:balance;word-break:auto-phrase}.it p{margin:4px 0 0;font-size:16px;line-height:1.75}.it:hover b{text-decoration:underline}
table.num td{font-variant-numeric:tabular-nums}.ks{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0 24px;margin:8px 0 22px}.ks div{border-top:2px solid var(--ac);padding:12px 0 16px}.ks b{display:block;white-space:nowrap;font-size:23px;line-height:1.35}.ks span{font-size:15px;line-height:1.6;color:#59646a;display:block}
.bs{margin:14px 0 8px}.bs div{display:grid;grid-template-columns:5.2em minmax(0,1fr) 5.4em;gap:10px;align-items:center;padding:5px 0;font-size:16px}.bs i{display:block;height:14px;background:#b8c4cf}.bs .me i{background:var(--ac)}.bs .me{font-weight:700}.bs b{font-weight:inherit;text-align:right;font-variant-numeric:tabular-nums}
.pl{border-top:1px solid #dfe4e4;padding:16px 0}.pl:last-of-type{border-bottom:1px solid #dfe4e4}.pl b{display:block;font-size:18px;line-height:1.55}.pl p{margin:4px 0 0;font-size:16px;line-height:1.75}.st{display:inline-block;font-size:14px;font-weight:700;border:1px solid #7d8a93;padding:1px 9px;margin-bottom:6px;color:#48535a}.st.a{background:var(--ac);border-color:var(--ac);color:#fff}.st.b{border-color:var(--ac);color:var(--ac)}
@media(max-width:520px){.it{grid-template-columns:minmax(0,1fr)}}[hidden]{display:none!important}.when{font-weight:700;color:var(--ac);margin:-4px 0 18px}'''
U='https://www.city.sakura.lg.jp/'
TG=[('shizu','志津のほうに住んでいる'),('baby','小さな子がいる'),('flood','豪雨・台風の被害を受けた'),('shop','お店や会社をしている'),('job','仕事を探している'),('kokuho','国民健康保険に入っている'),('keisei','京成線に乗る'),('dog','犬と暮らしている')]
# id, 終わる日(この日まで表示), いつ, 見出し, 一言, 対象タグ(空=全員), 本文, 出典[(名前,URL)]
N=[
('nishishizu-center','2027-01-31','12月27日が最後','西志津の市民サービスセンターが廃止に','土曜の窓口がなくなり、日曜は月2回の市役所だけになります。',['shizu'],
 '<p>西志津市民サービスセンターは、12月末で廃止されます。月曜と祝日、12月28日から1月4日は休みなので、<b>開くのは12月27日（日）が最後</b>とみられます。休止していた佐倉市民サービスセンター（宮前）も、同じく廃止です。</p><h2>これからはどうする</h2><ul><li><b>コンビニで取る</b>：マイナンバーカードがあれば、住民票などをコンビニで取れます。市の案内では、窓口より1通150円安くなっています</li><li><b>日曜に市役所へ行く</b>：第2・第4日曜の9時〜12時に、市民課だけ開いています</li><li><b>平日に出張所へ行く</b>：志津、ユーカリが丘などの出張所は9時〜16時30分です</li></ul><p>コンビニでの交付は、12月29日〜1月3日は休みです。</p>',
 [('西志津市民サービスセンター',U+'soshiki/shiminka/sonota/3039.html'),('日曜開庁の案内',U+'soshiki/shiminka/gyomu_syokai/2339.html'),('コンビニ交付の休止',U+'soshiki/shiminka/oshirase/21196.html')]),
('nenmatsu-gomi','2027-01-04','12月30日（水）','年内最後の「もやせるごみ」は30日','29日と31日、元日は収集がありません。',[],
 '<p>12月28日（月）までは、いつもどおりです。30日（水）は、もやせるごみだけの臨時収集があります。</p>'+T([['日にち','収集'],['12月28日（月）','もやせるごみ'],['12月29日（火）','休み'],['12月30日（水）','もやせるごみ（臨時）'],['12月31日〜1月3日','休み'],['1月4日（月）','もやせるごみ。通常どおり再開']])+'<p>朝8時30分までに出してください。資源物など、もやせるごみ以外の日程は市のページに載っていません。廃棄物対策課（043-484-6149）で確かめてください。</p><p>酒々井リサイクル文化センターへの持ち込みは、12月29日（8時30分〜11時30分、13時〜16時30分）が年内最後です。</p>',
 [('年末年始のごみ収集',U+'soshiki/haikibutsutaisakuka/oshirase/16707.html')]),
('nenmatsu-kyubyo','2027-01-03','12月29日〜1月3日','年末年始に具合が悪くなったときの電話番号','大人の内科は夜、子どもは昼と夜に診ています。',[],
 T([['困ったとき','電話','受付'],['大人の内科（夜）','043-239-2020','19時〜21時45分'],['子どもの内科','043-485-3355','9時〜16時45分と、19時〜22時45分'],['今日の当番医を知りたい','043-484-2516','8時30分〜22時（自動音声）']])+'<p>場所は、どちらの診療所も江原台の健康管理センターの中です。行く前に電話をしてください。</p><p><b>意識がない、息が苦しい、急な激しい頭痛や胸の痛み</b>などは、迷わず119番へ電話してください。</p><p>東邦大学医療センター佐倉病院と聖隷佐倉市民病院の外来は、12月29日〜1月3日が休みです。いつもの薬は、28日までに確かめておくと安心です。</p>',
 [('こうほう佐倉（休日の急病）','https://www.city.sakura.lg.jp/material/files/group/1/20261001.pdf'),('印旛市郡医師会','https://www.inba-med.or.jp/clinic/shne.html')]),
('nenmatsu-shiyakusho','2027-01-03','12月29日〜1月3日','市役所の窓口は1月4日まで休み明けを待つことに','急ぐ証明書は、27日の日曜に市民課で。',[],
 '<p>市役所と出張所は、12月29日（火）から1月3日（日）まで休みです。12月27日（日）は、9時〜12時に市民課だけ開きます。</p><p>この間は、コンビニでの証明書の交付も止まります。出生や死亡などの届け出は、休みの間も市役所1号館の守衛室で受け付けています。</p>',
 [('窓口の受付時間',U+'soshiki/shisankeieika/3/1889.html'),('コンビニ交付の休止',U+'soshiki/shiminka/oshirase/21196.html')]),
('nurse-boshu','2027-01-04','1月4日必着','市が看護師・保健師・助産師を募集','赤ちゃんのいる家を訪ねる仕事。時給1,590円。',['job'],
 '<p>週3日、1日4時間ほどの仕事です。普通免許も必要です。書類は1月4日に必ず着くように出します。年末の郵便は遅れやすいので、早めに送ってください。</p>',
 [('募集の案内',U+'saiyou/hizyoukin/19195.html'),('市のほかの募集',U+'saiyou/index.html')]),
('seijinshiki','2027-01-10','1月10日（日）','成人式は日曜に変更、地区で時間が違います','会場は佐倉ハーモニーホール。',[],
 T([['地区','時間'],['臼井・千代田','10時〜10時35分'],['志津','11時30分〜12時5分'],['佐倉・根郷・和田・弥富','13時30分〜14時5分']])+'<p>今回から、祝日の月曜ではなく日曜の開催になりました。遠くから帰る人に配慮したためです。届いた案内状を持って行きます。</p>',
 [('令和9年佐倉市成人式',U+'soshiki/kodomoseisakuka/275/3830.html')]),
('inbanuma-mizukusa','2027-01-15','1月15日まで申し込み','印旛沼の水草を抜く会、参加者を募集','1月23日（土）9時から、無料、先着50人。',[],
 '<p>場所は小竹です。印旛沼で増えて困っている外来の水草を、手で抜きます。寒い水辺での作業なので、服装と持ち物はチラシで確かめてください。</p>',
 [('市のチラシ（PDF）',U+'material/files/group/34/nagaetirasipdf.pdf')]),
('akachan-ouenbin','2027-02-15','2月15日まで','赤ちゃん1人に2万円分の電子ギフト','過ぎると受け取れません。案内の封筒を確認してください。',['baby'],
 '<p>2023年4月2日〜2026年11月1日に生まれ、11月1日に佐倉市に住民登録がある子が対象です。ベビー用品などの購入に使えます。</p><h2>受け取り方</h2><ol><li>市から簡易書留で届く案内を探す</li><li>スマホなどで申請し、電子ギフトに引き換える</li></ol><p>届いていない、なくしたというときは、こども政策課（043-484-6139）へ。</p>',
 [('佐倉市赤ちゃん応援便',U+'kids/topics/welovebaby.html')]),
('jigyosha-5man','2027-03-01','3月1日まで','豪雨と台風で被害を受けた事業者に5万円','床上浸水などで、被害額が5万円以上なら対象。',['flood','shop'],
 '<p>8月の豪雨か9月の台風25号で、市内の店舗や事務所が床上浸水か、それに近い被害を受けた中小企業や個人事業主が対象です。医療機関やNPOなども含みます。</p><p><b>対象にならない例</b>：農業者、床下浸水だけの被害、休業による売り上げの減少。</p><h2>必要なもの</h2><ul><li>申請書</li><li>罹災証明書の写しなど、被害が分かる書類</li><li>確定申告書の写しなど、事業者だと分かる書類</li><li>振込先が分かるもの</li></ul><p>商工振興課（043-484-6145）へ、持参か郵送で出します。</p>',
 [('被災事業者緊急支援金',U+'soshiki/shokoshinko/oshirase_shoko/23102.html')]),
('jutaku-shuri','2027-02-28','工事を頼む前に相談','豪雨などで壊れた家の修理に、最大75万7,000円','屋根、台所、トイレなど、暮らしに欠かせない部分が対象。',['flood'],
 '<p>罹災証明書で「準半壊」以上と認められ、自分の力では直せない世帯が対象です。借りている家は、原則として対象外です。</p>'+T([['被害の程度','上限'],['大規模半壊・中規模半壊・半壊','75万7,000円'],['準半壊','36万7,000円']])+'<p>修理を終える期限は延長されています。日付は変わることがあるので、<b>工事を頼む前に</b>都市計画課（043-484-6163）で確かめてください。</p>',
 [('住宅の応急修理',U+'soshiki/toshikeikakuka/56/22257.html')]),
('kakutei-shinkoku','2027-03-15','2月16日〜3月15日','確定申告の相談は中央公民館で、予約が必要','市役所では相談できません。',[],
 '<p>市の相談会場は中央公民館です。インターネットで予約し、予約完了のメールを持って行きます。申告書を出すだけなら、中央公民館では2月16日〜3月12日の9時30分〜15時30分（12時〜13時を除く）に受け付けます。土・日・月・祝日は休みです。</p><p>市民サービスセンターは廃止されるため、去年までのように書類を出すことはできません。</p>',
 [('申告の案内',U+'soshiki/shiminzeika/oshirase/12384.html')]),
('ningen-dock','2027-03-31','3月31日まで','国保の人間ドックに最大1万5,000円の補助','受ける前に申請が必要です。',['kokuho'],
 '<p>佐倉市の国民健康保険に入っている20歳以上で、保険税の滞納がない人が対象です。費用の半分を、上限まで補助します。</p>'+T([['種類','上限'],['人間ドック','1万5,000円'],['脳ドック','1万円']])+'<p>今年度に市の特定健診を受けた人は、人間ドックの補助を受けられません。脳ドックには別の条件があります。申請書は3月31日必着です。保険年金課 043-484-1783</p>',
 [('人間ドック助成',U+'soshiki/hokennenkinka/299/4017.html')]),
('keisei-unchin','2028-02-29','2028年3月の予定','京成線の運賃が平均14.1%上がる見込み','まだ申請の段階。初乗りは切符で150円から170円に。',['keisei'],
 '<p>京成電鉄が11月6日、国に認可を申請しました。認められれば、消費税によるものを除き32年ぶりの値上げです。京成本線の初乗りは、切符で150円から170円になります。定期券の額は、下の発表資料で確かめてください。</p><p>まだ申請の段階で、決まったわけではありません。</p>',
 [('京成電鉄の発表（PDF）','https://www.keisei.co.jp/cms/files/keisei/MASTER/0110/Npoajb6M.pdf')]),
('furusato-hiroba','2029-03-31','2029年4月の予定','ふるさと広場にドッグランの計画、2029年4月開園予定','それまでチューリップフェスタなどは休みです。',['dog'],
 '<p>風車のある佐倉ふるさと広場を、いまの約1.4ヘクタールから約10ヘクタールに広げる計画です。完成予定図には、芝生広場、遊具、バーベキュー場とともに、ドッグランが入っていると報じられています。使える犬の大きさなどの決まりは、確認できていません。</p><p>工事のため、チューリップフェスタなどの催しは2026年度からしばらく休みです。</p>',
 [('市の事業概要（PDF）',U+'material/files/group/44/03_jigyougaiyou_furusatohiroba.pdf'),('フェスタの休止',U+'soshiki/sakuranomiryoku/event_kanko/2990.html'),('Beloud（完成予定図の記事）','https://www.beloud.com/news/151342581')]),
('gikai-2026-11','2027-02-28','12月14日に採決','市議会の11月定例会、24の議案がすべて可決','意見が分かれたのは7つでした。',[],
 '<p>市長が出した24の議案は、すべて認められました。このうち、反対があったのは次の7つです。下水道の条例の改正や、職員の給与の条例の改正など、残りは全員賛成でした。</p>'+T([['議案','賛成','反対'],['一般会計の補正予算（第2号）','20','7'],['議員報酬などの条例の改正','20','7'],['市長など特別職の給与の条例の改正','20','7'],['国民健康保険の補正予算','21','6'],['後期高齢者医療の補正予算','21','6'],['市の財産の貸し付け','22','5'],['市の財産の取得（第13号）','25','2']])+'<p>11月24日には、豪雨と台風で被害を受けた事業者を支援する補正予算が、先に全員賛成で決まっています。</p><p class="n">議決の一覧だけを確かめています。それぞれの議案の中身と、賛成・反対の理由は、まだ確認していません。</p>',
 [('佐倉市議会（議決結果）','https://sakurashigikai.gijiroku.com/g07_giketsu.asp?Sflg=2')]),
]
N=[list(n) for n in N]
for n in N:
    if n[0]=='nenmatsu-shiyakusho':n[3]='市役所は1月3日まで休み、窓口は4日から'
N.sort(key=lambda n:'2026-12-27' if n[0]=='nishishizu-center' else '2026-12-30' if n[0]=='nenmatsu-gomi' else n[1])
CK=UPDATED
GA_NOTE='<h2>アクセス解析について</h2><p>Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：「自分に関係するもの」で選んだ中身。選んだ内容は、この端末だけに残ります</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>'
li=''.join(f'<a class="it" href="/n/{i}/" data-u="{u}" data-t="{" ".join(t)}"><span class="w1">{w}</span><div><b>{h}</b><p>{s}</p></div></a>' for i,u,w,h,s,t,b,o in N)
home=f'''<h1>今週の佐倉</h1><p class="d">佐倉市で暮らす人に関わることを、締め切りの近い順に。<br>最後に確かめた日：{jd(UPDATED)}</p><p class="old" id="old" hidden>最後の確認から2週間以上たっています。必ずリンク先で最新の情報を確かめてください。</p>
<fieldset><legend>自分に関係するものを先に見る</legend><div class="ch">{''.join(f'<label><input type="checkbox" value="{k}"><span>{v}</span></label>' for k,v in TG)}</div></fieldset>
<section id="me" hidden><h2>あなたに関係がありそうなこと</h2><div id="ml"></div></section><h2 id="ah">すべての人に知ってほしいこと、これからのこと</h2><div id="al">{li}</div>
<script>{{const $=i=>document.getElementById(i),now=new Date(Date.now()+324e5).toISOString().slice(0,10),I=[...document.querySelectorAll('.it')],C=[...document.querySelectorAll('.ch input')];I.forEach(x=>{{if(x.dataset.u<now)x.remove()}});const L=I.filter(x=>x.dataset.u>=now);$('old').hidden=(new Date(now)-new Date('{CK}'))/864e5<14;let v=[];try{{v=JSON.parse(localStorage.getItem('sakura')||'[]')}}catch{{}}
const go=()=>{{const s=C.filter(c=>c.checked).map(c=>c.value);try{{localStorage.setItem('sakura',JSON.stringify(s))}}catch{{}}let n=0;L.forEach(x=>{{const m=x.dataset.t.split(' ').some(t=>s.includes(t));(m?$('ml'):$('al')).append(x);n+=m}});$('me').hidden=!n;$('ah').textContent=n?'そのほか':'すべての人に知ってほしいこと、これからのこと'}};C.forEach(c=>{{c.checked=v.includes(c.value);c.onchange=go}});go()}}</script>'''
from cities import city,INDEX
P=[('/','まちの今｜市のお金、市長の公約、議会をわかりやすく','人口の多い市から順に、財政、市長の公約の進み具合、市議会、課題、ほかの市との比較を公式情報でまとめています。',INDEX),('/sakura/','今週の佐倉｜佐倉市の締め切り・手続き・市議会を短く','千葉県佐倉市で暮らす人のための地域ニュース。給付金の締め切り、ごみ収集、休日の病院、市議会の結果を、関係のある人がすぐ見つけられるようにまとめています。',home)]
for i,u,w,h,s,t,b,o in N:
    P.append((f'/n/{i}/',h+'｜今週の佐倉',s.rstrip('。')+f'。{w}。佐倉市の公式情報をもとに、することを短くまとめました。',f'<h1>{h}</h1><p class="when">{w}</p><p class="old" id="old" hidden>この話題は終わっています。最新の情報は、下のリンク先で確かめてください。</p>{b}<h2>もとの情報</h2><ul>'+''.join(f'<li><a href="{x}">{y}</a></li>' for y,x in o)+f'</ul><p class="n">確認日：{jd(CHECKED.get(i,FIRST))}。変わることがあるので、手続きの前にリンク先を確かめてください。</p><p><a class="go" href="/sakura/">ほかの話題を見る</a></p><script>document.getElementById("old").hidden=new Date(Date.now()+324e5).toISOString().slice(0,10)<="{u}"</script>'))
P+=city()
P.append(('/about/','このサイトについて｜まちの今','まちの今の運営、記事の作り方、アクセス解析について。','<h1>このサイトについて</h1>'+T([['項目','内容'],['運営','個人（SHIOKONBU）。<b>市の公式サイトではありません</b>'],['記事の作り方','市や議会、鉄道会社などが公表した情報を、AIが読んで短くまとめています。もとの情報へのリンクを必ず付けます'],['市長の公約','選挙公報にある公約ごとに、公表された動きだけを書きます。良い悪いの判定はしません。動きが見つからないときは「まだ確認できない」と書きます'],['市議会の扱い','決まったことを載せ、どちらが正しいかは書きません'],['選挙の扱い','特定の候補者や政党を応援する内容は書きません'],['お金','市や政党、お店から、掲載料は受け取っていません（2026年12月時点）'],['誤りの連絡','<a href="https://github.com/NORI-silver/local-lp/issues">GitHubの連絡ページ</a>から。公開の場なので、個人情報は書かないでください']])+GA_NOTE))
site(OUT,'local.shiokonbu.com','ja','まちの今','#1d4e89',[('/','市を選ぶ'),('/about/','このサイトについて')],'<p>市の公式サイトではありません。公表された情報を短くまとめています。申し込みや受診の前に、リンク先で確かめてください。</p><p><a href="/about/">このサイトについて・アクセス解析</a></p>',P)
print(len(P),'ページ')
