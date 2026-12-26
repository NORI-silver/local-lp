// 全国のまちを名前でさがす。入れた言葉は送らず、残さない。
(function(){
  var form = document.querySelector(".mf"), list = document.getElementById("ml"), cnt = document.getElementById("mc"), T, wait;
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function load(){
    return wait = wait || fetch("/assets/machi.json?v=82780f1b").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){ T = d; }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。下の都道府県から選んでください。"; });
  }
  function find(){ // 名前の頭が合うまちを先に出す
    var q = norm(form.q.value);
    if (!q) return [];
    var hit = T.filter(function(t){ return norm(t[2]).indexOf(q) >= 0; });
    if (!hit.length) hit = T.filter(function(t){ return norm(t[1] + t[2]).indexOf(q) >= 0; }); // 「千葉県佐倉」や「千葉県」
    return hit.sort(function(a, b){ return (norm(b[2]).indexOf(q) === 0) - (norm(a[2]).indexOf(q) === 0); });
  }
  function draw(){
    if (!T) return;
    var l = find(), q = form.q.value.trim();
    list.textContent = "";
    cnt.textContent = !q ? "" : l.length ? l.length + "のまちが見つかりました。" + (l.length > 30 ? "はじめの30を出しています。" : "") : "当てはまるまちがありません。漢字で入れてみてください。";
    l.slice(0, 30).forEach(function(t){
      var li = document.createElement("li"), a = document.createElement("a"), s = document.createElement("small");
      a.href = "/machi/" + t[0] + "/"; a.textContent = t[2]; s.textContent = t[1];
      a.append(s); li.append(a); list.append(li);
    });
  }
  form.hidden = false;
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){
    e.preventDefault();
    load().then(function(){ if (!T) return; draw(); var l = find(); if (l.length === 1) location.href = "/machi/" + l[0][0] + "/"; });
  });
})();
