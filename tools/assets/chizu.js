// 地図からまちを選ぶ。形と数字を読み込み、canvas にかく。見ている場所や選んだまちは送らず、このタブの中だけに残す。
(function(){
  var box = document.getElementById("chizu"), cv = document.getElementById("cv"), g = cv.getContext("2d"), view = cv.parentNode;
  var one = function(q){ return box.querySelector(q); };
  var pins = one(".pins"), list = document.getElementById("czl"), cnt = document.getElementById("czc"), wait = one(".czw"), form = one(".mf");
  var T = [], BY = {}, PREF, MODES, mode, inner, border, coast, extra, sel, hot, W = 0, H = 0, V = {k: 1, x: 0, y: 0}, HOME, KMAX = 700;
  var S = 20, merc = function(lat){ return Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) * 180 / Math.PI; }, TOP = merc(46);
  var X = function(lon){ return (lon - 122) * S; }, Y = function(lat){ return (TOP - merc(lat)) * S; };
  var calm = matchMedia("(prefers-reduced-motion:reduce)"), num = function(n){ return n.toLocaleString("ja-JP"); };
  var ses = function(k, v){ try { if (v === undefined) return sessionStorage.getItem(k); if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch (e) { return null; } };
  var get = function(u){ return fetch(u).then(function(r){ if (!r.ok) throw 0; return r.json(); }); };
  box.hidden = false;

  // ---- 形を組み立てる
  function build(d, m){
    PREF = m.pref; MODES = m.modes; mode = MODES[0];
    var arcs = d.a.map(function(a){
      var x = 0, y = 0, o = [];
      for (var i = 0; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; o.push([X(x * d.s[0] + d.t[0]), Y(y * d.s[1] + d.t[1])]); }
      return o;
    }), own = arcs.map(function(){ return []; });
    var rows = {}; m.rows.forEach(function(r){ rows[r[0]] = r; });
    extra = new Path2D();
    d.g.forEach(function(s){
      var r = rows[s[0]], t = {code: s[0], p: new Path2D(), b: [1e9, 1e9, -1e9, -1e9]}, big = 0;
      s[1].forEach(function(ring){
        var pts = [], area = 0, cx = 0, cy = 0;
        ring.forEach(function(i){
          var a = arcs[i < 0 ? ~i : i]; own[i < 0 ? ~i : i].push(s[0]);
          if (i < 0) a = a.slice().reverse();
          pts = pts.concat(pts.length ? a.slice(1) : a);
        });
        pts.forEach(function(q, i){
          t.p[i ? "lineTo" : "moveTo"](q[0], q[1]);
          t.b = [Math.min(t.b[0], q[0]), Math.min(t.b[1], q[1]), Math.max(t.b[2], q[0]), Math.max(t.b[3], q[1])];
          var n = pts[(i + 1) % pts.length], c = (q[0] - pts[0][0]) * (n[1] - pts[0][1]) - (n[0] - pts[0][0]) * (q[1] - pts[0][1]);
          area += c; cx += (q[0] + n[0] + pts[0][0]) * c; cy += (q[1] + n[1] + pts[0][1]) * c;
        });
        t.p.closePath();
        if (Math.abs(area) > big) { big = Math.abs(area); t.c = [cx / area / 3, cy / area / 3]; t.ring = pts; }
      });
      if (!r) { extra.addPath(t.p); return; }
      t.w = Math.sqrt(big / 2); // 名前を書ける広さの目安
      t.pref = r[1]; t.name = r[2]; t.pop = r[3]; t.v = r.slice(4, 7); t.id = r[7]; t.n = r[8] || 0;
      t.big = [Infinity, Infinity, -Infinity, -Infinity];
      t.ring.forEach(function(q){ t.big = [Math.min(t.big[0], q[0]), Math.min(t.big[1], q[1]), Math.max(t.big[2], q[0]), Math.max(t.big[3], q[1])]; });
      BY[t.code] = t;
    });
    T = m.rows.map(function(r){ return BY[r[0]]; }).filter(Boolean); // 人口の多い順
    inner = new Path2D(); border = new Path2D(); coast = new Path2D();
    arcs.forEach(function(a, i){
      var o = own[i], p = o.length < 2 ? coast : o[0].slice(0, 2) !== o[1].slice(0, 2) ? border : inner;
      a.forEach(function(q, j){ p[j ? "lineTo" : "moveTo"](q[0], q[1]); });
    });
    // 都道府県の名前を書く場所は、住む人の真ん中あたり
    PREF = PREF.map(function(n, i){
      var x = 0, y = 0, s = 0;
      T.forEach(function(t){ if (t.pref === i + 1) { x += t.c[0] * t.pop; y += t.c[1] * t.pop; s += t.pop; } });
      return {name: n, short: n === "北海道" ? n : n.slice(0, -1), c: [x / s, y / s]};
    });
  }
  function bin(t){ var v = t.v[MODES.indexOf(mode)], i = 0; while (i < mode.cut.length && v >= mode.cut[i]) i++; return i; }
  var fills;
  function paint(){ // 色ごとにまとめておくと、動かしたときに軽い
    fills = mode.col.map(function(){ return new Path2D(); });
    T.forEach(function(t){ fills[bin(t)].addPath(t.p); });
    var k = document.getElementById("czk"), c = mode.cut, u = mode.u;
    k.textContent = ""; document.getElementById("czh").textContent = mode.head;
    mode.col.forEach(function(x, i){
      var li = document.createElement("li"), b = document.createElement("i"), f = function(v){ return (mode.id === "jinko" && v > 0 ? "+" : "") + String(v).replace("-", "−"); };
      b.style.background = x;
      li.append(b, i === 0 ? f(c[0]) + u + "未満" : i === c.length ? f(c[i - 1]) + u + "以上" : f(c[i - 1]) + "〜" + f(c[i]) + u);
      k.append(li);
    });
  }
  function value(t){ var v = t.v[MODES.indexOf(mode)]; return mode.name + " " + (mode.id === "jinko" && v > 0 ? "+" : "") + v.toFixed(1).replace("-", "−") + mode.u; }

  // ---- かく
  var asked;
  function draw(){ if (!asked) asked = requestAnimationFrame(function(){ asked = 0; render(); }); }
  function render(){
    if (!fills || !W) return;
    var r = cv.width / W, k = V.k, dark = "#17233f";
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = "#dff1fd"; g.fillRect(0, 0, cv.width, cv.height);
    g.setTransform(r * k, 0, 0, r * k, r * V.x, r * V.y);
    g.lineJoin = "round";
    g.fillStyle = "#fff"; g.fill(extra, "evenodd");
    fills.forEach(function(p, i){ g.fillStyle = mode.col[i]; g.fill(p, "evenodd"); });
    var line = function(p, w, c){ g.lineWidth = w / k; g.strokeStyle = c; g.stroke(p); };
    if (k > 3) line(inner, Math.min(1.2, .25 + k / 40), "rgba(255,255,255,.95)");
    line(coast, .7, "#8aa0be"); line(border, k > 6 ? 1.8 : 1, "#5d7396");
    [hot, sel].forEach(function(t){ if (t) { line(t.p, 5, "#fff"); line(t.p, 2.6, dark); } });
    // 名前
    g.setTransform(r, 0, 0, r, 0, 0);
    g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 3.5; g.strokeStyle = "rgba(255,255,255,.92)";
    var used = place();
    var put = function(n, c, s){
      var x = c[0] * k + V.x, y = c[1] * k + V.y, w = n.length * s / 2 + 3, b = [x - w, y - s / 2 - 2, x + w, y + s / 2 + 2];
      if (b[2] < 0 || b[3] < 0 || b[0] > W || b[1] > H || used.some(function(u){ return hit(u, b); })) return;
      used.push(b); g.font = "700 " + s + "px 'Zen Kaku Gothic New','Hiragino Sans',sans-serif";
      g.strokeText(n, x, y); g.fillStyle = dark; g.fillText(n, x, y);
    };
    if (sel) put(sel.name, sel.c, 14);
    if (k < 9) { if (k > 1.1) PREF.forEach(function(p){ put(p.short, p.c, k < 2.2 ? 11 : 13); }); }
    else T.forEach(function(t){ if (t !== sel && t.w * k > t.name.length * 8) put(t.name, t.c, 12); });
  }
  var hit = function(a, b){ return a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]; };

  // 記事のあるまちの札。重なるときは、人口の多いまちを残し、ほかは点にする
  var P = [];
  function makePins(){
    P = T.filter(function(t){ return t.n; }).map(function(t){
      var b = document.createElement("button"), i = document.createElement("img");
      b.type = "button"; b.tabIndex = -1; b.setAttribute("aria-hidden", "true"); // 同じまちは、一覧からも選べる
      i.src = "/assets/art/c-" + t.id + ".svg"; i.width = i.height = 26; i.alt = "";
      b.append(i, t.n + "本");
      b.addEventListener("click", function(){ choose(t, true); });
      pins.append(b);
      return {t: t, e: b};
    });
  }
  function place(){
    var used = [];
    P.slice().sort(function(a, b){ return (b.t === sel) - (a.t === sel); }).forEach(function(p){
      var x = p.t.c[0] * V.k + V.x, y = p.t.c[1] * V.k + V.y, up = V.k >= 9 ? 26 : 0, b = [x - 38, y - 18 - up, x + 38, y + 18 - up];
      var out = b[2] < 0 || b[3] < 0 || b[0] > W || b[1] > H, dot = !out && used.some(function(u){ return hit(u, b); });
      p.e.hidden = out;
      p.e.className = (dot ? "dot" : "") + (p.t === sel ? " on" : "");
      p.e.style.transform = "translate(" + x + "px," + (dot ? y : y - up) + "px) translate(-50%,-50%)";
      if (!out && !dot) used.push(b);
    });
    return used;
  }

  // ---- 動かす
  function clamp(){
    V.k = Math.max(HOME.k * .8, Math.min(KMAX, V.k));
    var a = [X(123.5) * V.k, Y(45.8) * V.k, X(149) * V.k, Y(24) * V.k];
    V.x = Math.min(W * .7 - a[0], Math.max(W * .3 - a[2], V.x));
    V.y = Math.min(H * .7 - a[1], Math.max(H * .3 - a[3], V.y));
  }
  var settle;
  function moved(){ clamp(); draw(); clearTimeout(settle); settle = setTimeout(fresh, 160); }
  function zoom(f, x, y){
    var k = Math.max(HOME.k * .8, Math.min(KMAX, V.k * f)); f = k / V.k;
    V = {k: k, x: x - (x - V.x) * f, y: y - (y - V.y) * f}; moved();
  }
  var going;
  function fly(to){ // 倍率は比で、場所は画面の真ん中で動かす
    cancelAnimationFrame(going);
    var a = {k: V.k, x: (W / 2 - V.x) / V.k, y: (H / 2 - V.y) / V.k}, b = {k: to.k, x: (W / 2 - to.x) / to.k, y: (H / 2 - to.y) / to.k}, t0;
    if (calm.matches) { V = to; moved(); return; }
    going = requestAnimationFrame(function step(now){
      t0 = t0 || now;
      var t = Math.min(1, (now - t0) / 450), e = 1 - Math.pow(1 - t, 3), k = a.k * Math.pow(b.k / a.k, e), q = b.k === a.k ? e : (1 / a.k - 1 / k) / (1 / a.k - 1 / b.k);
      var x = a.x + (b.x - a.x) * q, y = a.y + (b.y - a.y) * q;
      V = {k: k, x: W / 2 - x * k, y: H / 2 - y * k}; moved();
      if (t < 1) going = requestAnimationFrame(step);
    });
  }
  function frame(b, pad){ // 枠 b が入る見え方
    var k = Math.min((W - pad * 2) / (b[2] - b[0]), (H - pad * 2) / (b[3] - b[1]), KMAX);
    return {k: k, x: W / 2 - (b[0] + b[2]) / 2 * k, y: H / 2 - (b[1] + b[3]) / 2 * k};
  }
  function near(t){ // まわりのまちも見える大きさで
    var b = t.big, w = b[2] - b[0], h = b[3] - b[1], v = frame([b[0] - w, b[1] - h, b[2] + w, b[3] + h], 10);
    v.k = Math.min(v.k, 260); v.x = W / 2 - t.c[0] * v.k; v.y = H / 2 - t.c[1] * v.k;
    return v;
  }

  // ---- 一覧
  function shape(t){ // まちの形を小さく見せる
    var b = t.big, w = b[2] - b[0], h = b[3] - b[1], k = 40 / Math.max(w, h), ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), p = document.createElementNS(ns, "path");
    s.setAttribute("viewBox", "0 0 48 48"); s.setAttribute("width", 48); s.setAttribute("height", 48); s.setAttribute("aria-hidden", "true");
    p.setAttribute("d", "M" + t.ring.map(function(q){ return ((q[0] - (b[0] + b[2]) / 2) * k + 24).toFixed(1) + " " + ((q[1] - (b[1] + b[3]) / 2) * k + 24).toFixed(1); }).join("L") + "Z");
    p.setAttribute("fill", mode.col[bin(t)]); p.setAttribute("stroke", "#5d7396"); s.append(p);
    return s;
  }
  function item(t){
    var li = mine.row(mine.town(t.code, t.name, PREF[t.pref - 1].name, t.id), PREF[t.pref - 1].name + "・" + (t.pop < 1e4 ? num(t.pop) : num(+(t.pop / 1e4).toFixed(t.pop < 1e6 ? 1 : 0)) + "万") + "人" + (t.n ? "・記事" + t.n + "本" : ""), shape(t));
    var v = document.createElement("small");
    v.className = "v"; v.textContent = value(t); li.querySelector("a > span").append(v);
    if (t === sel) li.className = "on";
    li.addEventListener("mouseenter", function(){ hot = t; draw(); });
    li.addEventListener("mouseleave", function(){ hot = null; draw(); });
    return li;
  }
  function fresh(){
    var l = T.filter(function(t){ var x = t.c[0] * V.k + V.x, y = t.c[1] * V.k + V.y; return x > 0 && y > 0 && x < W && y < H; });
    cnt.textContent = l.length ? "地図の中に" + num(l.length) + "のまち" + (l.length > 20 ? "。大きくすると、しぼれます。" : "") : "ここには、まちがありません。";
    l.sort(function(a, b){ return (b === sel) - (a === sel) || b.n - a.n; }); // 選んだまち、記事のあるまち、人口の多い順
    if (sel && l[0] !== sel) l.unshift(sel);
    list.textContent = ""; hot = null;
    l.slice(0, 20).forEach(function(t){ list.append(item(t)); });
    ses("chizu:view", JSON.stringify({k: V.k, x: (W / 2 - V.x) / V.k, y: (H / 2 - V.y) / V.k, s: sel ? sel.code : "", m: mode.id}));
  }
  function choose(t, go){
    sel = t; list.scrollLeft = list.scrollTop = 0;
    if (go || (t && t.w * V.k < 26)) fly(near(t)); else { draw(); fresh(); }
  }

  // ---- 指とマウス
  var F = new Map(), start, gap, probe = document.createElement("canvas").getContext("2d");
  function at(e){ var b = cv.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; }
  function find(q){
    var x = (q[0] - V.x) / V.k, y = (q[1] - V.y) / V.k, d = 16 / V.k, best = null;
    T.forEach(function(t){
      if (x < t.b[0] || y < t.b[1] || x > t.b[2] || y > t.b[3]) return;
      if (probe.isPointInPath(t.p, x, y, "evenodd")) best = t;
    });
    if (!best) T.forEach(function(t){ var h = Math.hypot(t.c[0] - x, t.c[1] - y); if (h < d) { d = h; best = t; } }); // 小さな島
    return best;
  }
  cv.addEventListener("pointerdown", function(e){
    cancelAnimationFrame(going); cv.setPointerCapture(e.pointerId);
    F.set(e.pointerId, at(e)); start = F.size === 1 ? {p: at(e), t: e.timeStamp} : null; gap = 0;
  });
  cv.addEventListener("pointermove", function(e){
    var q = at(e), o = F.get(e.pointerId);
    if (!o) return;
    if (F.size === 1) {
      if (start && Math.hypot(q[0] - start.p[0], q[1] - start.p[1]) < 6) return;
      start = null; V.x += q[0] - o[0]; V.y += q[1] - o[1]; F.set(e.pointerId, q); moved();
    } else {
      var c = function(){ var l = [...F.values()]; return [(l[0][0] + l[1][0]) / 2, (l[0][1] + l[1][1]) / 2, Math.hypot(l[0][0] - l[1][0], l[0][1] - l[1][1])]; }, a = c();
      F.set(e.pointerId, q); var b = c();
      V.x += b[0] - a[0]; V.y += b[1] - a[1]; zoom(b[2] / (a[2] || 1), b[0], b[1]);
    }
  });
  cv.addEventListener("pointerup", function(e){
    F.delete(e.pointerId);
    if (start && e.timeStamp - start.t < 600) { var t = find(at(e)); choose(t === sel ? null : t); }
    start = null;
  });
  cv.addEventListener("pointercancel", function(e){ F.delete(e.pointerId); start = null; });
  cv.addEventListener("dblclick", function(e){ var q = at(e); zoom(2, q[0], q[1]); });
  view.addEventListener("wheel", function(e){ e.preventDefault(); cancelAnimationFrame(going); var q = at(e); zoom(Math.exp(-e.deltaY * (e.deltaMode ? 30 : 1) * (e.ctrlKey ? .01 : .002)), q[0], q[1]); }, {passive: false});
  one(".czz").addEventListener("click", function(e){
    var z = e.target.closest("button"); if (!z) return;
    if (z.dataset.z === "0") { sel = null; fly(HOME); return; }
    var f = z.dataset.z > 0 ? 2 : .5, k = Math.max(HOME.k * .8, Math.min(KMAX, V.k * f)); f = k / V.k;
    fly({k: k, x: W / 2 - (W / 2 - V.x) * f, y: H / 2 - (H / 2 - V.y) * f});
  });
  one(".czo").addEventListener("change", function(e){ mode = MODES.filter(function(m){ return m.id === e.target.value; })[0]; paint(); draw(); fresh(); });

  // ---- 名前でさがす欄（machi.js）の結果は、ページへ進まずに地図で見せる
  var names = document.getElementById("ml");
  function jump(a){
    var h = a.getAttribute("href"), p = h.match(/^\/machi\/p(\d+)\/$/), m = h.match(/^\/machi\/(\d+)\/$/), t = m ? BY[m[1]] : T.filter(function(x){ return "/" + x.id + "/" === h; })[0];
    if (p) {
      var b = [1e9, 1e9, -1e9, -1e9];
      T.forEach(function(x){ if (x.pref === +p[1] && Math.hypot(x.c[0] - PREF[p[1] - 1].c[0], x.c[1] - PREF[p[1] - 1].c[1]) < 80) b = [Math.min(b[0], x.big[0]), Math.min(b[1], x.big[1]), Math.max(b[2], x.big[2]), Math.max(b[3], x.big[3])]; });
      sel = null; fly(frame(b, 20));
    } else if (t) choose(t, true); else return false;
    form.q.value = ""; form.q.blur(); form.q.dispatchEvent(new Event("input"));
    return true;
  }
  names.addEventListener("click", function(e){
    var a = e.target.closest("a");
    if (a && T.length && !e.metaKey && !e.ctrlKey && !e.shiftKey && jump(a)) e.preventDefault();
  });
  form.addEventListener("submit", function(e){ // machi.js より先に受ける
    var a = names.querySelector("a");
    if (a && T.length) { e.preventDefault(); e.stopImmediatePropagation(); jump(a); }
  });

  // ---- 始める
  function size(){
    var w = view.clientWidth, h = view.clientHeight, r = Math.min(devicePixelRatio || 1, 2), c = W && {x: (W / 2 - V.x) / V.k, y: (H / 2 - V.y) / V.k};
    if (!w || !h || (w === W && h === H)) return;
    W = w; H = h; cv.width = w * r; cv.height = h * r;
    var full = HOME && Math.abs(V.k - HOME.k) < 1e-6;
    var foot = matchMedia("(max-width:760px)").matches ? 44 : 0; // スマホでは、下の凡例の分をあける
    H -= foot; HOME = frame([X(127.2), Y(45.7), X(146), Y(25.6)], 6); H += foot;
    if (!c || full) V = Object.assign({}, HOME); else { V.x = W / 2 - c.x * V.k; V.y = H / 2 - c.y * V.k; }
    moved();
  }
  Promise.all([get("/assets/chizu.json?v=__SHVER__"), get("/assets/chizu-v.json?v=__CVER__")]).then(function(d){
    build(d[0], d[1]);
    var s = {}, go = BY[ses("chizu:go")];
    try { s = JSON.parse(ses("chizu:view")) || {}; } catch (e) {}
    MODES.forEach(function(m){ if (m.id === s.m) { mode = m; one('input[value="' + m.id + '"]').checked = true; } });
    paint(); makePins(); size(); wait.hidden = true;
    if (go) { ses("chizu:go", null); sel = go; V = near(go); }
    else if (s.k) { sel = BY[s.s] || null; V = {k: s.k, x: W / 2 - s.x * s.k, y: H / 2 - s.y * s.k}; }
    clamp(); render(); fresh();
    new ResizeObserver(size).observe(view);
    if (document.fonts) document.fonts.ready.then(draw);
  }).catch(function(){ wait.hidden = false; wait.textContent = "地図を読み込めませんでした。下の都道府県の名前から選んでください。"; });
})();
