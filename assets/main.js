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

// Articles: filtres per mitjà i tema, i cerca per paraula clau (sense accents).
(function () {
  var input = document.getElementById('article-search');
  if (!input) return;
  var cards = [].slice.call(document.querySelectorAll('[data-article]'));
  var groups = [].slice.call(document.querySelectorAll('[data-article-section]'));
  var topicChips = [].slice.call(document.querySelectorAll('.filter-chip[data-filter]'));
  var outletChips = [].slice.call(document.querySelectorAll('.filter-chip[data-outlet]'));
  var status = document.getElementById('filter-status');
  var empty = document.getElementById('filter-empty');
  var topic = '', outlet = '';
  function fold(s) {
    return (s || '').toLowerCase().replace(/’/g, "'").normalize('NFD').replace(/[̀-ͯ]/g, '');
  }
  function apply(updateUrl) {
    var words = fold(input.value).split(/\s+/).filter(Boolean);
    var shown = 0;
    cards.forEach(function (c) {
      var ok = (!topic || (' ' + c.dataset.topics + ' ').indexOf(' ' + topic + ' ') >= 0) &&
               (!outlet || c.dataset.outlet === outlet) &&
               words.every(function (w) { return c.dataset.search.indexOf(w) >= 0; });
      c.classList.toggle('is-hidden', !ok);
      if (ok) shown++;
    });
    groups.forEach(function (g) { g.classList.toggle('is-hidden', !g.querySelector('[data-article]:not(.is-hidden)')); });
    topicChips.forEach(function (ch) { ch.classList.toggle('is-active', ch.dataset.filter === topic); });
    outletChips.forEach(function (ch) { ch.classList.toggle('is-active', ch.dataset.outlet === outlet); });
    status.textContent = (shown === 1 ? '1 article' : shown + ' articles') + (topic || outlet || words.length ? ' amb aquests filtres' : '');
    empty.hidden = shown !== 0;
    if (updateUrl && window.history && history.replaceState) {
      var p = new URLSearchParams();
      if (outlet) p.set('mitja', outlet);
      if (topic) p.set('tema', topic);
      if (input.value.trim()) p.set('q', input.value.trim());
      var qs = p.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : ''));
    }
  }
  topicChips.forEach(function (ch) {
    ch.addEventListener('click', function () { topic = ch.dataset.filter === topic ? '' : ch.dataset.filter; apply(true); });
  });
  outletChips.forEach(function (ch) {
    ch.addEventListener('click', function () { outlet = ch.dataset.outlet === outlet ? '' : ch.dataset.outlet; apply(true); });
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
  outlet = params.get('mitja') || '';
  input.value = params.get('q') || '';
  // Adreces antigues (/articles#la-veu...) obrin la llista filtrada per mitjà.
  var h = location.hash.replace('#', '');
  if (h && document.querySelector('.filter-chip[data-outlet="' + h + '"]')) {
    outlet = h;
    setTimeout(function () { document.getElementById('filtres').scrollIntoView(); }, 50);
  }
  apply(false);
})();

// Ressenyes i entrevistes: filtre per llibre (un per secció)
(function () {
  document.querySelectorAll('[data-book-list]').forEach(function (list) {
    var scope = list.closest('section') || document;
    var cards = Array.prototype.slice.call(list.children);
    var chips = scope.querySelectorAll('.book-chip');
    function apply(book) {
      chips.forEach(function (c) { c.classList.toggle('is-active', c.dataset.bookFilter === book); });
      var shown = book ? cards.filter(function (c) { return c.dataset.book === book; })
        .sort(function (a, b) { return (b.dataset.sort || '').localeCompare(a.dataset.sort || ''); }) : cards;
      cards.forEach(function (c) { c.hidden = shown.indexOf(c) < 0; });
      shown.forEach(function (c) { list.appendChild(c); });
      var note = list.querySelector('.book-empty');
      if (!shown.length) { if (!note) { note = document.createElement('p'); note.className = 'book-empty text-neutral-500 text-center py-8'; note.textContent = list.dataset.empty || ''; list.appendChild(note); } note.hidden = false; }
      else if (note) note.hidden = true;
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { apply(c.dataset.bookFilter); }); });
  });
})();
