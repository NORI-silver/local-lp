"""「使い道が決まっているお金」「まちが使い道を決めるお金」「毎年必ず出ていくお金」を、金額と全体の何割かで見せる。数字は tools/data/okane.json（tools/okane_data.py で作る。国の市町村決算カード）。
2つの別の話を混ぜない。(1) 入ってくるお金の使い道が、もらう時に決まっているか。(2) 出ていくお金が、毎年必ず要るものか。
/machi/ の各まちと記事のあるまちの入口は section()、財政の記事は parts() を使う。"""
import json,os
import suii
from layout import table
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/okane.json'));Y=D['y'];O={c:dict(zip(D['cols'],v)) for c,v in D['rows'].items()}
SRC=[(f'市町村決算カード 令和{Y-2018}年度（総務省）','https://www.soumu.go.jp/iken/zaisei/card-25.html')]
oku=suii.oku;LEFT='#d5dce7'
def hbar(rows,total,label):
    """全体を1本の帯にした図と、金額と割合の一覧。rows: (名前, 説明, 金額, 色)"""
    x=0;o=''
    for n,_,v,c in rows:
        w=v/total*360;o+=f'<path fill="{c}" d="M{x:.1f} 0h{w:.1f}v46h-{w:.1f}z"><title>{n} {oku(v)}（{v/total*100:.1f}%）</title></path>'
        if w>=34:o+=f'<text class="v" x="{x+w/2:.1f}" y="27"{"" if c==LEFT else TX}>{v/total*100:.0f}%</text>'
        x+=w
    return f'<div class="sc hb"><svg viewBox="0 0 360 46" role="img" aria-label="{label}">{o}</svg><ul>'+''.join(f'<li><i style="background:{c}"></i>{n}<b>{oku(v)}（{v/total*100:.1f}%）</b><small>{d}</small></li>' for n,d,v,c in rows)+'</ul></div>'
