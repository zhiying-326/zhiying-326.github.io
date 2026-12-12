/* 介绍页交互：复制按钮 + 导航高亮。无依赖、无网络请求。 */
(function () {
  "use strict";

  // ── 复制代码块 ──────────────────────────────────────────
  function textOf(el) {
    // 复制时去掉提示符（❯）等标记元素，保留原始换行
    var clone = el.cloneNode(true);
    clone.querySelectorAll("[data-nocopy]").forEach(function (n) {
      n.remove();
    });
    return clone.textContent.replace(/[ \t]+$/gm, "").replace(/\n{3,}/g, "\n\n").trim();
  }

  function legacyCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (e) {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  function flash(btn, ok) {
    var label = btn.textContent;
    btn.textContent = ok ? "已复制" : "复制失败";
    btn.classList.toggle("done", ok);
    window.setTimeout(function () {
      btn.textContent = label;
      btn.classList.remove("done");
    }, 1600);
  }

  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = document.querySelector(btn.getAttribute("data-copy"));
      if (!target) return;
      var text = textOf(target);
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(
          function () { flash(btn, true); },
          function () { flash(btn, legacyCopy(text)); }
        );
      } else {
        flash(btn, legacyCopy(text));
      }
    });
  });

  // ── 导航高亮当前小节 ────────────────────────────────────
  var links = Array.prototype.slice.call(document.querySelectorAll(".nav-links a[href^='#']"));
  if (!links.length || !("IntersectionObserver" in window)) return;

  var byId = {};
  links.forEach(function (a) {
    byId[a.getAttribute("href").slice(1)] = a;
  });

  var observer = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (a) { a.classList.remove("active"); });
        var link = byId[entry.target.id];
        if (link) link.classList.add("active");
      });
    },
    { rootMargin: "-35% 0px -55% 0px", threshold: 0 }
  );

  Object.keys(byId).forEach(function (id) {
    var section = document.getElementById(id);
    if (section) observer.observe(section);
  });
})();
