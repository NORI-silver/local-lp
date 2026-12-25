"""全国の市区町村の数字を国のサイトから集め、tools/data/ranking.json に書く。使い方: python3 tools/ranking_data.py（openpyxl が必要）
年度が変わったら SRC のURLを新しい年度のファイルに差し替え、tools/ranking.py の年度の説明も直す。
列: [団体コード, 都道府県番号, 名前, 人口, 財政力指数, 経常収支比率, 実質公債費比率, 将来負担比率, 1人の借金(万円), 1人の貯金(万円), 待機児童, 保育の申込者, 人口の増減率, 1人1日のごみ(g)]
将来負担比率の -1 は「負担なし」（公表値は「-」）。null は数字がないもの。"""
import json,os,re,sys,tempfile,unicodedata,urllib.request,warnings
from concurrent.futures import ThreadPoolExecutor
import openpyxl
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));M='https://www.soumu.go.jp/main_content/'
CFA='https://www.cfa.go.jp/assets/contents/node/basic_page/field_ref_resources/68234dca-5d01-4ec2-ac2f-86f598c55b5c/'
SRC=dict(fin=M+'001105490.xlsx',           # 全市町村の主要財政指標（令和7年度）
 pop=M+'001083789.xlsx',                   # 住民基本台帳人口・人口動態（令和8年1月1日、総計）
 city1=M+'001061669.xlsx',town1=M+'001061674.xlsx',  # 市町村別決算状況調（令和6年度）概況: 決算と同じ時点の人口
 city5=M+'001061673.xlsx',town5=M+'001061678.xlsx',  # 同 地方債現在高、積立金現在高
 taiki=CFA+'3e3cd95a/20260826_%20policies_hoiku_torimatome_r%EF%BC%98_02.xlsx',  # 保育の申込者の状況（令和8年4月1日）
 **{f'gomi{i:02}':f'https://www.env.go.jp/recycle/waste_tech/ippan/r6/data/shori/city/{i:02}/01.xlsx' for i in range(1,48)})  # 一般廃棄物処理実態調査（令和6年度）
DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
def get(k):
    p=f'{DIR}/{k}.xlsx'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(SRC[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=120) as r:b=r.read()
        open(p,'wb').write(b)
    return p
os.makedirs(DIR,exist_ok=True)
with ThreadPoolExecutor(6) as ex:list(ex.map(get,SRC))
def rows(k,sheet=0):
    w=openpyxl.load_workbook(get(k),read_only=True,data_only=True)
    return list((w[sheet] if isinstance(sheet,str) else w.worksheets[sheet]).iter_rows(values_only=True))
num=lambda x:float(x) if isinstance(x,(int,float)) else float(x.replace(',','')) if isinstance(x,str) and re.fullmatch(r'\s*-?[\d,]+(\.\d+)?\s*',x) else None
nk=lambda s:re.sub(r'\s','',unicodedata.normalize('NFKC',str(s))).replace('ケ','ヶ').replace('條','条')
code=lambda x:re.sub(r'\D','',str(x or '')).zfill(6)
fin={code(r[0]):r for r in rows('fin') if r[2] and re.fullmatch(r'\d{5,6}',str(r[0] or ''))}
pop={code(r[0]):r for r in rows('pop') if re.fullmatch(r'\d{5,6}',str(r[0] or ''))}
debt={}
for k in ('city','town'):
    ppl={code(r[14]):num(r[16]) for r in rows(k+'1') if re.fullmatch(r'\s*\d{5,6}\s*',str(r[14] or ''))}
    for r in rows(k+'5'):
        c=code(r[14])
        if c in ppl and num(r[17]) is not None:debt[c]=((num(r[16]) or 0)/ppl[c]/10,num(r[17])/ppl[c]/10)  # 地方債の「-」は残高なし
taiki={nk(r[2])+nk(r[3]):(num(r[15]),num(r[4])) for r in rows('taiki','申込者の状況') if isinstance(r[1],(int,float)) and r[3]}
gomi={}
for i in range(1,48):
    for r in rows(f'gomi{i:02}'):
        if r[2] and re.fullmatch(r'\d{5}',str(r[1] or '')) and str(r[1])[2:]!='000' and num(r[11]):gomi[nk(r[0])+nk(r[2])]=num(r[11])
R=lambda x,n:None if x is None else round(x,n)
out=[];miss={k:[] for k in ('pop','debt','taiki','gomi')}
for c,f in fin.items():
    k=nk(f[1])+nk(f[2]);p=pop.get(c);d=debt.get(c);t=taiki.pop(k,None);g=gomi.pop(k,None)
    for n,v in (('pop',p),('debt',d),('taiki',t),('gomi',g)):
        if not v:miss[n].append(f[1]+f[2])
    s=num(f[6])
    out.append([c,int(c[:2]),f[2].strip(),int(p[5]) if p else None,num(f[3]),num(f[4]),num(f[5]),-1 if s is None and str(f[6]).strip() in '-－―‐' else s,
      R(d and d[0],1),R(d and d[1],1),t and (None if t[0] is None else int(t[0])),t and t[1] and int(t[1]),R(p and num(p[20]),2),R(g,0) and int(round(g))])
print(len(out),'自治体',{k:(len(v),v[:40]) for k,v in miss.items()});print('名前が合わない:',list(taiki)[:20],list(gomi)[:20])
os.makedirs(HERE+'/data',exist_ok=True)
open(HERE+'/data/ranking.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in out)+'\n]\n')
