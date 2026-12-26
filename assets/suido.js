// 水道料金の記事で、まちの名前から料金を見せる。入れた言葉は送らず、残さない。
(function(){
  var form = document.getElementById("sf"), list = document.getElementById("sl"), cnt = document.getElementById("sc"), T, wait;
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function load(){
    return wait = wait || fetch("/assets/suido.json?v=63c69331").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){ T = d; }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。時間をおいて、もう一度ためしてください。"; });
  }
  var yen = function(v){ return v.toLocaleString("ja-JP") + "円"; };
  function row(cells, tag){
    var tr = document.createElement("tr");
    cells.forEach(function(c, i){ var x = document.createElement(i ? tag : "th"); x.textContent = c; tr.append(x); });
    return tr;
  }
  function draw(){
    if (!T) return;
    var q = norm(form.q.value), ku = /[^市]区$/.test(q), l = !q ? [] : T.filter(function(t){ return ku ? t[0] === "東京都" && !t[1] : norm(t[0] + t[1]).indexOf(q) >= 0; });
    l.sort(function(a, b){ return (norm(b[1]).indexOf(q) === 0) - (norm(a[1]).indexOf(q) === 0); });
    list.textContent = "";
    cnt.textContent = !q ? "" : l.length ? (ku ? "東京23区の水道は、東京都が運んでいます。" : l.length + "の水道が見つかりました。") + (l.length > 5 ? "はじめの5つを出しています。" : "") : "当てはまる名前がありません。県や、いくつかのまちの組合が運んでいる所は、「東京都」「香川県」のように県の名前で入れてください。";
    l.slice(0, 5).forEach(function(t){
      var box = document.createElement("div"), tb = document.createElement("table");
      box.className = "t"; tb.className = "num";
      tb.append(row([t[1] ? t[1] + "（" + t[0] + "）" : t[0] + "の水道", ""], "th"), row(["月10立方メートルの料金", yen(t[2])], "td"), row(["安い順", T.length.toLocaleString("ja-JP") + "のうち" + (T.filter(function(x){ return x[2] < t[2]; }).length + 1).toLocaleString("ja-JP") + "番目"], "td"), row(["10年前の料金", t[3] ? yen(t[3]) : "くらべられない"], "td"), row(["使う人1人あたりの管", t[4] === null ? "わからない" : t[4] + "メートル"], "td"), row(["40年をすぎた管", t[5] === null ? "わからない" : t[5] + "%"], "td"));
      box.append(tb); list.append(box);
    });
  }
  form.hidden = false;
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){ e.preventDefault(); load().then(draw); });
})();
