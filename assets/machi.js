// 全国のまちを名前や読みでさがす。入れた言葉は送らず、残さない。
(function(){
  var form = document.querySelector(".mf"), list = document.getElementById("ml"), cnt = document.getElementById("mc"), MAX = 12, T, P, wait;
  // カタカナとひらがな、「ケ」と「ヶ」の違いを無視する。変換の途中で残るローマ字も外す
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ").replace(/[ァ-ヶ]/g, function(c){ return String.fromCharCode(c.charCodeAt(0) - 96); }).replace(/[a-z]+$/i, ""); };
  function load(){
    return wait = wait || fetch("/assets/machi.json?v=dd904706").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(d){
      P = {};
      T = d.map(function(t){ P[t[1]] = +t[0].slice(0, 2); return {t: t, n: norm(t[2]), y: t[3], f: norm(t[1] + t[2])}; });
    }).catch(function(){ wait = null; cnt.textContent = "読み込めませんでした。下の都道府県から選んでください。"; });
  }
  // 小さいほど先に出す。同じなら人口の多い順（machi.json の順）
  function score(x, q){
    if (x.n === q || x.y === q || x.n.slice(0, -1) === q || x.y.replace(/(し|く|まち|ちょう|むら|そん)$/, "") === q) return 0;
    if (x.n.indexOf(q) === 0 || x.y.indexOf(q) === 0) return 1;
    if (x.n.indexOf(q) > 0 || x.y.indexOf(q) > 0) return 2;
    return x.f.indexOf(q) >= 0 ? 3 : 9; // 「千葉県佐倉」
  }
  function find(q){
    return T.map(function(x, i){ return [score(x, q), i, x.t]; }).filter(function(h){ return h[0] < 9; })
      .sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; });
  }
  var url = function(t){ return t[4] ? "/" + t[4] + "/" : "/machi/" + t[0] + "/"; };
  function add(href, name, note, has){
    var li = document.createElement("li"), a = document.createElement("a"), b = document.createElement("span"), s = document.createElement("small");
    a.href = href; b.textContent = name; s.textContent = note;
    if (has) {
      var i = document.createElement("img");
      i.src = "/assets/art/c-" + has + ".svg"; i.width = i.height = 34; i.alt = "";
      a.className = "has"; a.append(i);
    }
    b.append(s); a.append(b); li.append(a); list.append(li);
  }
  function draw(){
    if (!T) return;
    var q = norm(form.q.value);
    list.textContent = "";
    if (!q) { cnt.textContent = ""; return; }
    var l = find(q), p = Object.keys(P).filter(function(n){ return q.length > 1 && n.indexOf(q) === 0; });
    cnt.textContent = l.length > MAX ? l.length + "のまちのうち、" + MAX + "を出しています。続きの文字を入れると、しぼれます。" : l.length ? l.length + "のまちが見つかりました。" : "当てはまるまちがありません。短く入れるか、下の都道府県から選んでください。";
    p.forEach(function(n){ add("/machi/p" + P[n] + "/", n, "まちの一覧"); });
    l.slice(0, MAX).forEach(function(h){ var t = h[2]; add(url(t), t[2], t[1] + (t[4] ? "・記事" + t[5] + "本" : ""), t[4]); });
  }
  form.hidden = false;
  form.q.addEventListener("focus", load);
  form.q.addEventListener("input", function(){ load().then(draw); });
  form.addEventListener("submit", function(e){
    e.preventDefault();
    load().then(function(){
      if (!T) return;
      draw();
      var q = norm(form.q.value), l = q ? find(q) : [];
      if (l.length === 1) location.href = url(l[0][2]); else form.q.blur(); // キーボードを閉じて、結果を見せる
    });
  });
})();
