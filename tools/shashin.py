"""まちの写真。tools/data/shashin.json に {まちのid: {alt, by, lic, licurl, page, title}}、写真は tools/assets/photo/<id>.webp（横960）と <id>-s.webp（横480）。どちらも 4:3 に切り抜く。
足すときは、使ってよい条件（CC0、CC BY、CC BY-SA など）を元のページで確かめ、作者と条件を必ず書く。写真のないまちは、イラストのまま出る。"""
import html,json,os
HERE=os.path.dirname(os.path.abspath(__file__))
S=json.load(open(HERE+'/data/shashin.json'))
def pic(i,big=False):
    """カードの写真。写真のないまちは空"""
    if i not in S:return ''
    a=html.escape(S[i]['alt'])
    if big:return f'<img class="ph" src="/assets/photo/{i}.webp" width="960" height="720" alt="{a}" fetchpriority="high">'
    return f'<img class="ph" src="/assets/photo/{i}-s.webp" width="480" height="360" alt="" loading="lazy">'
def by(i):
    """作者と使用条件。まちのページの写真のすぐ下に出す"""
    x=S[i];e=html.escape
    return f'写真：<a href="{e(x["page"])}">{e(x["by"])}</a>（<a href="{e(x["licurl"])}">{e(x["lic"])}</a>）'
def hero(i,alt):
    """まちのページの頭。写真がなければイラスト"""
    return f'<figure class="hp">{pic(i,True)}<figcaption>{by(i)}</figcaption></figure>' if i in S else alt
def credits(names):
    e=html.escape
    return '<h2 id="shashin">まちの写真について</h2><p>まちの写真は、Wikimedia Commonsで公開されているものを、大きさを変え、切り抜いて使っています。撮った人と使用条件は次のとおりです。「CC BY-SA」の写真は、切り抜いたものも同じ条件で使えます。いまの景色とは違うことがあります。</p><p>記事の中の写真も、Wikimedia Commonsのものを同じように切り抜いて使い、撮った人と使用条件を、それぞれの写真の下に書いています。記事ごとの小さな絵は、Microsoftの<a href="https://github.com/microsoft/fluentui-emoji">Fluent Emoji</a>（<a href="/assets/icon/LICENSE.txt">MIT License</a>）です。</p><ul>'+''.join(f'<li>{names[i]}：{e(x["alt"])}。{by(i)[3:]}</li>' for i,x in S.items() if i in names)+'</ul>'
