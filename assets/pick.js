// 期限が過ぎた話題を隠し、まち・テーマ・言葉で記事をさがす。入れた言葉と選んだ中身は送らず、この端末のタブの中だけに残す。
(function(){
  var today = new Date(Date.now() + 324e5).toISOString().slice(0, 10);
  var one = function(q, r){ return (r || document).querySelector(q); };
  var all = function(q, r){ return [].slice.call((r || document).querySelectorAll(q)); };
  all("[data-until]").forEach(function(e){ if (e.dataset.until < today) e.remove(); });
  all("[data-end]").forEach(function(e){ e.hidden = e.dataset.end >= today; });
  all("[data-checked]").forEach(function(e){ e.hidden = (new Date(today) - new Date(e.dataset.checked)) / 864e5 < 14; });
  all("[data-max]").forEach(function(l){ all(".card", l).slice(+l.dataset.max).forEach(function(e){ e.remove(); }); });

  // 広い画面では、目次を横に開いて出す
  if (matchMedia("(min-width:1040px)").matches) all(".toc").forEach(function(e){ e.open = true; });

  // 横に送る棚
  all(".shelf").forEach(function(s){
    var row = one(".row", s), mv = one(".mv", s), b = all("button", mv);
    if (!row.children.length) { s.remove(); return; }
    function state(){
      var end = row.scrollWidth - row.clientWidth;
      mv.hidden = end < 4;
      b[0].disabled = row.scrollLeft < 4;
      b[1].disabled = row.scrollLeft > end - 4;
    }
    mv.addEventListener("click", function(e){
      var t = e.target.closest("button");
      if (t) row.scrollBy({left: t.dataset.d * row.clientWidth * .9, behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth"});
    });
    row.addEventListener("scroll", state, {passive: true});
    addEventListener("resize", state);
    state();
  });

  // 選んだ印が見えるところまで、横の並びを送る
  function reveal(){
    all(".strip .w,.ops").forEach(function(r){
      var a = one("[aria-current]", r);
      if (a) r.scrollLeft = a.offsetLeft - r.offsetLeft - (r.clientWidth - a.offsetWidth) / 2;
    });
  }

  // トップでは、大きな検索バーが見えている間、上の小さな検索バーを出さない
  var big = one(".bar.big");
  if (big && window.IntersectionObserver) new IntersectionObserver(function(l){
    document.body.classList.toggle("past", !l[0].isIntersecting && l[0].boundingClientRect.top < 80);
  }, {rootMargin: "-64px 0px 0px"}).observe(big);

  // 全角と半角、大文字と小文字、カタカナとひらがなの違いを無視する
  var norm = function(s){ return s.normalize("NFKC").toLowerCase().replace(/[ァ-ヶ]/g, function(c){ return String.fromCharCode(c.charCodeAt(0) - 96); }); };
  var words = function(s){ return norm(s || "").split(/\s+/).filter(Boolean); };
  var KEY = "pick:", SEARCH = KEY + "/search/", here = KEY + location.pathname;
  function load(k){ try { return JSON.parse(sessionStorage.getItem(k)) || {}; } catch (e) { return {}; } }
  function save(k, v){ try { sessionStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  var index; // [まち, テーマ, 期限, 日程の有無, 言葉, URL]
  function data(){
    return index = index || fetch("/assets/arts.json?v=1f61c4bf").then(function(r){ if (!r.ok) throw 0; return r.json(); }).then(function(l){
      return l.filter(function(a){ return !a[2] || a[2] >= today; }).map(function(a){ return {city: a[0], theme: a[1], due: a[3], text: norm(a[4]), u: a[5]}; });
    }).catch(function(e){ index = null; throw e; });
  }
  // 条件 s に、記事 a が合うか
  function fits(a, s){
    return (!s.city || a.city === s.city) && (!s.theme || a.theme === s.theme) && (!s.due || a.due) && words(s.q).every(function(w){ return a.text.indexOf(w) >= 0; });
  }

  // ---- 記事の一覧
  var pick = one(".pick"), list = pick && one(".cards", pick), sel = {}, draw, refresh;
  if (pick) {
    var more = one(".more-btn", pick), cnt = one(".cnt", pick), on = one(".on", pick), zero = one(".zero", pick), STEP = 24, shown = STEP;
    var rows = all("[data-key]", pick), items = all(".card", list).map(function(e){
      return {e: e, city: e.dataset.city, theme: e.dataset.theme, due: !!one(".when", e) && !!e.dataset.until, text: norm(e.textContent), u: one("a", e).getAttribute("href")};
    });
    rows.forEach(function(r){ r.hidden = false; });
    var clean = function(){ // 選べる項目がなくなっていたら、すべてに戻す
      ["city", "theme"].forEach(function(k){ if (sel[k] && !items.some(function(c){ return c[k] === sel[k]; })) sel[k] = ""; });
    };
    draw = function(){
      var hit = items.filter(function(c){ return fits(c, sel); });
      items.forEach(function(c){ c.e.hidden = true; });
      hit.slice(0, shown).forEach(function(c){ c.e.hidden = false; });
      rows.forEach(function(r){
        var k = r.dataset.key;
        all("a", r).forEach(function(a){
          var s = Object.assign({}, sel), m;
          s[k] = a.dataset.v;
          m = items.filter(function(c){ return fits(c, s); }).length;
          one("small", a).textContent = m;
          a.classList.toggle("none", !m);
          if ((sel[k] || "") === a.dataset.v) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
        });
      });
      cnt.textContent = hit.length + "本の記事";
      more.hidden = hit.length <= shown;
      if (zero) zero.hidden = hit.length > 0;
      if (on) {
        all(".chip", on).forEach(function(e){ e.remove(); });
        [["q", sel.q && "「" + sel.q + "」"], ["city", name("city", sel.city)], ["due", sel.due && "締め切りや日程あり"]].forEach(function(x){
          if (!x[1]) return;
          var b = document.createElement("button");
          b.type = "button"; b.className = "chip"; b.dataset.k = x[0]; b.textContent = x[1];
          b.setAttribute("aria-label", x[1] + "を外す");
          on.append(b);
        });
        label();
      }
    };
    refresh = function(s){ sel = s; clean(); shown = STEP; save(here, sel); draw(); reveal(); };
    pick.addEventListener("click", function(e){
      var a = e.target.closest("[data-key] a"), c = e.target.closest(".chip");
      if (c) { sel[c.dataset.k] = ""; refresh(sel); one(".flt", on).focus(); return; }
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      sel[a.closest("[data-key]").dataset.key] = a.dataset.v;
      // 記事のない組み合わせになったら、ほかの条件を外す
      if (!items.some(function(c){ return fits(c, sel); })) { var k = a.closest("[data-key]").dataset.key, o = {}; o[k] = a.dataset.v; sel = o; }
      refresh(sel);
      // 一覧の途中で選び直したら、一覧の先頭へ戻す
      if (pick.getBoundingClientRect().top < 0) pick.scrollIntoView();
    });
    more.addEventListener("click", function(){
      var next = items.filter(function(c){ return fits(c, sel); })[shown];
      shown += STEP;
      draw();
      if (next) one("a", next.e).focus({preventScroll: true});
    });
  }

  // ---- さがす画面
  var dlg = document.getElementById("find"), form = dlg && one("form", dlg), go = form && one(".go", form);
  function name(k, v){
    var i = v && all('input[name="' + k + '"]', form).filter(function(x){ return x.value === v; })[0];
    return i ? i.parentNode.textContent.trim() : "";
  }
  function label(){ // 上の検索バーに、いまの条件を出す
    all("header .bar [data-s]").forEach(function(b){
      var k = b.dataset.s;
      b.textContent = name(k, sel[k]) || (k === "city" ? "どのまち？" : sel.q ? "「" + sel.q + "」" : "何を知りたい？");
      b.classList.toggle("set", b.textContent.slice(-1) !== "？");
    });
  }
  function read(){ return {q: form.q.value.trim(), city: form.city.value, theme: form.theme.value, due: form.due.checked ? 1 : ""}; }
  function count(){
    data().then(function(l){
      var s = read(), n = l.filter(function(a){ return fits(a, s); }).length;
      go.disabled = !n;
      go.textContent = n ? n + "本の記事を見る" : "記事がありません";
      form.due.parentNode.classList.toggle("none", !l.some(function(a){ return fits(a, Object.assign({}, s, {due: 1})); }));
      ["city", "theme"].forEach(function(k){
        all('input[name="' + k + '"]', form).forEach(function(i){
          var t = Object.assign({}, s); t[k] = i.value;
          i.parentNode.classList.toggle("none", !l.some(function(a){ return fits(a, t); }));
        });
      });
    }).catch(function(){ go.disabled = false; go.textContent = "記事を見る"; });
  }
  function open(){
    var s = location.pathname === "/search/" ? sel : {};
    if (pick && location.pathname !== "/search/") s = {city: sel.city, theme: sel.theme};
    var m = location.pathname.match(/^\/(theme\/)?([^\/]+)\/$/);
    if (m && m[1]) s.theme = m[2]; else if (m && name("city", m[2])) s.city = m[2];
    form.reset();
    form.q.value = s.q || ""; form.city.value = s.city || ""; form.theme.value = s.theme || ""; form.due.checked = !!s.due;
    dlg.showModal();
    one(".fb", dlg).scrollTop = 0;
    count();
  }
  if (dlg && dlg.showModal) {
    all(".bar,.flt").forEach(function(b){
      b.hidden = false;
      b.addEventListener("click", function(e){
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        open();
      });
    });
    form.addEventListener("input", count);
    one(".x", dlg).addEventListener("click", function(){ dlg.close(); });
    dlg.addEventListener("click", function(e){ if (e.target === dlg) dlg.close(); });
    one(".clr", dlg).addEventListener("click", function(){
      form.q.value = ""; form.city.value = ""; form.theme.value = ""; form.due.checked = false;
      count();
    });
    form.addEventListener("submit", function(e){
      e.preventDefault();
      if (go.disabled) return;
      var s = read();
      dlg.close();
      if (location.pathname === "/search/") { refresh(s); scrollTo(0, 0); return; }
      save(SEARCH, s);
      location.href = "/search/";
    });
  }

  if (pick) {
    sel = load(here); clean();
    draw();
    // さがすページでは、記事の本文に出てくる言葉も当てる
    if (location.pathname === "/search/") data().then(function(l){
      var t = {};
      l.forEach(function(a){ t[a.u] = a.text; });
      items.forEach(function(c){ c.text = t[c.u] || c.text; });
      if (sel.q) draw();
    }).catch(function(){});
  }
  reveal();
})();
