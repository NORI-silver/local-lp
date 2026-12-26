"""まちごとの、人口とお金の10年あまりの動きを国のサイトから集め、tools/data/suii.json に書く。使い方: python3 tools/suii_data.py [ダウンロード先]（openpyxl と xlrd が必要。古い年は .xls のため）
年度が変わったら FY と JY の終わりの年を1つのばす。ファイルの番号は、総務省のページと e-Stat の一覧から読む。
書き出す形: {"fy":[決算の年度], "jy":[人口の年（1月1日）], "fin":[決算の列], "ppl":[人口の列], "rows":{団体コード:[[決算の列ごとに、年度の順の値], [人口の列ごとに、年の順の値]]}}。金額は千円。数字がないところは null。"""
import io,json,os,re,sys,tempfile,urllib.request,warnings
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import openpyxl,xlrd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));FY=range(2014,2025);JY=range(2015,2027)
DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
PAGE=lambda y:'https://www.soumu.go.jp/iken/zaisei/'+(f'h{y-1988}' if y<2019 else f'r{y-2018:02}')+'_shichouson.html'  # 市町村別決算状況調
LIST='https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&toukei=00200241&tstat=000001039591&cycle=7&year={}0&month=0&tclass1=000001039601&result_back=1&tclass2val=0'  # 住民基本台帳に基づく人口、人口動態及び世帯数調査
KIND={'【総計】市区町村別人口、人口動態及び世帯数':'mv','【総計】市区町村別年齢階級別人口':'age','【外国人住民】市区町村別人口、人口動態及び世帯数':'gai'}
MOVE={'044237':'042161','403059':'402311'}  # 富谷町→富谷市（2016年）、那珂川町→那珂川市（2018年）
# 大きな区分は「一」「二」などの番号が付いた列。見出しで選んで足す
IN=dict(zei='地方税$',kokin='譲与税|割交付金|消費税交付金|利用税交付金|取得税交付金|引取税交付金|事業税交付金|特例交付金',kofu='地方交付税$',toku='特別区財政調整交付金',kuni='国庫支出金$',ken='都道府県支出金$',ryokin='分担金及び負担金|使用料|手数料',kifu='寄附金',kuriire='繰入金',kurikoshi='繰越金',kari='地方債$')
OUT=dict(gikai='議会費',somu='総務費',minsei='民生費',eisei='衛生費',nogyo='農林水産業費',shoko='商工費',doboku='土木費',shobo='消防費',kyoiku='教育費',saigai='災害復旧費',kosaihi='公債費')
SEI=dict(jinken='人件費',fujo='扶助費',bukken='物件費',hojo='補助費等',kensetsu='普通建設事業費',tsumi='積立金',kuridashi='繰出金')
SUB={0:dict(in_=r'^歳入総額',out=r'^歳出総額',keijo=r'^経常収支比率'),1:dict(kojin=r'市町村民税個人分',kotei=r'うち固定資産税'),2:dict(rojin=r'^2老人福祉費',jido=r'^3児童福祉費',seiho=r'^4生活保護費'),3:{},4:dict(sha=r'^地方債現在高',cho=r'^積立金現在高$')}
TOP={1:IN,2:OUT,3:SEI}
FIN=['in_','out','keijo',*IN,'kojin','kotei',*OUT,'rojin','jido','seiho',*SEI,'sha','cho']
PPL=['tot','a0','a15','a65','a75','man','woman','gai','born','died','came','left','home']
def fetch(u):
    p=f'{DIR}/{re.sub(r"[^0-9a-zA-Z.]","_",u[8:])[-120:]}'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as r:b=r.read()
        open(p,'wb').write(b)
    return p
def sheet(u):
    b=open(fetch(u),'rb').read()
    if b[:2]==b'PK':return [list(r) for r in openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True).worksheets[0].iter_rows(values_only=True)]
    s=xlrd.open_workbook(file_contents=b).sheet_by_index(0);return [s.row_values(i) for i in range(s.nrows)]
def num(x):
    if isinstance(x,(int,float)):return x
    s=str(x or '').replace(',','').strip();return float(s) if re.fullmatch(r'-?\d+(\.\d+)?',s) else None
