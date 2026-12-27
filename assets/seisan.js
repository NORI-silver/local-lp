// 生産性の記事で、まちの名前からお金と結果を見せる。入れた言葉は送らず、残さない。
(function(){
  var form = document.getElementById("zf"), list = document.getElementById("zl"), cnt = document.getElementById("zc"), T, wait;
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function load(){
    return wait = wait || fetch("/assets/seisan.json?v=84e9f4ff").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){ T = d; }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。時間をおいて、もう一度ためしてください。"; });
  }
  var yen = function(v){ return v.toLocaleString("ja-JP") + "円"; };
  function row(cells, tag){
    var tr = document.createElement("tr");
    cells.forEach(function(c, i){ var x = document.createElement(i ? tag : "th"); x.textContent = c; tr.append(x); });
    return tr;
  }
  function draw(){
    if (!T) return;
    var q = norm(form.q.value), l = q ? T.filter(function(t){ return norm(t[0] + t[1]).indexOf(q) >= 0; }) : [];
    l.sort(function(a, b){ return (norm(b[1]).indexOf(q) === 0) - (norm(a[1]).indexOf(q) === 0); });
    list.textContent = "";
    cnt.textContent = !q ? "" : l.length ? l.length + "のまちが見つかりました。" + (l.length > 5 ? "はじめの5つを出しています。" : "") : "当てはまるまちがありません。漢字で入れてみてください。";
    l.slice(0, 5).forEach(function(t){
      var box = document.createElement("div"), tb = document.createElement("table");
      box.className = "t"; tb.className = "num";
      var none = "数字なし", pc = function(v){ return v == null ? none : v + "%"; }, ok = function(a, b){ return a == null || b == null ? "" : a > b ? "良い" : "低い"; };
      tb.append(row([t[1] + "（" + t[0] + "）", "このまち", "似たまち", ""], "th"),
        row(["役所を動かすお金（1人）", yen(t[2]), yen(t[3]), t[4] ? Math.abs(t[4]) + "%" + (t[4] < 0 ? "少ない" : "多い") : "ほぼ同じ"], "td"),
        row(["税を集められた割合", pc(t[5]), pc(t[6]), ok(t[5], t[6])], "td"), row(["オンラインで済んだ手続き", pc(t[7]), pc(t[8]), ok(t[7], t[8])], "td"),
        row(["リサイクルした割合", pc(t[9]), pc(t[10]), ok(t[9], t[10])], "td"), row(["待機児童", t[11] == null ? none : t[11] + "人", "", t[11] == null ? "" : t[11] ? "いる" : "良い"], "td"),
        row(["良い結果の数", t[13] + "つのうち" + t[12] + "つ", "", ""], "td"));
      box.append(tb); list.append(box);
    });
  }
  form.hidden = false;
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){ e.preventDefault(); load().then(draw); });
})();
