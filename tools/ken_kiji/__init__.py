"""都道府県の記事。1ファイルが1つの都道府県で、PREF（名前）と ARTS（記事）を持つ。記事のURLは /ken/<ローマ字>/<slug>/。
足すときは、このフォルダに tokyo.py と同じ形のファイルを1つ置く。/ken/<ローマ字>/ のページ、テーマのページ、さがす画面に自動で入る。
人口とお金の数字は、/ken/ と同じ tools/data/ken.json から取る（ken.S）。"""
import importlib,pkgutil
KEN=[]
for m in pkgutil.iter_modules(__path__):
    x=importlib.import_module(f'ken_kiji.{m.name}');i='ken/'+m.name
    KEN.append(dict(id=i,name=x.PREF,pref=x.PREF,arts=[dict(a,city=x.PREF,cid=i) for a in x.ARTS]))
import ranking
KEN.sort(key=lambda c:ranking.PREF.index(c['name']))
