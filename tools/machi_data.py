"""まちごとの数字のページ（/machi/）に使う、3年分の決算と人口を国のサイトから集め、tools/data/machi.json に書く。使い方: python3 tools/machi_data.py [ダウンロード先]（openpyxl が必要）
年度が変わったら YEARS と AGE、POP、GOMI のURLを新しい年度のファイルに差し替える。
書き出す形: {"cols":[決算の列の名前], "rows":{団体コード:{"y":[年度ごとの値の列], "age":[...], "mv":[...], "gomi":[[前年度の量, リサイクル率],[今年度]]}}}。金額は千円。数字がないところは null。"""
import json,os,re,sys,tempfile,unicodedata,urllib.request,warnings
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import openpyxl
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));M='https://www.soumu.go.jp/main_content/'
# 市町村別決算状況調の10ファイル（都市別5つ、町村別5つ。概況、歳入、目的別歳出、性質別歳出、地方債現在高等の順）
YEARS={2022:None,2023:['000999900','000999901','000999902','000999903','000999904','000999905','000999906','000999908','000999910','000999911'],
 2024:['001061669','001061670','001061671','001061672','001061673','001061674','001061675','001061676','001061677','001061678']}
PAGE={2022:'https://www.soumu.go.jp/iken/zaisei/r04_shichouson.html'}  # ファイル番号をページから読む年度
POP=M+'001083789.xlsx';AGE=M+'000892953.xlsx'  # 住民基本台帳 令和8年1月1日（人口動態、年齢階級別）
GOMI={y:'https://www.env.go.jp/recycle/waste_tech/ippan/'+y+'/data/shori/city/{:02}/01.xlsx' for y in ('r5','r6')}
# 列の名前: (何番目のファイルか, 見出しの正規表現)
COLS={'pop':(0,r'住民基本台帳登載人口'),'area':(0,r'面積'),'keijo':(0,r'^経常収支比率'),'zaisei':(0,r'財政力指数'),'kosai':(0,r'実質公債費比率'),'shorai':(0,r'将来負担比率'),'in':(0,r'^歳入総額'),'out':(0,r'^歳出総額'),
'zei':(1,r'^一地方税'),'kofu':(1,r'^十[四五]地方交付税'),'kuni':(1,r'^(十九|二十)国庫支出金'),'ken':(1,r'^二十[一二]都道府県支出金'),'furusato':(1,r'ふるさと納税'),'kari':(1,r'^二十[七八]地方債'),'tokubetsuku':(1,r'特別区財政調整交付金'),'kuriire':(1,r'^二十[四五]繰入金'),'kurikoshi':(1,r'^二十[五六]繰越金'),
'gikai':(2,r'^一議会費'),'somu':(2,r'^二総務費'),'minsei':(2,r'^三民生費'),'shakai':(2,r'^民生費内訳1社会福祉費'),'rojin':(2,r'^2老人福祉費'),'jido':(2,r'^3児童福祉費'),'seiho':(2,r'^4生活保護費'),'eisei':(2,r'^四衛生費'),'hokenjo':(2,r'^3保健所費'),'seiso':(2,r'^4清掃費'),
'nogyo':(2,r'^六農林水産業費'),'shoko':(2,r'^七商工費'),'doboku':(2,r'^八土木費'),'doro':(2,r'^2道路橋りょう費'),'koen':(2,r'公園費'),'shobo':(2,r'^九消防費'),'kyoiku':(2,r'^十教育費'),'sho':(2,r'^2小学校費'),'chu':(2,r'^3中学校費'),'kyushoku':(2,r'学校給食費'),'kyosomu':(2,r'^教育費内訳1教育総務費'),'shakyo':(2,r'^7社会教育費'),'taiiku':(2,r'体育施設費等'),'saigai':(2,r'^十一災害復旧費'),'kosaihi':(2,r'^十二公債費'),
'jinken':(3,r'^一人件費'),'giin':(3,r'議員報酬等'),'shucho':(3,r'市町村長等特別職の給与'),'shokuin':(3,r'職員総数'),'itaku':(3,r'^6委託料'),'kensetsu':(3,r'^六普通建設事業費'),
'sha':(4,r'^地方債現在高'),'cho':(4,r'^積立金現在高$'),'zaicho':(4,r'財政調整基金')}
DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
def fetch(u):
    p=f'{DIR}/{re.sub(r"[^0-9a-zA-Z.]","_",u[8:])}'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=120) as r:b=r.read()
        open(p,'wb').write(b)
    return p
