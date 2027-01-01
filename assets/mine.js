// ハートで保存したまちと記事、最近見たまち。どちらもこのブラウザの中（localStorage）だけに残し、どこにも送らない。
(function(){
  var HOZON = "hozon", MITA = "mita", MAX = 300, RECENT = 12;
  var one = function(q, r){ return (r || document).querySelector(q); };
  var all = function(q, r){ return [].slice.call((r || document).querySelectorAll(q)); };
  function load(k){ try { var l = JSON.parse(localStorage.getItem(k)); return Array.isArray(l) ? l.filter(function(x){ return x && /^\/[a-z0-9\/-]+$/.test(x.u) && x.t; }) : []; } catch (e) { return []; } }
  function save(k, l){ try { if (l.length) localStorage.setItem(k, JSON.stringify(l)); else localStorage.removeItem(k); return true; } catch (e) { return false; } }
  var id = function(s){ return /^[a-z0-9-]+$/.test(s || "") ? s : ""; };
  function el(tag, cls, text){ var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function pic(name, n, cls){ var i = el("img", cls); i.src = "/assets/art/" + name + ".svg"; i.width = i.height = n; i.alt = ""; return i; }

  // まち1つの控え。u はどのまちにもある数字のページ、i は記事のあるまちのid（あれば、記事のページへつなぐ）
  function town(code, name, pref, i){ return {u: "/machi/" + code + "/", m: 1, t: name, c: pref, i: id(i)}; }
  var href = function(x){ return x.m && id(x.i) ? "/" + x.i + "/" : x.u; };

  // ---- 保存
  var has = function(u){ return load(HOZON).some(function(x){ return x.u === u; }); };
  function sync(){
    var l = load(HOZON).map(function(x){ return x.u; });
    all(".hrt[data-u]").forEach(function(b){
      var on = l.indexOf(b.dataset.u) >= 0, w = one("span", b);
      b.setAttribute("aria-pressed", on);
      if (w) w.textContent = on ? "保存ずみ" : "保存する";
    });
  }
  var note, timer;
  function toast(text, link){
    if (!note) { note = el("div", "toast"); note.setAttribute("role", "status"); document.body.append(note); }
    note.textContent = text;
    if (link && location.pathname !== "/hozon/") { var a = el("a", "", "保存したものを見る"); a.href = "/hozon/"; note.append(a); }
    note.classList.add("on");
    clearTimeout(timer); timer = setTimeout(function(){ note.classList.remove("on"); }, 3500);
  }
  function toggle(x){
    var l = load(HOZON), n = l.filter(function(y){ return y.u !== x.u; }), on = n.length === l.length;
    if (on) n = [x].concat(n).slice(0, MAX);
    if (!save(HOZON, n)) { toast("このブラウザでは保存できません。"); return; }
    sync();
    toast(on ? "保存しました。" : "保存をやめました。", on);
  }
  // wide: 「保存する」の文字も出す
  function heart(x, wide){
    var b = el("button", "hrt" + (wide ? " wide" : ""));
    b.type = "button"; b.dataset.u = x.u;
    if (wide) b.append(el("span", "", "保存する")); else b.setAttribute("aria-label", x.t + "を保存");
    b.setAttribute("aria-pressed", has(x.u));
    b.addEventListener("click", function(e){ e.preventDefault(); e.stopPropagation(); toggle(x); });
    return b;
  }
  var art = function(img){ return img ? id((img.getAttribute("src").match(/\/art\/([a-z0-9-]+)\.svg/) || [])[1]) : ""; };
  var theme = function(e){ return id((e.className.match(/\bt-([a-z]+)/) || [])[1]); };

  // 記事のカード
  function dress(c){
    var a = one("a", c), city = one(".ct", c), h = one("h1");
    if (!a || one(".hrt", c) || !/^\/[a-z0-9\/-]+$/.test(a.getAttribute("href"))) return;
    var w = (c.dataset.town || "").split("|");
    if (w.length === 4) { c.append(heart(town(w[0], w[1], w[2], w[3]))); return; }
    // まちのページのカードには、まちの名前がないので補う
    var t = document.body.dataset.town;
    c.append(heart({u: a.getAttribute("href"), t: one("b", c).textContent, c: city ? city.textContent : t ? t.split("|")[1] : "", k: theme(c), i: c.dataset.theme || art(one(".pic img", c))}));
  }
  all(".card").forEach(dress);

  // ページの上のボタン
  var here = (document.body.dataset.town || "").split("|"), me = here.length === 4 && town(here[0], here[1], here[2], here[3]);
  var piece = one("main > article[class*='t-']"), head = one(".head .w");
  if (head && (piece || me)) {
    var box = el("div", "acts");
    if (piece) box.append(heart({u: location.pathname, t: one("h1").textContent, c: me ? me.t : (one(".ah a.ct") || {}).textContent || "", k: theme(piece), i: art(one(".head .in > img"))}, true));
    else {
      var g = el("a", "mapb", "地図"); g.href = "/chizu/";
      g.addEventListener("click", function(){ try { sessionStorage.setItem("chizu:go", here[0]); } catch (e) {} });
      box.append(g, heart(me, true));
    }
    head.append(box);
  }

  // ---- 最近見たまち
  if (me) save(MITA, [me].concat(load(MITA).filter(function(x){ return x.u !== me.u; })).slice(0, RECENT));
  function chip(x){
    var li = el("li"), a = el("a"), b = el("b", "", x.t);
    a.href = href(x);
    if (id(x.i)) a.append(pic("c-" + x.i, 40));
    b.append(el("small", "", x.c)); a.append(b); li.append(a);
    return li;
  }
  function recent(){
    var l = load(MITA).filter(function(x){ return !me || x.u !== me.u; });
    all(".rec").forEach(function(s){
      var u = one("ul", s);
      u.textContent = ""; l.forEach(function(x){ u.append(chip(x)); });
      s.hidden = !l.length;
    });
  }
  // さがす画面にも出す
  var fb = one("#find .fq");
  if (fb) {
    var s = el("section", "rec"); s.hidden = true;
    s.append(el("h3", "", "最近見たまち"), el("ul", "cities one"));
    fb.after(s);
  }
  all(".rec .clr").forEach(function(b){ b.addEventListener("click", function(){ save(MITA, []); recent(); toast("最近見たまちの記録を消しました。"); }); });

  // ---- まちの1行。地図の一覧と、保存したまちに使う。shape は絵のないまちに出す形、line は2行目
  function row(x, line, shape){
    var li = el("li"), a = el("a"), t = el("span");
    a.href = href(x);
    a.append(id(x.i) ? pic("c-" + x.i, 48) : shape || pic("kurashi", 48));
    t.append(el("b", "", x.t), el("small", "", line || x.c));
    a.append(t); li.append(a, heart(x));
    return li;
  }

  // ---- 保存したもののページ
  function shelf(){
    if (!one(".hz")) return;
    var l = load(HOZON), m = l.filter(function(x){ return x.m; }), k = l.filter(function(x){ return !x.m; });
    var u1 = one("#hz1 ul"), u2 = one("#hz2 ul");
    u1.textContent = u2.textContent = "";
    m.forEach(function(x){ u1.append(row(x)); });
    k.forEach(function(x){
      var li = el("li", "card t-" + id(x.k)), a = el("a"), p = el("span", "pic"), t = el("span", "tx"), g = el("span", "tags");
      a.href = x.u; if (id(x.i)) p.append(pic(x.i, 150));
      // 記事ごとの絵。名前はURLから決まる。なければテーマの絵のまま
      var q = el("img"); q.width = q.height = 150; q.alt = "";
      q.onload = function(){ p.textContent = ""; p.append(q); }; q.src = "/assets/icon/" + x.u.replace(/^\/|\/$/g, "").replace(/\//g, "-") + ".svg";
      if (x.c) { g.append(el("span", "ct", x.c)); t.append(g); }
      t.append(el("b", "", x.t)); a.append(p, t); li.append(a, heart(x)); u2.append(li);
    });
    one("#hz1").hidden = !m.length; one("#hz2").hidden = !k.length;
    one("#hz0").hidden = l.length > 0; one("#hzx").hidden = !l.length;
  }
  var wipe = one("#hzx"), sure;
  if (wipe) wipe.addEventListener("click", function(){ // 2回押すと消える
    if (!sure) { sure = true; wipe.textContent = "もう一度押すと、すべて消えます"; setTimeout(function(){ sure = false; wipe.textContent = "保存したものをすべて消す"; }, 5000); return; }
    save(HOZON, []); shelf(); toast("すべて消しました。");
  });

  recent(); shelf(); sync();
  // ほかのタブで変わったとき、「戻る」で帰ってきたとき
  addEventListener("storage", function(){ recent(); shelf(); sync(); });
  addEventListener("pageshow", function(e){ if (e.persisted) { recent(); shelf(); sync(); } });
  window.mine = {town: town, row: row, heart: heart};
})();
