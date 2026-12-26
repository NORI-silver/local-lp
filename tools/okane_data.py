"""まちごとの「使い道が決まっているお金」と「まちが使い道を決めるお金」を、国の「市町村決算カード」から集め、tools/data/okane.json に書く。使い方: python3 tools/okane_data.py [ダウンロード先]（pdftotext が必要）
年度が変わったら PAGE と Y を直す。金額は千円。数字が suii.json の決算と合うか、足し算が合うかを確かめてから書く。
書き出す形: {"y":年度, "cols":[列], "rows":{団体コード:[値]}}。列の名前は、general=歳入一般財源等、kei_in=経常一般財源等の合計、rinsai=臨時財政対策債など、toshikei=都市計画税、
s_* は性質別に充てた一般財源等、k_* はそのうち毎年かかる分、m_* は目的別に充てた一般財源等。"""
import json,os,re,subprocess,sys,tempfile,time,urllib.request
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));Y=2024;PAGE='https://www.soumu.go.jp/iken/zaisei/card-25.html'
DIR=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp()
SEI=dict(jinken='人件費',fujo='扶助費',kosaihi='公債費',bukken='物件費',iji='維持補修費',hojo='補助費等',kuridashi='繰出金',tsumi='積立金',toshi='投資・出資金・貸付金',kensetsu='投資的経費')
MOK=dict(gikai='議会費',somu='総務費',minsei='民生費',eisei='衛生費',rodo='労働費',nogyo='農林水産業費',shoko='商工費',doboku='土木費',shobo='消防費',kyoiku='教育費',saigai='災害復旧費',kosaihi='公債費',shoshi='諸支出金')
KEI=[k for k in SEI if k!='kensetsu' and k!='tsumi'];COLS=['general','kei_in','rinsai','toshikei','kei_out','ritsu',*(f's_{k}' for k in SEI),*(f'k_{k}' for k in KEI),*(f'm_{k}' for k in MOK)]
num=lambda x:0 if x=='-' else int(x.replace(',',''));N=r'(-?[\d,]*\d|-)';P=r'(-?[\d.]*\d|-)'
def get(u,f):
    p=f'{DIR}/{f}'
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as r:b=r.read()
        open(p,'wb').write(b);time.sleep(1)
    return p
def card(t):
    """1ページ（1つのまち）を読む。文字の間の空白をつめ、行の見出しに続く数字を取る"""
    t=re.sub(r'(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])','',t);L=t.split('\n');o={}
    def f(p):
        m=re.search(p,t,re.M);return [num(x) if i not in () else x for i,x in enumerate(m.groups())] if m else None
    o['in_']=f(rf'^\s*歳入合計\s+{N}\s+[\d.]+\s+')[0];o['kei_in']=f(rf'^\s*歳入合計\s+[\d,]+\s+[\d.]+\s+{N}')[0];o['toshikei']=f(rf'都市計画税\s+{N}')[0]
    rin=[f(rf'{k}\s*{N}\s') for k in (r'うち減収補塡債\s*\(\s*特例分\s*\)',r'うち臨時財政対策債')];assert all(rin);o['rinsai']=sum(x[0] for x in rin)
    for k,n in SEI.items():
        r=f(rf'^\s*{n}\s+{N}\s+{P.replace("(","(?:")}\s+{N}'+(rf'\s+{N}' if k in KEI else ''));assert r,(n,);o[f'r_{k}'],o[f's_{k}']=r[:2]
        if k in KEI:o[f'k_{k}']=r[2]
    for k,n in MOK.items():
        r=f(rf'(?<![^\s\d\-訳総務]){n}\s+{N}\s+{P.replace("(","(?:")}\s+{N}\s+{N}') if k!='kosaihi' else None
        if k=='kosaihi':
            m=[x for x in re.findall(rf'公債費\s+{N}\s+{P.replace("(","(?:")}\s+{N}\s+{N}(?!\s+[\d.]+\s)',t) if x[1]=='-'];r=[num(x) for x in m[-1]] if m else None
        assert r,(n,);o[f'mr_{k}'],o[f'm_{k}']=r[0],r[2]
    q=[num(x) for x in re.findall(r'([\d,]{4,}) *千円',t)];o['kei_out'],o['general']=q[0],q[1]
    o['ritsu']=float(re.search(r'([\d.]+) *％? *\( *[\d.]+ *％ *\)',t)[1]) if re.search(r'([\d.]+) *％? *\( *[\d.]+ *％ *\)',t) else None
    return o
def pref(a):
    i,f=a;t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout;R={};bad=[]
    for p in t.split('\f'):
        if '性' not in p or '目次' in p:continue
        c=[f'{i:02}{x}' for x in re.findall(rf'(?<![\d,.]){i:02} +(\d{{4}})(?![\d,.])',p)]
        try:R[c[0]]=card(p)
        except Exception as e:bad.append((c[:2],repr(e)[:80]))
    return R,bad
if __name__=='__main__':
    os.makedirs(DIR,exist_ok=True);h=open(get(PAGE,'card.html'),'rb').read().decode('cp932','replace')
    l=list(dict.fromkeys(re.findall(r'/main_content/\d+\.pdf',h)));assert len(l)==48,len(l)  # 北海道は2つに分かれている
    fs=[(i,get('https://www.soumu.go.jp'+u,os.path.basename(u))) for i,u in zip([1,*range(1,48)],l)]
    R={};bad=[]
    with ProcessPoolExecutor() as ex:
        for r,b in ex.map(pref,fs):R.update(r);bad+=b
    print(len(R),'まち','読めない',len(bad),bad[:12])
    D=json.load(open(HERE+'/data/suii.json'));S={c:dict(zip(D['fin'],[v[D['fy'].index(Y)] for v in x[0]])) for c,x in D['rows'].items()}
    miss=[c for c in S if c not in R];print('ないまち',len(miss),miss[:10]);E={}
    for c,o in R.items():
        if c not in S:E.setdefault('コード',[]).append(c);continue
        s=S[c]
        for k,ok in dict(歳入=o['in_']==s['in_'],人件費=o['r_jinken']==s['jinken'],扶助費=o['r_fujo']==s['fujo'],公債費=o['mr_kosaihi']==s['kosaihi'],物件費=o['r_bukken']==s['bukken'],民生費=o['mr_minsei']==s['minsei'],教育費=o['mr_kyoiku']==s['kyoiku'],総務費=o['mr_somu']==s['somu'],
          性質の和=abs(sum(o[f's_{k}'] for k in SEI)-sum(o[f'm_{k}'] for k in MOK))<60,毎年の和=abs(sum(o[f'k_{k}'] for k in KEI)-o['kei_out'])<=20,割合=s['keijo'] is None or abs(o['kei_out']/(o['kei_in']+o['rinsai'])*100-s['keijo'])<.11,一般財源=0<o['kei_in']<=o['general']<=o['in_']).items():
            if not ok:E.setdefault(k,[]).append(c)
    print('合わない',{k:(len(v),v[:5]) for k,v in E.items()})
    json.dump(dict(y=Y,cols=COLS,rows={c:[R[c][k] for k in COLS] for c in S if c in R}),open(HERE+'/data/okane.json','w'),separators=(',',':'))
