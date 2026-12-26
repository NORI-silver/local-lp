"""まちごとの、人口の内訳、入ってきたお金（歳入）の内訳、使ったお金（歳出）の内訳と、10年あまりの動き。数字は tools/data/suii.json（tools/suii_data.py で作る）。
/machi/ の各まちのページと、記事のあるまちのページの両方に同じものを出す。「良くなった」「きびしくなった」の決まりは ITEMS。"""
import json,os,statistics
from layout import table
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/suii.json'));FY,JY=D['fy'],D['jy']
S={c:dict(zip(D['fin']+D['ppl'],f+p)) for c,(f,p) in D['rows'].items()}
Y0,Y1,J0,J1=FY[0],FY[-1],JY[0],JY[-1]
SRC=[('市町村別決算状況調 平成26年度（総務省）','https://www.soumu.go.jp/iken/zaisei/h26_shichouson.html'),('同 令和6年度','https://www.soumu.go.jp/iken/zaisei/r06_shichouson.html'),('住民基本台帳に基づく人口、人口動態及び世帯数調査 2015年から2026年まで（総務省、e-Stat）','https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00200241&tstat=000001039591')]
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2'];GRAY='#9aa6b8'
add=lambda s,*k:[sum(v) for v in zip(*(s[x] for x in k))]
rest=lambda s,t,*k:[a-b for a,b in zip(s[t],add(s,*k))]
AGE=[('14歳まで','a0'),('15〜64歳','a15'),('65〜74歳','a65'),('75歳から','a75')]
# 表の行: (名前, 説明, 値を出す関数)
IN=[('税金','住民税、固定資産税など、まちが集めた税',lambda s:s['zei']),
('国が配り直すお金','税収の少ないまちほど多い「地方交付税」。使い道は自由',lambda s:s['kofu']),
('都が配り直すお金','23区の固定資産税などを都が集め、区に分ける「財政調整交付金」。使い道は自由',lambda s:s['toku']),
('消費税などの分け前','国や都道府県が集めた税の一部',lambda s:s['kokin']),
('国からの補助','生活保護や児童手当など、使い道が決まっている',lambda s:s['kuni']),
('都道府県からの補助','医療や福祉など、使い道が決まっている',lambda s:s['ken']),
('使用料や手数料','施設の使用料、証明書の手数料、保育料など',lambda s:s['ryokin']),
('寄付','ふるさと納税など',lambda s:s['kifu']),
('貯金などからの繰り入れ','貯金の取りくずしや、ほかの会計からのお金',lambda s:s['kuriire']),
('前の年の残り','使い切らずに繰りこしたお金',lambda s:s['kurikoshi']),
('借金','学校や道路などのために借りたお金',lambda s:s['kari']),
('そのほか','貸したお金の返済、土地を売ったお金など',lambda s:rest(s,'in_','zei','kofu','toku','kokin','kuni','ken','ryokin','kifu','kuriire','kurikoshi','kari'))]
OUT=[('子ども','保育所、児童手当、医療費の助成、学童など',lambda s:s['jido']),
('高齢者','介護保険や75歳以上の医療への支出など',lambda s:s['rojin']),
('生活保護','生活費、住まい、医療の費用',lambda s:s['seiho']),
('障害のある人・福祉全般','障害福祉サービス、国民健康保険、給付金など',lambda s:rest(s,'minsei','jido','rojin','seiho')),
('健康・ごみ','健診、予防接種、病院、ごみの処理',lambda s:s['eisei']),
('学校・図書館・スポーツ','小中学校、給食、図書館、体育館など',lambda s:s['kyoiku']),
('道路・公園・まちづくり','道路、公園、下水道、再開発など',lambda s:s['doboku']),
('消防・救急','消防署、救急車、消防団など',lambda s:s['shobo']),
('農業・お店・観光','農林水産業と商工業への支援、貸し付け、観光',lambda s:add(s,'nogyo','shoko')),
('役所の運営・議会','庁舎、システム、税の事務、貯金への積み立て、議会',lambda s:add(s,'somu','gikai')),
('借金の返済','昔の工事などで借りたお金の返済',lambda s:s['kosaihi']),
('そのほか','災害の復旧、仕事の支援など',lambda s:rest(s,'out','minsei','eisei','kyoiku','doboku','shobo','nogyo','shoko','somu','gikai','kosaihi'))]
SEI=[('働く人の給与','職員、議員、非常勤の人の給与や手当',lambda s:s['jinken']),
('手当や医療費など','生活保護、児童手当、保育、医療費の助成',lambda s:s['fujo']),
('借金の返済','',lambda s:s['kosaihi']),
('買い物や委託','光熱費、システム、民間への委託',lambda s:s['bukken']),
('補助金など','団体や会社への補助、近くのまちと一緒にする仕事の負担',lambda s:s['hojo']),
('建てる、直す','学校、道路、施設の工事',lambda s:s['kensetsu']),
('ほかの会計へ','国民健康保険や介護保険などを支えるお金',lambda s:s['kuridashi']),
('貯金への積み立て','',lambda s:s['tsumi']),
('そのほか','貸し付け、施設の手入れ、災害の復旧など',lambda s:rest(s,'out','jinken','fujo','kosaihi','bukken','hojo','kensetsu','kuridashi','tsumi'))]
# グラフのまとまり（色は順番で決まる。最後の「そのほか」は灰色）
GIN=[('税金',lambda s:s['zei']),('国や都道府県が分けるお金（使い道は自由）',lambda s:add(s,'kofu','toku','kokin')),('国と都道府県の補助（使い道は決まっている）',lambda s:add(s,'kuni','ken')),('貯金の取りくずし、前の年の残り',lambda s:add(s,'kuriire','kurikoshi')),('借金',lambda s:s['kari']),('そのほか',lambda s:rest(s,'in_','zei','kofu','toku','kokin','kuni','ken','kuriire','kurikoshi','kari'))]
GOUT=[('子ども',lambda s:s['jido']),('高齢者、生活保護、障害のある人など',lambda s:rest(s,'minsei','jido')),('学校・図書館・スポーツ',lambda s:s['kyoiku']),('健康・ごみ',lambda s:s['eisei']),('道路・公園・まちづくり',lambda s:s['doboku']),('役所の運営・議会',lambda s:add(s,'somu','gikai')),('借金の返済',lambda s:s['kosaihi']),('そのほか',lambda s:rest(s,'out','minsei','kyoiku','eisei','doboku','somu','gikai','kosaihi'))]
def oku(sen):
    v=abs(sen);g='−' if sen<0 else ''
    if v>=1e9:q=round(v/1e5);return g+(f'{q//10000}兆{q%10000:,}億円' if q%10000 else f'{q//10000}兆円')
    return g+(f'{v/1e5:,.0f}億円' if v>=9.95e6 else f'{v/1e5:,.1f}億円' if v>=1e5 else f'{v/10:,.0f}万円' if v>=5 else '0円')