TX=' style="fill:#fff"'
C=suii.C
def parts(code,name,kind):
    """3つのまとまりを (使い道が決まっているか, 自由なお金の使い道, 毎年必ず出ていくお金) で返す"""
    o=O[code];s={k:v[-1] for k,v in suii.S[code].items()};I=s['in_'];g=o['general'];f=I-g;ku='区' if kind=='w' else name[-1]
    kari=s['kari']-o['rinsai'];etc=f-s['kuni']-s['ken']-kari;fr=g-s['zei']-s['kofu']-s['toku']-s['kokin']-o['rinsai'];p=lambda v:f'{v/I*100:.1f}%'
    a=f'<p>{Y}年度に入ってきたお金は、全部で{oku(I)}です。もらった時に使い道が決まっているお金と、{ku}が使い道を決めるお金に分かれます。ここでは、この{oku(I)}を全体（100%）とします。</p>'+hbar([('使い道が決まっているお金','「この仕事に使うこと」という条件つきで入ってきたお金',f,C[1]),(f'{ku}が使い道を決めるお金',f'{ku}長が案を作り、議会が決める。役所の言葉では「一般財源」',g,C[0])],I,f'{name}に入ってきたお金のうち、使い道が決まっているお金は{p(f)}、{ku}が使い道を決めるお金は{p(g)}')
    r=[['使い道が決まっているお金','金額','全体のうち'],['国からの補助<small>生活保護、児童手当、保育所、障害福祉サービスなど。ほかのことには使えない</small>',oku(s['kuni']),p(s['kuni'])],['都道府県からの補助<small>保育所、障害福祉サービス、医療費の助成、選挙や統計の仕事など</small>',oku(s['ken']),p(s['ken'])]]
    if kari>0:r.append(['工事などのための借金<small>学校、道路、施設など、借りる時に決めた工事に使う</small>',oku(kari),p(kari)])
    if etc>=0:r.append(['そのほか<small>施設の使用料、保育料、使い道を選んだ寄付、目的のある貯金の取りくずしなど</small>',oku(etc),p(etc)])
    else:r.append([f'{ku}が使い道を決めるお金の方に数えられた分<small>国などのお金でも、国の表の数え方で、こちらに入らないものがある</small>',f'−{oku(-etc)}',f'−{p(-etc)}'])
    a+=table(r+[['合計',oku(f),p(f)]],'num use')
    r=[[f'{ku}が使い道を決めるお金','金額','全体のうち'],['税金<small>住民税、固定資産税など</small>',oku(s['zei']),p(s['zei'])]]
    for n,d,v in (('地方交付税','税収の少ないまちも同じ仕事ができるように、国が配るお金',s['kofu']),('財政調整交付金','23区の固定資産税などを都が集め、区に分けるお金',s['toku']),('消費税などの分け前','国や都道府県が集めた税の一部。消費税が上がった時に増えた分は、福祉や医療に使う約束がある',s['kokin']),('臨時財政対策債など','地方交付税の不足をうめるための借金',o['rinsai']),('そのほか','前の年の残りや、貯金の取りくずしなど'+('。上の表で引いた国などのお金も入る' if etc<0 else ''),fr)):
        if v>0:r.append([f'{n}<small>{d}</small>',oku(v),p(v)])
    a+=table(r+[['合計',oku(g),p(g)]],'num use')
    if o['toshikei']>0:a+=f'<p class="n">税金のうち「都市計画税」の{oku(o["toshikei"])}は、公園、道路、下水道などに使う決まりがある税です。国の表では{ku}が使い道を決めるお金に入っているので、ここでもそのまま数えました。</p>'
    m=lambda *k:sum(o['m_'+x] for x in k);u=[('福祉・子育て','保育所、介護や75歳以上の医療、障害福祉、生活保護のうち、国などの補助で足りない分',m('minsei')),('役所の運営・議会','職員の給与、庁舎、システム、税の事務、貯金への積み立て、議会',m('somu','gikai')),('学校・図書館・スポーツ','小中学校の運営、給食、図書館、体育館など',m('kyoiku')),('健康・ごみ','ごみの処理、予防接種、健診、病院など',m('eisei')),('借金の返済','昔の工事などで借りたお金の返済',m('kosaihi')),('道路・公園・まちづくり','道路や公園の手入れ、'+('まちづくりなど' if kind=='w' else '下水道など'),m('doboku')),('消防・救急','消防団や災害への備えなど。消防署と救急車は都の仕事' if kind=='w' else '消防署、救急車、消防団など',m('shobo'))]
    u=sorted((x for x in u if x[2]>0),key=lambda x:-x[2]);e=m('nogyo','shoko','rodo','saigai','shoshi');rest=g-sum(x[2] for x in u)-e
    rows=[(*x,C[i]) for i,x in enumerate(u)]+([('そのほか','農業、お店や観光、仕事の支援、災害の復旧など',e,suii.GRAY)] if e>0 else [])+([('次の年へ回したお金','その年に使い切らなかった分',rest,LEFT)] if rest>0 else [])
    b=f'<p>{ku}が使い道を決めるお金{oku(g)}を、今度は全体（100%）とします。実際に使われた先は、次の通りです。</p>'+hbar(rows,g,f'{name}が使い道を決めるお金の使われ先。いちばん多いのは{rows[0][0]}で{rows[0][2]/g*100:.1f}%')
    b+=f'<p>「{ku}が使い道を決める」といっても、好きなことに使えるお金ばかりではありません。国の補助がつく仕事でも、残りは{ku}が出す決まりのものが多いからです。</p>'
    T=o['kei_in']+o['rinsai'];K=o['kei_out'];z=lambda k:o['k_'+k];l=[('働く人の給与','職員、先生、非常勤の人、議員など' if kind=='s' else '職員、非常勤の人、議員など',z('jinken')),('買い物や委託','ごみの収集、施設の管理、システム、光熱費など',z('bukken')),('ほかの会計へ','国民健康保険、介護保険、75歳以上の医療を支えるお金',z('kuridashi')),('補助金や負担金','ごみの処理などを23区で一緒にする負担、団体への補助など' if kind=='w' else '近くのまちと一緒にする仕事の負担、下水道や病院の会計、団体への補助など',z('hojo')),('手当や医療費など','生活保護、保育、障害福祉、子どもの医療費など',z('fujo')),('借金の返済','利子を含む',z('kosaihi')),('施設の手入れなど','道路や建物の小さな修理など',z('iji')+z('toshi'))]
    l=sorted((x for x in l if x[2]>0),key=lambda x:-x[2]);W=max(T,K);rows=[(*x,C[i]) for i,x in enumerate(l)]
    c=f'<p>これは、上の「使い道が決まっているか」とは別の話です。{ku}が使い道を決めるお金のうち、毎年決まって入ってくるのは{oku(T)}でした。{"これを全体（100%）とします。" if T>=K else ""}ここから、給与や借金の返済など、毎年必ず出ていくお金を引きます。</p>'
    if T>=K:c+=hbar(rows+([('残ったお金','新しい仕事、工事、貯金などに回せる分',T-K,LEFT)] if T>K else []),T,f'毎年決まって入る{oku(T)}のうち、毎年必ず出ていくお金は{K/T*100:.1f}%')+f'<p>毎年必ず出ていくお金は{oku(K)}で、全体の<b>{K/T*100:.1f}%</b>です。100円のうち{K/T*100:.0f}円が先に出ていき、新しいことに回せるのは残りの{oku(T-K)}です。</p>'
    else:c+=hbar(rows,K,f'毎年必ず出ていくお金{oku(K)}の内訳')+f'<p>毎年必ず出ていくお金は{oku(K)}で、毎年決まって入るお金より{oku(K-T)}多くなりました。100円入るうちに{K/T*100:.1f}円が出ていく計算です。足りない分は、貯金や、その年だけの収入などでうめることになります。図の割合は、出ていくお金を全体（100%）としたものです。</p>'
    return a,b,c+'<p class="n">役所の言葉では、この割合を「経常収支比率」といいます。</p>'
