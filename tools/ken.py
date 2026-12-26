"""47都道府県のページ（/ken/<ローマ字>/）と一覧（/ken/）。数字は tools/data/ken.json（tools/ken_data.py で作る）。文章は数字から組み立てる。
グラフ、内訳の表、「良くなった」「きびしくなった」の決まりは suii.py と同じものを使う。比べる相手は、人口が近い10の都道府県の真ん中（画面では「似た県」）。
くらしの結果（犯罪、医師の数など）の決まりは KURA。年度が変わったら SRC と PAY の説明を直す。"""
import json,math,os,statistics
import ranking,suii
from ranking import PREF,SEIREI,CITY,own
from suii import oku,chg,share,chart,breakdown,allyears,wide,add,rest,man,ppl,AGE,FY,JY,Y0,Y1,J0,J1
from okane import hbar,LEFT
from layout import table,crumbs,jd
CHECKED='2026-12-26'
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/ken.json'));assert D['fy']==FY and D['jy']==JY and D['cy']==Y1
SLUG='hokkaido aomori iwate miyagi akita yamagata fukushima ibaraki tochigi gunma saitama chiba tokyo kanagawa niigata toyama ishikawa fukui yamanashi nagano gifu shizuoka aichi mie shiga kyoto osaka hyogo nara wakayama tottori shimane okayama hiroshima yamaguchi tokushima kagawa ehime kochi fukuoka saga nagasaki kumamoto oita miyazaki kagoshima okinawa'.split()
AREA=[('北海道・東北',1,7),('関東',8,14),('中部',15,23),('近畿',24,30),('中国・四国',31,39),('九州・沖縄',40,47)]
SRC=[('都道府県決算状況調 平成26年度（総務省）','https://www.soumu.go.jp/iken/zaisei/h26_todohuken.html'),('同 令和6年度','https://www.soumu.go.jp/iken/zaisei/r06_todohuken.html'),('都道府県決算カード 令和6年度（総務省）','https://www.soumu.go.jp/iken/zaisei/card.html'),suii.SRC[2],
('社会生活統計指標 都道府県の指標 2016（総務省統計局、e-Stat）','https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00200502&tstat=000001080035'),('統計でみる都道府県のすがた 2026（同）','https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00200502&tstat=000001240736'),ranking.SRC[3],('地方公共団体の議会の議員及び長の所属党派別人員調 令和7年12月31日現在（総務省）','https://www.soumu.go.jp/main_content/001072101.pdf')]
S={int(p):{**dict(zip(D['fin'],r['f'])),**dict(zip(D['ppl'],r['p'])),'c':dict(zip(D['card'],r['c'])),'k':r['k']} for p,r in D['rows'].items()}
for s in S.values():
    s['came'],s['left']=s['soc'],[0]*len(JY)  # 差だけを使う
    s['kunis'],s['wakeru'],s['tetsu']=add(s,'kuni','kotsu','kichi'),add(s,'joyo','tabako','tokurei'),add(s,'futan','shiyo','tesu')
url=lambda i:f'/ken/{SLUG[i-1]}/'
ku=lambda n:n[-1]
gyo=lambda i:'市区町村' if i==13 else '市町村'
PEER={i:sorted((j for j in S if j!=i),key=lambda j:abs(math.log(S[j]['tot'][-1]/S[i]['tot'][-1])))[:10] for i in S}
med=lambda i,f:statistics.median(f(S[j]) for j in PEER[i])
N=len(FY)-1
per=lambda s,k:s[k][N]/s['tot'][N]  # 千円
def yen(v):
    """千円の値を、1人あたりの額にする"""
    return man(v) if v>=10 else f'{round(v*1000,-1):,.0f}円'