def wide(rows,c=''):
    """列の多い表。スマホでは1行ずつのまとまりにして、見出しを各数字に付ける"""
    h=rows[0];return f'<div class="t"><table class="num use wd {c}"><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr>'+''.join(f'<tr><th>{q[0]}</th>'+''.join(f'<td data-l="{l}">{x}</td>' for l,x in zip(h[1:],q[1:]))+'</tr>' for q in rows[1:])+'</table></div>'
man=lambda v:f'{v/10:,.1f}万円' if v<995 else f'{v/10:,.0f}万円'  # 1人あたり（千円）
def chg(a,b):
    """a から b への変化"""
    if not a:return '新しく増えた' if b else '―'
    if b<0 or a<0:return '―'
    p=(b/a-1)*100;return f'{b/a:.1f}倍' if b/a>=3 else 'ほぼ同じ' if abs(p)<.5 else f'{abs(p):.0f}%{"増" if p>0 else "減"}' if abs(p)>=10 else f'{abs(p):.1f}%{"増" if p>0 else "減"}'
share=lambda v,t:f'{v/t*100:.1f}%' if t else '―'
def chart(years,series,fmt,label,unit):
    """積み上げの棒グラフ。series: [(名前, 年ごとの値)]。1つの色は1つの path にまとめる。棒に触れると、その年の内訳が出る"""
    n=len(years);tot=[sum(max(v[i],0) for _,v in series) for i in range(n)];mx=max(tot);w=360/n;H=170;T=20;base=[0]*n;o='';col=lambda j:GRAY if series[j][0]=='そのほか' else C[j]
    for j,(_,v) in enumerate(series):
        d=''
        for i in range(n):
            h=max(v[i],0)/mx*H
            if h>.4:d+=f'M{i*w+w*.11:.1f} {T+H-base[i]:.1f}v-{h:.1f}h{w*.78:.1f}v{h:.1f}z'
            base[i]+=h
        if d:o+=f'<path fill="{col(j)}" d="{d}"/>'
    o+=''.join(f'<text x="{i*w+w/2:.1f}" y="{T+H+16}">{y}</text>' for i,y in enumerate(years))
    for i,a,q in ((0,'start',base[:3]),(n-1,'end',base[-3:])):o+=f'<text class="v" x="{(w*.11 if i==0 else 360-w*.11):.1f}" y="{T+H-max(q)-6:.1f}" text-anchor="{a}">{fmt(tot[i])}</text>'
    o+=''.join(f'<path class="h" d="M{i*w:.1f} 0h{w:.1f}v{T+H}h-{w:.1f}z"><title>{y}{unit} {fmt(tot[i])}&#10;{"&#10;".join(f"{k} {fmt(v[i])}" for k,v in reversed(series))}</title></path>' for i,y in enumerate(years))
    lg=''.join(f'<li><i style="background:{col(j)}"></i>{k}<b>{share(v[-1],tot[-1])}</b><small>{years[0]}{unit}は{share(v[0],tot[0])}</small></li>' for j,(k,v) in enumerate(series) if any(v))
    return f'<div class="sc"><svg viewBox="0 0 360 212" role="img" aria-label="{label}">{o}</svg><ul>{lg}</ul></div>'
