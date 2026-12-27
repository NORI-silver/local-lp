"""地図の形のデータを作る。使い方: python3 tools/chizu_data.py <作業用フォルダ>（Node.js が必要。mapshaper を npx で動かす）
もとは国土数値情報（行政区域）を、スマートニュース メディア研究所が軽くして公開しているファイル（2021年1月1日の境）。まちの合併や分割があったら作り直す。
tools/data/chizu.json = {s,t: 元の座標に戻す倍率と原点, a: 線（差分の並び）, g: [[番号, [輪ごとの線の番号]]]}、tools/assets/nihon.svg = トップの入口の絵"""
import json,math,os,subprocess,sys,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1];os.makedirs(W,exist_ok=True)
SRC='https://raw.githubusercontent.com/smartnews-smri/japan-topography/main/data/municipality/topojson/s0010/N03-21_210101_designated_city.json'
urllib.request.urlretrieve(SRC,W+'/src.json')
run=lambda *a:subprocess.run(['npx','--yes','mapshaper@0.6','src.json',*a],cwd=W,check=True)
run('-filter','N03_007!=null','-simplify','40%','weighted','keep-shapes','-each','c=N03_007','-filter-fields','c','-o','m.json','format=topojson','quantization=20000')
run('-filter','N03_007!=null','-each','p=N03_007.slice(0,2)','-simplify','7%','weighted','-filter-islands','min-area=60km2','-dissolve','p','-o','p.json','format=geojson')
d=json.load(open(W+'/m.json'));g=next(iter(d['objects'].values()))['geometries']
rings=lambda x:x['arcs'] if x['type']=='Polygon' else [r for p in x['arcs'] for r in p]
G=sorted([x['properties']['c'],rings(x)] for x in g)
have={k[:5] for k in json.load(open(HERE+'/data/machi.json'))['rows']};got={c for c,_ in G}
print('形のないまち',sorted(have-got),'／数字のない形（北方領土の6村のはず）',sorted(got-have));assert not have-got
json.dump(dict(s=d['transform']['scale'],t=d['transform']['translate'],a=[[v for p in a for v in p] for a in d['arcs']],g=G),open(HERE+'/data/chizu.json','w'),separators=(',',':'))
# 入口の絵。沖縄は、左上の枠に寄せる
my=lambda lat:math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
def path(geo,f):
    o=''
    for poly in ([geo['coordinates']] if geo['type']=='Polygon' else geo['coordinates']):
        for r in poly:
            q=[f(x,y) for x,y in r]
            if all(-5<=x<=425 and -5<=y<=345 for x,y in q):o+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in q[:-1])+'Z'
    return o
K=16.6;main=lambda x,y:((x-128.4)*K+70,(my(45.7)-my(y))*K);oki=lambda x,y:((x-126.4)*34+16,(my(27.2)-my(y))*34+24)
FILL=['#ffd43b','#8fd0f3','#9fdcb4','#ffb48f','#f7b3cf','#c9b8f5'];s=''
for f in json.load(open(W+'/p.json'))['features']:
    n=int(f['properties']['p']);s+=f'<path fill="{FILL[(n*5+n//7)%6]}" d="{path(f["geometry"],oki if n==47 else main)}"/>'
open(HERE+'/assets/nihon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 340"><g stroke="#fff" stroke-width="1.2" stroke-linejoin="round">{s}</g><path d="M8 112H104L136 80V8" fill="none" stroke="#7f93b2" stroke-width="1.5"/></svg>\n')