IN=[('税金','住民税、会社の税、消費税のうち都道府県の分、自動車の税など',lambda s:s['zei']),
('国が配り直すお金','税収の少ない所ほど多い「地方交付税」。使い道は自由',lambda s:s['kofu']),
('国が集めて分ける税','会社の税の一部を、国が人口などで分け直すお金など。使い道は自由',lambda s:s['wakeru']),
('国からの補助','先生の給与の一部、道路や川の工事、医療や福祉など。使い道が決まっている',lambda s:s['kunis']),
('貸したお金の返済など','会社などに貸したお金が戻った分、宝くじの収益など',lambda s:s['shunyu']),
('使用料、手数料、負担金','高校の授業料、公営住宅の家賃、免許や申請の手数料など',lambda s:s['tetsu']),
('貯金などからの繰り入れ','貯金の取りくずしなど',lambda s:s['kuriire']),
('前の年の残り','使い切らずに繰りこしたお金',lambda s:s['kurikoshi']),
('借金','道路、川、学校などのために借りたお金',lambda s:s['kari']),
('そのほか','土地や建物を貸したり売ったりしたお金、寄付',lambda s:add(s,'zaisan','kifu'))]
SAIGAI='災害の復旧と支援'
OUT=[('小学校と中学校','ほとんどは先生の給与。建物や給食は市区町村',lambda s:add(s,'sho','chu')),
('高校','都道府県立の高校の先生、建物、授業',lambda s:s['koko']),
('特別支援学校','障害のある子が通う学校',lambda s:s['shien']),
('そのほかの教育','教育委員会、奨学金、大学、図書館、スポーツなど',lambda s:rest(s,'kyoiku','sho','chu','koko','shien')),
('警察','警察官の給与、警察署、パトカー、信号機など',lambda s:s['keisatsu']),
('高齢者','介護保険と、75歳以上の医療の負担分など',lambda s:s['rojin']),
('子ども','保育所や児童手当の負担分、児童相談所など',lambda s:s['jido']),
('障害のある人・福祉全般','障害福祉サービスや国民健康保険の負担分、生活保護など',lambda s:add(s,'shakai','seiho')),
('医療・健康','病院への支援、保健所、感染症や難病の対策、薬',lambda s:s['eisei']),
('道路','国道の一部と、都道府県が受け持つ道の工事や手入れ',lambda s:s['doro']),
('川や海岸','堤防、ダム、土砂災害を防ぐ工事',lambda s:s['kasen']),
('港・まちづくり・住宅','港、空港、大きな公園、公営住宅、都市計画など',lambda s:rest(s,'doboku','doro','kasen')),
('会社・お店・観光','会社に貸すお金、産業の支援、観光',lambda s:s['shoko']),
('農業・林業・漁業','田畑や山の工事、農家への支援',lambda s:s['nogyo']),
('役所の運営・議会','職員の給与、庁舎、税を集める仕事、貯金への積み立て、議会',lambda s:add(s,'somu','gikai')),
('借金の返済','昔の工事などで借りたお金の返済',lambda s:s['kosaihi']),
('市区町村に分けるお金','消費税などを都道府県がまとめて受け取り、市区町村に渡す分',lambda s:s['wake']),
('消防・救急','23区などの消防。ほかの道府県では市町村の仕事',lambda s:s['shobo']),
(SAIGAI,'壊れた道や川を直す工事、避難所や仮設住宅など。災害のあった年に大きく増える',lambda s:add(s,'saigai','saikyu')),
('そのほか','仕事の支援など',lambda s:add(s,'rodo','shoshi','kuriage'))]
SEI=[('働く人の給与','先生、警察官、職員の給与や手当',lambda s:s['jinken']),
('負担金や補助金','市区町村に分ける税、介護や医療の負担、私立学校や会社への補助',lambda s:s['hojo']),
('建てる、直す','道路、川、学校などの工事',lambda s:s['kensetsu']),
('借金の返済','',lambda s:s['s_kosai']),
('買い物や委託','光熱費、システム、民間への委託',lambda s:s['bukken']),
('貸したお金','会社が銀行などから借りやすくするための貸し付けなど。多くは後で戻る',lambda s:s['kashi']),
('手当や医療費など','難病の医療費、児童養護施設、生活保護など',lambda s:s['fujo']),
('貯金への積み立て','',lambda s:s['tsumi']),
('そのほか','施設の手入れ、災害の復旧、ほかの会計へ渡すお金など',lambda s:add(s,'iji','saifuku','shitsugyo','toshi','kuridashi','s_kuriage'))]
GIN=[('税金',lambda s:s['zei']),('国が分けるお金（使い道は自由）',lambda s:add(s,'kofu','wakeru')),('国の補助（使い道は決まっている）',lambda s:s['kunis']),('貯金の取りくずし、前の年の残り',lambda s:add(s,'kuriire','kurikoshi')),('借金',lambda s:s['kari']),('貸したお金の返済など',lambda s:s['shunyu']),('そのほか',lambda s:add(s,'tetsu','zaisan','kifu'))]
GOUT=[('学校・教育',lambda s:s['kyoiku']),('福祉（高齢者、子ども、障害のある人など）',lambda s:s['minsei']),('警察',lambda s:s['keisatsu']),('道路・川・港・まちづくり',lambda s:s['doboku']),('借金の返済',lambda s:s['kosaihi']),('市区町村に分けるお金',lambda s:s['wake']),('医療・健康',lambda s:s['eisei']),('そのほか',lambda s:rest(s,'out','kyoiku','minsei','keisatsu','doboku','kosaihi','wake','eisei'))]
def gout(s):
    """棒グラフの分け方。災害のお金が使ったお金の5%をこえた年がある県は、警察のかわりに災害を出す"""
    d=add(s,'saigai','saikyu')
    if max(a/b for a,b in zip(d,s['out']))<.05:return GOUT
    return [x for x in GOUT if x[0] not in('警察','そのほか','福祉（高齢者、子ども、障害のある人など）')]+[('福祉（高齢者、子ども、障害のある人など）',lambda s:rest(s,'minsei','saikyu')),(SAIGAI,lambda s:add(s,'saigai','saikyu')),('そのほか',lambda s:rest(s,'out','kyoiku','minsei','saigai','doboku','kosaihi','wake','eisei'))]
for s in S.values():  # 足し算が合うか
    for l,t in ((IN,'in_'),(OUT,'out'),(SEI,'out'),(GIN,'in_'),(GOUT,'out'),(gout(s),'out')):
        assert all(abs(sum(x)-y)<=9 for x,y in zip(zip(*(q[-1](s) for q in l)),s[t])),t
def fix(h,n):
    """suii.py の文を、都道府県のページの言葉に直す"""
    for a,b in (('似たまち','似た県'),('まちや国の評価','都道府県や国の評価'),('市や区の仕事','都道府県の仕事'),('使い道をまちが決める',f'使い道を{ku(n)}が決める')):h=h.replace(a,b)
    assert 'まち' not in h.replace('まちづくり',''),h[max(h.replace('まちづくり','＊＊＊＊＊').find('まち')-30,0):][:80];return h
inc=lambda a,b:chg(a,b).replace('増','増えました').replace('減','減りました').replace('ほぼ同じ','ほとんど変わっていません').replace('倍','倍になりました')
# くらしの結果: 番号: (名前, 説明, 見せ方, 良い向き, 「ほぼ同じ」の幅, 差で比べるか)
KURA={'#K06101':('犯罪の数','住民1,000人あたり、警察が知った犯罪（交通事故を除く）',lambda v:f'{v:.1f}件',-1,5,False),
'#K06201':('犯罪を解決した割合','警察が知った犯罪のうち、だれがしたかをつきとめた割合',lambda v:f'{v:.1f}%',1,2,True),
'#K04106':('交通事故で亡くなった人','住民10万人あたり',lambda v:f'{v:.1f}人',-1,10,False),
'#I0920101':('医師の数','住民10万人あたり、病院や診療所で働く医師',lambda v:f'{v:.0f}人',1,5,False),
'#J042011':('老人ホームの定員','65歳以上の1,000人あたり',lambda v:f'{v:.1f}人',1,5,False),
'#A05203':('1人の女性が産む子どもの数の目安','合計特殊出生率',lambda v:f'{v:.2f}',1,.05,True),
'#E09214':('学校に行けていない中学生','不登校で年に30日以上休んだ生徒。1,000人あたり',lambda v:f'{v:.1f}人',-1,5,False),
'#I0520101':('平均寿命（男性）','0歳の子が平均して何歳まで生きるか',lambda v:f'{v:.2f}歳',1,.3,True),
'#I0520102':('平均寿命（女性）','同じ',lambda v:f'{v:.2f}歳',1,.3,True)}
KY=D['kurashi'];JP=D['japan']
def kj(k,a,b):
    _,_,_,way,w,diff=KURA[k];d=b-a if diff else (b/a-1)*100;return 0 if abs(d)<=w+1e-9 else 1 if d*way>0 else -1
def krank(k,i):
    way=KURA[k][3];v=S[i]['k'][k][1];l=[s['k'][k][1] for s in S.values()];return 1+sum(x*way>v*way for x in l),l.count(v)
WORD={1:('a','良くなった'),0:('d','ほぼ同じ'),-1:('c','きびしくなった')}
def tai(i):
    l=[t['tai'] for t in ranking.T if t['pref']==i and t['tai'] is not None];return sum(l)
