"""まちの読みがなを国の団体コードの表から集め、tools/data/yomi.json（{団体コード: ひらがな}）に書く。使い方: python3 tools/yomi_data.py（openpyxl が必要）
合併や市への昇格があったら、https://www.soumu.go.jp/denshijiti/code.html の新しいExcelに URL を差し替える。"""
import io,json,os,unicodedata,urllib.request
import openpyxl
URL='https://www.soumu.go.jp/main_content/000925835.xlsx'
HERE=os.path.dirname(os.path.abspath(__file__))
hira=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in unicodedata.normalize('NFKC',s)).replace(' ','')
if __name__=='__main__':
    b=urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'}),timeout=120).read()
    k={str(r[0]):hira(str(r[4])) for s in openpyxl.load_workbook(io.BytesIO(b),read_only=True) for r in s.iter_rows(values_only=True) if r[0] and r[2] and r[4]}
    codes=list(json.load(open(HERE+'/data/machi.json'))['rows']);assert not [c for c in codes if c not in k]
    open(HERE+'/data/yomi.json','w').write('{\n'+',\n'.join(f'"{c}":"{k[c]}"' for c in codes)+'\n}\n');print(len(codes),'のまち')
