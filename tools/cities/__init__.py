"""自治体のデータ。1ファイルが1つの自治体で、CITY（市の情報）と ARTS（記事）を持つ。
自治体を足すときは、このフォルダに yokohama.py と同じ形のファイルを1つ置く。トップ、市のページ、テーマのページに自動で入る。"""
import importlib,pkgutil
CITIES=[]
for m in pkgutil.iter_modules(__path__):
    x=importlib.import_module(f'cities.{m.name}')
    CITIES.append(dict(x.CITY,arts=[dict(a,city=x.CITY['name'],cid=x.CITY['id']) for a in x.ARTS]))
CITIES.sort(key=lambda c:c['order'])