def sheet(u):return list(openpyxl.load_workbook(fetch(u),read_only=True,data_only=True).worksheets[0].iter_rows(values_only=True))
def num(x):
    if isinstance(x,(int,float)):return x
    s=str(x or '').replace(',','').strip();return float(s) if re.fullmatch(r'-?\d+(\.\d+)?',s) else None
nk=lambda s:re.sub(r'\s','',unicodedata.normalize('NFKC',str(s))).replace('ケ','ヶ').replace('條','条')
CODE=re.compile(r'\s*\d{5,6}\s*');cd=lambda x:str(x).strip().zfill(6)
def one(a):
    """決算の1ファイルから、COLS のうち kind 番目のファイルの列を抜き出す"""
    u,kind=a;r=sheet(u);st=next(i for i,x in enumerate(r) if CODE.fullmatch(str(x[14] or '')))
    hd=[re.sub(r'\s|\(単位千円\)','',''.join(str(r[i][j]) for i in range(1,st) if j<len(r[i]) and r[i][j] is not None)) for j in range(max(len(x) for x in r[:st]))]
    ix={}
    for k,(f,p) in COLS.items():
        if f!=kind:continue
        hit=[j for j,h in enumerate(hd) if j>15 and re.search(p,re.sub(r'^(（参考）.*)','',h))]
        assert hit,(u,k,p);ix[k]=hit[0]
    if kind==3 and '市' in str(r[st][15]):print(os.path.basename(u),{k:hd[j] for k,j in ix.items()})
    o={}
    for x in r:
        if CODE.fullmatch(str(x[14] or '')):o[cd(x[14])]={k:num(x[j]) for k,j in ix.items()}
    return kind,o
def gomi(a):
    y,i=a;o={}
    for r in sheet(GOMI[y].format(i)):
        if r[2] and re.fullmatch(r'\d{5}',str(r[1] or '')) and str(r[1])[2:]!='000' and num(r[11]):o[nk(r[0])+nk(r[2])]=[round(num(r[11])),None if num(r[37]) is None else round(num(r[37]),1)]
    return y,o
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True)
    for y,p in PAGE.items():
        s=open(fetch(p),'rb').read().decode('cp932','replace');YEARS[y]=list(dict.fromkeys(re.findall(r'main_content/(\d+)\.xlsx',s)));assert len(YEARS[y])==10,YEARS[y]
    with ThreadPoolExecutor(8) as ex:list(ex.map(fetch,[M+n+'.xlsx' for l in YEARS.values() for n in l]+[POP,AGE]+[GOMI[y].format(i) for y in GOMI for i in range(1,48)]))
    D={}
    with ProcessPoolExecutor() as ex:
        jobs=[(y,M+n+'.xlsx',i%5) for y,l in YEARS.items() for i,n in enumerate(l)]
        for (y,_,_),(k,o) in zip(jobs,ex.map(one,[(u,k) for _,u,k in jobs])):
            for c,v in o.items():D.setdefault(c,{}).setdefault(y,{}).update(v)
        G={y:{} for y in GOMI}
        for y,o in ex.map(gomi,[(y,i) for y in GOMI for i in range(1,48)]):G[y].update(o)
    age={cd(r[0]):[int(v) for v in r[4:26]] for r in sheet(AGE) if CODE.fullmatch(str(r[0] or '')) and r[3]=='計'}
    pop={cd(r[0]):r for r in sheet(POP) if CODE.fullmatch(str(r[0] or ''))}
    base=json.load(open(HERE+'/data/ranking.json'));C=list(COLS);R={};pre='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
    for b in base:
        c,k=b[0],pre[b[1]-1]+nk(b[2]);d=D.get(c,{});p=pop.get(c);it=lambda v:None if v is None else int(v) if float(v).is_integer() else v
        R[c]=dict(y=[[it(d.get(y,{}).get(n)) for n in C] for y in YEARS],age=age.get(c) and age[c][1:],  # 5歳きざみ
          mv=p and [int(p[i] or 0) for i in (10,16,9,15,6)],  # 生まれた人、亡くなった人、転入、転出、世帯
          gomi=[G[y].get(k) for y in GOMI])
    print(len(R),'自治体',{n:sum(not v[n] for v in R.values()) for n in ('age','mv')},'決算なし',[c for c,v in R.items() if any(all(x is None for x in l) for l in v['y'])],'ごみなし',[sum(v['gomi'][i] is None for v in R.values()) for i in (0,1)])
    open(HERE+'/data/machi.json','w').write(json.dumps(dict(years=list(YEARS),cols=C),ensure_ascii=False)[:-1]+',"rows":{\n'+',\n'.join(json.dumps(c)+':'+json.dumps(v,separators=(',',':')) for c,v in R.items())+'\n}}\n')
