/* Mobile menu and ?lang=fr / ?lang=en shortcuts. */
(function () {
  var q = new URLSearchParams(location.search).get("lang");
  var onFr = /\/fr\/?$/.test(location.pathname);
  if (q === "fr" && !onFr) { location.replace(location.pathname.replace(/\/?$/, "/") + "fr/" + location.hash); return; }
  if (q === "en" && onFr) { location.replace(location.pathname.replace(/fr\/?$/, "") + location.hash); return; }

  var btn = document.querySelector(".menu"), nav = document.getElementById("nav");
  if (!btn || !nav) return;
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open);
  });
  nav.addEventListener("click", function (e) {
    if (e.target.closest("a")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
  });
})();
