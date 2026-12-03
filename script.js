// Play the scenario diagram once, when it is first on screen.
(function () {
  var flow = document.querySelector('.flow svg');
  if (!flow) return;
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !('IntersectionObserver' in window)) { flow.classList.add('run'); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { flow.classList.add('run'); io.disconnect(); }
    });
  }, { threshold: 0.4 });
  io.observe(flow);
})();
