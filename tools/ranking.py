"""比較とランキングのページ（/ranking/）。全国の市区町村の数字は tools/data/ranking.json（tools/ranking_data.py で作る）。順位と点数は計算で出す。
年度が変わったら、YEAR の説明と SRC を直す。一覧のしぼり込みは tools/assets/rank.js。"""
import json,os
CHECKED='2026-12-25'
RAW=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/ranking.json'))
SRC=[('地方公共団体の主要財政指標一覧 令和7年度（総務省）','https://www.soumu.go.jp/iken/zaisei/02zaisei07_04000143.html'),
('市町村別決算状況調 令和6年度（総務省）','https://www.soumu.go.jp/iken/zaisei/r06_shichouson.html'),
('住民基本台帳に基づく人口、人口動態 令和8年1月1日（総務省）','https://www.soumu.go.jp/main_sosiki/jichi_gyousei/daityo/jinkou_jinkoudoutai-setaisuu.html'),
('保育所等関連状況取りまとめ 令和8年4月1日（こども家庭庁）','https://www.cfa.go.jp/policies/hoiku/torimatome/r8'),
('一般廃棄物処理実態調査 令和6年度（環境省）','https://www.env.go.jp/recycle/waste_tech/ippan/r6/index.html')]
PREF='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
SEIREI='札幌市 仙台市 さいたま市 千葉市 横浜市 川崎市 相模原市 新潟市 静岡市 浜松市 名古屋市 京都市 大阪市 堺市 神戸市 岡山市 広島市 北九州市 福岡市 熊本市'.split()
SIZE=['政令指定都市','人口30万人以上の市','人口10万〜30万人','人口5万〜10万人','人口1万〜5万人','人口1万人未満','東京23区']
CITY={'東川町':'higashikawa','福津市':'fukutsu','明石市':'akashi','印西市':'inzai','流山市':'nagareyama','江東区':'koto','横浜市':'yokohama','大阪市':'osaka','神戸市':'kobe','京都市':'kyoto','さいたま市':'saitama','名古屋市':'nagoya','札幌市':'sapporo','福岡市':'fukuoka','川崎市':'kawasaki','世田谷区':'setagaya','千代田区':'chiyoda','港区':'minato','那覇市':'naha','鳥取市':'tottori','長崎市':'nagasaki','琴浦町':'kotoura','宝塚市':'takarazuka','江戸川区':'edogawa','足立区':'adachi','練馬区':'nerima','大田区':'ota','佐倉市':'sakura'}
# id, 見出し, 小さいほど良いか, 小数の桁, 単位, いつの数字か, 説明, 財政の項目か
ITEMS=[
('sogo','財政の総合',False,1,'点','2024年度と2025年度の決算','財政の6項目のそれぞれで、全国の市町村の何%より良いかを出し、平均した点数です。100点に近いほど余裕があります。このサイト独自の点数です。',True),
('jiyu','毎年必ず出ていくお金の少なさ',True,1,'%','2025年度の決算','毎年決まって入り、使い道をまちが決めるお金（税金や地方交付税など）のうち、給与、福祉、借金の返済などに毎年必ず出ていく割合です。95%なら、新しいことに使えるのは100円のうち5円です。低いほど余裕があります。100%を超えると、入るお金より必ず出ていくお金の方が多くなります。正式には「経常収支比率」といいます。',True),
('hensai','借金の返済の軽さ',True,1,'%','2025年度の決算','収入に対する、借金の返済の重さです。18%以上になると、借金をするのに国や都道府県の許可が必要になります。マイナスは、返済より国などからの手当てのほうが多い状態です。正式には「実質公債費比率」といいます。',True),
('shorai','将来の負担の軽さ',True,1,'%','2025年度の決算','これから払う借金などが、1年の収入の規模に対してどれくらいあるかです。「負担なし」は、ためたお金などで返せる計算になる状態です。正式には「将来負担比率」といいます。',True),
('shakkin','1人あたりの借金の少なさ',True,1,'万円','2024年度の決算','市区町村の借金を、住んでいる人の数で割った額です。政令指定都市は、県に代わって道路なども受け持つため、額が大きくなりやすいです。',True),
('chokin','1人あたりの貯金の多さ',False,1,'万円','2024年度の決算','積み立てた基金を、住んでいる人の数で割った額です。災害や不景気で収入が減ったときの備えになります。人口が少ない町や村は、額が大きくなりやすいです。',True),
('zaisei','自前でまかなう力',False,2,'','2025年度','必要なお金を、自分の税収などでどれだけまかなえるかを表します。1に近いほど、また1を超えるほど力があります。大きな工場や発電所がある町や村は、高くなりやすいです。正式には「財政力指数」といいます。',True),
('taiki','待機児童の少なさ',True,2,'%','2026年4月1日','保育所などに申し込んだ子どものうち、条件を満たしているのに入れなかった子の割合で順位を付けています。希望の園に入れず待っている子の一部は、国の決まりで数に入りません。ゼロでも、だれもが希望どおりに入れたという意味ではありません。',False),
('jinko','人口の増え方',False,2,'%','2025年の1年間','住民の数の増減です。引っ越しと、生まれた人、亡くなった人の数で決まります。増えている街では、保育所や学校が足りなくなることもあります。',False),
('gomi','ごみの少なさ',True,0,'g','2024年度','1人が1日に出したごみの量です。お店や会社のごみも含むため、働く人や観光客が多い街は多くなります。東京23区は、23区をまとめて集計しているため入れていません。',False)]
def size(r):
    n,p=r[2],r[3]
    if r[1]==13 and n.endswith('区'):return 6
    return 0 if n in SEIREI else 1 if p>=3e5 else 2 if p>=1e5 else 3 if p>=5e4 else 4 if p>=1e4 else 5
