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
  // L'etiqueta de secció de cada article filtra la llista per eixe mitjà.
  document.querySelectorAll('[data-outlet-link]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault(); outlet = a.dataset.outletLink; apply(true);
      document.getElementById('filtres').scrollIntoView({ behavior: 'smooth' });
    });
  });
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
        .sort(function (a, b) { return list.hasAttribute('data-keep-order') ? 0 : (b.dataset.sort || '').localeCompare(a.dataset.sort || ''); }) : cards;
      cards.forEach(function (c) { c.hidden = shown.indexOf(c) < 0; });
      shown.forEach(function (c) { list.appendChild(c); });
      var note = list.querySelector('.book-empty');
      if (!shown.length) { if (!note) { note = document.createElement('p'); note.className = 'book-empty text-neutral-500 text-center py-8'; note.textContent = list.dataset.empty || ''; list.appendChild(note); } note.hidden = false; }
      else if (note) note.hidden = true;
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { apply(c.dataset.bookFilter); }); });
  });
})();

// Galeries de fotos (Actes): visor amb fletxes sense eixir de la pàgina.
(function () {
  var box, img, vid, cap, list = [], idx = 0;
  function build() {
    box = document.createElement('div');
    box.className = 'lightbox'; box.hidden = true;
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true');
    box.innerHTML = '<button type="button" class="lb-close" aria-label="Tanca">&times;</button>' +
      '<button type="button" class="lb-prev" aria-label="Foto anterior">&#8249;</button>' +
      '<figure><img alt=""><video controls playsinline hidden></video><figcaption></figcaption></figure>' +
      '<button type="button" class="lb-next" aria-label="Foto següent">&#8250;</button>';
    document.body.appendChild(box);
    img = box.querySelector('img'); vid = box.querySelector('video'); cap = box.querySelector('figcaption');
    box.querySelector('.lb-close').addEventListener('click', close);
    box.querySelector('.lb-prev').addEventListener('click', function (ev) { ev.stopPropagation(); show(idx - 1); });
    box.querySelector('.lb-next').addEventListener('click', function (ev) { ev.stopPropagation(); show(idx + 1); });
    box.addEventListener('click', function (ev) { if (ev.target === box) close(); });
    var x0 = null;
    box.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (ev) {
      if (x0 === null) return; var dx = ev.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) show(idx + (dx < 0 ? 1 : -1));
    });
    document.addEventListener('keydown', function (ev) {
      if (box.hidden) return;
      if (ev.key === 'Escape') close();
      else if (ev.key === 'ArrowLeft') show(idx - 1);
      else if (ev.key === 'ArrowRight') show(idx + 1);
    });
  }
  function show(i) {
    idx = (i + list.length) % list.length;
    var it = list[idx];
    vid.pause();
    if (it.video) { img.hidden = true; img.src = ''; vid.hidden = false; vid.src = it.href; vid.play().catch(function () {}); }
    else { vid.hidden = true; vid.removeAttribute('src'); img.hidden = false; img.src = it.href; img.alt = it.alt; }
    cap.textContent = (idx + 1) + ' / ' + list.length;
    var multi = list.length > 1;
    box.querySelector('.lb-prev').hidden = !multi; box.querySelector('.lb-next').hidden = !multi;
  }
  function open(links, i) {
    if (!box) build();
    list = links.map(function (a) { var im = a.querySelector('img'); return { href: a.getAttribute('href'), alt: im ? im.alt : '', video: a.hasAttribute('data-video') }; });
    box.hidden = false; document.body.style.overflow = 'hidden'; show(i);
  }
  function close() { box.hidden = true; document.body.style.overflow = ''; img.src = ''; vid.pause(); vid.removeAttribute('src'); }
  [].forEach.call(document.querySelectorAll('.entry-gallery'), function (g) {
    var links = [].slice.call(g.querySelectorAll('a'));
    links.forEach(function (a, i) {
      a.addEventListener('click', function (ev) { ev.preventDefault(); open(links, i); });
    });
    var card = g.closest('article');
    var ph = card && card.querySelector('.entry-photo');
    if (ph && !/^https?:/.test(ph.getAttribute('href') || '')) {
      ph.addEventListener('click', function (ev) {
        ev.preventDefault();
        var src = ph.querySelector('img').getAttribute('src');
        var k = links.findIndex(function (a) { return a.getAttribute('href') === src; });
        open(links, k < 0 ? 0 : k);
      });
    }
  });
})();
