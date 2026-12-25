"""比較とランキングのページ（/ranking/）。数字を新しくするときは DATA と年度の説明を直す。順位と平均は計算で出す。"""
SRC=[('地方公共団体の主要財政指標一覧（総務省）','https://www.soumu.go.jp/iken/shihyo_ichiran.html'),
('財政の数字の確認に使ったページ（自治体財政カルテ）','https://zaisei-karte.jp/141003'),
('住民基本台帳にもとづく人口（総務省）','https://www.soumu.go.jp/main_content/001083785.pdf'),
('人口の増減率の確認に使ったページ（街pedia）','https://machipedia.hakutaka-shop.jp/data/population-change-rate-japan-ranking/'),
('保育所等関連状況取りまとめ 2026年4月（こども家庭庁）','https://www.cfa.go.jp/policies/hoiku/torimatome/r8'),
('待機児童（横浜市）','https://www.city.yokohama.lg.jp/city-info/koho-kocho/press/kodomo/2026/0423taiki080401.html'),
('待機児童（大阪市）','https://www.city.osaka.lg.jp/kodomo/page/0000678900.html'),
('待機児童（川崎市）','https://www.city.kawasaki.jp/templates/prs/450/0000186972.html'),
('待機児童（名古屋市）','https://www.city.nagoya.jp/houdou/_res/projects/project_houdou/_page_/003/004/631/hoikuhoudou.pdf'),
('待機児童（札幌市）','https://kosodate.city.sapporo.jp/mokuteki/azukeru/hoiku/ninka/838.html'),
('待機児童（福岡県内）','https://www.pref.fukuoka.lg.jp/uploaded/attachment/296495.pdf'),
('待機児童の確認に使ったページ（佐倉市、保活の味方）','https://www.hokatsunomikata.com/taiki_infos/584'),
('1人1日のごみの量（川崎市）','https://www.city.kawasaki.jp/300/page/0000186331.html'),
('1人1日のごみの量、政令指定都市（東京23区のごみ問題を考える）','https://wa8823.hatenablog.com/entry/2026/03/28/%E3%80%90_%E6%94%BF%E4%BB%A4%E6%8C%87%E5%AE%9A%E9%83%BD%E5%B8%82%E3%80%91%E4%B8%80%E8%88%AC%E5%BB%83%E6%A3%84%E7%89%A9%E5%87%A6%E7%90%86%E5%AE%9F%E6%85%8B%E8%AA%BF%E6%9F%BB%E7%B5%90%E6%9E%9C%EF%BC%88')]
WARD=('setagaya','nerima','ota')
# 2024年度の決算: 財政力, 経常収支比率, 実質公債費比率, 将来負担比率(Noneは算定なし=負担なし), 1人の借金(万円), 1人の貯金(万円)
FIN=dict(yokohama=(.95,99.0,9.2,114.9,65.5,1.9),osaka=(.94,89.8,.1,None,52.7,12.8),nagoya=(.98,101.2,6.4,84.2,61.0,3.4),sapporo=(.70,98.0,3.2,22.2,56.9,5.3),
 fukuoka=(.87,93.6,7.7,58.8,66.9,8.3),kawasaki=(1.06,99.3,8.4,111.4,56.0,2.0),sakura=(.84,95.6,2.2,None,16.7,8.3),
 setagaya=(.68,81.8,-1.5,None,4.4,16.7),nerima=(.45,81.3,-2.1,None,6.3,16.2),ota=(.54,78.7,-2.3,None,3.0,15.8))
