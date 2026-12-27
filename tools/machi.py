"""全国の市区町村ごとの数字のページ（/machi/<5けたの団体コード>/）と、都道府県ごとの一覧（/machi/p<番号>/）、入口（/machi/）。
数字は tools/data/machi.json（tools/machi_data.py で作る）と tools/data/ranking.json。文章は数字から組み立てる。
比べる相手は、同じ種類（政令指定都市、東京23区、保健所を持つ市、そのほかの市、町と村）の中で、人口が近い30のまち。年度が変わったら Y0〜Y2 の説明と SRC を直す。"""
import json,math,os,statistics
import ken,okane,ranking,suii
from ranking import PREF,SEIREI,CITY,own
from layout import table,crumbs,jd,cicon,cityindex
CHECKED='2026-12-26'
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/machi.json'));C={c:i for i,c in enumerate(D['cols'])}
YOMI=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/yomi.json'))  # まちの読みがな（tools/yomi_data.py）
Y2,Y1,Y0=2024,2023,2022
SRC=okane.SRC+[('市町村別決算状況調 令和6年度（総務省）','https://www.soumu.go.jp/iken/zaisei/r06_shichouson.html'),('同 令和5年度','https://www.soumu.go.jp/iken/zaisei/r05_shichouson.html'),('同 令和4年度','https://www.soumu.go.jp/iken/zaisei/r04_shichouson.html')]+suii.SRC[:1]+suii.SRC[2:]+ranking.SRC[:1]+ranking.SRC[2:]
HOKENJO=set('函館市 旭川市 青森市 八戸市 盛岡市 秋田市 山形市 福島市 郡山市 いわき市 水戸市 宇都宮市 前橋市 高崎市 川越市 川口市 越谷市 船橋市 柏市 八王子市 横須賀市 富山市 金沢市 福井市 甲府市 長野市 松本市 岐阜市 豊橋市 岡崎市 豊田市 一宮市 大津市 豊中市 高槻市 枚方市 八尾市 寝屋川市 吹田市 東大阪市 姫路市 尼崎市 明石市 西宮市 奈良市 和歌山市 鳥取市 松江市 倉敷市 呉市 福山市 下関市 高松市 松山市 高知市 久留米市 長崎市 佐世保市 大分市 宮崎市 鹿児島市 那覇市 小樽市 町田市 藤沢市 茅ヶ崎市 四日市市'.split())
KIND={'s':'政令指定都市','w':'東京23区','h':'保健所を持つ市','c':'市','t':'町と村'}
# 使い道。id: (名前, 中身の説明, 多いときの考えられる理由, 聞いてみたいこと)
USE={
'jido':('子ども','保育所、児童手当、医療費の助成、学童など','保育所に通う子が多い、独自の給付がある、施設を建てている','増えた分で、待つ人は減ったか。使った人は何人か'),
'rojin':('高齢者','介護保険や後期高齢者医療への支出、生きがいづくりなど','高齢者の割合が高い、施設を建てている','介護の予防に使ったお金で、介護が必要な人の割合は変わったか'),
'shakai':('障害のある人・福祉全般','障害福祉サービス、国民健康保険への支出、給付金など','国の給付金の配り方、障害福祉サービスを使う人の多さ','給付金は届くべき人に届いたか。事務にかかった費用はいくらか'),
'seiho':('生活保護','生活費、住まい、医療の費用','収入の少ない世帯や、ひとり暮らしの高齢者が多い','仕事や暮らしを立て直す支援に、何人がつながったか'),
'kenko':('健康・衛生','健診、予防接種、保健所、病院への支出など','市立や町立の病院を支えている、保健所を受け持っている','健診を受けた人の割合は上がったか。病院の赤字を減らす計画は進んでいるか'),
'seiso':('ごみ','集める、燃やす、リサイクルする費用','焼却場の建てかえや修理、住まいが広い範囲に散らばっている','ごみ1トンあたりの費用はいくらか。近くのまちと一緒に処理できないか'),
'kyoiku':('学校・図書館・スポーツ','小中学校、給食、図書館、公民館、体育館など','校舎の建てかえ、小さな学校が多い、市立の高校や大学がある','建てる費用と毎年の費用は、それぞれいくらか。使う人は増えたか'),
'doboku':('道路・公園・まちづくり','道路、公園、下水道、駅前の再開発など','雪かき、大きな再開発、面積が広い','工事で使う人や通る人はどれだけ増える見込みか。直す費用は後でいくらかかるか'),
'shobo':('消防・救急','消防署、救急車、消防団など','面積が広く署を多く置いている、車両や無線を買いかえた','救急車が着くまでの時間は短くなったか'),
'sangyo':('農業・お店・観光','農林水産業と商工業への支援、観光など','農業や漁業が盛ん、企業への貸し付け、商品券の発行','補助を受けた店や人の売り上げは伸びたか。商品券の事務費はいくらか'),
'somu':('役所の運営','庁舎、システム、税の事務、貯金への積み立てなど','ふるさと納税の返礼品と事務費、貯金への積み立て、庁舎の建てかえ','積み立てを除くといくらか。返礼品と手数料を引いて、いくら手元に残ったか'),
'gikai':('議会','議員の報酬、議会の事務など','人口が少ないと、1人あたりは高く出る','議員は何回質問し、条例をいくつ提案したか'),
'kosaihi':('借金の返済','学校や道路などを作ったときの借金の返済','昔の大きな工事や、過去の赤字の返済が続いている、早めにまとめて返した','返済の山はいつまで続くか。新しい借金は返す額より少ないか'),
'saigai':('災害の復旧','壊れた道路や施設を直す費用','',''),
'other':('そのほか','仕事の支援、公営企業への支出など','','')}
PARTS=dict(kenko=lambda g:g('eisei')-g('seiso'),sangyo=lambda g:g('nogyo')+g('shoko'))
def vals(y):
    g=lambda k:y[C[k]] or 0
    o={k:PARTS[k](g) if k in PARTS else g(k) for k in USE if k!='other'};o['other']=g('out')-sum(o.values());return o
