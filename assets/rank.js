// 全国ランキングのしぼり込みと、まちごとの成績。選んだ中身は送らず、残さない。
(function(){
  var form = document.querySelector(".rf"), list = document.getElementById("rl"), cnt = document.getElementById("rc"), more = document.getElementById("rm");
  var D, T, STEP = 50, shown = STEP, cur = [];
  var CODE = 0, PREF = 1, NAME = 2, POP = 3, SIZE = 4, TAI = 5, V = 6, WARD = 6; // 列の番号と、東京23区の番号
  var norm = function(s){ return s.normalize("NFKC").replace(/\s/g, "").replace(/ケ/g, "ヶ"); };
  function el(tag, cls, text){ var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function add(p){ for (var i = 1; i < arguments.length; i++) p.append(arguments[i]); return p; }

  // 項目 i で比べる相手。財政の項目は、市町村と東京23区を分ける
  function pool(i, ward){
    return T.filter(function(t){ return t[V + i] != null && (!D.items[i].fin || (t[SIZE] === WARD) === ward); });
  }
  function rank(i, t, p){
    var s = D.items[i].low ? -1 : 1, v = s * t[V + i], n = 1;
    p.forEach(function(x){ if (s * x[V + i] > v) n++; });
    return n;
  }
  function show(i, t){
    var m = D.items[i], v = t[V + i];
    if (v == null) return "数字なし";
    if (m.id === "shorai" && v === -1) return "負担なし";
    if (m.id === "taiki") return t[TAI] + "人";
    return (m.id === "jinko" && v > 0 ? "+" : "") + v.toLocaleString("ja", {minimumFractionDigits: m.d, maximumFractionDigits: m.d}).replace(/^-(0\.?0*)$/, "$1") + m.u;
  }

  function profile(t){ // まちの成績
    var ward = t[SIZE] === WARD, box = el("div", "pf"), rows = [];
    D.items.forEach(function(m, i){
      if (t[V + i] == null) return;
      var p = pool(i, ward), q = p.filter(function(x){ return x[SIZE] === t[SIZE]; }), s = m.low ? -1 : 1, v = s * t[V + i], w = 0;
      p.forEach(function(x){ var y = s * x[V + i]; w += y < v ? 1 : y === v ? .5 : 0; });
      rows.push({i: i, m: m, r: rank(i, t, p), n: p.length, sr: rank(i, t, q), sn: q.length, pt: w / p.length});
    });
    var by = rows.slice(1).sort(function(a, b){ return b.pt - a.pt; }), f = function(l){ return l.map(function(x){ return x.m.name; }).join("、"); };
    var good = by.filter(function(x){ return x.pt >= .6; }).slice(0, 3), bad = by.filter(function(x){ return x.pt < .4; }).slice(-3).reverse();
    var line = function(c, h, l){ var p = el("p"); add(p, el("b", c, h + "："), l.length ? f(l) : "目立つ項目はありません"); return p; };
    add(box, line("g", ward ? "得意な項目" : "全国の中で得意", good), line("b", ward ? "苦しい項目" : "全国の中で苦しい", bad));
    var tb = el("table"), h = el("tr");
    ["項目", "数字", "全国の順位", ward ? "" : "同じ大きさの順位"].forEach(function(x){ if (x) h.append(el("th", "", x)); });
    tb.append(h);
    rows.forEach(function(x){
      var r = el("tr"), a = el("td", "", x.r.toLocaleString() + "位"), wd = ward && x.m.fin;
      add(a, el("small", "", " / " + (wd ? "23区" : x.n.toLocaleString())));
      add(r, el("th", "", x.m.name), el("td", "", show(x.i, t)), a);
      if (!ward) r.append(add(el("td", "", x.sr.toLocaleString() + "位"), el("small", "", " / " + x.sn)));
      tb.append(r);
    });
    add(box, add(el("div", "t"), tb), el("p", "n", "人口" + t[POP].toLocaleString() + "人（2026年1月1日）。大きさの区分は「" + D.size[t[SIZE]] + "」です。"));
    var m = el("a", "", t[NAME] + "のお金の使い道を、似たまちや前の年と比べる");
    m.href = "/machi/" + t[CODE].slice(0, 5) + "/";
    box.append(add(el("p"), m));
    if (D.city[t[CODE]]) {
      var a = el("a", "", t[NAME] + "の記事を読む");
      a.href = "/" + D.city[t[CODE]] + "/";
      box.append(add(el("p"), a));
    }
    return box;
  }

  function draw(){
    var i = +form.i.value, m = D.items[i], q = norm(form.q.value), size = form.s.value, pref = form.p.value, ward = size === "" + WARD;
    var hit = function(t){ return norm(D.pref[t[PREF] - 1] + t[NAME]).indexOf(q) >= 0; };
    var area = function(t){ return (!pref || t[PREF] === +pref) && (size === "" || t[SIZE] === +size); };
    var p = pool(i, ward).filter(area), note = "", inWard = false;
    // 財政の項目で23区の名前をさがしたときは、23区の中の順位に切りかえる
    if (q && m.fin && !ward && size === "" && !p.some(hit)) {
      var w = pool(i, true).filter(area);
      if (w.some(hit)) { p = w; note = "東京23区の中での順位です。"; inWard = true; }
    }
    var s = m.low ? -1 : 1;
    p.sort(function(a, b){ return s * (b[V + i] - a[V + i]) || b[POP] - a[POP]; });
    var r = 0;
    cur = p.map(function(t, k){ if (!k || t[V + i] !== p[k - 1][V + i]) r = k + 1; return [r, t]; });
    if (q) cur = cur.filter(function(x){ return hit(x[1]); });
    if (form.o.value) cur.reverse();
    document.getElementById("rh").textContent = m.name;
    document.getElementById("rd").textContent = m.text + "（" + m.when + "）";
    if (!note && m.fin && !ward && !q && (!pref || pref === "13")) note = "東京23区は「まちの大きさ」で選べます。";
    cnt.textContent = !cur.length ? "当てはまるまちがありません。名前か、しぼり込みを変えてください。" :
      (q ? cur.length.toLocaleString() + "のまちが見つかりました。" : "") + (inWard ? "" : p.length.toLocaleString() + "のまちの中での順位です。") + note;
    list.textContent = "";
    page(0);
    if (q && cur.length === 1) list.querySelector("button").click();
  }
  function page(from){
    var i = +form.i.value;
    cur.slice(from, shown).forEach(function(x){
      var t = x[1], b = el("button"), li = el("li"), nm = el("span", "nm", t[NAME]), no = el("span", "no", x[0].toLocaleString());
      b.type = "button";
      b.setAttribute("aria-expanded", "false");
      add(no, el("small", "", "位"));
      add(nm, el("small", "", D.pref[t[PREF] - 1]));
      add(b, no, nm, el("b", "", show(i, t)));
      b.addEventListener("click", function(){
        var open = b.getAttribute("aria-expanded") === "true";
        b.setAttribute("aria-expanded", String(!open));
        if (open) li.lastChild.remove(); else li.append(profile(t));
      });
      list.append(add(li, b));
    });
    more.hidden = cur.length <= shown;
  }
  function reset(){ shown = STEP; draw(); }

  fetch("/assets/ranking.json?v=7c6e775b").then(function(r){ return r.json(); }).then(function(d){
    D = d; T = d.rows;
    form.hidden = false;
    var timer;
    form.addEventListener("submit", function(e){ e.preventDefault(); });
    form.addEventListener("change", function(e){ if (e.target.name !== "q") reset(); });
    form.q.addEventListener("input", function(){ clearTimeout(timer); timer = setTimeout(reset, 200); });
    more.addEventListener("click", function(){
      var from = shown;
      shown += STEP;
      page(from);
      list.children[from].querySelector("button").focus({preventScroll: true});
    });
    draw();
  }).catch(function(){}); // 読めないときは、はじめから書いてある上位20を見せたままにする
})();
