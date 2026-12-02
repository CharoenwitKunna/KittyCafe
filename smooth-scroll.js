(function () {
  if (typeof window.Lenis !== 'function') return;

  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var lenis;

  function updateScrolling() {
    if (lenis) lenis.destroy();

    lenis = new window.Lenis({
      autoRaf: true,
      anchors: !motion.matches,
      lerp: motion.matches ? 0.35 : 0.12
    });
  }

  updateScrolling();
  motion.addEventListener('change', updateScrolling);
})();