R={}
for t in ranking.T:
    d=D['rows'][t['code']];y=d['y'];a=d['age'];n=t['name']
    k='w' if t['size']==6 else 's' if n in SEIREI else 'h' if n in HOKENJO else 'c' if n.endswith('市') else 't'
    m=R[t['code']]=dict(t=t,c=t['code'],k=k,y=y,name=n,full=PREF[t['pref']-1]+n,url=f'/machi/{t["code"][:5]}/',pops=[x[C['pop']] for x in y],use=[vals(x) for x in y],age=a,mv=d['mv'],gomi=d['gomi'])
    m['kids'],m['old'],m['school']=sum(a[:3]),sum(a[13:]),a[1]+a[2]
    m['per']=[{u:v/p*1000 for u,v in w.items()} for w,p in zip(m['use'],m['pops'])]  # 1人あたり（円）
    g=lambda key,i=2,y=y:y[i][C[key]] or 0
    m['g']=g;p=m['pops'][2]
    m['out']=[g('out',i)/m['pops'][i]*1000 for i in range(3)]
    m['x']=dict(kid=g('jido')/m['kids']*1000 if m['kids'] else None,old=g('rojin')/m['old']*1000,school=(g('kyosomu')+g('sho')+g('chu')+g('kyushoku'))/m['school']*1000 if m['school'] else None,
      lib=(g('shakyo')+g('taiiku'))/p*1000,staff=g('shokuin')/p*1000,jinken=g('jinken')/p*1000,giin=g('giin')/p*1000,zei=g('zei')/p*1000,sha=g('sha')/p*1000,cho=g('cho')/p*1000,seiso=g('seiso')/p*1000,grow=m['out'][2]/m['out'][1]*100-100,gomi=m['gomi'][1] and m['gomi'][1][0],rec=m['gomi'][1] and m['gomi'][1][1],soc=(m['mv'][2]-m['mv'][3])/t['pop']*100)
for m in R.values():
    l=[x for x in R.values() if x['k']==m['k'] and x is not m]
    m['peers']=sorted(l,key=lambda x:abs(math.log(x['pops'][2]/m['pops'][2])))[:30]
ALLOLD=statistics.median(m['old']/sum(m['age']) for m in R.values())
med=lambda m,f:(lambda l:statistics.median(l) if l else None)([v for v in map(f,m['peers']) if v is not None])
def yen(v):
    """1人あたりの額。1万円以上は「3.5万円」、下は「2,310円」"""
    if abs(v)>=9995:return f'{v/1e4:,.1f}万円'
    return f'{round(v,-1 if abs(v)>=100 else 0)+0:,.0f}円'
def oku(sen):
    """千円の値を、億円や万円にする"""
    v=abs(sen)
    if v>=1e9:
        q=round(v/1e5);return f'{q//10000}兆{q%10000:,}億円' if q%10000 else f'{q//10000}兆円'
    return f'{v/1e5:,.0f}億円' if v>=9.95e6 else f'{v/1e5:,.1f}億円' if v>=1e5 else f'{v/10:,.0f}万円'
pct=lambda a,b:(a/b-1)*100
def cmpw(p,near='ほぼ同じ'):return near if abs(p)<5 else f'{abs(p):.0f}%'+('多い' if p>0 else '少ない')
def ratio(a,b):
    """似たまちとの差。3倍を超えるときは倍率で出す"""
    if not b:return '比べる数字なし'
    return f'{a/b:.1f}倍' if a/b>=3 else cmpw(pct(a,b))
