// ふるさと納税の記事で、まちの名前から入ったお金と出たお金を見せる。入れた言葉は送らず、残さない。
(function(){
  var form = document.getElementById("ff"), list = document.getElementById("fl"), cnt = document.getElementById("fc"), T, wait;
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function load(){
    return wait = wait || fetch("/assets/furusato.json?v=034c7874").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){ T = d; }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。時間をおいて、もう一度ためしてください。"; });
  }
  // 金額は万円で届く
  function yen(v){
    var a = Math.abs(v), s = a >= 1e4 ? (a / 1e4).toLocaleString("ja-JP", {minimumFractionDigits: 1, maximumFractionDigits: 1}) + "億円" : a.toLocaleString("ja-JP") + "万円";
    return (v < 0 ? "−" : "") + s;
  }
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
      tb.append(row([t[1] + "（" + t[0] + "）", "金額"], "th"), row(["入った寄付", yen(t[2])], "td"), row(["集めるための費用", yen(-t[3])], "td"), row(["へった住民税", yen(-t[4])], "td"), row(["差し引き", (t[2] - t[3] - t[4] > 0 ? "+" : "") + yen(t[2] - t[3] - t[4])], "td"));
      box.append(tb); list.append(box);
    });
  }
  form.hidden = false;
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){ e.preventDefault(); load().then(draw); });
})();