def better(vals,low):
    """値ごとに、ほかの自治体の何%より良いか（同じ値は半分ずつ数える）"""
    k=sorted((-v if low else v) for v in vals);import bisect
    def f(v):
        v=-v if low else v;a,b=bisect.bisect_left(k,v),bisect.bisect_right(k,v)
        return (a+(b-a-1)/2)/(len(k)-1)*100
    return f
T=[]  # 自治体ごとの dict。v は ITEMS の順の値
for r in RAW:
    code,pref,name,pop,zai,jiyu,hen,sho,sha,cho,tai,ap,jin,gomi=r
    T.append(dict(code=code,pref=pref,name=name,pop=pop,size=size(r),tai=tai,v=[None,jiyu,hen,sho,sha,cho,zai,round(tai/ap*100,2) if ap else 0.0,jin,gomi]))
WARDS=[t for t in T if t['size']==6];MUNI=[t for t in T if t['size']!=6]
for pool in (MUNI,WARDS):
    fs=[better([t['v'][i] for t in pool],ITEMS[i][2]) for i in range(1,7)]
    for t in pool:t['v'][0]=round(sum(f(t['v'][i]) for i,f in enumerate(fs,1))/6,1)
def pool(i,t=None):
    """その項目で比べる相手。財政は、市町村と東京23区を分ける"""
    base=(WARDS if t and t['size']==6 else MUNI) if ITEMS[i][7] else T
    return [x for x in base if x['v'][i] is not None]
def rank(i,t,p=None):
    p=p or pool(i,t);s=-1 if ITEMS[i][2] else 1;return 1+sum(s*x['v'][i]>s*t['v'][i] for x in p),len(p)
def show(i,t):
    v=t['v'][i];id_,_,_,d,u=ITEMS[i][:5]
    if v is None:return '数字なし'
    if id_=='shorai' and v==-1:return '負担なし'
    if id_=='taiki':return f'{t["tai"]}人'
    v=round(v,d)+0.0;s='+' if id_=='jinko' and v>0 else ''
    return f'{s}{v:,.{d}f}{u}'