def ud(p):return '横ばい' if abs(p)<.5 else f'{abs(p):.1f}%'+('増' if p>0 else '減')
def flags(m):
    """似たまちより目立って多い使い道と、少ない使い道"""
    hi,lo=[],[];n=len(m['peers'])
    for u in USE:
        if u in('saigai','other'):continue
        f=dict(jido=lambda x:x['x']['kid'],rojin=lambda x:x['x']['old']).get(u,lambda x:x['per'][2][u]);v,b=f(m),med(m,f)  # 子どもと高齢者は、使う人の数で割って比べる
        if not b or v is None:continue
        above=sum((f(x) or 0)>v for x in m['peers']);r=v/b
        if r>=1.25 and above<=n*.2 and v-b>=1000:hi.append((v-b,u,v,b,above+1))
        if r<=.8 and above>=n*.8 and b-v>=1000 and u not in('kosaihi','seiho','gikai'):lo.append((b-v,u,v,b,n-above+1))
    k=lambda z:-z[0]*HEAD(m,z[1])
    return sorted(hi,key=k),sorted(lo,key=k)
UNIT=dict(jido='14歳までの子ども1人',rojin='65歳以上の人1人')
HEAD=lambda m,u:dict(jido=m['kids'],rojin=m['old']).get(u,m['pops'][2])
bar=lambda name,v,b,f=yen:(lambda mx:'<div class="bs"><div class="me"><span>'+name+f'</span><span><i style="width:{max(v/mx*100,.5):.1f}%"></i></span><b>{f(v)}</b></div><div><span>似たまち</span><span><i style="width:{max(b/mx*100,.5):.1f}%"></i></span><b>{f(b)}</b></div></div>')(max(v,b) or 1)
def block(st,cls,h,t,dl=()):return f'<div class="pl"><span class="st {cls}">{st}</span><b>{h}</b><p>{t}</p>'+(f'<dl>{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a,b in dl)}</dl>' if dl else '')+'</div>'
def effect(m):
    """お金と結果を並べて見る"""
    o='';x=m['x'];me=lambda k:med(m,lambda z:z['x'][k]);t=m['t'];n=m['name']
    if m['gomi'][1] and x['seiso']>0 and me('seiso') and me('gomi'):
        cost,amt=pct(x['seiso'],me('seiso')),pct(x['gomi'],me('gomi'));p=m['gomi'][0]
        hi,big=cost>=5,amt>=5;low,small=cost<=-5,amt<=-5
        s=('費用は多め、量も多め','c','ごみの量そのものを減らすと、費用も下げられる余地があります。') if hi and big else ('費用は多め、量は少なめ','b','ごみは減らせているのに、費用は高めです。焼却場の建てかえや修理がないか、集め方に無理がないかを確かめたい所です。') if hi and small else ('費用は多め','b','量は似たまちと同じくらいなのに、費用は高めです。施設の工事か、集める費用かで、意味が変わります。') if hi else ('費用は少なめ、量も少なめ','a','少ない費用で、ごみも少なくできています。') if low and small else ('費用は少なめ、量は多め','b','いまの費用は抑えられていますが、量は多めです。施設が古くなると、建てかえの費用がまとまって出ることがあります。') if low and big else ('費用は少なめ','a','似たまちと同じくらいの量を、少ない費用で処理しています。') if low else ('似たまちと同じくらい','','費用は、似たまちとほとんど変わりません。')
        if dis(m) and x['seiso']>me('seiso')*1.5:s=('災害の年','b','災害で出たごみの片づけの費用が入っているとみられます。ふだんの年の費用は、この数字では比べられません。')
        dl=[('1人あたりの費用',f'年{yen(x["seiso"])}（似たまちの真ん中は{yen(me("seiso"))}）'),('1人が1日に出す量',f'{x["gomi"]:,}g（似たまちの真ん中は{me("gomi"):,.0f}g）'+(f'。前の年は{p[0]:,}gで、{abs(x["gomi"]-p[0]):,}g{"増えました" if x["gomi"]>p[0] else "減りました"}' if p and p[0]!=x['gomi'] else ''))]
        if x['rec'] is not None:dl.append(('リサイクルした割合',f'{x["rec"]}%（似たまちの真ん中は{me("rec"):.1f}%）'+(f'。前の年は{p[1]}%' if p and p[1] is not None else '')))
        o+=block(*s[:2],'ごみの処理',s[2],dl)
    if x['kid'] and t['tai'] is not None and me('kid'):
        c=pct(x['kid'],me('kid'));w=t['tai'];ap=f'{w}人'
        s=('待つ子がいる','c',f'保育所などに申し込んで、条件を満たしているのに入れなかった子が{ap}います。'+('お金は似たまちより多めにかけているので、足りないのが場所か、働く人かを確かめたい所です。' if c>=5 else 'かけているお金は似たまちより少なめです。' if c<=-5 else '')) if w else ('待機児童はゼロ','a','国の数え方では、保育所などを待つ子はいません。'+('希望した園に入れず待っている子は、別に数えられています。')) 
        o+=block(*s[:2],'子どもへのお金と、保育所の入りやすさ',s[2],[('14歳までの子ども1人あたり',f'年{yen(x["kid"])}（似たまちの真ん中は{yen(me("kid"))}）'),('待機児童',f'{w}人（2026年4月1日）')])
    g=m['g'];d,c=g('sha')-g('sha',0),g('cho')-g('cho',0)
    s=('借金が減り、貯金が増えた','a','2年前と比べて、将来の負担は軽くなりました。ためたお金が、いま必要なサービスに回っているかも見どころです。') if d<=0<=c and (d or c) else ('借金が増え、貯金が減った','c','2年前より、将来の負担は重くなりました。何のための借金で、いつ返し終わるかを確かめたい所です。') if d>0>c else ('借金も貯金も増えた','b','借金をしながら、貯金もしています。貯金に使い道の計画があるかを確かめたい所です。') if d>0 else ('借金も貯金も減った','b','借金を返しながら、貯金も取りくずしています。このペースがいつまで続けられるかが見どころです。')
    sd=lambda v:f'{oku(v)}{"増" if v>0 else "減"}' if abs(v)>=10 else 'ほぼ同じ'
    o+=block(*s[:2],'借金と貯金',s[2],[('借金',f'{oku(g("sha"))}（2022年度から{sd(d)}）。1人あたり{yen(x["sha"])}で、似たまちの真ん中は{yen(me("sha"))}'),('貯金',f'{oku(g("cho"))}（2022年度から{sd(c)}）。1人あたり{yen(x["cho"])}で、似たまちの真ん中は{yen(me("cho"))}')])
    b,de,i,ou,_=m['mv'];s=('入ってくる人が多い','a',f'2025年は、引っ越してきた人が、出ていった人より{i-ou:,}人多くなりました。') if i>ou else ('出ていく人が多い','c',f'2025年は、出ていった人が、引っ越してきた人より{ou-i:,}人多くなりました。') if i<ou else ('出入りは同じ','b','2025年は、引っ越してきた人と出ていった人が同じ数でした。')
    o+=block(*s[:2],'住む人の動き',s[2]+'住みやすさのほか、仕事や大学の場所にも左右されます。',[('引っ越し',f'入ってきた人{i:,}人、出ていった人{ou:,}人'),('生まれた人と亡くなった人',f'生まれた人{b:,}人、亡くなった人{de:,}人')])
    return o