def breakdown(s,rows,total,peers):
    """内訳の表。10年前、5年前、いま、いまの割合、似たまちの割合。元の数字の足し算がわずかに合わず「そのほか」が負になる所（上牧町と知夫村の1年ずつ）は「―」にする"""
    i5=len(FY)-6;t=s[total];l=[]
    for n,d,f in rows:
        v=f(s)
        if not any(v):continue
        b=statistics.median(f(p)[-1]/p[total][-1]*100 for p in peers);l.append((n=='そのほか',-v[-1],[f'{n}<small>{d}</small>' if d else n,*(oku(v[i]) if v[i]>=0 else '―' for i in (0,i5,-1)),chg(v[0],v[-1]),share(v[-1],t[-1]),f'{b:.1f}%']))
    l=[x[2] for x in sorted(l,key=lambda x:x[:2])]
    return wide([['内訳',f'{Y0}年度',f'{FY[i5]}年度',f'{Y1}年度','10年の変化',f'{Y1}年度の割合','似たまちの割合']]+l+[['合計',oku(t[0]),oku(t[i5]),oku(t[-1]),chg(t[0],t[-1]),'100%','100%']])
def allyears(s,years,unit,rows,fmt,title):
    return f'<details class="yr"><summary>{title}</summary>{table([[""]+[f"{y}{unit}" for y in years]]+[[n]+[fmt(x) for x in v] for n,v in rows if any(v)],"num")}</details>'