cd=lambda x:re.sub(r'\.0$','',str(x or '').strip()).zfill(6)
isc=lambda x:bool(re.fullmatch(r'\s*\d{5,6}(\.0)?\s*',str(x or '')))
def fin(a):
    """決算の1ファイル。大きな区分の合計が総額と合うかは、まとめるときに確かめる"""
    y,k,u=a;r=sheet(u);st=next(i for i,x in enumerate(r) if len(x)>14 and isc(x[14]));w=len(r[st])
    hd=[re.sub(r'\(単位千円\)','',re.sub(r'\s','',''.join(str(r[i][j]) for i in range(1,st) if j<len(r[i]) and r[i][j] is not None))) for j in range(w)]
    ix={}
    for n,p in SUB[k].items():
        h=[j for j in range(16,w) if re.search(p,hd[j])];assert h,(y,k,n);ix[n]=h[:1]
    if k in TOP:
        end=next((j for j in range(16,w) if hd[j].startswith('参考') or hd[j]=='合計'),w)
        head=[j for j in range(16,end) if re.match(r'^[一二三四五六七八九十]+',hd[j])]+[end]
        g=[]
        for a,b in zip(head,head[1:]):
            m=re.match(r'^[一二三四五六七八九十]+(.*?)(1.*)?$',hd[a]);g.append((m[1],list(range(a,b)) if m[2] else [a]))  # 合計の列がなく、内訳だけの年がある
        for n,p in TOP[k].items():
            h=[c for t,cs in g if re.search(p if k==1 else '^'+p,t) for c in cs];assert h or n=='toku',(y,k,n,[t for t,_ in g]);ix[n]=h
        ix[f'sum{k}']=[c for _,cs in g for c in cs]
    o={}
    for x in r:
        if len(x)>14 and isc(x[14]):
            q={n:[num(x[j]) for j in l] for n,l in ix.items()};o[cd(x[14])]={n:None if all(v is None for v in l) and n in('keijo',) else sum(v or 0 for v in l) for n,l in q.items()}
    return y,o
def ppl(a):
    y,k,u=a;o={}
    for r in sheet(u):
        if not isc(r[0]) or not str(r[2] or '').strip(' -'):continue
        c=cd(r[0]);v=[num(x) or 0 for x in r[3:]]
        if k=='age':
            if str(r[3]).strip()=='計':a=v[2:23];o[c]=dict(a0=sum(a[:3]),a15=sum(a[3:13]),a65=sum(a[13:15]),a75=sum(a[15:]),all=v[1])
        elif k=='gai':o[c]=dict(gai=v[2])
        else:o[c]=dict(man=v[0],woman=v[1],tot=v[2],home=v[3],came=v[6],born=v[7],left=v[12],died=v[13])
    return y,o
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True);J=[];K=[]
    for y in FY:
        l=list(dict.fromkeys(re.findall(r'main_content/\d+\.xlsx?',open(fetch(PAGE(y)),'rb').read().decode('cp932','replace'))))[:10];assert len(l)==10,y
        J+=[(y,i%5,'https://www.soumu.go.jp/'+f) for i,f in enumerate(l)]
    for y in JY:
        n=0
        for a in open(fetch(LIST.format(y)),encoding='utf-8').read().split('<article class="stat-dataset_list-item">')[1:]:
            t=re.search(r'data-key="uid"[^>]*>\s*(.*?)\s*</a>',a,re.S);i=re.search(r'statInfId=(\d+)&(?:amp;)?fileKind=0',a);k=t and KIND.get(re.sub(r'\s','',t[1]))
            if k and i:K.append((y,k,f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={i[1]}&fileKind=0'));n+=1
        assert n==3,(y,n)
    with ThreadPoolExecutor(6) as ex:list(ex.map(fetch,[x[2] for x in J+K]))
    F={};P={}
    with ProcessPoolExecutor() as ex:
        for D,f,l in ((F,fin,J),(P,ppl,K)):
            for y,o in ex.map(f,l):
                for c,v in o.items():D.setdefault(MOVE.get(c,c),{}).setdefault(y,{}).update(v)
    codes=list(json.load(open(HERE+'/data/machi.json'))['rows']);it=lambda v:None if v is None else int(v) if float(v).is_integer() else round(v,1)
    bad=[(c,y,k) for c in codes for y in FY for k,t in ((1,'in_'),(2,'out'),(3,'out')) if abs(F[c][y][f'sum{k}']-F[c][y][t])>5];print('合計が総額と合わない:',len(bad),bad[:10])
    # 外国人が少ないまちは、外国人の年齢が公表されないため、年齢別の合計が人口より少し小さい
    bad=[(c,y,P[c][y]) for c in codes for y in JY if not 0<=P[c][y]['tot']-sum(P[c][y][k] for k in ('a0','a15','a65','a75'))<=P[c][y]['gai']+3 or abs(P[c][y]['man']+P[c][y]['woman']-P[c][y]['tot'])>9];print('年齢や男女の合計が人口と合わない:',len(bad),bad[:5])
    R={c:[[[it(F[c][y][n]) for y in FY] for n in FIN],[[it(P[c][y][n]) for y in JY] for n in PPL]] for c in codes}
    print(len(R),'自治体','数字なし',{n:sum(v is None for x in R.values() for v in x[0][i]) for i,n in enumerate(FIN) if any(v is None for x in R.values() for v in x[0][i])})
    open(HERE+'/data/suii.json','w').write(json.dumps(dict(fy=list(FY),jy=list(JY),fin=FIN,ppl=PPL))[:-1]+',"rows":{\n'+',\n'.join(json.dumps(c)+':'+json.dumps(v,separators=(',',':')) for c,v in R.items())+'\n}}\n')
