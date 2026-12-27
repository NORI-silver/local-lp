"""「100件の申し込みのうち、オンラインは何件？」の数字を国の調べから取り出し、tools/data/riyo.json に書く。使い方: python3 tools/riyo_data.py（openpyxl が必要）
もとは seisan_data.py と同じ「自治体DX・情報化推進概要」の個別資料のZIP（DX）。毎年秋ごろに新しい年が出たら、seisan_data.py の DX を直してから動かす。
市区町村の49の手続きのうち、件数を答えた分だけで割合を出す。税の申告は入っていない。
書き出す形: {"zen":{全体, 予約をのぞく, 手続き...}, "machi":{団体コード:同じ形}}。それぞれ [全部の件数, オンラインの件数]。null は件数がないもの。"""
import io,json,os,re,zipfile
import openpyxl
import okane_data as O
from seisan_data import DX
HERE=os.path.dirname(os.path.abspath(__file__))
KEY={'tosho':'図書館の図書貸出予約等','shisetsu':'文化・スポーツ施設等の利用予約','sodai':'粗大ごみ収集の申込','tenshutsu':'転出届','hoiku':'保育施設等の利用申込','jido':'児童手当等の受給資格及び児童手当の額についての認定請求','kaigo':'要介護・要支援認定の申請'}
def rows():
    z=zipfile.ZipFile(O.get(DX,'dx.zip'));n=next(i for i in z.infolist() if i.file_size>2.2e6)
    s=[r for r in openpyxl.load_workbook(io.BytesIO(z.read(n)),read_only=True,data_only=True)['市町村'].iter_rows(values_only=True)]
    h=next(r for r in s if any(v=='図書館の図書貸出予約等' for v in r));H={j:re.sub(r'\s','',str(v)) for j,v in enumerate(h) if v and j>=6}
    assert set(KEY.values())<=set(H.values()),set(KEY.values())-set(H.values())
    for r in s:
        if re.fullmatch(r'\d{5}',str(r[1] or '')):  # 手続きごとに5列: 状況、件数がわかるか、全部、オンライン、割合
            yield str(r[1]),{n:(r[j+2],r[j+3]) for j,n in H.items() if all(isinstance(r[j+k],(int,float)) for k in (2,3))}
def matome(l):
    """l: [{手続き:(全部, オンライン)}]。まちが1つでも、全国でも同じ計算"""
    t=lambda f:(lambda v:[sum(a for a,_ in v),sum(b for _,b in v)] if v else None)([v for d in l for n,v in d.items() if f(n)])
    yo=(KEY['tosho'],KEY['shisetsu'])
    return {'zentai':t(lambda n:True),'nozoku':t(lambda n:n not in yo),**{k:t(lambda n,x=x:n==x) for k,x in KEY.items()}}
if __name__=='__main__':
    import dx
    os.makedirs(O.DIR,exist_ok=True);R=dict(rows());m={c:matome([R[c[:5]]]) for c in dx.CODE.values()}
    json.dump({'y':2024,'kotae':sum(bool(d) for d in R.values()),'zen':matome(list(R.values())),'machi':m},open(HERE+'/data/riyo.json','w'),ensure_ascii=False,separators=(',',':'))
