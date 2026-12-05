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

// Articles: filtre per tema i cerca per paraula clau (sense accents).
(function () {
  var input = document.getElementById('article-search');
  if (!input) return;
  var cards = [].slice.call(document.querySelectorAll('[data-article]'));
  var sections = [].slice.call(document.querySelectorAll('[data-article-section]'));
  var chips = [].slice.call(document.querySelectorAll('.filter-chip'));
  var status = document.getElementById('filter-status');
  var empty = document.getElementById('filter-empty');
  var subnav = document.querySelectorAll('nav[aria-label="Subseccions"] a');
  var topic = '';
  function fold(s) {
    return (s || '').toLowerCase().replace(/’/g, "'").normalize('NFD').replace(/[̀-ͯ]/g, '');
  }
  function apply(updateUrl) {
    var words = fold(input.value).split(/\s+/).filter(Boolean);
    var shown = 0;
    cards.forEach(function (c) {
      var okTopic = !topic || (' ' + c.dataset.topics + ' ').indexOf(' ' + topic + ' ') >= 0;
      var hay = c.dataset.search;
      var okText = words.every(function (w) { return hay.indexOf(w) >= 0; });
      var ok = okTopic && okText;
      c.classList.toggle('is-hidden', !ok);
      if (ok) { shown++; c.classList.add('is-visible'); }
    });
    sections.forEach(function (s) {
      var any = s.querySelector('[data-article]:not(.is-hidden)');
      var hasCards = s.querySelector('[data-article]');
      s.classList.toggle('is-hidden', !!hasCards && !any);
      for (var i = 0; i < subnav.length; i++) {
        if (subnav[i].getAttribute('href') === '#' + s.id) subnav[i].hidden = !!hasCards && !any;
      }
    });
    chips.forEach(function (ch) { ch.classList.toggle('is-active', ch.dataset.filter === topic); });
    var filtering = topic || words.length;
    status.textContent = filtering ? (shown === 1 ? '1 article' : shown + ' articles') : '';
    empty.hidden = shown !== 0;
    if (updateUrl && window.history && history.replaceState) {
      var p = new URLSearchParams();
      if (topic) p.set('tema', topic);
      if (input.value.trim()) p.set('q', input.value.trim());
      var qs = p.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
    }
  }
  chips.forEach(function (ch) {
    ch.addEventListener('click', function () { topic = ch.dataset.filter === topic ? '' : ch.dataset.filter; apply(true); });
  });
  document.addEventListener('click', function (ev) {
    var t = ev.target.closest && ev.target.closest('.topic-chip');
    if (!t) return;
    topic = t.dataset.topic; apply(true);
    document.getElementById('filtres').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  var timer;
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { apply(true); }, 120); });
  var params = new URLSearchParams(location.search);
  topic = params.get('tema') || '';
  input.value = params.get('q') || '';
  apply(false);
})();