dis=lambda m:m['per'][2]['saigai']>=30000  # 災害の復旧に大きなお金を使った年
HINAN={'福島県'+n for n in '双葉町 大熊町 浪江町 富岡町 飯舘村 葛尾村'.split()}
def note(m):
    """ふつうに比べると読みちがえるまちへの注意"""
    s=[];v=m['per'][2]['saigai']
    if m['full'] in HINAN:s.append('原発事故による避難の影響で、住民票のある人数と、実際に住む人数が違います。1人あたりの数字は、実態と離れます。')
    if dis(m):s.append(f'2024年度は、災害で壊れた道路や施設を直す費用が、1人あたり{yen(v)}ありました。ふだんの年とは、お金の使い方が違います。')
    if m['pops'][2]<3000:s.append('人口が少ないため、工事や買いかえが1つあるだけで、1人あたりの額は大きく動きます。1年だけで判断せず、何年かの動きで見てください。')
    return ''.join(f'<p><b>読むときの注意</b>：{x}</p>' for x in s)
SIM={'s':'ほかの19の政令指定都市','w':'東京23区のほかの22区','h':'保健所を持ち、人口が近い30の市','c':'人口が近い30の市','t':'人口が近い30の町と村'}
def ten(m):
    """人口、歳入、歳出の内訳と10年の動き"""
    w=''
    if m['full'] in HINAN:w='<p><b>読むときの注意</b>：原発事故による避難の影響で、住民票のある人数と、実際に住む人数が違います。お金も、復興の事業や基金の出し入れで大きく動いています。良くなったかどうかを、この数字だけで決めることはできません。</p>'
    elif m['pops'][2]<3000:w='<p><b>読むときの注意</b>：人口が少ないため、数人の引っ越しや1つの工事だけでも、割合が大きく動きます。</p>'
    return suii.section(m['c'],m['name'],m['k'],[z['c'] for z in m['peers']],SIM[m['k']],w)+okane.section(m['c'],m['name'],m['k'])
