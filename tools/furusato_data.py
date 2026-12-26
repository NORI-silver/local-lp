"""ふるさと納税で、まちごとに入ったお金、かかった費用、へった住民税を国のサイトから集め、tools/data/furusato.json に書く。使い方: python3 tools/furusato_data.py [ダウンロード先]（openpyxl が必要）
毎年7月の終わりに総務省が新しい調査を出す（https://www.soumu.go.jp/main_sosiki/jichi_zeisei/czaisei/czaisei_seido/furusato/archive/）。UKEIRE と KOJO のファイルの番号と、YEAR を直す。
書き出す形: {"year":入ったお金の年度, "cols":[…], "rows":{団体コード:[入ったお金, 被災したまちの代わりに受けた分, 費用の合計, そのうち仲介サイトに払った分, へった住民税（市区町村の分）]}}。金額は円。"""
import json,os,re,sys,tempfile,urllib.request
import openpyxl
HERE=os.path.dirname(os.path.abspath(__file__));DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
YEAR=2025;UKEIRE,KOJO='001084989','001085012'  # 各自治体の受入額等 / 各自治体の住民税控除額等
CODES=json.load(open(HERE+'/data/suii.json'))['rows']
def rows(f):
    p=f'{DIR}/{f}.xlsx'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(f'https://www.soumu.go.jp/main_content/{f}.xlsx',headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as r:open(p,'wb').write(r.read())
    return [list(r) for r in openpyxl.load_workbook(p,read_only=True,data_only=True).worksheets[0].iter_rows(values_only=True)]
cd=lambda x:str(x or '').strip().zfill(6)  # 先頭の0が落ちたコードと、都道府県の行がまざっている
num=lambda x:round(float(x)) if re.fullmatch(r'-?\d+(\.\d+)?(E[+-]?\d+)?',str(x).strip()) else 0
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True);u,k=rows(UKEIRE),rows(KOJO);t=lambda r,i:re.sub(r'\s','',''.join(str(x[i] or '') for x in r))
    # 列がずれていないか、見出しで確かめる
    assert '①令和７年度に受け入れた' in t(u[7:12],3) and '④' in t(u[7:12],9) and '合計' in t(u[7:12],17) and '合計' in t(u[7:12],24) and '市町村民税' in t(k[11:15],54) and '控除額' in t(k[14:17],56)
    a={cd(r[0]):[num(r[i]) for i in (4,10,17,24)] for r in u if cd(r[0]) in CODES};b={cd(r[0]):num(r[56]) for r in k if cd(r[0]) in CODES}
    assert set(a)==set(b)==set(CODES),(len(a),len(b))
    json.dump({'year':YEAR,'cols':['in','dairi','cost','site','kojo'],'rows':{c:a[c]+[b[c]] for c in sorted(a)}},open(HERE+'/data/furusato.json','w'),separators=(',',':'))
    print(len(a),'のまち')
