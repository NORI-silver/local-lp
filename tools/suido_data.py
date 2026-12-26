"""家庭の水道料金と、水道ごとの管の長さや費用を国のサイトから集め、tools/data/suido.json に書く。使い方: python3 tools/suido_data.py [ダウンロード先]（xlrd が必要）
総務省「地方公営企業年鑑」の水道事業（23）「施設・業務概況及び経営分析に関する調」。新しい年度が出たら NEW と YEAR を直す（https://www.soumu.go.jp/main_sosiki/c-zaisei/kouei_kessan.html）。
書き出す形: {"year":年度, "old":くらべる年度, "cols":[…], "rows":[[都道府県, 名前, …]]}。料金は口径13mmで月10立方メートル、税込みの円。"""
import json,os,re,sys,tempfile,urllib.request
import xlrd
HERE=os.path.dirname(os.path.abspath(__file__));DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
YEAR,OLD=2024,2014
NEW='https://www.soumu.go.jp/main_content/001064895.xls';PAST='https://www.soumu.go.jp/main_sosiki/c-zaisei/kouei26/excel/suido/su23.xls'
# ほしい列と、もとの表の見出し（番号や記号を除いて、はじめが同じもの）
WANT={'pop':'現在給水人口','pipe':'導送配水管延長','old_pipe':'うち法定耐用年数を経過した管路延長','new_pipe':'うち当該年度に更新した管路延長','water':'年間総有収水量','ryokin':'10m３当たり料金','date':'現行料金実施年月日','price':'供給単価','cost':'給水原価'}
# 水1立方メートルあたりの費用の内訳
COST={'staff':'職員給与費','dep':'減価償却費','power':'動力費','fix':'修繕費','itaku':'委託料','buy':'受水費','total':'費用合計'}
# 福島県天栄村の3,597円は、同じ表の1立方メートルあたりの収入（201円）と合わないので入れない
SKIP={('福島県','天栄村')}
def read(url,name,want):
    p=f'{DIR}/{name}.xls'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as r:open(p,'wb').write(r.read())
    out={}
    for s in xlrd.open_workbook(p).sheets():
        if s.nrows<50:continue
        lab=[re.sub(r'^(（[^）]*）|[アイウエオ][．.]|\d+[．.])','',re.sub(r'\s','',''.join(str(v) for v in s.row_values(i)[1:7]))) for i in range(s.nrows)]
        at={k:next(i for i,l in enumerate(lab) if l.startswith(w)) for k,w in want.items()}
        for j in range(7,s.ncols):
            c=lambda i:s.cell_value(i,j)
            if c(4)=='末端給水事業':
                key=(str(c(5)).strip(),re.sub(r'\s|（事業会計分）','',str(c(6))))
                assert key not in out,key
                out[key]={k:(c(i) if isinstance(c(i),float) else (str(c(i)) if k=='date' else 0)) for k,i in at.items()}
    return out
def nen(d):
    m=re.match(r'([RHS])\.\s*(\d+)\.\s*(\d+)',d);return ({'R':2018,'H':1988,'S':1925}[m[1]]+int(m[2]))*100+int(m[3]) if m else 0
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True)
    a=read(NEW,'new',{**WANT,**COST});b=read(PAST,'old',{'ryokin':WANT['ryokin']})
    a={k:v for k,v in a.items() if v['ryokin'] and k not in SKIP};W=sum(v['water'] for v in a.values())
    rows=[[*k,round(v['ryokin']),round(b.get(k,{}).get('ryokin',0)),round(v['pop']),round(v['pipe'],1),round(v['old_pipe'],1),round(v['new_pipe'],2),v['price'],v['cost'],nen(v['date'])] for k,v in sorted(a.items(),key=lambda x:x[1]['ryokin'])]
    json.dump({'year':YEAR,'old':OLD,'cols':['ken','name','ryokin','ryokin_old','pop','pipe_km','pipe_old_km','pipe_new_km','price_m3','cost_m3','date'],
      'cost':{k:round(sum(v[k]*v['water'] for v in a.values())/W,1) for k in COST},'rows':rows},open(HERE+'/data/suido.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(rows),'の水道')
