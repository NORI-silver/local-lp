// 47都道府県の表を、見出しを押して並べかえる。押すたびに多い順と少ない順が入れかわる。
(function(){
  var t = document.getElementById("kt"), b = t && t.tBodies[0], base = b && [].slice.call(b.rows);
  if (!b) return;
  [].forEach.call(t.tHead.rows[0].cells, function(h, i){
    var k = document.createElement("button");
    k.type = "button"; k.textContent = h.textContent; h.textContent = ""; h.append(k);
    k.addEventListener("click", function(){
      var up = h.getAttribute("aria-sort") === "descending";
      [].forEach.call(t.tHead.rows[0].cells, function(c){ c.removeAttribute("aria-sort"); });
      h.setAttribute("aria-sort", up ? "ascending" : "descending");
      var v = function(r){ return i ? +r.cells[i].dataset.n : -base.indexOf(r); };
      base.slice().sort(function(x, y){ return up ? v(x) - v(y) : v(y) - v(x); }).forEach(function(r){ b.append(r); });
    });
  });
})();
