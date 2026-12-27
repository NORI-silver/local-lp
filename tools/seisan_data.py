"""「少ないお金で結果を出しているまち」の記事（/oudan/seisansei/）に使う数字を国のサイトから集め、tools/data/seisan.json に書く。使い方: python3 tools/seisan_data.py [ダウンロード先]（pdftotext と openpyxl が必要）
年度が変わったら、okane_data.py の PAGE（市町村決算カード）と、ここの DX（自治体DX・情報化推進概要の個別資料のZIP）を新しい年度のものに直す。
書き出す形: {"y":年度, "rows":{団体コード:[税を集められた割合(%), 1年前の同じ数字, オンラインで済んだ手続きの割合(%)]}}。税の割合は、前の年までの未納の分も入れた「計」。null は数字がないもの。"""
import html,io,json,os,re,subprocess,sys,zipfile
from concurrent.futures import ProcessPoolExecutor
import openpyxl
import okane_data as O
HERE=os.path.dirname(os.path.abspath(__file__));DX='https://www.soumu.go.jp/main_content/001092314.zip'
W=re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]*)</word>')
def pref(a):
    """決算カードの右下、「徴収率」の表の「合計」の行を読む。並びは、この年度の現年、計、前の年度の現年、計"""
    i,f=a;R={};bad=[]
    for n,p in enumerate(subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True,text=True).stdout.split('<page ')[1:]):
        w=[(float(x),float(y),html.unescape(t)) for x,y,t in W.findall(p)]
        c=[t for x,y,t in w if y<130 and re.fullmatch(r"\d{4}",t) and any(u==f'{i:02}' and abs(v-y)<2 and 0<x-z<200 for z,v,u in w)]
        q=[(x,y,float(t)) for x,y,t in w if x>1270 and y>900 and re.fullmatch(r'\d{2,3}\.\d',t)]
        rows={}
        for x,y,t in q:rows.setdefault(round(y/4),[]).append((x,t))
        l=[[t for _,t in sorted(v)] for _,v in sorted(rows.items()) if len(v)==4]
        if c and l:R[f'{i:02}{c[0]}']=l[0]
        elif c:bad.append((n,c[:1]))
    return R,bad
if __name__=='__main__':
    os.makedirs(O.DIR,exist_ok=True);h=open(O.get(O.PAGE,'card.html'),'rb').read().decode('cp932','replace')
    l=list(dict.fromkeys(re.findall(r'/main_content/\d+\.pdf',h)));assert len(l)==48,len(l)
    fs=[(i,O.get('https://www.soumu.go.jp'+u,os.path.basename(u))) for i,u in zip([1,*range(1,48)],l)]
    Z={};bad=[]
    with ProcessPoolExecutor() as ex:
        for r,b in ex.map(pref,fs):Z.update(r);bad+=b
    print('決算カード',len(Z),'読めない',len(bad),bad[:8])
    z=zipfile.ZipFile(O.get(DX,'dx.zip'));N={}
    n=next(i for i in z.infolist() if i.file_size>2.2e6)  # （６）オンライン利用状況調査
    s=openpyxl.load_workbook(io.BytesIO(z.read(n)),read_only=True,data_only=True)['市町村'].iter_rows(values_only=True)
    hd=[next(s) for _ in range(7)];k=next(j for j,v in enumerate(hd[2]) if v and 'オンライン利用率（全体）' in str(v))
    for r in s:
        if re.fullmatch(r'\d{5}',str(r[1] or '')):N[str(r[1])]=round(r[k+2],1) if isinstance(r[k+2],(int,float)) else None  # 総件数、オンライン件数、割合の順
    B=[r[0] for r in json.load(open(HERE+'/data/ranking.json'))];R={}
    for c in B:
        t=Z.get(c) or Z.get(c[:5]);R[c]=[t and t[1],t and t[3],N.get(c[:5])]
    print(len(R),'まち。税なし',[c for c in B if R[c][0] is None][:10],'オンラインなし',sum(R[c][2] is None for c in B),[c for c in B if R[c][2] is None][:10])
    bad=[c for c in B if R[c][0] is not None and not 60<=R[c][0]<=100];print('範囲の外',bad)
    json.dump(dict(y=O.Y,rows=R),open(HERE+'/data/seisan.json','w'),separators=(',',':'))
