"""都道府県ごとの人口とお金の10年、くらしの数字を国のサイトから集め、tools/data/ken.json に書く。使い方: python3 tools/ken_data.py [ダウンロード先]（openpyxl と xlrd と pdftotext が必要。suii_data.py と同じ場所を渡すと、人口のファイルを使い回す）
年度が変わったら suii_data.py の FY と JY をのばし、CARD と SUG と GIIN を新しいファイルに替える。
資料: 都道府県決算状況調（2014年度から）、都道府県決算カード（最新の年度。使い道が決まっているか、職員の数、給料の額）、住民基本台帳に基づく人口、社会生活統計指標（2016年版と最新）、議員の所属党派別人員調（定数と人数。決算カードの議員定数は古いことがあるので使わない）。
書き出す形: {"fy","jy","fin":[決算の列],"ppl":[人口の列],"card":[決算カードの列],"kurashi":{番号:[前の年, いまの年]},"rows":{都道府県の番号:{"f":[列ごとに年度の順の値],"p":[列ごとに年の順の値],"c":[値],"k":{番号:[前, いま]}}}}。金額は千円。"""
import html,json,os,re,subprocess,sys
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
sys.dont_write_bytecode=True
import suii_data as S
from suii_data import FY,JY,HERE,fetch,num,cd
import openpyxl,io,xlrd
PRE='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
PAGE=lambda y:'https://www.soumu.go.jp/iken/zaisei/'+(f'h{y-1988}' if y<2019 else f'r{y-2018:02}')+'_todohuken'+('_00001' if y==2018 else '')+'.html'
CARD=(2024,'https://www.soumu.go.jp/main_content/001064044.xlsx')
GIIN='https://www.soumu.go.jp/main_content/001072101.pdf'  # 2025年12月31日の人数
SUG={'a':'https://www.e-stat.go.jp/stat-search/file-download?statInfId=0000313690{}&fileKind=0','b':'https://www.e-stat.go.jp/stat-search/file-download?statInfId=0000404125{}&fileKind=0'}
z=lambda x:re.sub(r'\s','',str(x if x is not None else ''))
KAN='[一二三四五六七八九十]+'
# 列の名前: 見出しの正規表現（大きな区分は漢数字、その内訳は数字の番号が付く）
IN=dict(zei='地方税',joyo='地方譲与税',tabako='市町村たばこ税都道府県交付金',tokurei='地方特例交付金',kofu='地方交付税',kotsu='交通安全対策特別交付金',futan='分担金及び負担金',shiyo='使用料',tesu='手数料',kuni='国庫支出金',kichi='国有提供施設',zaisan='財産収入',kifu='寄附金',kuriire='繰入金',kurikoshi='繰越金',shunyu='諸収入',kari='地方債')
OUT=dict(gikai='議会費',somu='総務費',minsei='民生費',eisei='衛生費',rodo='労働費',nogyo='農林水産業費',shoko='商工費',doboku='土木費',keisatsu='警察費',shobo='消防費',kyoiku='教育費',saigai='災害復旧費',kosaihi='公債費',shoshi='諸支出金',kuriage='前年度繰上充用金',**{f'wake{i}':n for i,n in enumerate(('利子割交付金','配当割交付金','株式等譲渡所得割交付金','分離課税所得割交付金','地方消費税交付金','ゴルフ場利用税交付金','特別地方消費税交付金','自動車取得税交付金','軽油引取税交付金','自動車税環境性能割交付金','法人事業税交付金','特別区財政調整交付金','道府県民税所得割臨時交付金'))})
SUB=dict(shakai='民生費内訳1社会福祉費',rojin='2老人福祉費',jido='3児童福祉費',seiho='4生活保護費',saikyu='5災害救助費',hokenjo='6保健所費',doro='2道路橋りょう費',kasen='3河川海岸費',kyosomu='教育費内訳1教育総務費',sho='2小学校費',chu='3中学校費',koko='4高等学校費',shien='5特別支援学校費',daigaku='9大学費')
SEI=dict(jinken='人件費',bukken='物件費',iji='維持補修費',fujo='扶助費',hojo='補助費等',kensetsu='普通建設事業費',saifuku='災害復旧事業費',shitsugyo='失業対策事業費',s_kosai='公債費',tsumi='積立金',toshi='投資及び出資金',kashi='貸付金',kuridashi='繰出金',s_kuriage='前年度繰上充用金')
FIN=['in_','out',*IN,*[k for k in OUT if not k.startswith('wake')],'wake','toku',*SUB,*SEI,'keijo','kosai','shorai','zaisei','sha','rinsai','cho','zaicho','gensai']
PPL=['tot','a0','a15','a65','a75','man','woman','gai','born','died','soc','home']
SEIK=dict(jinken='人件費',fujo='扶助費',kosaihi='公債費',bukken='物件費',iji='維持補修費',hojo='補助費等',kuridashi='繰出金',tsumi='積立金',toshi='投資及び出資金',kashi='貸付金',kensetsu='投資的経費計')
MOK=dict(gikai='議会費',somu='総務費',minsei='民生費',eisei='衛生費',rodo='労働費',nogyo='農林水産業費',shoko='商工費',doboku='土木費',keisatsu='警察費',shobo='消防費',kyoiku='教育費',saigai='災害復旧費',kosaihi='公債費',shoshi='諸支出金')
STAFF=dict(ippan='一般職員',keisatsu='警察官',kyoin='教育公務員',rinji='臨時職員',total='合計');PAY=dict(chiji='知事',fuku='副知事',gicho='議会議長',giin='議会議員')
CRD=['general','kei_in','rinsai','kei_out','ritsu','all_ippan',*(f's_{k}' for k in SEIK),*(f'k_{k}' for k in SEIK),*(f'm_{k}' for k in MOK),'m_wake',*(f'n_{k}' for k in STAFF),*(f'y_{k}' for k in PAY),'t_kojin','t_hojin','t_shohi','t_kuruma','giinsu','giin_ima','giin_josei']
# くらしの数字: (2016年版のファイルの番号, 最新の版のファイルの番号)
KURA={'#K06101':(46,32),'#K06201':(46,32),'#K04106':(46,32),'#I0920101':(44,30),'#A05203':(36,22),'#E09214':(40,26),'#J042011':(45,31),'#I0520101':(44,30),'#I0520102':(44,30)}
def book(u):
    b=open(fetch(u),'rb').read()
    if b[:2]==b'PK':return [(w.title,[list(r) for r in w.iter_rows(values_only=True)]) for w in openpyxl.load_workbook(io.BytesIO(b),data_only=True).worksheets]
    return [(w.name,[w.row_values(i) for i in range(w.nrows)]) for w in xlrd.open_workbook(file_contents=b).sheets()]
