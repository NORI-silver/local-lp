"""国の人口予測の答え合わせのページ（/yosoku/）。数字は tools/data/yosoku.json（tools/yosoku_data.py で作る）。まちごとの答え合わせは tools/assets/yosoku.js。
新しい国勢調査か推計が出たら、データを作り直し、本文の説明も読み直す。"""
import json,os,statistics
import ranking
from layout import table,bars,crumbs,with_toc,jd,img
CHECKED='2026-12-26';HERE=os.path.dirname(os.path.abspath(__file__))
RAW={r[0]:r for r in json.load(open(HERE+'/data/yosoku.json'))}
INFO={int(t['code'][:5]):t for t in ranking.T}
# 推計ごと: 公表した年, 何年先を当てたか, もとにした人口の列, 2025年の予測の列, 5年前の人口の列
ED=[(2023,5,4,9),(2018,10,3,8),(2013,15,2,7),(2008,20,1,6)]
ACT=5
BAND=[('10万人以上',1e5,1e9),('3万〜10万人',3e4,1e5),('1万〜3万人',1e4,3e4),('1万人未満',0,1e4)]
FULL=[r for r in RAW.values() if None not in r]  # 4回の予測が全部そろうまち
def err(r,e):return r[e[3]]/r[ACT]-1          # プラスは、予測の方が多かった
def med(l):return statistics.median(l)*100
def within(l,x):return sum(a<=x for a in l)/len(l)*100
def p80(l):return sorted(l)[int(.8*len(l))]*100  # 10のまちのうち8つが、この幅に収まる
def band(p):return next(i for i,b in enumerate(BAND) if b[1]<=p<b[2])
W={e[1]:[p80([abs(err(r,e)) for r in FULL if band(r[e[2]])==i]) for i in range(4)] for e in ED}
nm=lambda r:INFO[r[0]]['name']
pf=lambda r:ranking.PREF[INFO[r[0]]['pref']-1]
def pct(x,s=True):return f'{"+" if s and x>0 else "−" if x<0 else ""}{abs(x)*100:.1f}%'
def horizon():
    o=[['予測が出た年','何年先か','ずれの真ん中','ずれが5%以内のまち','「人口は変わらない」と考えたときのずれ']]
    for e in ED:
        a=[abs(err(r,e)) for r in FULL];n=[abs(r[e[2]]/r[ACT]-1) for r in FULL]
        o.append([f'{e[0]}年',f'約{e[1]}年',f'{med(a):.1f}%',f'{within(a,.05):.0f}%',f'{med(n):.1f}%'])
    return table(o,'num')
def bysize():return table([['予測したときの人口']+[f'約{e[1]}年先' for e in ED]]+[[b[0]]+[f'{med([abs(err(r,e)) for r in FULL if band(r[e[2]])==i]):.1f}%' for e in ED] for i,b in enumerate(BAND)],'num')
def spread():return table([['いまの人口','2030年','2035年','2040年']]+[[b[0]]+[f'±{W[h][i]:.0f}%' for h in (10,15,20)] for i,b in enumerate(BAND)],'num')
def worst(e,over,n=6):
    l=sorted((r for r in FULL if r[e[2]]>=1e5),key=lambda r:err(r,e),reverse=over)[:n]
    return table([['まち','予測','実際','予測と実際の差']]+[[f'{nm(r)}（{pf(r)}）',f'{r[e[3]]:,}人',f'{r[ACT]:,}人',pct(err(r,e))] for r in l],'num')
def ours():
    l=sorted((r for r in FULL if ranking.own(INFO[r[0]])),key=lambda r:-r[ACT])
    return table([['まち','2025年の実際']+[f'{e[0]}年の予測' for e in ED[::-1]]]+[[f'<a href="/{ranking.CITY[nm(r)]}/">{nm(r)}</a>',f'{r[ACT]:,}人']+[pct(err(r,e)) for e in ED[::-1]] for r in l],'num')
def client():
    return json.dumps(dict(pref=ranking.PREF,w=[[round(W[h][i],1) for h in (10,15,20)] for i in range(4)],band=[b[1] for b in BAND],size=[b[0] for b in BAND],
      rows=[[INFO[c]['pref'],INFO[c]['name'],*r[4:]] for c,r in RAW.items()]),ensure_ascii=False,separators=(',',':'))