def city(name):return ten(next(m for m in R.values() if m['name']==name and own(m['t'])))
def page(m,rank_n):
    n,g,x=m['name'],m['g'],m['x'];pn=len(m['peers']);me=lambda k:med(m,lambda z:z['x'][k]);t=m['t'];pf=PREF[t['pref']-1]
    sim=SIM[m['k']]
    mo=med(m,lambda z:z['out'][2]);hi,lo=flags(m);dv={u:m['use'][2][u]-m['use'][1][u] for u in USE if u!='other'};up=max(dv,key=dv.get);dn=min(dv,key=dv.get);do=g('out')-g('out',1);p=pct(m['out'][2],mo)
    un=lambda l:'、'.join(f'「{USE[z[1]][0]}」' for z in l)
    pts=[f'2024年度に使ったお金は<b>{oku(g("out"))}</b>。住民1人あたり{yen(m["out"][2])}で、似たまちの真ん中（{yen(mo)}）'+('と同じくらい' if abs(p)<5 else f'の{p/100+1:.1f}倍' if p>=200 else f'より{abs(p):.0f}%{"多い" if p>0 else "少ない"}'),
      f'前の年から{oku(do)}{"増えた" if do>0 else "減った"}{f"（{ud(pct(g('out'),g('out',1)))}）" if g('out')<g('out',1)*3 else ''}。'+(f'いちばん増えたのは「{USE[up][0]}」で{oku(dv[up])}' if do>0 else f'いちばん減ったのは「{USE[dn][0]}」で{oku(dv[dn])}'),
      (f'似たまちより目立って多いのは{un(hi[:3])}' if hi else '似たまちより目立って多い使い道はない')+(f'。少ないのは{un(lo[:3])}' if lo else ''),
      f'財政の点数は{t["v"][0]:.1f}点で、'+(f'東京23区の中で{ranking.rank(0,t)[0]}位' if m['k']=='w' else f'全国{rank_n:,}市町村の中で{ranking.rank(0,t)[0]:,}位')]
    # 使い道の表
    rows=[['使い道','1人あたり','似たまち','差','前の年から']]
    for u in sorted((u for u in USE if u!='other'),key=lambda u:-m['per'][2][u]):
        v,b,q=m['per'][2][u],med(m,lambda z:z['per'][2][u]),m['per'][1][u]
        if v<1 and b<1:continue
        rows.append([f'{USE[u][0]}<small>{USE[u][1]}</small>',yen(v),yen(b),ratio(v,b) if b>=50 else '―',ud(pct(v,q)) if q>=50 and v/q<3 else f'{v/q:.1f}倍' if q>=50 else '―'])
    body=ten(m)+f'<h2>1人あたりにすると、似たまちより多い？ 少ない？</h2><p>2024年度の決算を、住民1人あたりに直しました。「似たまち」は、{sim}の真ん中の額です。平均ではなく真ん中を使うのは、1つだけ飛びぬけたまちに引っぱられないようにするためです。</p>{table(rows,"num use")}{note(m)}<p>入ってきた市区町村の税金は、住民1人あたり{yen(x["zei"])}（会社が払った分を含む）。使った額との差は、国や{pf}からのお金、借金、貯金などでまかなっています。</p>'.replace('市区町村の税金',f'{"区" if m["k"]=="w" else n[-1]}の税金')
    # 受けられるサービス
    ro=lambda k:1+sum((z['x'][k] or 0)>x[k] for z in m['peers']);el=m['old']/sum(m['age'])*100
    body+='<h2>くらしの場面ごとに、いくら使われている？</h2><p>使う人の数で割ると、サービスの手厚さを比べやすくなります。</p>'
    if x['kid'] and me('kid'):body+=f'<h3>14歳までの子ども1人あたり</h3>{bar(n,x["kid"],me("kid"))}<p>保育所や学童、児童手当、子どもの医療費の助成などに使われています。{pn+1}のまちの中で、多い方から{ro("kid")}番目です。</p>'
    if x['school'] and me('school'):body+=f'<h3>小中学生の年ごろの子1人あたり（学校と給食）</h3>{bar(n,x["school"],me("school"))}<p>小中学校の運営、修理、給食などの費用です。校舎を建てかえた年は大きく増えます。多い方から{ro("school")}番目です。</p>'
    body+=f'<h3>65歳以上の人1人あたり</h3>{bar(n,x["old"],me("old"))}<p>介護保険や75歳以上の医療を支えるお金、見守りや集まりの場などです。{n}は、65歳以上の人が住民の{el:.0f}%です（全国の市区町村の真ん中は{ALLOLD*100:.0f}%）。</p>'
    if me('lib'):body+=f'<h3>図書館、公民館、スポーツの場（住民1人あたり）</h3>{bar(n,x["lib"],me("lib"))}<p>だれでも使える場所にかけているお金です。本を借りる、部屋を安く借りる、講座に出るといった形で使えます。</p>'
    body+=f'<h2>お金は、結果につながっている？</h2><p>使ったお金と、数字で分かる結果を並べました。評価はこのサイトの整理で、{n}や国の評価ではありません。</p>{effect(m)}'
    # 見直し
    body+=f'<h2>{"災害の年に、多く使った所は？" if dis(m) else "もっとうまく使えそうな所は？"}</h2>'
    if hi and dis(m):
        body+='<p>災害からの立て直しの途中なので、ふだんの年のように「多すぎないか」を比べることはできません。ここでは、似たまちより多かった使い道だけを挙げます。</p><ul>'+''.join(f'<li><b>{USE[u][0]}</b>：{UNIT.get(u,"1人")}あたり{yen(v)}（似たまちの真ん中は{yen(b)}）</li>' for _,u,v,b,_ in hi[:4])+'</ul>'
    elif hi:
        body+=f'<p>似たまちの真ん中より25%以上多く、上から2割に入る使い道です。多いこと自体は、むだという意味ではありません。理由と効果を聞いてみたい所として挙げました。</p>'
        for df,u,v,b,r in hi[:3]:body+=block('多め','b',f'{USE[u][0]}：{UNIT.get(u,"1人")}あたり{yen(v)}',f'似たまちの真ん中は{yen(b)}で、{pn+1}のまちの中で多い方から{r}番目です。真ん中と同じ額なら、年に約{oku(df*HEAD(m,u)/1000)}少なくなる計算です。',[('考えられる理由',USE[u][2]),('役所や議員に聞いてみたいこと',USE[u][3])])
    else:body+='<p>似たまちの真ん中より25%以上多く、上から2割に入る使い道はありませんでした。1つの使い道の中のむだまでは、この数字では分かりません。</p>'
    if lo and not dis(m):
        body+='<h3>手薄になっていないか、確かめたい所</h3>'+''.join(block('少なめ','',f'{USE[u][0]}：{UNIT.get(u,"1人")}あたり{yen(v)}',f'似たまちの真ん中は{yen(b)}です。うまく節約できているのか、サービスが足りないのかで、意味が反対になります。',[('考えられる見方','施設を建てる工事がない年だった、近くのまちと一緒に運営している、必要な人が少ない'),('中身',USE[u][1])]) for _,u,v,b,r in lo[:2])
    # 3年
    yr=['','2022年度','2023年度','2024年度'];q=lambda k:[oku(g(k,i)) if g(k,i) else '0円' for i in range(3)];pc=lambda k:[f'{m["y"][i][C[k]]:.1f}%' if m['y'][i][C[k]] is not None else '―' for i in range(3)]
    rows=[yr,['使ったお金']+q('out'),['税収']+q('zei'),['ふるさと納税で受け取った額']+q('furusato'),['新しく借りたお金']+q('kari'),['借金の残り']+q('sha'),['貯金の残り']+q('cho'),['毎年必ず出ていくお金の割合']+pc('keijo'),['職員の数']+[f'{g("shokuin",i):,.0f}人' for i in range(3)],['住民の数']+[f'{v:,}人' for v in m['pops']]]
    gm=me('grow');gr=x['grow'];k5=t['v'][1];k4=m['y'][2][C['keijo']]
    body+=f'<h2>ここ3年を、くわしく見ると？</h2>{table(rows,"num")}<p>1人あたりの支出は、前の年から{ud(gr)}でした。似たまちの真ん中は{ud(gm)}です。'+(f'増え方が似たまちより大きく、' if gr-gm>=3 else '増え方は似たまちより小さく、' if gm-gr>=3 else '')+(f'前の年から増えた額がいちばん大きいのは「{USE[up][0]}」（{oku(dv[up])}増）' if dv[up]>0 else '')+(f'、減った額がいちばん大きいのは「{USE[dn][0]}」（{oku(dv[dn])}減）です。' if dv[dn]<0 else 'です。')+'理由は、この数字だけでは分かりません。</p>'
    if k5 is not None and k4 is not None:body+=f'<p>「毎年必ず出ていくお金の割合」は、毎年決まって入り、使い道をまちが決めるお金のうち、給与、福祉、借金の返済などに必ず出ていく分です。中身と金額は、上の「毎年必ず出ていくお金は、いくら？」にあります。2025年度は{k5:.1f}%で、前の年（{k4:.1f}%）より{"余裕が減りました" if k5-k4>=.1 else "余裕が増えました" if k4-k5>=.1 else "変わりません"}。</p>'
    # 役所と議会
    body+=f'<h2>役所と議会には、いくらかかっている？</h2>{table([["","{0}".format(n),"似たまちの真ん中"],["職員の数（住民1,000人あたり）",f"{x["staff"]:.1f}人",f"{me("staff"):.1f}人"],["人件費（住民1人あたり）",yen(x["jinken"]),yen(me("jinken"))],["議員の報酬など（住民1人あたり）",yen(x["giin"]),yen(me("giin"))]],"num")}<p>2024年度に、議員の報酬などに{oku(g("giin"))}、{"区" if m["k"]=="w" else n[-1]}長や副{"区" if m["k"]=="w" else n[-1]}長など特別職の給与に{oku(g("shucho"))}を使いました。金額に見合う仕事かどうかは、議会での質問や提案、約束の進み具合とあわせて見る必要があります。</p><p>消防やごみの処理を近くのまちと一緒にしている場合、その職員は数に入らないため、少なく見えます。</p>'
    body+=f'<h2>自分で確かめるには？</h2><ul><li><b>何をして、どんな結果だったか</b>：{n}のサイトで「主要施策の成果」や「事務事業評価」をさがす</li><li><b>むだを指摘されていないか</b>：「決算審査意見書」「監査結果」をさがす</li><li><b>意見を届けたい</b>：意見募集（パブリックコメント）、議員への相談、議会への請願や陳情が使えます。お金の使い方が法律などに合わないと思うときは、住民監査請求という手続きもあります</li></ul>'
    near=''.join(f'<li><a href="{z["url"]}">{z["name"]}<small>{PREF[z["t"]["pref"]-1] if m["k"]!="w" else ""}</small></a></li>' for z in m['peers'][:8])
    art=f'<p><a class="go" href="/{CITY[n]}/">{n}の記事を読む</a></p>' if n in CITY and own(t) else ''
    bc=[('トップ','/'),('全国のまち','/machi/'),(pf,f'/machi/p{t["pref"]}/'),(n,None)]
    ld=f'{n}（{pf}、人口{t["pop"]:,}人）の、人口、入ってきたお金、使ったお金の内訳と10年の動きをまとめました。似た規模のまちとも比べています。'
    h=f'''<article><div class="head hr"><div class="w">{crumbs(bc)}<div class="in"><header class="ah"><h1>{n}は良くなっている？ 人口とお金の10年</h1><p class="ld">{ld}</p><p class="n"><time datetime="{CHECKED}">{jd(CHECKED)}</time>に確認</p></header></div></div></div>
<div class="w read"><div class="intro"><div class="sum"><p>{n}のポイント</p><ul>{"".join(f"<li>{z}</li>" for z in pts)}</ul></div>{art}</div>@@TOC@@<div class="main"><div class="body">@@BODY@@</div>
<section class="src"><h2>もとの情報</h2><ul>{"".join(f'<li><a href="{u}">{a}</a></li>' for a,u in SRC)}</ul><p class="n">国が公表した数字から、このサイトで計算し、文章も数字から自動で組み立てました。金額は普通会計（国民健康保険、介護保険、水道などの会計を除く）です。子どもと高齢者の数は2026年1月1日のものです。</p></section></div></div></article>
<div class="w"><section class="more"><h2>{n}と人口が近いまち</h2><ul class="names">{near}</ul><p><a href="{ken.url(t["pref"])}">{pf}の人口とお金を見る</a>　<a href="/machi/p{t["pref"]}/">{pf}のまちをすべて見る</a>　<a href="/ranking/">全国ランキングを見る</a></p></section></div>'''
    same=sum(z['name']==n for z in R.values())>1
    return m['url'],f'{n+"（"+pf+"）" if same else n}の人口・歳入・歳出の内訳と10年の推移｜まちの今',f'{m["full"]}の人口の内訳、歳入と歳出の内訳、10年の推移を、似た規模のまちと比べました。1人あたり{yen(m["out"][2])}の使い道、借金と貯金、見直しを聞いてみたい所も分かります。',h,body,bc