def seirei(i):return [t['name'] for t in ranking.T if t['pref']==i and t['name'] in SEIREI]
def duty(i,n):
    """都道府県と市区町村の仕事の分け方と、その額"""
    s=S[i];k=ku(n);u=s['out'][-1];m=gyo(i)
    l=[('小中学校の先生',f'公立の小中学校の先生の給与を払う。校舎と給食は{m}',s['sho'][-1]+s['chu'][-1]),('高校、特別支援学校',f'{k}立の学校を運営する',s['koko'][-1]+s['shien'][-1]),('警察','警察署、交番、信号機、運転免許',s['keisatsu'][-1]),('道路と川',f'まちとまちを結ぶ道、大きな川の堤防。家の前の道の多くは{m}',s['doro'][-1]+s['kasen'][-1]),
       ('医療と健康',f'病院のベッドの計画、救急の体制、難病、感染症。予防接種や健診は{m}',s['eisei'][-1]),('介護と、75歳以上の医療',f'必要なお金の一部を負担する。窓口は{m}',s['rojin'][-1]),('子ども',f'児童相談所、保育所や児童手当の費用の一部。保育所の申し込みは{m}',s['jido'][-1]),('会社、観光、農業','会社への貸し付け、大きな工場や観光客を呼ぶ仕事、田畑や山の工事',s['shoko'][-1]+s['nogyo'][-1]),(f'{m}に分けるお金',f'消費税などを{k}がまとめて受け取り、決まった割合で渡す',s['wake'][-1])]
    o=f'<h2>{n}は、どんな仕事をしている？</h2><p>ごみ、保育所の申し込み、住民票など、毎日のくらしに近い仕事は{m}が受け持ちます。{k}は、1つのまちだけではできない広い仕事と、専門の人が要る仕事を受け持ちます。</p>'+table([[f'{k}の仕事',f'{Y1}年度に使ったお金','全体のうち']]+[[f'{a}<small>{b}</small>',oku(v),share(v,u)] for a,b,v in l],'num use')
    c=seirei(i)
    if c:o+=f'<p><b>{"、".join(c)}</b>は「政令指定都市」です。小中学校の先生の給与、児童相談所、市の中の国道や{k}道の手入れなど、{k}の仕事の一部を市が受け持ちます。警察は、{"ここでも" if len(c)==1 else "どの市でも"}{k}の仕事です。</p>'
    if i==13:o+=f'<p><b>東京都は、ほかの県と仕事の範囲が違います</b>。23区の中では、消防、水道、下水道など、ふつうは市がする仕事も都が受け持ちます。その代わり、23区の固定資産税や会社の住民税は都が集め、一部を区に渡します。{Y1}年度に区へ渡した「特別区財政調整交付金」は{oku(s["toku"][-1])}です。ほかの県と額を比べるときは、この違いに気をつけてください。</p>'
    return o
def people(i,n):
    s=S[i];P=[S[j] for j in PEER[i]];t=s['tot'];ages=[(a,s[k]) for a,k in AGE];at=[sum(x) for x in zip(*(v for _,v in ages))];pk=max(range(len(JY)),key=lambda q:t[q]);d=t[-1]-t[0]
    o=f'<h2>どんな人が住んでいる？ 人口の内訳と動き</h2><p>{J1}年1月1日に住んでいる人は{t[-1]:,}人です。{J0}年から{abs(d):,}人（{abs(d)/t[0]*100:.1f}%）{"増えました" if d>0 else "減りました"}。'+(f'この間でいちばん多かったのは{JY[pk]}年です。' if 0<pk<len(JY)-1 else '')+f'</p>{chart(JY,ages,ppl,f"{n}の人口を年齢で4つに分けた、{J0}年から{J1}年までの棒グラフ","年")}'
    r=[['年齢など',f'{J0}年',f'{JY[-6]}年',f'{J1}年','変化',f'{J1}年の割合','似た県の割合']]
    for a,k in AGE:r.append([a,*(ppl(s[k][q]) for q in (0,-6,-1)),chg(s[k][0],s[k][-1]),share(s[k][-1],at[-1]),f'{statistics.median(p[k][-1]/sum(p[x][-1] for _,x in AGE)*100 for p in P):.1f}%'])
    for a,k in (('男性','man'),('女性','woman'),('外国籍の人','gai')):r.append([a,*(ppl(s[k][q]) for q in (0,-6,-1)),chg(s[k][0],s[k][-1]),share(s[k][-1],t[-1]),f'{statistics.median(p[k][-1]/p["tot"][-1]*100 for p in P):.1f}%'])
    nat=[a-b for a,b in zip(s['born'],s['died'])];so=s['soc'];sg=lambda v:f'{v:,}人増' if v>0 else f'{-v:,}人減' if v<0 else '増減なし'
    o+=wide(r)+'<h3>増えたり減ったりした理由</h3><p>人口は、生まれた人と亡くなった人の差と、引っ越しの差で動きます。</p>'+wide([['',f'{J0-1}年',f'{JY[-6]-1}年',f'{J1-1}年']]+[[a]+[f(v[q]) for q in (0,-6,-1)] for a,v,f in (('生まれた人',s['born'],ppl),('亡くなった人',s['died'],ppl),('生まれた人−亡くなった人',nat,sg),(f'引っ越しの差<small>{n}の外や外国から入ってきた人から、出ていった人を引いた数</small>',so,sg))])
    a,b=so[-1],nat[-1]
    o+=f'<p>{J1-1}年は、'+('引っ越しでも、生まれた人と亡くなった人の差でも増えました。' if a>0 and b>0 else ('引っ越しで増えた分が、亡くなった人の多さを上回りました。' if a+b>0 else '引っ越しでは増えましたが、亡くなった人が生まれた人より多い分を、うめきれていません。') if a>0 else '引っ越しで減り、亡くなった人も生まれた人より多くなりました。' if b<0 else '引っ越しで減りました。')+'</p>'
    return o+allyears(s,JY,'年',[('人口',t)]+ages+[('外国籍の人',s['gai']),('世帯の数',s['home'])],lambda v:f'{v:,}','人口を全部の年で見る（人、世帯）')
