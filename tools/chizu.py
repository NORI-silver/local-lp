"""地図からまちを選ぶページ（/chizu/）と、保存したもののページ（/hozon/）、トップの地図の入口。
まちの形は tools/data/chizu.json（tools/chizu_data.py で作る）。地図の動きは tools/assets/chizu.js、保存と最近見たまちは tools/assets/mine.js"""
import json,os
import machi,ranking,suii
from layout import crumbs
HERE=os.path.dirname(os.path.abspath(__file__))
def pop10(c):
    """住民の数の動き（%）。最初の年から最後の年まで"""
    t=suii.S[c]['tot'];return round((t[-1]/t[0]-1)*100,1)
_i=[x[0] for x in ranking.ITEMS].index
# 色分け。id: (名前, 説明, 単位, 区切り, 色, 凡例の見出し)。区切りの数は、色の数より1つ少ない
MODES=[
('jinko','人口の動き',f'{suii.J0}年から{suii.J1}年までに、住民が増えた割合と減った割合です（1月1日）。','%',[-20,-10,-3,3,10],['#d0564f','#ec9a92','#f8cfc9','#e6e8ec','#9dc8f7','#338ced'],f'{suii.J0}年から{suii.J1}年の人口'),
('sogo','財政の点数','財政の6項目を、ほかのまちと比べた点数です。100点に近いほど余裕があります。東京23区は、23区の中で比べています。','点',[40,50,60,70],['#cce3fd','#9dc8f7','#519ced','#2370cd','#0f4a96'],'100点に近いほど余裕'),
('shakkin','1人あたりの借金','2024年度の決算で、まちの借金を、住む人の数で割った額です。色が濃いほど多くなります。','万円',[25,50,75,100],['#ffe6d3','#ffc39a','#f79a5a','#d96a1f','#96410a'],'2024年度の決算')]
def shapes():return open(HERE+'/data/chizu.json').read().strip()
def client():
    """地図のまちの数字。人口の多い順。[番号, 都道府県, 名前, 人口, 色分けの数字3つ, 記事のページのid, 記事の数]"""
    r=[]
    for m in sorted(machi.R.values(),key=lambda m:-m['t']['pop']):
        t=m['t'];v=t['v'];r.append([m['c'][:5],t['pref'],m['name'],t['pop'],pop10(m['c']),v[_i('sogo')],round(v[_i('shakkin')],1),*(machi.arts(m) or ())])
    return json.dumps(dict(pref=ranking.PREF,modes=[dict(id=a,name=b,u=d,cut=e,col=f,head=h) for a,b,c,d,e,f,h in MODES],rows=r),ensure_ascii=False,separators=(',',':'))
def entry():
    """トップに置く、地図への入口"""
    return '<a class="mapin" href="/chizu/"><img src="/assets/nihon.svg" width="420" height="340" alt="" loading="lazy"><span><b>地図からさがす</b><small>地図を動かして、近くのまちを見くらべられます。</small><i class="go">地図をひらく</i></span></a>'
def page(date):
    bc=[('トップ','/'),('地図からさがす',None)];n=len(machi.R)
    modes=''.join(f'<label class="op"><input type="radio" name="m" value="{x[0]}"{"" if i else " checked"}><span>{x[1]}</span></label>' for i,x in enumerate(MODES))
    return ('/chizu/',f'地図からまちをさがす｜全国{n:,}の市区町村｜まちの今',f'全国{n:,}の市区町村を、地図から選べます。人口の動き、財政の点数、1人あたりの借金で色分けして、近くのまちと見くらべられます。',f'''<section class="cz" id="chizu" hidden><div class="czt"><h1>地図からさがす</h1><div class="czs">{machi.picker().replace("<label>名前でさがす","<label><span class=vh>まちの名前でさがす</span>").replace("例：佐倉、さくら","まちの名前（例：佐倉、さくら）")}</div>
<fieldset class="czo"><legend class="vh">地図の色分け</legend>{modes}</fieldset></div>
<div class="czm"><canvas id="cv" role="img" aria-label="全国の市区町村の地図。同じ内容を、一覧と、名前でさがす欄からも選べます。"></canvas><div class="pins"></div><div class="czz"><button type="button" data-z="1" aria-label="地図を大きくする">＋</button><button type="button" data-z="-1" aria-label="地図を小さくする">−</button><button type="button" data-z="0" aria-label="日本全体にもどす">全国</button></div><div class="czg"><b id="czh"></b><ul id="czk"></ul></div><p class="czw" role="status">地図を読み込んでいます</p></div>
<div class="czb"><p class="cnt" id="czc" role="status"></p><ul id="czl" class="twl"></ul></div></section>
<div class="w machi">{crumbs(bc)}<noscript><h1>都道府県からまちをさがす</h1><p>地図を見るには、JavaScriptが必要です。</p></noscript><h2>都道府県の名前から選ぶ</h2>{machi.prefs()}<h2>この地図について</h2><ul>{"".join(f"<li><b>{x[1]}</b>：{x[2]}</li>" for x in MODES)}<li>まちの境は2021年1月1日のもので、線を少し省いています。境の近くの場所がどちらのまちかは、自治体の地図で確かめてください</li><li>北方領土の6つの村は、国の数字がないため、色を付けていません</li></ul><p class="n">まちの形は「<a href="https://nlftp.mlit.go.jp/ksj/">国土数値情報（行政区域データ）</a>」（国土交通省）をもとに、<a href="https://github.com/smartnews-smri/japan-topography">スマートニュース メディア研究所</a>が加工したデータを、さらに加工して作りました。数字の出典は、<a href="/ranking/">ランキング</a>と、まちごとのページにあります。</p></div>
<script src="/assets/chizu.js?v=__CVER__" defer></script><script src="/assets/machi.js?v=__VER__" defer></script>''',None,date,bc)
def saved(date):
    bc=[('トップ','/'),('保存したもの',None)]
    return ('/hozon/','保存したもの｜まちの今','ハートを押して保存したまちと記事、最近見たまちの一覧です。',f'''<div class="w hz">{crumbs(bc)}<h1 class="st1">保存したもの</h1>
<div id="hz0"><p>まちや記事の <span class="hrt" aria-hidden="true"></span> を押すと、ここに残ります。</p><p><a class="go" href="/chizu/">地図からまちをさがす</a></p></div>
<section id="hz1" hidden><h2>まち</h2><ul class="twl"></ul></section><section id="hz2" hidden><h2>記事</h2><ul class="cards"></ul></section>
{recent()}
<p class="n">保存したものと、最近見たまちは、このブラウザの中だけに残ります。どこにも送りません。ほかの端末では見られません。iPhoneのSafariなどでは、しばらく開かないと消えることがあります。</p>
<p><button class="clr" id="hzx" type="button" hidden>保存したものをすべて消す</button></p></div>''',None,date,bc)
def recent():
    """最近見たまち。中身は mine.js が入れる。見たまちがなければ出ない"""
    return '<section class="rec" hidden><div class="sh"><h2>最近見たまち</h2><button class="clr" type="button">記録を消す</button></div><ul class="cities one"></ul></section>'