GYO=dict(zip('あかさたなはまやらわ',('あいうえお','かきくけこがぎぐげご','さしすせそざじずぜぞ','たちつてとだぢづでど','なにぬねの','はひふへほばびぶべぼぱぴぷぺぽ','まみむめも','やゆよ','らりるれろ','わをん')))
def arts(m):
    """記事のあるまちなら (id, 記事の数)"""
    from cities import CITIES  # まちの記事が okane.py からこのファイルを読むので、ここで読む
    return next(((c['id'],len(c['arts'])) for c in CITIES if c['name']==m['name']),None) if own(m['t']) else None
def town(m):
    """まちを選ぶボタン。記事のあるまちは絵を付けて、記事の一覧へつなぐ"""
    a=arts(m)
    return f'<li><a class="has" href="/{a[0]}/">{cicon(a[0],30)}<span>{m["name"]}<small>記事{a[1]}本</small></span></a></li>' if a else f'<li><a href="{m["url"]}">{m["name"]}</a></li>'
def aiueo(l,jump):
    """まちを五十音で分けて並べる。jump を付けると、行へ飛ぶボタンも出す"""
    l=sorted(l,key=lambda m:YOMI[m['c']]);g={k:[m for m in l if YOMI[m['c']][0] in v] for k,v in GYO.items()};g={k:v for k,v in g.items() if v}
    assert sum(map(len,g.values()))==len(l)
    return (f'<nav class="jp" aria-label="五十音で飛ぶ">{"".join(f'<a href="#g-{k}">{k}</a>' for k in g)}</nav>' if jump else '')+f'<dl class="pk">{"".join(f'<div{f' id="g-{k}"' if jump else ""}><dt>{k}</dt><dd><ul>{"".join(map(town,v))}</ul></dd></div>' for k,v in g.items())}</dl>'