def money_in(i,n):
    s=S[i];k=ku(n);P=[S[j] for j in PEER[i]];I=s['in_'];c=s['c'];zs=[a/b*100 for a,b in zip(s['zei'],I)];pz=med(i,lambda p:p['zei'][-1]/p['in_'][-1]*100);dz=zs[-1]-zs[0]
    o=f'<h2>お金は、どこから入ってくる？ 歳入の内訳と動き</h2><p>{Y1}年度に入ってきたお金は{oku(I[-1])}で、{Y0}年度の{oku(I[0])}から{inc(I[0],I[-1])}。</p>{chart(FY,[(a,f(s)) for a,f in GIN],oku,f"{n}に入ってきたお金を種類で分けた、{Y0}年度から{Y1}年度までの棒グラフ","年度")}{fix(breakdown(s,IN,"in_",P),n)}'
    o+=f'<p>自分で集めた税金は、入ってきたお金の{zs[-1]:.1f}%です。{Y0}年度は{zs[0]:.1f}%でした。'+('税金の割合が上がり、自分で決められるお金の土台は強くなりました。' if dz>1 else '税金の割合が下がり、国からのお金や、貯金、借金などに頼る割合が増えました。' if dz<-1 else '割合はほとんど変わっていません。')+f'似た県の真ん中は{pz:.1f}%です。</p>'
    tx=[('会社の税','会社のもうけなどにかかる税。景気で大きく動く',c['t_hojin']),('消費税のうちの分け前','買い物でかかる10%のうち2.2%分が地方の分。この半分は市区町村に渡す',c['t_shohi']),('働く人などの住民税','給与などにかかる税と、1人いくらで決まった額の税',c['t_kojin']),('車の税','自動車税と、軽油にかかる税',c['t_kuruma'])];z=s['zei'][-1];e=z-sum(v for *_,v in tx)
    o+=f'<h3>税金の中身は？</h3>'+hbar([(a,b,v,suii.C[q]) for q,(a,b,v) in enumerate(sorted(tx,key=lambda x:-x[2]))]+[('そのほか','不動産を買ったときの税、株の配当の税、たばこの税など'+('。23区の固定資産税も入る' if i==13 else ''),e,suii.GRAY)],z,f'{n}の税金{oku(z)}の内訳')+(f'<p>会社の税が{c["t_hojin"]/z*100:.0f}%を占めます。'+('会社が多い強みがある一方、景気が悪くなると税収が大きく減ります。' if c['t_hojin']/z>.33 else '')+'</p>')
    ka,kb=s['kari'][-1],s['s_kosai'][-1]
    o+=f'<p>{Y1}年度に新しく借りたお金は{oku(ka)}、返したお金は利子を含めて{oku(kb)}でした。'+('返した額の方が大きいので、借金は減る向きです。' if ka<kb else '借りた額の方が大きく、借金は増える向きです。')+(f'借金の残り{oku(s["sha"][-1])}のうち{oku(s["rinsai"][-1])}（{s["rinsai"][-1]/s["sha"][-1]*100:.0f}%）は「臨時財政対策債」です。国が配るお金の不足をうめるために借りたもので、返すお金は、後で国が地方交付税の計算に入れることになっています。' if s['rinsai'][-1] else '')+'</p>'
    return o+allyears(s,FY,'年度',[('合計',I)]+[(a,f(s)) for a,_,f in IN],oku,'歳入を全部の年で見る')
def free(i,n):
    """使い道が決まっているお金、自由なお金の使い道、毎年必ず出ていくお金（okane.py と同じ考え方）"""
    s={k:v[-1] for k,v in S[i].items() if isinstance(v,list)};o=S[i]['c'];k=ku(n);I=s['in_'];g=o['general'];f=I-g;p=lambda v:f'{v/I*100:.1f}%';kari=s['kari']-o['rinsai'];etc=f-s['kunis']-kari;C=suii.C+['#8a5a2b']
    a=f'<h2>使い道が決まっているお金と、{k}が決めるお金は、いくら？</h2><p>{Y1}年度に入ってきた{oku(I)}を全体（100%）とします。もらった時に使い道が決まっているお金と、{k}が使い道を決めるお金に分かれます。</p>'+hbar([('使い道が決まっているお金','「この仕事に使うこと」という条件つきで入ってきたお金',f,C[1]),(f'{k}が使い道を決めるお金','知事が案を作り、議会が決める。役所の言葉では「一般財源」',g,C[0])],I,f'{n}に入ってきたお金のうち、使い道が決まっているお金は{p(f)}、{k}が使い道を決めるお金は{p(g)}')
    r=[['使い道が決まっているお金','金額','全体のうち'],['国からの補助<small>先生の給与の一部、道路や川の工事、医療や福祉など。ほかのことには使えない</small>',oku(s['kunis']),p(s['kunis'])],['工事などのための借金<small>道路、川、学校など、借りる時に決めた工事に使う</small>',oku(kari),p(kari)]]
    r.append(['そのほか<small>会社などに貸したお金の返済、使用料、目的のある貯金の取りくずしなど</small>',oku(etc),p(etc)] if etc>=0 else [f'{k}が使い道を決めるお金の方に数えられた分',f'−{oku(-etc)}',f'−{p(-etc)}'])
    a+=table(r+[['合計',oku(f),p(f)]],'num use')
    fr=g-s['zei']-s['kofu']-s['wakeru']-o['rinsai'];r=[[f'{k}が使い道を決めるお金','金額','全体のうち'],['税金<small>住民税、会社の税、消費税の分け前など</small>',oku(s['zei']),p(s['zei'])]]
    for m,d,v in (('地方交付税','税収の少ない所も同じ仕事ができるように、国が配るお金',s['kofu']),('国が集めて分ける税','会社の税の一部を、国が人口などで分け直すお金など',s['wakeru']),('臨時財政対策債など','地方交付税の不足をうめるための借金',o['rinsai']),('そのほか','前の年の残りや、貯金の取りくずしなど',fr)):
        if v>0:r.append([f'{m}<small>{d}</small>',oku(v),p(v)])
    a+=table(r+[['合計',oku(g),p(g)]],'num use')
    m=lambda *q:sum(o['m_'+x] for x in q);u=[('学校・教育','先生の給与のうち、国の補助で足りない分など',m('kyoiku')),('福祉','介護、75歳以上の医療、保育、障害福祉の負担分など',m('minsei')),(f'{gyo(i)}に分けるお金','消費税などのうち、渡すことが決まっている分',o['m_wake']),('借金の返済','昔の工事などで借りたお金の返済',m('kosaihi')),('警察','警察官の給与、警察署など',m('keisatsu')),('役所の運営・議会','職員の給与、庁舎、税を集める仕事、貯金への積み立て、議会',m('somu','gikai')),('道路・川・まちづくり','道路や川の手入れなど',m('doboku')),('医療・健康','病院への支援、保健所など',m('eisei'))]
    u=sorted((x for x in u if x[2]>0),key=lambda x:-x[2]);e=m('nogyo','shoko','rodo','saigai','shoshi','shobo');left=g-sum(x[2] for x in u)-e
    rows=[(*x,C[q]) for q,x in enumerate(u)]+[('そのほか','農業、会社や観光の支援、仕事の支援、災害の復旧など'+('、消防' if i==13 else ''),e,suii.GRAY)]+([('次の年へ回したお金','その年に使い切らなかった分',left,LEFT)] if left>0 else [])
    a+=f'<h3>{k}が使い道を決めるお金は、何に使った？</h3><p>{k}が使い道を決めるお金{oku(g)}を、今度は全体（100%）とします。</p>'+hbar(rows,g,f'{n}が使い道を決めるお金の使われ先')+f'<p>「{k}が使い道を決める」といっても、好きなことに使えるお金ばかりではありません。先生や警察官の数は国の決まりをもとに決まり、介護や医療の負担、{gyo(i)}に分ける額も、法律で決まっているからです。</p>'
    T=o['kei_in']+o['rinsai'];K=o['kei_out'];q=lambda *l:sum(o['k_'+x] for x in l);l=[('働く人の給与','先生、警察官、職員、議員など',q('jinken')),('負担金や補助金','介護や医療の負担、私立学校への補助など。税の分け前として渡す分は除く',q('hojo')),('借金の返済','利子を含む',q('kosaihi')),('買い物や委託','光熱費、システム、施設の管理など',q('bukken')),('手当や医療費など','難病の医療費、児童養護施設など',q('fujo')),('施設の手入れなど','道路や建物の小さな修理、ほかの会計へ渡すお金など',q('iji','kuridashi','toshi','kashi'))]
    l=sorted((x for x in l if x[2]>0),key=lambda x:-x[2]);rows=[(*x,C[j]) for j,x in enumerate(l)];pm=med(i,lambda x:x['keijo'][-1])
    a+=f'<h3>毎年必ず出ていくお金は、いくら？</h3><p>これは、上の「使い道が決まっているか」とは別の話です。{k}が使い道を決めるお金のうち、毎年決まって入ってくるのは{oku(T)}でした（{gyo(i)}に渡す分は除きます）。'
    if T>=K:a+='これを全体（100%）とします。</p>'+hbar(rows+([('残ったお金','新しい仕事、工事、貯金などに回せる分',T-K,LEFT)] if T>K else []),T,f'毎年決まって入る{oku(T)}のうち、毎年必ず出ていくお金は{K/T*100:.1f}%')+f'<p>毎年必ず出ていくお金は{oku(K)}で、全体の<b>{K/T*100:.1f}%</b>です。100円のうち{K/T*100:.0f}円が先に出ていき、新しいことに回せるのは残りの{oku(T-K)}です。'
    else:a+='</p>'+hbar(rows,K,f'毎年必ず出ていくお金{oku(K)}の内訳')+f'<p>毎年必ず出ていくお金は{oku(K)}で、毎年決まって入るお金より{oku(K-T)}多くなりました。100円入るうちに{K/T*100:.1f}円が出ていく計算です。'
    return a+f'似た県の真ん中は{pm:.1f}%です。役所の言葉では「経常収支比率」といいます。</p>'