def kurabe(name,ids='jiyu hensai shakkin chokin taiki jinko gomi'):
    """記事に入れる「同じ大きさのまちと比べる」表。真ん中は、並べたときにちょうど中央の値"""
    from layout import table
    import statistics
    t=[x for x in T if x['name']==name and own(x)][0];rows=[['くらべること',name+'（良い方からの順位）',f'同じ大きさの{sum(x["size"]==t["size"] for x in T)}のまちの真ん中']]
    for k in ids.split():
        i=[x[0] for x in ITEMS].index(k);p=[x for x in T if x['size']==t['size'] and x['v'][i] is not None]
        if t['v'][i] is None or not p:continue
        r,n=rank(i,t,p);m=dict(v=[None]*len(ITEMS));m['v'][i]=statistics.median(x['v'][i] for x in p);same=sum(x['v'][i]==t['v'][i] for x in p)
        rows.append([ITEMS[i][1],f'{show(i,t)}（{r}位{f"、同じ値が{same}" if same>9 else ""}）',f'{m["v"][i]:.2f}%' if k=='taiki' else show(i,m)])
    return table(rows)
def client():
    """rank.js が読むデータ"""
    return json.dumps(dict(pref=PREF,size=SIZE,items=[dict(id=x[0],name=x[1],low=x[2],d=x[3],u=x[4],when=x[5],text=x[6],fin=x[7]) for x in ITEMS],
      city={t['code']:CITY[t['name']] for t in T if t['name'] in CITY and own(t)},rows=[[t['code'],t['pref'],t['name'],t['pop'],t['size'],t['tai'],*t['v']] for t in T]),ensure_ascii=False,separators=(',',':'))
def own(t):return t['name'] in CITY and dict(大田区=13).get(t['name'],t['pref'])==t['pref']
def label(t):return f'{t["name"]}<small>{PREF[t["pref"]-1]}</small>'
def li(i,t,p):
    r,_=rank(i,t,p);return f'<li><span class="no">{r}<small>位</small></span><span class="nm">{label(t)}</span><b>{show(i,t)}</b></li>'
def top(i=0,n=20):
    p=pool(i);return ''.join(li(i,t,p) for t in sorted(p,key=lambda t:-t['v'][i])[:n])
def bysize():
    o=''
    for s,n in enumerate(SIZE):
        p=sorted((t for t in T if t['size']==s),key=lambda t:-t['v'][0]);f=lambda l:'、'.join(f'{t["name"]}（{PREF[t["pref"]-1]}、{t["v"][0]:.1f}点）' if s!=6 else f'{t["name"]}（{t["v"][0]:.1f}点）' for t in l)
        o+=f'<div><dt>{n}<small>{len(p)}のまち</small></dt><dd><b>点数が高い3つ</b>{f(p[:3])}</dd><dd class="bad"><b>点数が低い3つ</b>{f(p[:-4:-1])}</dd></div>'
    return o
def ours():
    """記事のある自治体の、強い項目と苦しい項目"""
    o=''
    for t in sorted((t for t in T if own(t)),key=lambda t:(t['size']==6,-t['v'][0])):
        q=[]
        for i in range(1,len(ITEMS)):
            if t['v'][i] is None:continue
            q.append((better([x['v'][i] for x in pool(i,t)],ITEMS[i][2])(t['v'][i]),i))
        q.sort();f=lambda l:'、'.join(f'{ITEMS[i][1]}（{show(i,t)}、{rank(i,t)[0]:,}位）' for _,i in l)
        r,n=rank(0,t);o+=f'<div><dt><a href="/{CITY[t["name"]]}/">{t["name"]}</a><small>財政の総合 {"23区で" if t["size"]==6 else ""}{r:,}位（{t["v"][0]:.1f}点）</small></dt><dd><b>順位が高い項目</b>{f(q[:-3:-1])}</dd><dd class="bad"><b>順位が低い項目</b>{f(q[:2])}</dd></div>'
    return o
