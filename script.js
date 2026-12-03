// Run the automation diagram once when it scrolls into view.
(function () {
  var svg = document.querySelector('.flow svg');
  if (!svg) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) {
    svg.classList.add('run');
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    if (entries[0].isIntersecting) { svg.classList.add('run'); io.disconnect(); }
  }, { threshold: 0.5 });
  io.observe(svg);
})();