POP=dict(fukuoka=.79,osaka=.71,nerima=.62,ota=.61,setagaya=.59,kawasaki=.48,nagoya=.34,yokohama=0,sapporo=-.06,sakura=-.60)
TAIKI=dict(yokohama=0,osaka=0,sapporo=0,sakura=0,nagoya=0,kawasaki=0,fukuoka=1,nerima=6,ota=48,setagaya=166)
GOMI=dict(kawasaki=705,yokohama=752,sapporo=794,nagoya=833,fukuoka=852,osaka=954)
# 項目: 列, id, 見出し, 小さいほど良いか, 書式, 説明, 区も並べるか
ITEMS=[
(1,'jiyu','自由に使えるお金の余裕',True,'{:.1f}%','毎年決まって入るお金のうち、人件費、福祉、返済など、決まった支出に消える割合です。低いほど、新しいことに使えるお金が残ります。100%を超えると、決まった支出だけで足が出ます。正式には「経常収支比率」といいます。'),
(2,'hensai','借金の返済の軽さ',True,'{:.1f}%','収入に対する、借金の返済の重さです。18%以上になると、借金をするのに国や都道府県の許可が必要になります。マイナスは、返済より国などからの手当てのほうが多い状態です。正式には「実質公債費比率」といいます。'),
(3,'shorai','将来の負担の軽さ',True,'{:.1f}%','これから払う借金などが、1年の収入の規模に対してどれくらいあるかです。「負担なし」は、ためたお金などで返せる計算になる状態です。正式には「将来負担比率」といいます。'),
(4,'shakkin','1人あたりの借金の少なさ',True,'{:.1f}万円','市や区の借金を、住んでいる人の数で割った額です。政令指定都市は、県に代わって道路なども受け持つため、額が大きくなりやすいです。'),
(5,'chokin','1人あたりの貯金の多さ',False,'{:.1f}万円','積み立てた基金を、住んでいる人の数で割った額です。災害や不景気で収入が減ったときの備えになります。'),
(0,'zaisei','自前でまかなう力',False,'{:.2f}','必要なお金を、自分の税収などでどれだけまかなえるかを表します。1に近いほど、また1を超えるほど力があります。正式には「財政力指数」といいます。'),
]
def ranks(d,low):
    """同じ値は同じ順位。Noneは負担なしなので、小さいほど良い項目の1位にする。"""
    k=lambda v:(-1e9 if v is None else v)*(1 if low else -1)
    return sorted(((1+sum(k(x)<k(v) for x in d.values()),i,v) for i,v in d.items()),key=lambda t:t[0])
def rows(d,low,fmt,name,none='負担なし',f=None):
    m=max([abs(v) for v in d.values() if v] or [1])
    return '<ol class="rk">'+''.join(f'<li{" class=top" if r==1 else ""}><span class="no">{r}<small>位</small></span><a href="/{i}/">{name[i]}</a><i aria-hidden="true"><u style="width:{max(0,(v or 0)/m*100):.1f}%"></u></i><b>{none if v is None else f(v) if f else fmt.format(v)}</b></li>' for r,i,v in ranks(d,low))+'</ol>'
def page(CITIES):
    name={c['id']:c['name'] for c in CITIES};city=[i for i in FIN if i not in WARD]
    col=lambda n,ids:{i:FIN[i][n] for i in ids}
    # 財政の総合: 7つの市で、6項目の順位を平均する
    pos={i:[] for i in city}
    for n,_,_,low,*_ in ITEMS:
        for r,i,_ in ranks(col(n,city),low):pos[i].append(r)
    avg={i:sum(p)/len(p) for i,p in pos.items()}
    total=rows(avg,True,'平均{:.1f}位',name)
    o=''
    for n,id_,h,low,fmt,d in ITEMS:
        ward='' if n==0 else '<h4>東京の区</h4>'+('<p>3つの区とも「負担なし」です。</p>' if n==3 else rows(col(n,WARD),low,fmt,name))
        o+=f'<section id="{id_}"><h3>{h}</h3><p>{d}</p><h4>市</h4>{rows(col(n,city),low,fmt,name)}{ward}</section>'
    return total,o,avg,pos,name
VOICE=[ # うまくいっている所 / 苦しい所
('osaka','返済がほとんどなく、貯金も多い。人口も増えている','ごみの量は、比べた6市でいちばん多い','/osaka/zaisei/'),
('sakura','借金が少なく、将来の負担がない。待機児童もゼロ','人口の減り方が、10の中でいちばん大きい','/sakura/zaisei/'),
('fukuoka','人口の増え方がいちばん大きい。自由に使えるお金にも、比較的余裕がある','1人あたりの借金が、7市でいちばん多い','/fukuoka/zaisei/'),
('sapporo','返済と将来の負担が軽い。待機児童もゼロ','自前でまかなう力が、7市でいちばん弱い。人口も減り始めた','/sapporo/zaisei/'),
('kawasaki','自前でまかなう力がいちばん強い。ごみの量は20の政令指定都市で最少。待機児童も6年続けてゼロ','貯金が少なく、将来の負担が重い','/kawasaki/zaisei/'),
('nagoya','待機児童は13年続けてゼロ。自前でまかなう力も強い','決まった支出が収入を上回っている','/nagoya/zaisei/'),
('yokohama','待機児童が2年続けてゼロ。ごみの量も少ない','貯金が最も少なく、返済と将来の負担が最も重い','/yokohama/zaisei/'),
('ota','決まった支出の割合が最も低く、借金も少ない','待機児童が48人いる','/ota/zaisei/'),
('nerima','返済の負担がなく、貯金も多い','区は、いまの使い方なら基金が数年で底をつくと見込む','/nerima/zaisei/'),
('setagaya','1人あたりの貯金が、10の中でいちばん多い','待機児童が166人で、全国でも多い','/setagaya/zaisei/')]
