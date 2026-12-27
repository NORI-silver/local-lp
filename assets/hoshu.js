// 議員の給料の記事で、市か区の名前から額を見せる。入れた言葉は送らず、残さない。
(function(){
  var form = document.getElementById("hf"), list = document.getElementById("hl"), cnt = document.getElementById("hc"), T, wait;
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function load(){
    return wait = wait || fetch("/assets/hoshu.json?v=b482f724").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){ T = d; }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。時間をおいて、もう一度ためしてください。"; });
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
    cnt.textContent = !q ? "" : l.length ? l.length + "の市と区が見つかりました。" + (l.length > 5 ? "はじめの5つを出しています。" : "") : "当てはまる市や区がありません。漢字で入れてみてください。";
    l.slice(0, 5).forEach(function(t){
      var box = document.createElement("div"), tb = document.createElement("table");
      box.className = "t"; tb.className = "num";
      tb.append(row([t[1] + "（" + t[0] + "）", "2021年", "2025年"], "th"), row(["月の額", yen(t[2]), yen(t[3])], "td"), row(["ボーナス", t[4] + "か月分", t[5] + "か月分"], "td"), row(["1年の額", "約" + t[6].toLocaleString("ja-JP") + "万円", "約" + t[7].toLocaleString("ja-JP") + "万円"], "td"));
      box.append(tb); list.append(box);
    });
  }
  form.hidden = false;
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){ e.preventDefault(); load().then(draw); });
})();