def tab(u,row=None):
    """47の都道府県が縦に並ぶ表。見出しの列と、番号ごとの行。row は、続きの表で県の名前がないときに使う、最初の県の行の番号"""
    for _,r in book(u):
        ix=[(i,PRE.index(z(x[0]))+1) for i,x in enumerate(r) if x and z(x[0]) in PRE]
        if not ix and row:assert z(r[row-1][0])=='(A)' and all(z(r[row+i][0])=='-' or num(r[row+i][0]) is not None for i in range(47)),u;ix=[(row+i,i+1) for i in range(47)]
        if len(ix)==47:
            h=ix[0][0];w=max(len(x) for x in r[:h+1]);hd=[''.join(z(r[i][j]) for i in range(h) if j<len(r[i])) for j in range(w)];hd=[re.sub(r'\(単位千円\)|\(単位%\)','',x) for x in hd]
            return hd,{p:r[i] for i,p in ix}
    raise ValueError(u)
v=lambda r,j:num(r[j]) or 0 if j<len(r) else 0
def top(hd,names,end='参考'):
    e=next((j for j,x in enumerate(hd) if x.lstrip('（(').startswith(end)),len(hd));o={}
    for k,n in names.items():
        h=[j for j in range(1,e) if re.match(rf'{KAN}{n}',hd[j])];assert len(h)<=1,(k,h);o[k]=h
    allh=[j for j in range(1,e) if re.match(KAN,hd[j])];used={j for l in o.values() for j in l};assert set(allh)==used,[hd[j] for j in allh if j not in used]
    return o