def money_out(i,n):
    s=S[i];k=ku(n);P=[S[j] for j in PEER[i]];U=s['out'];df=sorted(((f(s)[-1]-f(s)[0],a) for a,_,f in OUT if a!='そのほか'),reverse=True);z=lambda p,q=-1:(p['jinken'][q]+p['fujo'][q]+p['s_kosai'][q])/p['out'][q]*100
    o=f'<h2>お金は、何に使われている？ 歳出の内訳と動き</h2><p>{Y1}年度に使ったお金は{oku(U[-1])}で、{Y0}年度は{oku(U[0])}でした。10年でいちばん増えたのは「{df[0][1]}」（{oku(df[0][0])}増）'+(f'、いちばん減ったのは「{df[-1][1]}」（{oku(-df[-1][0])}減）' if df[-1][0]<0 else '')+f'です。</p>{chart(FY,[(a,f(s)) for a,f in gout(s)],oku,f"{n}が使ったお金を目的で分けた、{Y0}年度から{Y1}年度までの棒グラフ","年度")}{fix(breakdown(s,OUT,"out",P),n)}'
    o+=f'<h3>給与、負担金、工事などで分けると</h3>{fix(breakdown(s,SEI,"out",P),n)}<p>給与、手当や医療費、借金の返済は、簡単には減らせない支出です。この3つで、使ったお金の{z(s):.1f}%になります（{Y0}年度は{z(s,0):.1f}%、似た県の真ん中は{statistics.median(map(z,P)):.1f}%）。</p>'
    # 1人あたり
    r=[['使い道',n,'似た県','差']]
    for a,_,f in OUT:
        v=f(s)[-1]/s['tot'][N];b=statistics.median(f(p)[-1]/p['tot'][N] for p in P)
        if a in('そのほか','消防・救急') or a==SAIGAI and (v<5 or not b):continue  # 災害は、1人5,000円より少なければ比べない
        d=(v/b-1)*100;r.append([a,yen(v),yen(b),f'{v/b:.1f}倍' if v/b>=3 else 'ほぼ同じ' if abs(d)<5 else f'{abs(d):.0f}%{"多い" if d>0 else "少ない"}'])
    v,b=per(s,'out'),med(i,lambda p:per(p,'out'));hi=[x[0] for x in sorted(r[1:],key=lambda x:x[0]) if x[3].endswith('多い') and int(x[3].split('%')[0])>=25 or x[3].endswith('倍')]
    o+=f'<h3>1人あたりにすると、似た県より多い？ 少ない？</h3><p>{Y1}年度は、住民1人あたり{yen(v)}を使いました。似た県の真ん中は{yen(b)}です。</p><div class="kn">{table(r+[["合計",yen(v),yen(b),"ほぼ同じ" if abs(v/b-1)<.05 else f"{abs(v/b-1)*100:.0f}%{"多い" if v>b else "少ない"}"]],"num")}</div><p>'+(f'似た県より25%以上多いのは、{"、".join(f"「{x}」" for x in hi)}です。' if hi else '似た県より25%以上多い使い道はありませんでした。')+'多いこと自体は、むだという意味ではありません。広さ、雪、島の数、政令指定都市があるかどうか、災害の工事などでも変わります。'+('「会社・お店・観光」は、会社への貸し付けが多い年にふくらみます。' if '会社・お店・観光' in hi else '')+'</p>'
    o+=allyears(s,FY,'年度',[('合計',U)]+[(a,f(s)) for a,_,f in OUT],oku,'歳出を全部の年で見る')
    nt=['消費税が2014年4月に8%、2019年10月に10%へ上がったため、税金と「市区町村に分けるお金」は、その後に増えています。','2020年度から2022年度ごろは、新型コロナウイルスの対策（病院のベッドの確保、お店への協力金、会社への貸し付け）で、国の補助と「医療・健康」「会社・お店・観光」が大きくふくらみました。']
    if seirei(i):nt.append(f'2017年度に、{"、".join(seirei(i))}の小中学校の先生の給与を払う仕事が市に移りました。「小学校と中学校」が2017年度に減ったのは、この影響が大きいです。')
    return o+f'<p><b>グラフと表の読み方</b>：{"".join(nt)}「似た県」は、人口が近い10の都道府県（{"、".join(PREF[j-1] for j in PEER[i])}）の真ん中の値です。金額は、物の値段が上がった分を直していません。</p>'
