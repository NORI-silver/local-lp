"""国の人口予測（社人研の市区町村別の推計、4回分）と、国勢調査の結果を集め、tools/data/yosoku.json に書く。使い方: python3 tools/yosoku_data.py [保存先]（openpyxl と xlrd が必要）
列: [団体コードの上5けた, 2005年, 2010年, 2015年, 2020年, 2025年の人口, 2008年・2013年・2018年・2023年に出た「2025年の予測」, 2023年に出た2030年・2035年・2040年・2050年の予測]
推計に市町村別の数字がないところ（福島県など）は null。2005年と2008年の推計は、いまの市区町村に合わせて合併前の数を足す（まちの一部だけが移った分は直していない）。"""
import json,os,re,sys,tempfile,urllib.request
from concurrent.futures import ThreadPoolExecutor
import openpyxl,xlrd
HERE=os.path.dirname(os.path.abspath(__file__));I='https://www.ipss.go.jp/pp-shicyoson/j/shicyoson'
SRC={'c25.xlsx':'https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040506423&fileKind=0',  # 令和7年国勢調査 人口等基本集計 第1-1表
 'p23.xlsx':I+'23/2gaiyo_hyo/kekkahyo1.xlsx','p18.xls':I+'18/2gaiyo_hyo/kekkahyo1.xls','p13.xls':I+'13/2gaiyo_hyo/kekkahyo1.xls',
 **{f'p08_{i:02}.xls':I+f'08/kekka1/kekkahyo1/kekkahyo1-{i:02}.xls' for i in range(1,48)}}
DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp();os.makedirs(DIR,exist_ok=True)
def get(k):
    p=f'{DIR}/{k}'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(SRC[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=120) as r:b=r.read()
        open(p,'wb').write(b)
    return p
with ThreadPoolExecutor(4) as ex:list(ex.map(get,SRC))
num=lambda x:float(x) if isinstance(x,(int,float)) or isinstance(x,str) and re.fullmatch(r'\d+(\.\d+)?',x) else None
def rows(k):
    if k.endswith('x'):return openpyxl.load_workbook(get(k),read_only=True).worksheets[0].iter_rows(values_only=True)
    s=xlrd.open_workbook(get(k)).sheets()[0];return (s.row_values(i) for i in range(s.nrows))
def table(k,col,y0):
    """{コード: {年: 人口}}"""
    return {int(num(r[0])):{y0+5*j:num(r[col+j]) for j in range(7)} for r in rows(k) if num(r[0]) and num(r[0])>=1000 and num(r[col])}
census={int(r[5]):(num(r[10]) or 0,num(r[7]) or 0) for r in rows('c25.xlsx') if str(r[0]) in ('0','1','2','3') and str(r[5]).isdigit() and '旧' not in str(r[6])}
# 2008年12月より後の合併と、市になって変わったコード: いまのコード → 前のコード
OLD={1472:[1439],1520:[1488],1559:[1558],3216:[3305],3209:[3422],3202:[3487],4216:[4423],4205:[4603],9203:[9321,9365,9366,9367,9368],9209:[9341],10201:[10303],10202:[10363],10421:[10427],11203:[11226],11210:[11421,11424,11425],11246:[11445],11232:[11446,11461,11462],12231:[12325,12328],12239:[12402],14150:[14209],15202:[15441],17212:[17344],19368:[19361,19362],20407:[20406],20202:[20449],20201:[20581,20589],22207:[22361],22214:[22401],22221:[22503],23238:[23304],23233:[23345],23237:[23421,23422,23423],23213:[23481,23482,23483],23236:[23521],23207:[23603],25204:[25381],25203:[25482,25483,25501,25502,25503,25504],32201:[32304],32203:[32401],33100:[33201],35203:[35504],40230:[40222,40462,40463],40231:[40305],40210:[40541,40543,40545,40546],42202:[42388,42389],43100:[43201,43341,43385],45201:[45301],45204:[45321,45322],45205:[45362],46225:[46441,46442,46443]}
def now(t,c,y):
    l=[t[x][y] for x in [c,*OLD.get(c,[])] if x in t];return round(sum(l)) if l else None
p08={}
for i in range(1,48):p08.update(table(f'p08_{i:02}.xls',2,2005))
p13,p18,p23=table('p13.xls',2,2010),table('p18.xls',4,2015),table('p23.xlsx',4,2020)
out=[]
for r in json.load(open(HERE+'/data/ranking.json')):
    c=int(r[0][:5]);f=c//1000==7  # 福島県は、2013年と2018年に市町村別の推計がないので、2008年のものも使わない
    a,b=census[c]
    out.append([c,None if f else now(p08,c,2005),None if f else now(p13,c,2010),None if f else now(p18,c,2015),round(a),round(b),None if f else now(p08,c,2025),None if f else now(p13,c,2025),None if f else now(p18,c,2025),now(p23,c,2025),*(now(p23,c,y) for y in (2030,2035,2040,2050))])
print(len(out),'自治体、予測がそろわないもの',sum(None in r for r in out))
open(HERE+'/data/yosoku.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in out)+'\n]\n')