def facts():
    """本文で使う数。文章に直に書いた数が古くなっていないかも、ここで確かめる"""
    e8=ED[3];tot=lambda p,e:sum(r[e[3]] for r in FULL if p(r[0]))/sum(r[ACT] for r in FULL if p(r[0]))-1
    w23=lambda c:13100<c<13124
    return dict(n=len(FULL),over=sum(all(err(r,e)>0 for e in ED) for r in FULL),under=sum(all(err(r,e)<0 for e in ED) for r in FULL),
      w23=pct(tot(w23,e8)),oth=pct(tot(lambda c:c//1000 not in (11,12,13,14),e8)),small=sum(err(r,e8)>0 for r in FULL if r[1]<3e4)/sum(r[1]<3e4 for r in FULL)*100,
      up=sum(r[6]>r[1] for r in FULL),upok=sum(r[6]>r[1] and r[ACT]>r[1] for r in FULL),upmiss=sum(r[6]<=r[1] and r[ACT]>r[1] for r in FULL),dn=sum(r[6]<=r[1] for r in FULL))
SRC=[('日本の地域別将来推計人口 2023年推計（国立社会保障・人口問題研究所）','https://www.ipss.go.jp/pp-shicyoson/j/shicyoson23/t-page.asp'),
('同 2018年推計','https://www.ipss.go.jp/pp-shicyoson/j/shicyoson18/t-page.asp'),('同 2013年推計','https://www.ipss.go.jp/pp-shicyoson/j/shicyoson13/t-page.asp'),
('日本の市区町村別将来推計人口 2008年推計（同）','https://www.ipss.go.jp/pp-shicyoson/j/shicyoson08/t-page.asp'),
('2025年国勢調査 人口等基本集計（総務省統計局、e-Stat）','https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&lid=000001491012'),
('2020年国勢調査と比較した2018年推計の残差の傾向（社人研の研究者による報告、2022年）','https://ipss.repo.nii.ac.jp/record/508/files/Daikokusai2022_Koike_Suga_Kamata.pdf'),
('日本の将来推計人口 2023年推計の報告書（出生数の前回との比較）','https://www.ipss.go.jp/pp-zenkoku/j/zenkoku2023/pp_zenkoku2023.asp'),
('日本の将来推計人口 2017年推計の概要','https://www.ipss.go.jp/pp-zenkoku/j/zenkoku2017/pp29_gaiyou.pdf'),('同 2006年推計（厚生労働省の会議資料）','https://www.mhlw.go.jp/shingi/2007/01/dl/s0119-6d.pdf'),
('同 2002年推計と1997年推計の比較（厚生労働省の会議資料）','https://www.mhlw.go.jp/shingi/2002/01/s0130-6a.html'),
('2025年の実績と2023年推計の比較（厚生労働省の会議資料）','https://www.mhlw.go.jp/content/12602000/001770216.pdf'),
('2025年 人口動態統計の確定数（厚生労働省）','https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei25/dl/05_gaikyouR07.pdf'),
('公共事業の需要予測等に関する調査の結果（総務省、2008年）','https://www.soumu.go.jp/main_sosiki/hyouka/hyouka_kansi_n/ketsuka_nendo/pdf/000254181.pdf'),
('2025年度 高速鉄道事業会計の決算資料（福岡市）','https://www.city.fukuoka.lg.jp/gikaizimukyoku/giji/shisei/documents/260928_R7_ko-tsu-kessannsetumeishiryo.pdf'),
('横浜市の長期財政推計 2020年9月','https://www.city.yokohama.lg.jp/city-info/zaisei/jokyo/zaisejokyo/tyoukisuikei.files/tyoukisuikei.pdf'),
('同 2022年8月','https://www.city.yokohama.lg.jp/city-info/zaisei/jokyo/zaisejokyo/tyoukisuikei.files/tyoukisuikei4-2.pdf'),('同 2025年12月','https://www.city.yokohama.lg.jp/city-info/zaisei/jokyo/zaisejokyo/tyoukisuikei.files/tyoukisuikei7.pdf'),
('How (In)accurate Are Demand Forecasts in Public Works Projects?（Flyvbjergほか、2005年）','https://arxiv.org/abs/1303.6654'),
('Improving the Accuracy of Geopolitical Risk Assessments（予測の大会の研究のまとめ）','https://scholar.harvard.edu/sites/scholar.harvard.edu/files/rzeckhauser/files/improving_the_accuracy_of_geopolitical_risk_assessments.pdf')]
TITLE='未来予測は当たる？ 国の人口予測を全国のまちで答え合わせ'
DESC='国の研究所が2008年から4回出した「2025年の人口」の予測を、実際の国勢調査と全国の市区町村で比べました。何年先まで当たるのか、どんなまちで外れたのか、これからの予測をどう読めばよいかをまとめています。'
def page():
    F=facts();e8=ED[3]
    # 文章に書いた数が、データとずれたら止める
    h={e[1]:med([abs(err(r,e)) for r in FULL]) for e in ED};assert [round(h[k],1) for k in (5,10,15,20)]==[1.3,2.5,4.1,5.9],h
    q=lambda c,e:RAW[c][e[3]]
    toc,body=with_toc(f"""<h2>国の人口予測は、どれくらい当たった？</h2>
<p>近い未来はよく当たり、遠くなるほど外れていました。5年先のずれは、真ん中のまちで1.3%です。20年先では5.9%に広がりました。</p>
<p>予測を出したのは、国の研究所（国立社会保障・人口問題研究所）です。およそ5年ごとに、市区町村ごとの将来の人口を出しています。2008年、2013年、2018年、2023年の4回とも「2025年の人口」を予測しているので、2025年10月の国勢調査と比べました。</p>
{horizon()}
<p>「ずれの真ん中」は、全国の{F["n"]:,}のまちを、ずれの小さい順に並べたときの中央の値です。「何年先か」は、予測のもとになった国勢調査から数えています。</p>
<p>いちばん右は、予測をせずに「人口はこのまま変わらない」と考えた場合です。どの年の予測も、これよりずっと実際に近い結果でした。外れることはあっても、役に立つ予測だったと言えます。</p>
<h2>記事のある10のまちは？</h2>
<p>横浜市と練馬区は、17年前の予測でも1%ほどしかずれていません。大阪市、大田区、福岡市、川崎市は、2008年の予測より1割以上多くなりました。</p>
{ours()}
<p>マイナスは「予測が実際より少なかった」、プラスは「予測が実際より多かった」という意味です。佐倉市は、2008年の予測では減りすぎ、2018年の予測では減らなさすぎでした。</p>
<h2>どんなまちで外れた？</h2>
<h3>小さなまちほど、外れやすい</h3>
<p>人口が少ないと、工場が1つできる、数十人が引っ越すといったことで、割合が大きく動きます。</p>
{bysize()}
<p>人口3万人未満のまちでは、2008年の予測の約{F["small"]:.0f}%が「実際より多め」でした。つまり、思ったより早く人が減ったまちが多かったことになります。</p>
<h3>東京の中心と、新しい鉄道の沿線は、予測より大きく増えた</h3>
<p>2008年の予測を合計すると、東京23区は実際より{F["w23"][1:]}少なく、首都圏の1都3県を除く地域は{F["oth"][1:]}少ないだけでした。もとの人口が10万人以上のまちで、予測より増えたのは次のところです。</p>
{worst(e8,False)}
<p>流山市、三郷市、つくば市、台東区には、2005年8月に開業したつくばエクスプレスの駅があります。予測のもとになった2000年から2005年には、その効果がまだほとんど表れていませんでした。</p>
<h3>予測より減ったまちもある</h3>
{worst(e8,True)}
<h3>増えるか減るかは、だいたい当たった</h3>
<p>2008年の予測で「2005年より減る」とされた{F["dn"]:,}のまちのうち、実際に減ったのは{F["dn"]-F["upmiss"]:,}です。「増える」とされた{F["up"]}のまちでは、{F["upok"]}で実際に増えました。</p>
<h2>どうして外れる？</h2>
<ul><li><b>引っ越しは読みにくい</b>：予測は、直前の数年の引っ越しの流れが続く、または弱まると考えて計算します。2008年と2013年の予測は「都会への集中は弱まる」と置きましたが、東京23区ではそうなりませんでした</li>
<li><b>外国人が予想より増えた</b>：2018年の予測を2020年の結果と比べた研究所の報告でも、外国人の割合が高い都道府県ほど、予測が実際より少なくなる傾向がありました</li>
<li><b>災害は予測に入らない</b>：石川県珠洲市は、2024年1月の能登半島地震の前に出た2023年の予測が{q(17205,ED[0]):,}人、実際は{RAW[17205][ACT]:,}人でした</li>
<li><b>直前の大きな変化を延ばすと、逆に外れることもある</b>：熊本県球磨村は、2020年7月の豪雨の後に人口が急に減りました。2023年の予測は{q(43513,ED[0]):,}人でしたが、実際は{RAW[43513][ACT]:,}人で、予測ほどは減りませんでした</li></ul>
<h2>国全体の人口は当たった？</h2>
<p>合計はよく当たり、中身は外れていました。2025年の実際の人口は、1億2,297万人です。</p>
{table([['予測が出た年','2025年の予測','実際との差'],*[[f'{y}年',f'1億{v-10000:,}万人',pct(v/12297.3-1)] for y,v in ((1997,12091),(2002,12114),(2006,11927),(2017,12254),(2023,12326))]],'num')}
<p>28年前の予測でも差は2%以内で、いちばん外れた2006年の予測でも3%でした（2012年の予測は、もとの表を確かめられなかったため入れていません）。ところが、生まれる子どもの数は、続けて多めに見込まれてきました。</p>
{bars([('2002年の予測',86.3),('2017年の予測',82.5),('2023年の予測',74.9),('実際',67.1)],'実際','万人')}
<p>2025年に生まれた日本人の子どもは67万1,270人で、2年前に出た予測より約1割少なくなりました（2002年の予測は、集計の範囲が少し違う可能性があります）。</p>
<p>2023年の予測では、日本人は約76万人多く、外国人は約47万人少なく見込まれていました。逆向きのずれが打ち消し合い、合計が近くなったのです。合計が当たっていても、学校や保育の計画では、子どもの数を別に確かめる必要があります。</p>
<h2>地下鉄や税金の予測は当たった？</h2>
<h3>地下鉄：開業してすぐは、半分ほどの路線もあった</h3>
<p>総務省が2008年に、全国の公共事業の予測と実績を調べました。地下鉄の5路線は、どれも予測に届いていませんでした。</p>
{table([['路線','予測（1日）','2006年度の実績','予測に対する割合'],['福岡市 七隈線','110,957人','51,909人','46.8%'],['名古屋市 名城線','144,138人','69,000人','47.9%'],['札幌市 東西線','80,356人','42,323人','52.7%'],['東京都 大江戸線','820,000人','720,000人','87.8%'],['京都市 東西線','138,000人','128,000人','92.8%']],'num')}
<p>予測の対象の年度と、実績の年度が違う路線があります。名城線と札幌の東西線は、延ばした区間の調査です。</p>
<p>七隈線は、その後大きく変わりました。2023年3月に博多駅まで延び、2025年度は1日156,396人です。1994年度に立てた最初の予測は、2006年度に149,806人でした。約20年遅れで届いたことになりますが、最初の予測とは路線の長さが違います。</p>
<h3>横浜市の市税：予測より多く入った</h3>
{table([['いつの予測か','2025年度の市税'],['2020年9月の予測','8,138億円'],['2022年8月の予測','8,728億円'],['2025年12月の見込み','9,429億円']],'num')}
<p>5年で約1,300億円、見通しが上がりました。2020年は新型コロナで税収が落ちると見られていた時期です。2022年の予測は、物価や賃金の上がり方を計算に入れていませんでした。横浜市は2025年の版から、それを入れています。</p>
<p>市税が増えても、余裕ができたとは限りません。物価や賃金が上がると、市が払うお金も増えるためです。</p>
<h2>世界の研究では、何がわかっている？</h2>
<ul><li><b>鉄道の利用者は、多めに見込まれやすい</b>：14か国の210の事業を調べた2005年の研究では、鉄道の10件のうち9件で、予測が実際より多くなっていました。平均すると、予測は実際の約2倍です。道路は半分の事業で、20%を超えるずれがありました</li>
<li><b>30年たっても、うまくなっていなかった</b>：同じ研究は、予測の精度が良くなっていないとし、事業を通したい側の都合が数字に入ることも原因に挙げています</li>
<li><b>人の予測は、鍛えると良くなる</b>：国際情勢などを数千人が予測したアメリカの大会では、練習した人たちのチームが、1人で予測した人より正確でした。多くの人の予測をまとめる方法も効果がありました</li></ul>
<h2>これからの予測は、どう読めばいい？</h2>
<p>1つの数字ではなく、幅で読むのが安全です。過去と同じくらい外れるとしたら、いま出ている2023年の予測の幅は、次のようになります。</p>
{spread()}
<p>過去の同じ長さの予測で、10のまちのうち8つが収まった幅です。このサイトの計算で、研究所が出したものではありません。残りの2つは、これより大きく外れています。</p>
<ul><li>5年から10年先の「増えるか減るか」は、暮らしの計画に使える</li>
<li>20年先の数字は、多い場合と少ない場合の両方を考える</li>
<li>合計だけでなく、子ども、働く世代、高齢者を分けて見る</li>
<li>大きな事業の説明を聞くときは、「だれが予測したか」「少なかったときはどうするか」「前の予測は当たったか」をたずねる</li></ul>
<p>予測は「何もしなければこうなる」という見通しでもあります。まちの取り組みで変わることもあり、外れたから悪い、当たったから良い、とは言えません。</p>
<h2>比べ方と、わからないこと</h2>
<ul><li>4回の予測がそろう{F["n"]:,}の市区町村で比べました。福島県の59市町村は、原発事故のあとの2013年と2018年に市町村別の予測が出ていないため、入れていません</li>
<li>2008年の予測は、その後に合併したまちの分を足して、いまの形に合わせました。まちの一部だけが移った分は直していません</li>
<li>それぞれのまちで外れた理由は、1つずつ確かめたものではありません。上に書いた理由は、研究所の説明と、時期の重なりから考えたものです</li>
<li>予測と実際の割合、幅、まちどうしの比較は、公表された数字からこのサイトで計算しました</li></ul>""")
    bc=[('トップ','/'),('未来予測の答え合わせ',None)]
    return ('/yosoku/',TITLE+'｜まちの今',DESC,f"""<article class="t-gikai yo"><div class="head"><div class="w">{crumbs(bc)}<div class="in">{img("rank",150)}<header class="ah"><h1>{TITLE.replace("？ ","？<br>")}</h1><p class="n"><time datetime="{CHECKED}">{jd(CHECKED)}</time>に確認</p></header></div></div></div>
<div class="w read"><div class="intro"><p class="ld">「2040年に人口が2割減る」。まちの計画は、こうした予測をもとに作られます。では、昔の予測は当たったのでしょうか。17年前からの4回の予測を、2025年の国勢調査と比べました。</p>
<div class="sum"><p>この記事のポイント</p><ul><li>5年先の人口は、95%のまちで、ずれが5%以内だった</li><li>20年先になると、ずれが5%以内だったのは43%のまち</li><li>東京23区は予測より大きく増え、小さなまちの多くは予測より早く減った</li><li>国全体の合計は当たったが、子どもの数は予測より少なかった</li></ul></div>
<section class="yk" id="tool" hidden><form class="rf"><label class="q">あなたのまちで答え合わせ<input type="search" name="q" placeholder="例：佐倉" autocomplete="off" enterkeyhint="search"></label></form><p class="cnt" role="status"></p><div class="yl"></div><div class="yr"></div></section></div>
{toc}<div class="main"><div class="body">{body}</div>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{n}</a></li>' for n,u in SRC)}</ul><p class="n">公表された資料をもとに、AIが書いた記事です。</p></section></div></div></article><script src="/assets/yosoku.js?v=__YVER__" defer></script>""",CHECKED,CHECKED,bc)
if __name__=='__main__':print(facts(),W)