def result(i,n):
    """使ったお金と、くらしの結果を並べる"""
    s=S[i];c=s['c'];k=ku(n);rows=[['見るところ','前','いま','どう変わった','全国','47の中で']];cnt={1:0,0:0,-1:0}
    for q,(a,d,f,*_) in KURA.items():
        x,y=s['k'][q];j=kj(q,x,y);cnt[j]+=1;r,m=krank(q,i);rows.append([f'{a}<small>{d}</small>',f'{f(x)}<small>{KY[q][0]}年</small>',f'{f(y)}<small>{KY[q][1]}年</small>',f'<span class="st {WORD[j][0]}">{WORD[j][1]}</span>',f'{f(JP[q][1])}<small>前は{f(JP[q][0])}</small>',f'良い方から{r}番目'+(f'<small>同じ数字が{m}</small>' if m>1 else '')])
    o=f'<h2>お金は、くらしの結果につながっている？</h2><p>{k}の仕事と関わりの深い{len(KURA)}つの数字です。良くなったのは{cnt[1]}つ、きびしくなったのは{cnt[-1]}つでした。</p>{wide(rows,"jd")}<p class="n">判定の決まりは、このサイトが作ったものです。{k}の仕事だけで決まる数字ではなく、国の制度、景気、年齢の割合にも左右されます。学校に行けていない生徒は、休むことへの考え方が変わったことも、増えた理由の1つと考えられます。</p>'
    from machi import block
    pm=lambda p:p['tot'][-1]/p['c']['n_keisatsu'];v,b=per(s,'keisatsu'),med(i,lambda p:per(p,'keisatsu'));x,y=s['k']['#K06101'];d=v/b-1
    o+=block(*(('犯罪は減った','a') if kj('#K06101',x,y)>0 else ('犯罪は増えた','c') if kj('#K06101',x,y)<0 else ('犯罪はほぼ同じ','')),'警察のお金と、犯罪の数',f'警察には、{Y1}年度に{oku(s["keisatsu"][-1])}を使いました。{Y0}年度からは{chg(s["keisatsu"][0],s["keisatsu"][-1])}です。住民1人あたりでは似た県{"とほぼ同じ" if abs(d)<.05 else f"より{abs(d)*100:.0f}%{"多く" if d>0 else "少なく"}"}なります。',[('1人あたりの費用',f'年{yen(v)}（似た県の真ん中は{yen(b)}）'),('警察官',f'{c["n_keisatsu"]:,}人。1人が受け持つ住民は{pm(s):,.0f}人（似た県の真ん中は{med(i,pm):,.0f}人）'),('犯罪の数',f'住民1,000人あたり、{KY["#K06101"][0]}年の{x:.1f}件から、{KY["#K06101"][1]}年は{y:.1f}件（全国は{JP["#K06101"][1]:.1f}件）')])
    w=tai(i);v,b=s['jido'][-1]/s['a0'][-2],med(i,lambda p:p['jido'][-1]/p['a0'][-2]);x,y=s['k']['#A05203']
    o+=block(*(('待つ子がいる','c') if w else ('待機児童はゼロ','a')),'子どものお金と、保育所の入りやすさ',f'保育所や児童相談所など、子どものためのお金は{Y1}年度に{oku(s["jido"][-1])}で、{Y0}年度の{oku(s["jido"][0])}から{inc(s["jido"][0],s["jido"][-1])}。'+(f'条件を満たしているのに保育所などに入れなかった子は、{n}の{gyo(i)}を合わせて{w:,}人です。' if w else f'国の数え方では、保育所などを待つ子は{n}の中にいません。'),[('14歳までの子ども1人あたり',f'年{yen(v)}（似た県の真ん中は{yen(b)}）。{gyo(i)}が使うお金は、別にあります'),('待機児童',f'{w:,}人（2026年4月1日）'),('生まれた赤ちゃん',f'{J0-1}年の{s["born"][0]:,}人から、{J1-1}年は{s["born"][-1]:,}人')])
    v,b=per(s,'eisei'),med(i,lambda p:per(p,'eisei'));x,y=s['k']['#I0920101'];r=krank('#I0920101',i)[0]
    o+=block(*(('医師は増えた','a') if kj('#I0920101',x,y)>0 else ('医師はほぼ同じ','')),'医療のお金と、医師の数',f'医療と健康には、{Y1}年度に{oku(s["eisei"][-1])}を使いました。医師の数は、住民10万人あたりで見ると、47の都道府県の中で多い方から{r}番目です。これは{k}全体の平均で、地域による差は、この数字では分かりません。',[('1人あたりの費用',f'年{yen(v)}（似た県の真ん中は{yen(b)}）'),('医師の数',f'住民10万人あたり、{KY["#I0920101"][0]}年の{x:.0f}人から、{KY["#I0920101"][1]}年は{y:.0f}人（全国は{JP["#I0920101"][1]:.0f}人）')])
    return o
