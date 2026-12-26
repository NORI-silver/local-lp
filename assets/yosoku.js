// 人口予測の答え合わせ。まちの名前は、この端末の中だけで使い、送らない。
(function(){
  var box = document.getElementById("tool"), form = box.querySelector("form"), cnt = box.querySelector(".cnt"), list = box.querySelector(".yl"), out = box.querySelector(".yr");
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  var PREF = 0, NAME = 1, Y20 = 2, Y25 = 3, P = 4, F = 8; // 列の番号。P から4つが2025年の予測、F から4つが2030・2035・2040・2050年の予測
  var ED = [2008, 2013, 2018, 2023], FY = [2030, 2035, 2040, 2050], D;
  function el(tag, cls, text){ var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  var man = function(n){ return n.toLocaleString("ja") + "人"; };
  var pct = function(x){ return (x > 0 ? "+" : x < 0 ? "−" : "") + Math.abs(x).toFixed(1) + "%"; };
  function table(rows){
    var w = el("div", "t"), t = el("table", "num");
    rows.forEach(function(r, i){ var tr = el("tr"); r.forEach(function(x, j){ tr.append(el(i && j ? "td" : "th", "", x)); }); t.append(tr); });
    w.append(t);
    return w;
  }
  function show(r){
    list.textContent = ""; out.textContent = ""; cnt.textContent = "";
    out.append(el("h3", "", r[NAME] + "（" + D.pref[r[PREF] - 1] + "）"));
    if (r[Y25] == null || r[P + 3] == null){ out.append(el("p", "", "このまちだけの予測は公表されていません。福島県の沿岸の13市町村は、まとめて予測されています。")); return; }
    var rows = [["いつの予測か", "2025年の予測", "実際との差"]], last = 100 * (r[P + 3] / r[Y25] - 1);
    ED.forEach(function(y, i){ if (r[P + i] != null) rows.push([y + "年", man(r[P + i]), pct(100 * (r[P + i] / r[Y25] - 1))]); });
    rows.push(["実際", man(r[Y25]), ""]);
    out.append(el("p", "", "いちばん新しい2023年の予測は、実際より" + (Math.abs(last) < .05 ? "ほとんどずれていません" : Math.abs(last).toFixed(1) + "%" + (last > 0 ? "多め" : "少なめ") + "でした") + "。"), table(rows));
    if (rows.length < 6) out.append(el("p", "n", "福島県は、2013年と2018年に市町村別の予測が出ていないため、2023年だけを載せています。"));
    var k = 0; while (r[Y20] < D.band[k]) k++;
    var next = [["これから", "2023年の予測", "過去と同じくらい外れるなら"]];
    FY.forEach(function(y, i){
      var v = r[F + i], w = i < 3 && D.w[k][i] / 100, f = function(x){ return (Math.round(x / 100) * 100).toLocaleString("ja"); };
      next.push([y + "年", man(v), w ? (v < 3000 ? Math.round(v * (1 - w)).toLocaleString("ja") + "〜" + Math.round(v * (1 + w)).toLocaleString("ja") : f(v * (1 - w)) + "〜" + f(v * (1 + w))) + "人" : "比べる過去の例なし"]);
    });
    out.append(table(next), el("p", "n", "右の幅は、人口が「" + D.size[k] + "」のまちの過去の予測で、10のうち8つが収まったずれをもとに、このサイトで計算しました。"));
  }
  function draw(){
    var q = norm(form.q.value);
    list.textContent = ""; out.textContent = ""; cnt.textContent = "";
    if (!q) return;
    var hit = D.rows.filter(function(r){ return norm(r[NAME]).indexOf(q) >= 0 || norm(D.pref[r[PREF] - 1] + r[NAME]) === q; });
    if (!hit.length){ cnt.textContent = "当てはまるまちがありません。名前を変えてください。"; return; }
    if (hit.length === 1) return show(hit[0]);
    cnt.textContent = hit.length + "のまちが見つかりました。" + (hit.length > 20 ? "名前をもう少し入れてください。" : "選んでください。");
    hit.slice(0, 20).forEach(function(r){
      var b = el("button", "", r[NAME]); b.type = "button";
      b.append(el("small", "", D.pref[r[PREF] - 1]));
      b.addEventListener("click", function(){ show(r); });
      list.append(b);
    });
  }
  fetch("/assets/yosoku.json?v=30a0d581").then(function(r){ return r.json(); }).then(function(d){
    D = d; box.hidden = false;
    var timer;
    form.addEventListener("submit", function(e){ e.preventDefault(); draw(); });
    form.q.addEventListener("input", function(){ clearTimeout(timer); timer = setTimeout(draw, 200); });
  }).catch(function(){}); // 読めないときは、この欄を出さない
})();