A3=lambda v:sum(v)/3
per=lambda s,k,i:s[k][i]/s['tot'][i]  # 決算の年度の終わりに近い、翌年1月1日の人口で割る
old=lambda s,i:(s['a65'][i]+s['a75'][i])/(s['a0'][i]+s['a15'][i]+s['a65'][i]+s['a75'][i])*100
soc=lambda s:[(a-b)/t*1000 for a,b,t in zip(s['came'],s['left'],s['tot'])]
ppl=lambda v:f'{v:,.0f}人'
# (名前, 決まりの説明, 前の値, いまの値, 見せ方, 良い向き, 「ほぼ同じ」の幅, 差で比べるか, 前の時点, いまの時点)
ITEMS=[
('住んでいる人','1%より大きく動いたら判定',lambda s:s['tot'][0],lambda s:s['tot'][-1],ppl,1,1,False,f'{J0}年',f'{J1}年'),
('14歳までの子ども','2%より大きく動いたら判定',lambda s:s['a0'][0],lambda s:s['a0'][-1],ppl,1,2,False,f'{J0}年',f'{J1}年'),
('1年に生まれた赤ちゃん','5%より大きく動いたら判定',lambda s:s['born'][0],lambda s:s['born'][-1],ppl,1,5,False,f'{J0-1}年',f'{J1-1}年'),
('65歳以上の人の割合','1ポイントより大きく動いたら判定。高いほど、支える人の負担が重くなる',lambda s:old(s,0),lambda s:old(s,-1),lambda v:f'{v:.1f}%',-1,1,True,f'{J0}年',f'{J1}年'),
('引っ越しの差','住民1,000人あたり、入ってきた人から出ていった人を引いた数。3年の平均',lambda s:A3(soc(s)[:3]),lambda s:A3(soc(s)[-3:]),lambda v:f'{"+" if v>=.05 else "−" if v<=-.05 else ""}{abs(v):.1f}人',1,1,True,f'{J0-1}〜{J0+1}年',f'{J1-3}〜{J1-1}年'),
('1人あたりの税収','5%より大きく動いたら判定',lambda s:per(s,'zei',0),lambda s:per(s,'zei',len(FY)-1),man,1,5,False,f'{Y0}年度',f'{Y1}年度'),
('1人あたりの貯金','5%より大きく動いたら判定',lambda s:per(s,'cho',0),lambda s:per(s,'cho',len(FY)-1),man,1,5,False,f'{Y0}年度',f'{Y1}年度'),
('1人あたりの借金','5%より大きく動いたら判定。減ると「良くなった」',lambda s:per(s,'sha',0),lambda s:per(s,'sha',len(FY)-1),man,-1,5,False,f'{Y0}年度',f'{Y1}年度'),
('毎年必ず出ていくお金の割合','毎年決まって入り、使い道をまちが決めるお金のうち、給与、福祉、借金の返済などに必ず出ていく分。1ポイントより大きく動いたら判定。下がると「良くなった」',lambda s:s['keijo'][0],lambda s:s['keijo'][-1],lambda v:f'{v:.1f}%',-1,1,True,f'{Y0}年度',f'{Y1}年度')]
def judge(s,it):
    """1 良くなった、0 ほぼ同じ、-1 きびしくなった。2つめは、良い向きに直した動きの大きさ"""
    _,_,f,g,_,way,w,diff,*_=it;a,b=f(s),g(s)
    d=(b-a) if diff else (b/a-1)*100 if a else (999 if b else 0)
    return (0 if abs(d)<=w else 1 if d*way>0 else -1),d*way,a,b
def card(s,name,peers,warn):
    rows=[['見るところ','前','いま','どう変わった','似たまちと比べると']];cnt={1:[],0:[],-1:[]};word={1:('a','良くなった'),0:('d','ほぼ同じ'),-1:('c','きびしくなった')}
    for it in ITEMS:
        j,d,a,b=judge(s,it);cnt[j].append(it[0]);m=statistics.median(judge(p,it)[1] for p in peers);w=it[6]
        v='同じくらいの動き' if abs(d-m)<=w else '似たまちより良い動き' if d>m else '似たまちより悪い動き'
        k=(lambda x:'変わらず' if abs(x)<.05 else f'{abs(x):.1f}{"人分、プラス" if x>0 else "人分、マイナス"}に動いた' if it[0]=='引っ越しの差' else f'{abs(x):.1f}ポイント{"上がった" if x>0 else "下がった"}')(b-a) if it[7] else chg(a,b)
        rows.append([f'{it[0]}<small>{it[1]}</small>',f'{it[4](a)}<small>{it[8]}</small>',f'{it[4](b)}<small>{it[9]}</small>',f'<span class="st {word[j][0]}">{word[j][1]}</span><small>{k}</small>',v])
    n=len(ITEMS);med=statistics.median(sum(judge(p,it)[0]>0 for it in ITEMS) for p in peers);g=len(cnt[1])
    lead=f'<p class="sc3"><span class="st a">良くなった <b>{g}</b></span><span class="st d">ほぼ同じ <b>{len(cnt[0])}</b></span><span class="st c">きびしくなった <b>{len(cnt[-1])}</b></span></p><p>10年あまりの動きを{n}つの数字で見ると、{name}で良くなったのは{g}つ、きびしくなったのは{len(cnt[-1])}つでした。似たまちでは、良くなった数の真ん中は{med:g}つです。</p>'
    return lead+warn+wide(rows,'jd')+'<p class="n">判定の決まりは、このサイトが作ったものです。まちや国の評価ではありません。人口や引っ越しは、市や区の仕事だけでなく、会社や大学の場所、家の値段にも左右されます。金額は、物の値段が上がった分を直していません。</p>'
