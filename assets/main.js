// vicentflor.com: menú mòbil, capçalera en fer scroll i animacions d'aparició.
(function () {
  var nav = document.getElementById('site-nav');
  var swapEls = nav ? [nav].concat([].slice.call(nav.querySelectorAll('[data-scrolled]'))) : [];
  var scrolled = null;
  function setState(on) {
    if (on === scrolled) return;
    scrolled = on;
    swapEls.forEach(function (el) {
      var from = (on ? el.dataset.top : el.dataset.scrolled).split(' ');
      var to = (on ? el.dataset.scrolled : el.dataset.top).split(' ');
      from.forEach(function (c) { if (c) el.classList.remove(c); });
      to.forEach(function (c) { if (c) el.classList.add(c); });
    });
  }
  function onScroll() { setState(window.scrollY > 20); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  var btn = document.getElementById('menu-toggle');
  var menu = document.getElementById('mobile-menu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var open = menu.hidden;
      menu.hidden = !open;
      btn.setAttribute('aria-expanded', String(open));
      btn.querySelector('[data-icon="open"]').hidden = open;
      btn.querySelector('[data-icon="close"]').hidden = !open;
    });
  }

  var items = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -40px 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('is-visible'); });
  }
})();