def prefpage(i):
    l=sorted((m for m in R.values() if m['t']['pref']==i),key=lambda m:-m['t']['pop']);pf=PREF[i-1];bc=[('トップ','/'),('全国のまち','/machi/'),(pf,None)]
    rows=[['まち','人口','1人あたりの支出','1人あたりの借金','1人あたりの貯金','待機児童']]+[[f'<a href="{m["url"]}">{m["name"]}</a>',f'{m["t"]["pop"]:,}人',yen(m['out'][2]),yen(m['x']['sha']),yen(m['x']['cho']),'―' if m['t']['tai'] is None else f'{m["t"]["tai"]}人'] for m in l]
    w=[m for m in l if m['k']=='w'];o=[m for m in l if m['k']!='w']
    pick=f'<h2>東京23区</h2>{aiueo(w,False)}<h2>市と町と村</h2>{aiueo(o,False)}' if w else f'<h2 class="vh">まちを選ぶ</h2>{aiueo(l,len(l)>40)}'
    ld='名前を選ぶと、人口とお金の10年、似たまちとの比較が読めます。'+('絵のついたまちは、記事も読めます。' if any(map(arts,l)) else '')
    return f'/machi/p{i}/',f'{pf}の{len(l)}市区町村のお金の使い道｜まちの今'.replace('市区町村','市区町村' if i==13 else '市町村'),f'{pf}の{len(l)}のまちについて、住民1人あたりの支出、借金、貯金、待機児童の数を並べました。まちを選ぶと、似た規模のまちや前の年との比較が読めます。',f'''<div class="head hr"><div class="w">{crumbs(bc)}<div class="in"><div class="themehead"><h1>{pf}の{len(l)}のまち</h1><p>{ld}</p></div></div></div></div>
<div class="w machi">{pick}<h2>数字で比べる</h2>{table(rows,"num")}<p class="n">人口は2026年1月1日、お金は2024年度の決算、待機児童は2026年4月1日の数字です。人口の多い順に並べています。</p><p><a class="go" href="{ken.url(i)}">{pf}そのものの人口とお金を見る</a></p></div>''',bc
def picker():
    """まちの名前でさがす欄。動きは tools/assets/machi.js"""
    return '<form class="mf" role="search" hidden><label>名前でさがす<input type="search" name="q" placeholder="例：佐倉、さくら" autocomplete="off" enterkeyhint="search"></label></form><p class="cnt" id="mc" role="status"></p><ul class="names" id="ml"></ul>'