# 決算の表の後に、知事や議員の額が大きく変わった県
PAYNOTE={13:['<b>いまの額は違います</b>：上の知事の額は、半分にしていた時のものです。減らす決まりは2026年7月31日で終わり、いまは月151万7,000円です。議員は2026年4月から月106万5,000円です。<a href="/ken/tokyo/kyuyo/">知事と都議の給与の記事</a>']}
def leader(i,n):
    s=S[i];c=s['c'];k=ku(n);m=lambda f:med(i,f);y=lambda v:f'{v/1e4:,.1f}万円';gi=lambda p:p['tot'][-1]/p['c']['giinsu'];r=1+sum(p['c']['y_chiji']>c['y_chiji'] for p in S.values());g=s['gikai'][-1]
    o=f'<h2>知事と議員には、いくらかかっている？</h2><div class="kn">{table([["",n,"似た県の真ん中"]]+[[a,y(c[f"y_{q}"]),y(m(lambda p:p["c"][f"y_{q}"]))] for a,q in (("知事の月の額","chiji"),("副知事の月の額","fuku"),("議長の月の額","gicho"),("議員の月の額","giin"))]+[["議員の定数",f"{c["giinsu"]}人",f"{m(lambda p:p["c"]["giinsu"]):.0f}人"],["いまの議員のうち女性",f"{c["giin_ima"]}人のうち{c["giin_josei"]}人（{c["giin_josei"]/c["giin_ima"]*100:.0f}%）",f"{m(lambda p:p["c"]["giin_josei"]/p["c"]["giin_ima"])*100:.0f}%"],["議員1人あたりの住民",ppl(gi(s)),ppl(m(gi))],[f"議会の費用（{Y1}年度）",oku(g),oku(m(lambda p:p["gikai"][-1]))],["議会の費用を住民1人あたりにすると",f"{g/s["tot"][N]*1000:,.0f}円",f"{m(lambda p:p["gikai"][-1]/p["tot"][N])*1000:,.0f}円"]],"num")}</div>'
    o+=f'<p>知事の月の額は、47の都道府県の中で{"いちばん多い" if r==1 else "いちばん少ない" if min(p["c"]["y_chiji"] for p in S.values())==c["y_chiji"] else f"多い方から{r}番目"}{"額" if r==1 or min(p["c"]["y_chiji"] for p in S.values())==c["y_chiji"] else ""}です。国の決算の表に載っている額で、このほかに年2回の期末手当などがあります。知事や議員が自分から減らしているときは、減らした後の額が載ることがあります。議員の人数は2025年12月31日の数字です。</p>'
    o+=f'<p>働く人は{c["n_total"]:,}人です。先生などの教育公務員が{c["n_kyoin"]:,}人、警察官が{c["n_keisatsu"]:,}人で、{k}庁などで働く一般の職員は{c["n_ippan"]:,}人です。'+(f'ほかに臨時の職員が{c["n_rinji"]:,}人います。' if c['n_rinji'] else '')+'</p>'
    o+=''.join(f'<p>{x}</p>' for x in PAYNOTE.get(i,[]))
    return o+'<p>金額に見合う仕事かどうかは、この数字だけでは分かりません。議会での質問や、議員が出した条例の案、知事の約束の進み具合とあわせて見る必要があります。</p>'
# 災害で、お金の動きが大きく変わった県
FUKKO='東日本大震災からの復興の事業があったため、10年前のお金はふだんよりずっと大きい額です。使ったお金や国からの補助が減ったのは、おもに復興の工事が進んで終わったためと考えられます。'
WARN={3:FUKKO,4:FUKKO,7:'東日本大震災と原発事故からの復興の事業があり、お金の動きがほかの県と大きく違います。避難している人がいるため、住民票のある人数と、実際に住む人数も違います。',17:'2024年1月に能登半島地震があり、2024年度は災害の復旧や被災した人の支援で、入ったお金も使ったお金もふだんよりずっと大きくなりました。',43:'2016年4月に熊本地震があり、その後の数年は災害の復旧で使ったお金がふくらみました。'}
def page(i):
    n=PREF[i-1];k=ku(n);s=S[i];P=[S[j] for j in PEER[i]];t=s['tot'];I,U=s['in_'],s['out'];d=t[-1]-t[0];js=[suii.judge(s,x)[0] for x in suii.ITEMS];g=s['c']['general'];m=gyo(i)
    top3=sorted(((f(s)[-1],a) for a,_,f in OUT if a!='そのほか'),reverse=True)[:3];x,y=s['k']['#K06101']
    pts=[f'人口は<b>{t[-1]:,}人</b>。{J0}年から{abs(d)/t[0]*100:.1f}%{"増えた" if d>0 else "減った"}',f'{Y1}年度に使ったお金は<b>{oku(U[-1])}</b>。住民1人あたり{yen(per(s,"out"))}で、多い順に{"、".join(f"「{a}」" for _,a in top3)}',f'入ったお金{oku(I[-1])}のうち、使い道が決まっているのは{(I[-1]-g)/I[-1]*100:.0f}%、{k}が使い道を決めるのは{g/I[-1]*100:.0f}%',f'借金の残りは{oku(s["sha"][-1])}（1人あたり{yen(per(s,"sha"))}）、貯金は{oku(s["cho"][-1])}（同じく{yen(per(s,"cho"))}）',f'人口とお金の{len(js)}つの数字のうち、10年で良くなったのは{js.count(1)}つ、きびしくなったのは{js.count(-1)}つ',f'犯罪の数は、住民1,000人あたり{x:.1f}件（{KY["#K06101"][0]}年）から{y:.1f}件（{KY["#K06101"][1]}年）']
    warn=f'<p><b>読むときの注意</b>：{WARN[i]}</p>' if i in WARN else ''
    body=f'<h2>この10年で、良くなった？ きびしくなった？</h2>{fix(suii.card(s,n,P,warn),n)}{duty(i,n)}{people(i,n)}{money_in(i,n)}{free(i,n)}{money_out(i,n)}{result(i,n)}{leader(i,n)}'
    body+=f'<h2>自分で確かめるには？</h2><ul><li><b>何をして、どんな結果だったか</b>：{n}のサイトで「主要施策の成果」や「事業評価」をさがす</li><li><b>むだを指摘されていないか</b>：「決算審査意見書」「包括外部監査」「監査結果」をさがす</li><li><b>意見を届けたい</b>：意見募集（パブリックコメント）、議員への相談、{k}議会への請願や陳情が使えます</li></ul>'
    ts=sorted((r for r in ranking.T if r['pref']==i),key=lambda r:-r['pop']);cs=[r for r in ts if r['name'] in CITY and own(r)]
    from cities import CITIES
    from layout import cityindex,cards
    from ken_kiji import KEN
    ar=[x for c in KEN if c['name']==n for x in c['arts']]
    a=[c for c in CITIES if c['name'] in {r['name'] for r in cs}]
    bc=[('トップ','/'),('都道府県','/ken/'),(n,None)]
    h=f'''<article><div class="head hr"><div class="w">{crumbs(bc)}<div class="in"><header class="ah"><h1>{n}は良くなっている？ 人口とお金の10年</h1><p class="ld">{n}の人口、入ってきたお金、使ったお金の内訳と10年の動きをまとめました。{k}の仕事が{m}とどう違うか、犯罪や医師の数がどう変わったかも読めます。</p><p class="n"><time datetime="{CHECKED}">{jd(CHECKED)}</time>に確認</p></header></div></div></div>
<div class="w read"><div class="intro"><div class="sum"><p>{n}のポイント</p><ul>{"".join(f"<li>{z}</li>" for z in pts)}</ul></div></div>{f'<section class="kk"><h2>{n}の記事</h2>{cards(ar,False)}</section>' if ar else ''}@@TOC@@<div class="main"><div class="body">@@BODY@@</div>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{b}</a></li>' for b,u in SRC)}</ul><p class="n">国が公表した数字から、このサイトで計算し、文章も数字から自動で組み立てました。金額は普通会計（国民健康保険、水道、病院などの会計を除く）です。1人あたりの額は、{Y1+1}年1月1日の人口で割りました。</p></section></div></div></article>
<div class="w">{f'<section class="more"><h2>{n}で、記事を読めるまち</h2>{cityindex(a)}</section>' if a else ''}<section class="more" id="machi"><h2>{n}の{len(ts)}のまちも、数字で読めます</h2><ul class="names">{"".join(f'<li><a href="/machi/{r["code"][:5]}/">{r["name"]}<small>{r["pop"]:,}人</small></a></li>' for r in ts[:12])}</ul><p><a class="go" href="/machi/p{i}/">{len(ts)}のまちをすべて見る</a></p></section>
<section class="more"><h2>{n}と人口が近い都道府県</h2><ul class="names">{"".join(f'<li><a href="{url(j)}">{PREF[j-1]}<small>{S[j]["tot"][-1]:,}人</small></a></li>' for j in PEER[i])}</ul><p><a href="/ken/">47の都道府県を比べる</a></p></section></div>'''
    return url(i),f'{n}の人口・歳入・歳出の内訳と10年の推移｜まちの今',f'{n}の人口の内訳、歳入と歳出の内訳、10年の推移を、人口の近い都道府県と比べました。{k}と{m}の仕事の違い、借金と貯金、犯罪や医師の数、知事の給与も分かります。',h,body,bc
