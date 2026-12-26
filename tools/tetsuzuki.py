"""「どんな手続きが、家でできる？」の表。まちごとに、公式ページで確かめた手続きの名前、使い方、気をつけることを並べる。
マイナポータルの申請が止まっていることは dx.myna() にまとめてある。ここには「マイナポータルを使う」とだけ書く。"""
from layout import table
from dx import myna,MYNA
Y='https://www.city.yokohama.lg.jp/';O='https://www.city.osaka.lg.jp/';N='https://www.city.nagoya.jp/kurashi/todokede/'
S='https://www.city.sapporo.jp/';F='https://www.city.fukuoka.lg.jp/';K='https://www.city.kawasaki.jp/'
SE='https://www.city.setagaya.lg.jp/';NE='https://www.city.nerima.tokyo.jp/';OT='https://www.city.ota.tokyo.jp/'
MP='マイナポータルを使う'
# まち: (まちの名前, 入口の説明, [(したいこと, リンク, 家でできること, 気をつけること)], できないこと, [出典])
T={
'yokohama':('横浜市','証明書は「横浜e申請」、子どもの手当は市のアプリ「パマトコ」、保険や介護はマイナポータルと、入口が分かれています。',[
 ('住民票や戸籍がほしい',Y+'kurashi/koseki-zei-hoken/todokede/koseki-juminhyo/shoumei/shoumei-online.html','住民票、戸籍、印鑑登録証明、身分証明書などを申請し、郵便で受け取る','届くまで約1週間。頼めるのは本人の分だけ。マイナンバーカードと、クレジットカードかPayPayがいる'),
 ('税金の証明や支払い',Y+'aoba/kurashi/koseki_zei_hoken/zeikin/sonota/aobaonline.html','市税の証明の申請、口座振替の申し込み、スマホでの支払い','スマホで払うと、領収書は出ない'),
 ('児童手当を受ける',Y+'kosodate-kyoiku/oyakokenko/teate/teate/jite-denshi.html','子育て応援アプリ「パマトコ」から申請する','パマトコは、マイナポータルが止まっていても使える'),
 ('国民健康保険に入る、やめる',Y+'kurashi/koseki-zei-hoken/kokuho/todokede/onlinetetuduki.html','加入、脱退、出産前後の保険料の軽減、資格確認書の再発行',MP),
 ('介護の認定を受ける',Y+'kenko-iryo-fukushi/fukushi-kaigo/koreisha-kaigo/kaigo-hoken/kaigo-online-r.html','新しい申請、更新、区分の変更、保険証の再発行',MP)],
 '証明書のオンライン申請は、家族の分や、代わりの人からは頼めません。急ぐときも向きません。',
 [('住民票などのオンライン申請（横浜市）',Y+'kurashi/koseki-zei-hoken/todokede/koseki-juminhyo/shoumei/shoumei-online.html'),('児童手当の電子申請（横浜市）',Y+'kosodate-kyoiku/oyakokenko/teate/teate/jite-denshi.html'),('国民健康保険のオンライン手続き（横浜市）',Y+'kurashi/koseki-zei-hoken/kokuho/todokede/onlinetetuduki.html')]),
'osaka':('大阪市',f'主な入口は「<a href="{O}ictsenryakushitsu/page/0000509799.html">大阪市行政オンラインシステム</a>」です。先に、名前などを登録します。何を出せばよいかわからないときは、質問に答えて必要な手続きを調べる「手続き判定ナビ」もあります。',[
 ('住民票や戸籍がほしい',O+'shimin/page/0000510824.html','住民票、戸籍、戸籍の附票を申請し、郵便で受け取る','住民票は1通300円、戸籍は450円。ほかに郵便代が110円から。マイナンバーカードと、クレジットカードかPayPayがいる'),
 ('国民健康保険の手続き',O+'nishi/page/0000608054.html','やめる届け、高額療養費、限度額の認定など','西区の案内で確かめたもの。ほかの区は、その区のページで見る'),
 ('妊娠した、子どもが生まれた',O+'nishi/page/0000608054.html','妊娠の届け、児童手当の申請など','同じく西区の案内。児童手当などは、マイナポータルを使うものがある'),
 ('災害で家がこわれた',O+'nishi/page/0000608054.html','被害を証明する「り災証明」の申請','同じく西区の案内'),
 ('窓口で待ちたくない',O+'nishi/page/0000608054.html','窓口へ行く時間を予約する','区によって、予約できる窓口が違うことがある')],
 '住民票などは、代わりの人や会社からは、オンラインで頼めません。送り先も、マイナンバーカードに書かれた住所だけです。',
 [('行政オンラインシステム（大阪市）',O+'ictsenryakushitsu/page/0000509799.html'),('住民票などのオンライン請求（大阪市）',O+'shimin/page/0000510824.html'),('オンラインでできる手続き（大阪市西区）',O+'nishi/page/0000608054.html')]),
'nagoya':('名古屋市',f'主な入口は「<a href="{N}tetsuzuki/1011734.html">名古屋市電子申請サービス</a>」です。LINEやGoogleのアカウントか、メールアドレスで使えます。',[
 ('住民票や戸籍がほしい',N+'tetsuzuki/1007862.html','住民票、戸籍、戸籍の附票、身元証明書などを申請し、郵便で受け取る','住民票は1通300円、戸籍は450円。ほかに郵便代。マイナンバーカードとクレジットカードがいる'),
 ('同じものを、早く安く',N+'1007851/1052691/1053055.html','2026年12月16日から、コンビニでも取れるようになった','住民票は200円、戸籍は350円。窓口や電子申請より100円安い'),
 ('保険、介護、子ども','https://www.city.nagoya.jp/meito/kurashi/1036853/1044716.html','国民健康保険、介護、敬老パス、児童手当、予防接種の券などの申請','名東区の一覧で確かめたもの。できる中身は手続きごとに違う'),
 ('スポーツや講座',N+'tetsuzuki/1011734.html','スポーツ施設、生涯学習センターなどの申し込み','申し込みの期間は、施設や講座のページで見る'),
 ('市の外へ引っこす',N+'1007833/1007834/1007837.html','名古屋市を出る「転出届」',MP)],
 '住民票の電子申請は、代わりの人からは頼めません。亡くなった人や、引っこした人の昔の住民票も対象外です。',
 [('電子申請サービス（名古屋市）',N+'tetsuzuki/1011734.html'),('電子申請で取れる証明書（名古屋市）',N+'tetsuzuki/1007862.html'),('証明書のコンビニ交付（名古屋市）',N+'1007851/1052691/1053055.html'),('来なくてもできる手続き（名東区）','https://www.city.nagoya.jp/meito/kurashi/1036853/1044716.html')]),
'sapporo':('札幌市','住民票などの証明書、医療費の助成、国民健康保険、税金の証明で、入口のページが分かれています。',[
 ('住民票や戸籍がほしい',S+'shimin/koseki/shomei/online.html','住民票、印鑑登録証明、戸籍、戸籍の附票を申請し、郵便で受け取る',MP+'。本人だけが頼める。同じものをコンビニで取ると、200円安い'),
 ('子どもなどの医療費の助成',S+'hoken-iryo/iryojosei/onlineshinsei.html','新しい申請、住所などの変更、受給者証の再発行','本人を確かめる書類の写真がいる'),
 ('会社の保険に入った',S+'hoken-iryo/kokuho/todokede-dattai.html','国民健康保険をやめる届け','会社の保険に入ったことがわかる書類が、やめる人の全員分いる'),
 ('税金の証明がほしい',S+'citytax/shomei/online.html','市税の証明を申請する','取れる証明の種類は、市のページで見る')],
 '証明書のオンライン申請は、速達にできません。家族の代わりに頼むこともできません。急ぐ人は、コンビニが向いています。',
 [('住民票などのオンライン申請（札幌市）',S+'shimin/koseki/shomei/online.html'),('医療費の助成のオンライン申請（札幌市）',S+'hoken-iryo/iryojosei/onlineshinsei.html'),('国民健康保険をやめる届け（札幌市）',S+'hoken-iryo/kokuho/todokede-dattai.html')]),
'fukuoka':('福岡市',f'市は「<a href="{F}soki/dxsenryaku/net-tetsuduki/tetuduki-itiran.html">インターネットでできる手続一覧</a>」に、手続きを名前ごとに並べています。その中から、暮らしに近いものを選びました。',[
 ('住民票や戸籍がほしい',F+'shimin/kusei/life/juminkoseki_online.html','住民票、戸籍、身分証明書などを申請し、郵便で受け取る','住民票は250円、戸籍は400円で、窓口より50円安い。郵便代は2027年3月末まで無料。マイナンバーカードとクレジットカードがいる'),
 ('原付を買った、手放した',F+'zaisei/shisanzei/life/keiji_online.html','125cc以下のバイクの登録、廃車、名前の変更','廃車のときは、10日以内にナンバーを返す。ほかのまちのナンバーは、窓口へ'),
 ('引っこす',F+'soki/dxsenryaku/net-tetsuduki/tetuduki-itiran.html','転出届、区役所の予約、水道の開始と中止','転出届は、'+MP),
 ('子どもの手続き',F+'soki/dxsenryaku/net-tetsuduki/tetuduki-itiran.html','子ども医療証、就学援助、給食費の口座振替、児童手当','児童手当は、'+MP),
 ('暮らしの予約',F+'soki/dxsenryaku/net-tetsuduki/tetuduki-itiran.html','粗大ごみ、体育館などの施設、図書館の本、検診','それぞれ、申し込む場所が違う')],
 '証明書を、住民票の住所と違う所へ送ることはできません。その場合は、郵便で頼みます。',
 [('インターネットでできる手続一覧（福岡市）',F+'soki/dxsenryaku/net-tetsuduki/tetuduki-itiran.html'),('住民票などのオンライン申請（福岡市）',F+'shimin/kusei/life/juminkoseki_online.html'),('原付のオンライン手続き（福岡市）',F+'zaisei/shisanzei/life/keiji_online.html')]),
'kawasaki':('川崎市',f'主な入口は「<a href="{K}170/page/0000148739.html">オンライン手続かわさき</a>」です。先に登録がいります。手続きによっては、マイナンバーカードも使います。',[
 ('証明書や申し込みをさがす',K+'main/eappdata/eappdata_list.html','住民票、戸籍、印鑑登録証明、粗大ごみ、給食、口座振替など','手続きの名前でさがせる'),
 ('国民健康保険をやめる',K+'main/eappdata/eappdata_list.html','会社の保険に入ったときの届け','市が「よく使われる手続き」に挙げている'),
 ('税金の証明がほしい',K+'230/page/0000168280.html','市税の証明を申請する','取れる証明の種類は、市のページで見る'),
 ('引っこす',K+'170/page/0000172462.html','「引越れんらく帳」で、転出届と、電気、ガス、水道の連絡をまとめてする','川崎市に入る届けは、窓口へ行く'),
 ('窓口で書く手間をへらす',K+'250/page/0000134383.html','「ネットdeスマート」で、届けの中身を先に入れておく','家で終わるわけではない。窓口へは行く')],
 '名前が似ていて、まちがえやすいのが「ネットdeスマート」です。これは準備だけのサービスで、手続きは窓口で終わらせます。',
 [('オンライン手続かわさき（川崎市）',K+'170/page/0000148739.html'),('手続きの一覧（川崎市）',K+'main/eappdata/eappdata_list.html'),('ネットdeスマート（川崎市）',K+'250/page/0000134383.html'),('引越れんらく帳（川崎市）',K+'170/page/0000172462.html')]),
'setagaya':('世田谷区',f'区は「<a href="{SE}onlinetetsuzuki/index.html">オンライン手続き</a>」のページに入口をまとめています。',[
 ('区の外へ引っこす',SE+'02233/45.html','転出届を出す',MP+'。郵便でも出せる。国の外へ行くときは使えない'),
 ('介護の書類をなくした',SE+'01000/8046.html','介護の負担割合証を、もう一度出してもらう','オンラインで申請した人は、2025年度に5.0%'),
 ('粗大ごみを出す',SE+'onlinetetsuzuki/index.html','ネットで申し込む','オンラインの割合は73.9%'),
 ('体育館や会議室を使う',SE+'onlinetetsuzuki/index.html','「けやきネット」で予約する','施設の予約は、すべてオンラインになっている'),
 ('子ども、健康',SE+'onlinetetsuzuki/index.html','子育て、学校に入る手続き、検診、予防接種など','入口は手続きごとに分かれている')],
 '区の表では、住民票、印鑑登録証明、戸籍の証明は、スマホからの電子申請の対象に入っていません。コンビニ、区内31か所の自動交付機、まちづくりセンター20か所で取れます。どこで何が取れるかは証明書ごとに違い、印鑑登録証明は郵便では頼めません。',
 [('オンライン手続き（世田谷区）',SE+'onlinetetsuzuki/index.html'),('窓口に来ないで証明書を取る方法（世田谷区）',SE+'02233/45.html')]),
'nerima':('練馬区',f'主な入口は「<a href="{NE}kurashi/yakandonichi/sonota/denshishinse20100223.html">電子申請サービス</a>」です。本人を確かめるアプリ「xID」とマイナンバーカードを使うものもあります。',[
 ('住民票や戸籍がほしい',NE+'kurashi/koseki/oshirase/20200303.html','住民票、印鑑登録証明、戸籍を申請し、郵便で受け取る','マイナンバーカードと専用のアプリがいる。コンビニなら、窓口より100円安い'),
 ('国民健康保険をやめる',NE+'kurashi/nenkinhoken/kokuminkenkohoken/hoken_kanyu/densisinsei_dattai.html','会社の保険に入ったときの届け','新しい保険の書類の写真が、やめる人の全員分いる。出せるのは世帯主、本人、同じ世帯の人'),
 ('保育園や学童に入りたい',NE+'digital/shinsei/online.html','保育園の申し込みと中身の変更、延長保育、学童クラブの申し込み','締め切りと必要な書類は、募集の案内で見る'),
 ('妊娠した、出産した',NE+'digital/shinsei/online.html','妊娠の届け、産後ケアの利用の申請、児童手当','一部は、'+MP),
 ('介護、犬、自転車',NE+'digital/shinsei/online.html','介護の認定、犬の登録、区の駐輪場の定期利用','介護は、マイナポータルを使うものがある')],
 '「995の手続き」には、薬局や介護の会社が出す届けも入っています。暮らしで使うものは、その一部です。',
 [('電子申請サービス（練馬区）',NE+'kurashi/yakandonichi/sonota/denshishinse20100223.html'),('オンラインで受け付けた手続きの一覧（練馬区）',NE+'digital/shinsei/online.html'),('区役所に行かずにできる手続き（練馬区）',NE+'kurashi/koseki/oshirase/20200303.html')]),
'ota':('大田区',f'主な入口は「<a href="{OT}denshishinsei/1_itiran.html">電子申請</a>」のページです。引っこし、結婚、出産、家族が亡くなったときなどは、質問に答えると必要な手続きがわかる「手続きガイド」も使えます。',[
 ('住民票などがほしい',OT+'denshishinsei/1_itiran.html','住民票、戸籍、税の証明を申請し、郵便で受け取る','2026年10月に始まった。急ぐ人は、150円で取れるコンビニが向く'),
 ('税金の証明がほしい',OT+'seikatsu/zeikin/zei_syoumei/online_kazeishoumei.html','住民税の証明を申請する','取れる証明の種類は、区のページで見る'),
 ('介護の認定を受ける',OT+'seikatsu/fukushi/kaigo/hoken-tetsuduki_myna-portal.html','認定の申請、保険証の再発行、高額介護の払いもどし',MP),
 ('手すりや介護の道具を買う',OT+'seikatsu/fukushi/kaigo/hoken-tetsuduki_myna-portal.html','住まいの改修、福祉の道具のお金の申請',MP)],
 '夜や休みの日に申請しても、区が処理するのは、役所が開いてからです。',
 [('電子申請について（大田区）',OT+'denshishinsei/1_itiran.html'),('介護の電子申請（大田区）',OT+'seikatsu/fukushi/kaigo/hoken-tetsuduki_myna-portal.html'),('税の証明のオンライン申請（大田区）',OT+'seikatsu/zeikin/zei_syoumei/online_kazeishoumei.html')]),
}
def iede(me):
    """「どんな手続きが、家でできる？」の見出し、表、できないことと、マイナポータルの注意"""
    n,p,rows,no,_=T[me]
    return f'''<h2>どんな手続きが、家でできる？</h2>
<p>「オンラインでできる」とは、スマホやパソコンから、役所に申請や予約を出せることです。{p}</p>
'''+table([['したいこと','家でできること','気をつけること']]+[[f'<a href="{u}">{a}</a>',b,c] for a,u,b,c in rows])+f'''
<p><b>できないこと</b>：{no}{n}へ引っこしてきたときの届け（転入届）は、いまも窓口へ行く必要があります。</p>
<p>全部の手続きを並べたものではありません。2026年12月26日に、公式のページで確かめたものを選びました。</p>
'''+myna()
def src(me):return T[me][4]+[IKKOSHI]+MYNA
IKKOSHI=('引っこしの手続きのオンライン化（デジタル庁）','https://www.digital.go.jp/policies/moving_onestop_service')