def year(a):
    y,u=a;o={p:{} for p in range(1,48)}
    for kind,names in (('in',IN),('out',OUT),('sei',SEI)):
        hd,R=tab(u[kind]);ix=top(hd,names)
        for p,r in R.items():
            q={k:v(r,l[0]) if l else 0 for k,l in ix.items()};t=v(r,1);assert abs(sum(q.values())-t)<=9,(y,kind,p,sum(q.values())-t)
            if kind=='out':
                q['toku']=q['wake11'];q['wake']=sum(q.pop(k) for k in list(q) if k.startswith('wake'))
                for k,n in SUB.items():q[k]=v(r,next(j for j,x in enumerate(hd) if x==n))
                q['out']=t
            if kind=='in':q['in_']=t
            if kind=='sei':assert t==o[p]['out'],(y,p)
            o[p].update(q)
    hd,R=tab(u['ritsu']);f=lambda n:next(j for j,x in enumerate(hd) if re.search(n,x))
    for k,n in dict(keijo=r'^経常収支比率',kosai='実質公債費比率',shorai='将来負担比率',zaisei='財政力指数').items():
        for p,r in R.items():o[p][k]=num(r[f(n)])
    hd,R=tab(u['kikin']);l=[j for j,x in enumerate(hd) if '末現在高' in x and '(B)' in x and '(C)' in x];assert len(l)==4,(y,[hd[j] for j in l])
    for p,r in R.items():o[p]['zaicho'],o[p]['gensai'],_,o[p]['cho']=(v(r,j) for j in l)
    sha=rin=None
    for x in u['sai']:
        hd,R=tab(x,7)
        for j,h in enumerate(hd):
            if re.search(r'[総合]計[（(]1',h) and '末現在高' in h:sha=(R,j,hd)
            if re.search(r'^\d+臨時財政対策債',h) and '末現在高' in h:rin=(R,j,hd)
    assert sha and rin,y
    for k,(R,j,hd) in dict(sha=sha,rinsai=rin).items():
        j=next(i for i in range(j+1,j+12) if '差引現在高' in hd[i])
        for p,r in R.items():o[p][k]=v(r,j)
    return y,o
def links(y):
    s=open(fetch(PAGE(y)),'rb').read().decode('cp932','replace');o={}
    for m in re.finditer(r'<(?:p|li|td|h\d)[^>]*>(.*?)</(?:p|li|td|h\d)>',s,re.S):
        t=z(re.sub(r'<[^>]*>|&nbsp;','',m[1])).replace('－','-').replace('−','-').replace('‐','-');h=['https://www.soumu.go.jp'+x for x in re.findall(r'href="([^"]*main_content[^"]*\.xlsx?)"',m[1])]
        for k,n in dict(in_=r'^3-2',out=r'^5-2',sei=r'^6-2',ritsu=r'^1-3',kikin=r'^13-2-\(1\)',sai=r'^17-2').items():
            if h and re.search(n,t):o.setdefault(k.strip('_'),h if k=='sai' else h[0])
    assert len(o)==6,(y,o);return o
def ppl(a):
    y,k,u=a;o={}
    for r in S.sheet(u):
        if not S.isc(r[0]):continue
        c=cd(r[0])
        if c[2:5]!='000':continue
        p=int(c[:2]);x=[num(q) or 0 for q in r[3:]]
        if k=='age':
            if z(r[3])=='計':a=x[2:23];o[p]=dict(a0=sum(a[:3]),a15=sum(a[3:13]),a65=sum(a[13:15]),a75=sum(a[15:]))
        elif k=='gai':o[p]=dict(gai=x[2])
        else:o[p]=dict(man=x[0],woman=x[1],tot=x[2],home=x[3],born=x[7],died=x[13],soc=x[6]-x[12])  # 県の中の引っ越しも両方に入るが、差し引くと消える
    assert len(o)==47,(y,k,len(o));return y,o