def names():return ''.join(f'<h3>{a}</h3><ul class="names">{"".join(f"<li><a href={chr(34)}{url(i)}{chr(34)}>{PREF[i-1]}</a></li>" for i in range(x,y+1))}</ul>' for a,x,y in AREA)
def index():
    bc=[('トップ','/'),('都道府県',None)];g=lambda s:(s['tot'][-1]/s['tot'][0]-1)*100
    cols=[('人口',lambda s:s['tot'][-1],lambda v:f'{v:,}人'),(f'{J0}年からの増減',g,lambda v:f'{"+" if v>0 else "−"}{abs(v):.1f}%'),('1人あたりの支出',lambda s:per(s,'out'),yen),('1人あたりの借金',lambda s:per(s,'sha'),yen),('1人あたりの貯金',lambda s:per(s,'cho'),yen),('税金の割合',lambda s:s['zei'][-1]/s['in_'][-1]*100,lambda v:f'{v:.1f}%'),('犯罪の数',lambda s:s['k']['#K06101'][1],lambda v:f'{v:.1f}件'),('医師の数',lambda s:s['k']['#I0920101'][1],lambda v:f'{v:.0f}人'),('知事の月の額',lambda s:s['c']['y_chiji'],lambda v:f'{v/1e4:.1f}万円')]
    tb='<div class="t"><table class="num" id="kt"><thead><tr><th>都道府県</th>'+''.join(f'<th>{a}</th>' for a,*_ in cols)+'</tr></thead><tbody>'+''.join(f'<tr><th><a href="{url(i)}">{PREF[i-1]}</a></th>'+''.join(f'<td data-n="{f(S[i]):.4f}">{w(f(S[i]))}</td>' for _,f,w in cols)+'</tr>' for i in S)+'</tbody></table></div>'
    up=sorted(S,key=lambda i:-g(S[i]));u=[i for i in up if g(S[i])>0];tot=lambda k:sum(s[k][-1] for s in S.values())
    big=sorted(((sum(f(s)[-1] for s in S.values()),a,b) for a,b,f in OUT if a!='そのほか'),reverse=True)
    return '/ken/','47都道府県の人口とお金の10年を比べる｜まちの今','47都道府県の人口、歳入、歳出の内訳と10年の動き、借金と貯金、犯罪や医師の数、知事の給与を比べられます。都道府県と市区町村の仕事の違いも説明します。',f'''<div class="head hr"><div class="w">{crumbs(bc)}<div class="in"><div class="themehead"><h1>あなたの都道府県は、良くなっている？</h1><p>47の都道府県に1ページずつあります。人口、入ってきたお金、使ったお金の内訳と10年の動きを、人口の近い所と比べて読めます。</p><p class="n"><time datetime="{CHECKED}">{jd(CHECKED)}</time>に確認</p></div></div></div></div>
<div class="w machi"><section class="kens"><h2>都道府県を選ぶ</h2>{names()}</section>
<section><h2>都道府県と市区町村、仕事はどう違う？</h2><div class="body data"><p>同じ「役所」でも、受け持つ仕事が違います。困ったときや意見を言いたいときは、どちらの仕事かを知っておくと早く進みます。</p>{table([['こんなとき','都道府県の仕事','市区町村の仕事'],['学校','高校、特別支援学校。小中学校の先生の給与','小中学校の校舎と給食、図書館'],['安全','警察、交番、信号機、運転免許','消防、救急（東京23区は都）、避難所'],['道と川','まちとまちを結ぶ道、大きな川の堤防','家の前の道の多く、小さな水路'],['医療','病院のベッドの計画、救急の体制、難病の医療費','予防接種、健診、休日の診療所'],['子ども','児童相談所、保育所の費用の一部','保育所の申し込み、子どもの医療費の助成'],['お年寄り','介護保険や75歳以上の医療の費用の一部','介護の認定と窓口'],['くらし','パスポート、消費生活センター（市にもある）','住民票、ごみ、国民健康保険の窓口']])}<p class="n">政令指定都市などの大きな市は、都道府県の仕事の一部も受け持ちます。小中学校の先生の給与、児童相談所、保健所などです。</p>
<p>47の都道府県が{Y1}年度に使ったお金は、合わせて{oku(tot("out"))}です。多い順に、{"、".join(f"「{a}」（{oku(v)}）" for v,a,_ in big[:4])}でした。</p></div></section>
<section><h2>47の都道府県を比べる</h2><p>人口は{J1}年1月1日、お金は{Y1}年度の決算です。{f"{J0}年より人口が増えたのは、{'、'.join(PREF[i-1] for i in u)}だけです。" if 0<len(u)<8 else ""}</p>{tb}<p class="n">犯罪の数は住民1,000人あたり（{KY["#K06101"][1]}年）、医師の数は住民10万人あたり（{KY["#I0920101"][1]}年）です。税金の割合は、入ってきたお金のうちの割合です。知事の月の額は国の決算の表の数字で、自分から減らしている場合は、減らした後の額が載ることがあります。東京都は、23区の消防などの市の仕事も受け持つため、お金の額をそのまま比べられません。</p></section>
<section class="more"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{a}</a></li>' for a,u in SRC)}</ul></section></div><script src="/assets/ken.js?v=__VER__" defer></script>''',bc
def pages():
    yield (*index(),CHECKED)
    for i in S:yield (*page(i),CHECKED)
