"""全国の市と東京23区（815）の議員の報酬とボーナスの月数を集め、tools/data/hoshu.json に書く。使い方: python3 tools/hoshu_data.py [ダウンロード先]（pymupdf と openpyxl が必要）
市と区は全国市議会議長会の「市議会議員報酬に関する調査結果」（毎年12月31日現在、PDF）、市と町村の平均は総務省の「特別職に属する職員の定数及び平均給料（報酬）月額」（毎年4月1日現在、Excel）。
新しい年が出たら PDF と XLS に1行足す。書き出す形: {"y":[調査の年], "rows":[[団体コード, 都道府県の番号, 名前, [月額（円）], [ボーナスの月数], [ボーナスの上乗せ（％）]]], "avg":{"市":{年:[議員の数, 平均の月額]}, "町村":{…}}}"""
import json,os,re,sys,tempfile,unicodedata,urllib.request
import openpyxl,pymupdf
HERE=os.path.dirname(os.path.abspath(__file__));DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
G='https://www.si-gichokai.jp/';S='https://www.soumu.go.jp/main_content/'
PDF={2021:G+'research/teisu/__icsFiles/afieldfile/2023/04/24/r3housyusyuusei_1.pdf',2023:G+'research/teisu/__icsFiles/afieldfile/2025/05/12/202505housyu.pdf',
2024:G+'research/teisu/__icsFiles/afieldfile/2025/05/12/202505housyu_1.pdf',2025:G+'publish/chousa/teisu/__icsFiles/afieldfile/2026/06/04/20260604_housyu_tyousa.pdf'}
XLS={2019:'000661285',2020:'000722867',2021:'000782920',2022:'000853272',2023:'000938280',2024:'000984834',2025:'001047981',2026:'001108453'}
FIX={'飛驒市':'飛騨市','飛市':'飛騨市','城市':'葛城市','駒ヶ根市':'駒ヶ根市','鶴ヶ島市':'鶴ヶ島市'}  # PDFの字が読めない市
PRE='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
nk=lambda s:re.sub(r'\s','',unicodedata.normalize('NFKC',s)).replace('ケ','ヶ')
def fetch(u):
    p=f'{DIR}/{re.sub(r"[^0-9a-zA-Z.]","_",u[8:])}'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as r:b=r.read()
        open(p,'wb').write(b)
    return p
def bonus(s):
    """「6月、12月、合計、加算率」の並びから、合計の月数と加算率を取り出す。合計は、前の2つか3つの和"""
    n=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
    for i in reversed(range(len(n))):
        if n[i]>50 and any(i>=j and abs(sum(n[i-j:i])-n[i])<.06 for j in (2,3)):return n[i]/100,n[i+1] if i+1<len(n) else 0
    raise ValueError(s)
def survey(u):
    o={}
    for p in pymupdf.open(fetch(u)):
        L=[]
        for w in sorted(p.get_text('words'),key=lambda w:w[1]+w[3]):
            y=(w[1]+w[3])/2
            if L and abs(L[-1][0]-y)<4:L[-1][1].append(w)
            else:L.append([y,[w]])
        for _,l in L:
            t=' '.join(w[4] for w in sorted(l)).replace('\u3000','')
            m=re.match(r'^(.*?)([\d,]{4,}) ([\d,]{6,}) ([\d,]{6,}) ([\d,]{6,})(.*)$',t);a=m and nk(m[1]);i=next((i for i,x in enumerate(PRE,1) if a and a.startswith(x)),0)
            if i:n=a[len(PRE[i-1]):];o[i,FIX.get(n,n)]=[int(m[5].replace(',','')),*bonus(m[6])]
    return o
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True)
    code={(r[1],nk(r[2])):r[0] for r in json.load(open(HERE+'/data/ranking.json'))};Y=list(PDF);D={y:survey(u) for y,u in PDF.items()};R=[]
    for k in sorted(D[Y[-1]],key=lambda k:code[k]):
        d=[D[y].get(k) or D[y][k[0],{'丹波篠山市':'篠山市'}[k[1]]] for y in Y];R.append([code[k],k[0],k[1],[x[0] for x in d],[round(x[1],3) for x in d],[x[2] for x in d]])
    print(len(R),{y:len(D[y]) for y in Y},'平均',[round(sum(r[3][i] for r in R)/len(R)) for i in range(len(Y))])
    A={}
    for y,n in XLS.items():
        wb=openpyxl.load_workbook(fetch(S+n+'.xlsx'),data_only=True)
        for t in ('市','町村'):
            q=[list(r) for r in wb[t].iter_rows(values_only=True)];i,j=next((i,j) for i,r in enumerate(q) for j,x in enumerate(r) if x and re.search('議会.*議員',str(x)) and '監査' not in str(x))
            r=next(r for r in q if nk(str(r[0]))=='都道府県計');A.setdefault(t,{})[y]=[r[j],r[j+1]]
    print(A)
    open(HERE+'/data/hoshu.json','w').write(json.dumps(dict(y=Y,avg=A),ensure_ascii=False)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in R)+'\n]}\n')