def card():
    """決算カードは1県1枚。見出しの場所は毎年ほぼ同じなので、見出しを確かめながら読む"""
    o={}
    w=openpyxl.load_workbook(fetch(CARD[1]),data_only=True)
    for s in w.worksheets:
        p=re.sub(r'^\d+','',z(s.title))
        if p not in PRE:continue
        L=[[(c.column,z(c.value)) for c in r if c.value not in (None,'')] for r in s.iter_rows()];n=lambda x:num(x) or 0
        def after(name,lo,hi,nth=0,rows=L):
            """name の見出しの右にある数字の並び（列は lo から hi まで）"""
            h=[r for r in rows if any(lo<=c<hi and re.fullmatch(name,x) for c,x in r)];assert len(h)>nth,(p,name)
            c0=next(c for c,x in h[nth] if lo<=c<hi and re.fullmatch(name,x));return [x for c,x in h[nth] if c0<c<hi]
        A,B,M,E=1,42,75,130;q={}
        i=next(i for i,r in enumerate(L) if any('性質別歳出の状況' in x for _,x in r));up,dn=L[:i],L[i:]
        q['in_']=n(after('歳入合計',A,B,rows=up)[0]);q['kei_in']=n(after('歳入合計',A,B,rows=up)[2]);q['rinsai']=sum(n(after(k,A,B,rows=up)[0]) for k in (r'うち減収補[塡填]債\(特例分\)','うち臨時財政対策債'))
        for k,nm in SEIK.items():x=after(nm,A,B,rows=dn);q[f'r_{k}'],q[f's_{k}'],q[f'k_{k}']=n(x[0]),n(x[2]),n(x[3]) if len(x)>3 and k!='kensetsu' else 0
        for k,nm in MOK.items():x=after(nm,B,M+6,rows=dn);q[f'm_{k}']=n(x[-1])
        q['m_wake']=sum(n(after(nm,B,M+6,rows=dn)[-1]) for k,nm in OUT.items() if k.startswith('wake') and nm not in ('特別地方消費税交付金','道府県民税所得割臨時交付金'));q['all_ippan']=n(after('歳出合計',A,B,rows=dn)[2])
        x=[(c,t) for r in dn for c,t in r if c<48];j=lambda t:next(i for i,(c,q) in enumerate(x) if q.startswith(t))
        q['kei_out']=next(n(t) for c,t in x[j('経常経費充当一般財源等計')+1:] if num(t) and 34<=c<=36 and num(t)>1e6);q['general']=next(n(t) for c,t in x[j('歳入一般財源等')+1:] if num(t) and 34<=c<=36 and num(t)>1e6)
        q['ritsu']=n(after('経常収支比率',30,48,rows=dn[10:])[0])
        for k,nm in STAFF.items():q[f'n_{k}']=n(after(nm,M,E,rows=up)[0])
        for k,nm in PAY.items():q[f'y_{k}']=n(after(nm,M,E,rows=up)[-1])*100
        T=lambda nm:n(after(nm,B,M,rows=up)[0]);q['t_kojin']=T('所得割')+T('個人均等割');q['t_hojin']=T('法人均等割')+T('法人税割')+T('法人分');q['t_shohi']=T('地方消費税');q['t_kuruma']=T('自動車税')+T('軽油引取税')
        o[PRE.index(p)+1]=q
    assert len(o)==47;return o
def giin():
    """都道府県議会の定数、いまの人数、そのうち女性"""
    t=subprocess.run(['pdftotext','-layout',fetch(GIIN),'-'],capture_output=True,text=True,check=True).stdout.split('都道府県議会議員の所属党派別人員調')[1].split('市区長の所属党派別人員調')[0];o={}
    for l in t.splitlines():
        m=re.match(r'\s*(\D+?)\s+(\d[\d,\s]*)$',l);k=z(m[1]) if m else ''
        if k in PRE or k=='合計':
            r=[int(x.replace(',','')) for x in m[2].split()];assert r[-4]+r[-3]==r[-2]==r[0]-r[-1],l;o[k]=(r[0],r[-2],r[-3])
    assert len(o)==48 and all(sum(o[p][i] for p in PRE)==o['合計'][i] for i in range(3)),len(o)
    return {i:o[p] for i,p in enumerate(PRE,1)}
def kura():
    o={p:{} for p in range(0,48)};Y={}
    for k,(a,b) in KURA.items():
        for w,f in enumerate((SUG['a'].format(a),SUG['b'].format(b))):
            for _,r in book(f):
                hr=next((i for i,x in enumerate(r) if k in map(z,x)),None)
                if hr is None:continue
                j=list(map(z,r[hr])).index(k);W=len(r[hr])
                if w==0:  # 2016年版は、1つの数字に3つの年が並ぶ。いちばん新しい年を取る
                    e=j
                    while e+1<W and not z(r[hr][e+1]).startswith('#') and re.fullmatch(r'\d{4}(\.0)?',z(r[hr+1][e+1])):e+=1
                    y=z(r[hr+1][e])[:4];j=e
                else:y=next(z(x[j]) for x in r[hr:] if re.match(r'20\d\d',z(x[j])))[:4]
                Y.setdefault(k,[None,None])[w]=int(y)
                for x in r[hr:]:
                    n=''.join(map(z,x[:12]));p=0 if '全国' in n else next((i for i,q in enumerate(PRE,1) if q in n),None)
                    if p is not None and num(x[j]) is not None:o[p].setdefault(k,[None,None])[w]=num(x[j])
                break
            else:raise ValueError((k,f))
    bad=[(p,k) for p in o for k in KURA if None in o[p].get(k,[None])];assert not bad,bad[:9]
    return Y,o