def words(code,name,kind):
    """役所の言葉を、そのまちの数字で説明する"""
    s={k:v[-1] for k,v in suii.S[code].items()};n=s['tot'];ku='区' if kind=='w' else name[-1];per=lambda v:f'{oku(v)}。1人あたり{suii.man(v/n)}'
    r=[['言葉','どういうもの？',f'{name}では（{Y}年度）'],['基金',f'{ku}の貯金。急な出費に使える「財政調整基金」、借金を返すための「減債基金」、学校の建てかえなど目的を決めた基金がある',per(s['cho'])],[f'{ku}債（地方債）',f'{ku}の借金。学校や道路は何十年も使うので、その間に住む人みんなで少しずつ返す',f'残りは{per(s["sha"])}']]
    r.append(['財政調整交付金','都が23区の固定資産税などを集め、区に分けるお金',per(s['toku'])] if kind=='w' else ['地方交付税','国が、税収の少ないまちほど多く配るお金。どのまちでも、学校や消防などの仕事ができるようにするため',per(s['kofu']) if s['kofu'] else 'もらっていない'])
    return '<h3>ニュースに出てくる言葉</h3>'+table(r)
def section(code,name,kind):
    a,b,c=parts(code,name,kind);ku='区' if kind=='w' else name[-1]
    return f'<h2>使い道が決まっているお金と、{ku}が決めるお金は、いくら？</h2>{a}<h3>{ku}が使い道を決めるお金は、何に使った？</h3>{b}<h3>毎年必ず出ていくお金は、いくら？</h3>{c}{words(code,name,kind)}'
def city(name):
    """記事のあるまちの名前から、団体コードと種類を返す"""
    import machi
    m=next(m for m in machi.R.values() if m['name']==name and machi.own(m['t']));return m['c'],name,m['k']
def story(name):
    """財政の記事に入れる3つのまとまり（見出しつき）"""
    a,b,c=parts(*city(name));ku='区' if city(name)[2]=='w' else name[-1]
    return f'<h2>使い道が決まっているお金と、{ku}が決めるお金は、いくら？</h2><p>内訳がわかるいちばん新しい国の表、{Y}年度の決算で見ます。どのまちも同じ決まりで集めた数字なので、この記事のほかの額とは少し違います。</p>{a}<h2>{ku}が使い道を決めるお金は、何に使った？</h2>{b}<h2>毎年必ず出ていくお金は、いくら？</h2>{c}'
def point(name):
    """記事の最初の「ポイント」に入れる1行"""
    c,_,k=city(name);I=suii.S[c]['in_'][-1];g=O[c]['general'];ku='区' if k=='w' else name[-1]
    return f'{Y}年度に入ったお金{oku(I)}のうち、使い道が決まっているのは{(I-g)/I*100:.0f}%、{ku}が使い道を決めるのは{g/I*100:.0f}%'