def prefs():
    """地方ごとに分けた47都道府県のボタン。押すと、その中のまちの一覧へ進む"""
    s=lambda p:p if p=='北海道' else p[:-1]
    return f'<dl class="pk p47">{"".join(f'<div><dt>{a}</dt><dd><ul>{"".join(f'<li><a href="/machi/p{i}/" aria-label="{PREF[i-1]}のまち">{s(PREF[i-1])}</a></li>' for i in range(x,y+1))}</ul></dd></div>' for a,x,y in ken.AREA)}</dl>'
def index():
    from cities import CITIES
    bc=[('トップ','/'),('全国のまち',None)]
    return '/machi/',f'全国{len(R):,}のまちの人口とお金の10年をさがす｜まちの今',f'全国{len(R):,}の市区町村について、人口、歳入、歳出の内訳と10年の動きを、似た規模のまちと比べて読めます。名前か都道府県から選べます。',f'''<div class="head hr"><div class="w">{crumbs(bc)}<div class="in"><div class="themehead"><h1>あなたのまちは、お金をうまく使えている？</h1><p>全国{len(R):,}の市区町村のすべてに、1ページずつあります。人口とお金の10年の動き、似たまちとの比較を読めます。</p>{picker()}</div></div></div></div>
<div class="w machi"><h2>都道府県から選ぶ</h2>{prefs()}<h2 id="kiji">記事も読めるまち</h2>{cityindex(CITIES)}<p><a href="/ken/">都道府県そのものの人口とお金を見る</a></p></div><script src="/assets/machi.js?v=__VER__" defer></script>''',bc
def pages():
    n=len(ranking.MUNI);yield (*index(),CHECKED)
    for i in range(1,48):yield (*prefpage(i),CHECKED)
    for m in R.values():
        u,t,d,h,b,bc=page(m,n);yield u,t,d,h,b,bc,CHECKED
def link(name,pref=None):
    m=next(m for m in R.values() if m['name']==name and own(m['t']));return m['url']
def _town(m):return f"{m['c'][:5]}|{m['name']}|{PREF[m['t']['pref']-1]}|{CITY[m['name']] if own(m['t']) else ''}"
TOWNS={m['url']:_town(m) for m in R.values()}  # 数字のページのURL → 最近見たまちと保存に使う控え（形は layout.shell の town）
def town(name):return TOWNS[link(name)]
def client(kiji=True):
    """名前でさがす欄の一覧。人口の多い順。[番号, 都道府県, 名前, 読み, 記事のページのid, 記事の数]。kiji=False は、記事が増えても変わらない形（build.py の mver に使う）"""
    return json.dumps([[m['c'][:5],PREF[m['t']['pref']-1],m['name'],YOMI[m['c']],*(kiji and arts(m) or ())] for m in sorted(R.values(),key=lambda m:-m['t']['pop'])],ensure_ascii=False,separators=(',',':'))