if __name__=='__main__':
    os.makedirs(S.DIR,exist_ok=True);J=[(y,links(y)) for y in FY];K=[]
    for y in JY:
        for a in open(fetch(S.LIST.format(y)),encoding='utf-8').read().split('<article class="stat-dataset_list-item">')[1:]:
            t=re.search(r'data-key="uid"[^>]*>\s*(.*?)\s*</a>',a,re.S);i=re.search(r'statInfId=(\d+)&(?:amp;)?fileKind=0',a);k=t and S.KIND.get(z(t[1]))
            if k and i:K.append((y,k,f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={i[1]}&fileKind=0'))
    with ThreadPoolExecutor(6) as ex:list(ex.map(fetch,[x for _,u in J for q in u.values() for x in (q if isinstance(q,list) else [q])]+[k[2] for k in K]+[CARD[1],GIIN]+[SUG['a'].format(a) for a,_ in KURA.values()]+[SUG['b'].format(b) for _,b in KURA.values()]))
    F={};P={}
    with ProcessPoolExecutor() as ex:
        c,k=ex.submit(card),ex.submit(kura)
        for y,o in ex.map(year,J):F[y]=o
        for y,o in ex.map(ppl,K):
            for p,x in o.items():P.setdefault(p,{}).setdefault(y,{}).update(x)
        C=c.result();KY,KV=k.result()
    for p,x in giin().items():C[p].update(zip(('giinsu','giin_ima','giin_josei'),x))
    # 性別が示されていない人が数人いる年がある
    # 確かめ: 決算状況調と決算カードが合うか、使い道を決めるお金の足し算が合うか、人口の足し算が合うか、市区町村の人口の合計と合うか
    Y=CARD[0];E=[]
    for p in range(1,48):
        f,q=F[Y][p],C[p]
        for n,a,b,w in (('歳入',q['in_'],f['in_'],0),('人件費',q['r_jinken'],f['jinken'],0),('補助費',q['r_hojo'],f['hojo'],0),('公債費',q['r_kosaihi'],f['s_kosai'],0),('経常収支比率',q['ritsu'],f['keijo'],.05),('割合の計算',round(q['kei_out']/(q['kei_in']+q['rinsai'])*100,1),q['ritsu'],.11),
          ('性質の和',sum(q[f's_{k}'] for k in SEIK),q['all_ippan'],99),('目的の和',sum(q[f'm_{k}'] for k in MOK)+q['m_wake'],q['all_ippan'],99),('毎年の和',sum(q[f'k_{k}'] for k in SEIK),q['kei_out'],99),('職員の和',sum(q[f'n_{k}'] for k in STAFF if k!='total'),q['n_total'],0)):
            if abs(a-b)>w:E.append((PRE[p-1],n,a,b))
    M=json.load(open(HERE+'/data/suii.json'));T={}
    for c0,x in M['rows'].items():T[int(c0[:2])]=T.get(int(c0[:2]),0)+x[1][0][-1]
    for p in range(1,48):
        for y in JY:
            x=P[p][y]
            if abs(sum(x[k] for k in ('a0','a15','a65','a75'))-x['tot'])>max(9,x['tot']*.001) or not 0<=x['tot']-x['man']-x['woman']<99:E.append((PRE[p-1],y,'人口',x))
        if abs(T[p]-P[p][JY[-1]]['tot'])>0:E.append((PRE[p-1],'市区町村の合計',T[p],P[p][JY[-1]]['tot']))
    print('合わない',len(E),E[:12])
    it=lambda x:None if x is None else int(x) if float(x).is_integer() else round(x,3)
    json.dump(dict(fy=list(FY),jy=list(JY),fin=FIN,ppl=PPL,card=CRD,cy=Y,kurashi=KY,japan=KV[0],rows={p:dict(f=[[it(F[y][p][n]) for y in FY] for n in FIN],p=[[it(P[p][y][n]) for y in JY] for n in PPL],c=[it(C[p][n]) for n in CRD],k=KV[p]) for p in range(1,48)}),open(HERE+'/data/ken.json','w'),ensure_ascii=False,separators=(',',':'))
    print('都道府県',47,'大きさ',os.path.getsize(HERE+'/data/ken.json'))
