// 期限が過ぎた話題を隠し、自治体とテーマで記事をしぼり込む。選んだ中身は送らず、この端末のタブの中だけに残す。
(function(){
  var today = new Date(Date.now() + 324e5).toISOString().slice(0, 10);
  var all = function(q, r){ return [].slice.call((r || document).querySelectorAll(q)); };
  all("[data-until]").forEach(function(e){ if (e.dataset.until < today) e.remove(); });
  all("[data-end]").forEach(function(e){ e.hidden = e.dataset.end >= today; });
  all("[data-checked]").forEach(function(e){ e.hidden = (new Date(today) - new Date(e.dataset.checked)) / 864e5 < 14; });
  all("[data-max]").forEach(function(l){ all(".card", l).slice(+l.dataset.max).forEach(function(e){ e.remove(); }); });

  // 広い画面では、目次を横に開いて出す
  if (matchMedia("(min-width:1040px)").matches) all(".toc").forEach(function(e){ e.open = true; });

  var pick = document.querySelector(".pick");
  var more = document.querySelector(".more-btn"), STEP = 20, shown = STEP;
  if (!pick) return;
  var rows = all("[data-key]", pick), items = all("#list .card"), cnt = document.querySelector(".cnt"), key = "pick:" + location.pathname, sel = {};
  try { sel = JSON.parse(sessionStorage.getItem(key)) || {}; } catch (e) {}
  // 選べる項目がなくなっていたら、すべてに戻す
  rows.forEach(function(r){
    var k = r.dataset.key;
    if (!items.some(function(c){ return c.dataset[k] === sel[k]; })) sel[k] = "";
  });
  function match(c, k, v){ // k の行だけ v に置きかえたときに、記事 c が残るか
    return rows.every(function(r){ var x = r.dataset.key, w = x === k ? v : sel[x]; return !w || c.dataset[x] === w; });
  }
  all(".sel", pick).forEach(function(e){ e.hidden = false; });
  function draw(){
    var n = 0;
    items.forEach(function(c){ var ok = match(c); n += ok; c.hidden = !ok || n > shown; });
    rows.forEach(function(r){
      var k = r.dataset.key;
      if (r.tagName === "SELECT") {
        r.value = sel[k] || "";
        all("option", r).forEach(function(o){ if (o.value) o.disabled = !items.some(function(c){ return match(c, k, o.value); }); });
        return;
      }
      all("a", r).forEach(function(a){
        var v = a.dataset.v, m = items.filter(function(c){ return match(c, k, v); }).length;
        a.querySelector("small").textContent = m;
        a.classList.toggle("none", !m);
        if ((sel[k] || "") === v) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      });
    });
    cnt.textContent = n + "本の記事";
    if (more) more.hidden = n <= shown;
  }
  function choose(k, v){
    sel[k] = v;
    shown = STEP;
    // 記事のない組み合わせになったら、もう一方の選択を外す
    if (!items.some(function(c){ return match(c); })) rows.forEach(function(r){ if (r.dataset.key !== k) sel[r.dataset.key] = ""; });
    try { sessionStorage.setItem(key, JSON.stringify(sel)); } catch (e) {}
    draw();
  }
  pick.addEventListener("click", function(e){
    var a = e.target.closest("a");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    choose(a.closest("[data-key]").dataset.key, a.dataset.v);
  });
  pick.addEventListener("change", function(e){ choose(e.target.dataset.key, e.target.value); });
  if (more) more.addEventListener("click", function(){
    var next = items.filter(function(c){ return match(c); })[shown];
    shown += STEP;
    draw();
    if (next) next.querySelector("a").focus({preventScroll: true});
  });
  draw();
})();