def section(code,name,kind,peers,sim,warn=''):
    """h2 の付いた4つのまとまり。kind は machi.py の種類（s 政令指定都市、w 東京23区）"""
    s=S[code];P=[S[c] for c in peers];ages=[(n,s[k]) for n,k in AGE];t=s['tot'];at=[sum(x) for x in zip(*(v for _,v in ages))]
    o=f'<h2>この10年で、良くなった？ きびしくなった？</h2>{card(s,name,P,warn)}'
    # 人口
    pk=max(range(len(JY)),key=lambda i:t[i]);d=t[-1]-t[0]
    o+=f'<h2>どんな人が住んでいる？ 人口の内訳と動き</h2><p>{J1}年1月1日に住んでいる人は{t[-1]:,}人です。{J0}年から{abs(d):,}人（{abs(d)/t[0]*100:.1f}%）{"増えました" if d>0 else "減りました" if d<0 else "で変わりません"}。'.replace('0人（0.0%）で','')
    o+=(f'この間でいちばん多かったのは{JY[pk]}年です。' if 0<pk<len(JY)-1 else '')+f'</p>{chart(JY,ages,ppl,f"{name}の人口を年齢で4つに分けた、{J0}年から{J1}年までの棒グラフ","年")}'
    r=[['年齢など',f'{J0}年',f'{JY[-6]}年',f'{J1}年','変化',f'{J1}年の割合','似たまちの割合']]
    for n,k in AGE:
        r.append([n,ppl(s[k][0]),ppl(s[k][-6]),ppl(s[k][-1]),chg(s[k][0],s[k][-1]),share(s[k][-1],at[-1]),f'{statistics.median(p[k][-1]/sum(p[x][-1] for _,x in AGE)*100 for p in P):.1f}%'])
    for n,k in (('男性','man'),('女性','woman'),('外国籍の人','gai')):r.append([n,ppl(s[k][0]),ppl(s[k][-6]),ppl(s[k][-1]),chg(s[k][0],s[k][-1]),share(s[k][-1],t[-1]),f'{statistics.median(p[k][-1]/p["tot"][-1]*100 for p in P):.1f}%'])
    o+=wide(r)
    nat=[a-b for a,b in zip(s['born'],s['died'])];so=[a-b for a,b in zip(s['came'],s['left'])];sg=lambda v:f'{v:,}人増' if v>0 else f'{-v:,}人減' if v<0 else '増減なし'
    o+=f'<h3>増えたり減ったりした理由</h3><p>人口は、生まれた人と亡くなった人の差と、引っ越しの差で動きます。</p>'+wide([['',f'{J0-1}年',f'{JY[-6]-1}年',f'{J1-1}年']]+[[n]+[f(v[i]) for i in (0,-6,-1)] for n,v,f in (('生まれた人',s['born'],ppl),('亡くなった人',s['died'],ppl),('生まれた人−亡くなった人',nat,sg),('入ってきた人',s['came'],ppl),('出ていった人',s['left'],ppl),('入ってきた人−出ていった人',so,sg))])
    o+=f'<p>{J1-1}年は、'+('引っ越しで増え、生まれた人と亡くなった人の差でも増えました。' if so[-1]>0 and nat[-1]>0 else ('引っ越しで増えた分が、亡くなった人の多さを上回りました。' if so[-1]+nat[-1]>0 else '引っ越しでは増えましたが、亡くなった人が生まれた人より多い分を、うめきれていません。') if so[-1]>0 else '引っ越しで減り、亡くなった人も生まれた人より多くなりました。' if so[-1]<0 and nat[-1]<0 else '生まれた人は亡くなった人以上でしたが、引っ越しで減りました。' if so[-1]<0 else '引っ越しの差はありませんでした。')+'</p>'
    o+=allyears(s,JY,'年',[('人口',t)]+ages+[('外国籍の人',s['gai']),('世帯の数',s['home'])],lambda v:f'{v:,}','人口を全部の年で見る（人、世帯）')
    small=t[-1]-at[-1]
    if small>0:o+='<p class="n">'+('外国籍の人が少ないまちは、その年齢が公表されていません。そのため、' if s['gai'][-1]<50 else '国の統計で年齢が示されていない人がいるため、')+'年齢ごとの数を足しても、住んでいる人の数より少し小さくなります。割合は、年齢がわかる人の中で計算しました。</p>'
    # 歳入
    I=s['in_'];zs=[a/b*100 for a,b in zip(s['zei'],I)];pz=statistics.median(p['zei'][-1]/p['in_'][-1]*100 for p in P);rows=IN if kind=='w' else [x for x in IN if x[0]!='都が配り直すお金']
    o+=f'<h2>お金は、どこから入ってくる？ 歳入の内訳と動き</h2><p>{Y1}年度に入ってきたお金は{oku(I[-1])}で、{Y0}年度の{oku(I[0])}から{chg(I[0],I[-1]).replace("増","増えました").replace("減","減りました").replace("ほぼ同じ","ほとんど変わっていません").replace("倍","倍になりました")}。</p>{chart(FY,[(n,f(s)) for n,f in GIN],oku,f"{name}に入ってきたお金を種類で分けた、{Y0}年度から{Y1}年度までの棒グラフ","年度")}{breakdown(s,rows,"in_",P)}'
    dz=zs[-1]-zs[0];o+=f'<p>自分のまちで集めた税金は、入ってきたお金の{zs[-1]:.1f}%です。{Y0}年度は{zs[0]:.1f}%でした。'+(f'税金の割合が上がり、自分で決められるお金の土台は強くなりました。' if dz>1 else '税金の割合が下がり、国や都道府県からのお金や、貯金、借金などに頼る割合が増えました。' if dz<-1 else '割合はほとんど変わっていません。')+f'似たまちの真ん中は{pz:.1f}%です。</p>'
    ka,kb=s['kari'][-1],s['kosaihi'][-1]
    o+=f'<p>{Y1}年度に新しく借りたお金は{oku(ka)}、返したお金は利子を含めて{oku(kb)}でした。'+('返した額の方が大きいので、借金は減る向きです。' if ka<kb else '借りた額の方が大きく、借金は増える向きです。何のための借金かを確かめたい所です。' if ka>kb else '')+'</p>'
    o+=allyears(s,FY,'年度',[('合計',I)]+[(n,f(s)) for n,_,f in rows],oku,'歳入を全部の年で見る')
    # 歳出
    U=s['out'];df=sorted(((f(s)[-1]-f(s)[0],n) for n,_,f in OUT if n!='そのほか'),reverse=True);gm=[(a+b+c)/u*100 for a,b,c,u in zip(s['jinken'],s['fujo'],s['kosaihi'],U)];pg=statistics.median((p['jinken'][-1]+p['fujo'][-1]+p['kosaihi'][-1])/p['out'][-1]*100 for p in P)
    o+=f'<h2>お金は、何に使われている？ 歳出の内訳と動き</h2><p>{Y1}年度に使ったお金は{oku(U[-1])}で、{Y0}年度は{oku(U[0])}でした。'+(f'10年でいちばん増えたのは「{df[0][1]}」（{oku(df[0][0])}増）' if df[0][0]>=100 else '')+(f'{"、" if df[0][0]>=100 else "10年で"}いちばん減ったのは「{df[-1][1]}」（{oku(-df[-1][0])}減）' if df[-1][0]<=-100 else '')+('です。' if df[0][0]>=100 or df[-1][0]<=-100 else '')+f'</p>{chart(FY,[(n,f(s)) for n,f in GOUT],oku,f"{name}が使ったお金を目的で分けた、{Y0}年度から{Y1}年度までの棒グラフ","年度")}{breakdown(s,OUT,"out",P)}'
    o+=f'<h3>給与、手当、工事などで分けると</h3>{breakdown(s,SEI,"out",P)}<p>給与、手当や医療費、借金の返済は、簡単には減らせない支出です。この3つで、使ったお金の{gm[-1]:.1f}%になります（{Y0}年度は{gm[0]:.1f}%、似たまちの真ん中は{pg:.1f}%）。'+('割合が上がったので、新しいことに回せるお金はせまくなりました。' if gm[-1]-gm[0]>1 else '割合が下がったので、ほかのことに回せるお金の幅は広がりました。工事や積み立てが多い年は、割合が下がって見えます。' if gm[-1]-gm[0]<-1 else '割合はほとんど変わっていません。')+'</p>'
    o+=allyears(s,FY,'年度',[('合計',U)]+[(n,f(s)) for n,_,f in OUT],oku,'歳出を全部の年で見る')
    nt=['2020年度は、国が1人10万円の給付金を配ったため、どのまちも入ったお金と使ったお金が大きくふくらんでいます。']
    if kind=='s':nt.append('政令指定都市は、2017年度に小中学校の先生の給与を受け持つようになりました。「働く人の給与」や「学校・図書館・スポーツ」が増えたのは、その影響が大きく、2018年度からの税金の増加にも、その財源として移された分が入っています。')
    return o+f'<p><b>グラフと表の読み方</b>：{"".join(nt)}「似たまち」は、{sim}の真ん中の値です。</p>'
