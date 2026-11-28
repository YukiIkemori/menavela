const selector = document.getElementById('language-select');
if (selector) selector.addEventListener('change', () => { window.location.assign(selector.value); });
// Cookie consent. Google Analytics loads only after Accept (window.avLoadGA, defined in the GA snippet in <head>).
(function () {
  var box = document.getElementById('consent');
  if (!box) return;
  var KEY = 'av-consent', saved = null;
  try { saved = localStorage.getItem(KEY); } catch (err) {}
  function clearAnalyticsCookies() {
    var host = location.hostname.split('.'), domains = [''];
    for (var i = 0; i < host.length - 1; i++) domains.push('; domain=.' + host.slice(i).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (name === '_ga' || name.indexOf('_ga_') === 0 || name === '_gid') {
        domains.forEach(function (d) { document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d; });
      }
    });
  }
  function choose(value) {
    try { localStorage.setItem(KEY, value); } catch (err) {}
    if (value === 'granted' && typeof window.avLoadGA === 'function') {
      window.avLoadGA();
      if (typeof window.gtag === 'function') window.gtag('consent', 'update', { analytics_storage: 'granted' });
    } else if (value === 'denied' && window.avGA) {
      // gtag.js is already on the page: switch it off for the rest of this page view. A consent update alone
      // still lets gtag send cookieless pings (2026-10-25 audit); the ga-disable flag stops every hit.
      if (window.avGAID) window['ga-disable-' + window.avGAID] = true;
      if (typeof window.gtag === 'function') window.gtag('consent', 'update', { analytics_storage: 'denied' });
    }
    if (value === 'denied') clearAnalyticsCookies();
    setOpen(false);
  }
  // While the banner is open, the page gets room at the bottom so the banner never covers the last links
  // (the language list on the root language gate, the footer elsewhere).
  function setOpen(open) {
    box.hidden = !open;
    document.body.style.paddingBottom = open ? (box.offsetHeight + 32) + 'px' : '';
  }
  if (saved !== 'granted' && saved !== 'denied' && !box.hasAttribute('data-defer')) setOpen(true);
  window.addEventListener('resize', function () { if (!box.hidden) setOpen(true); });
  box.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-consent]');
    if (b) choose(b.getAttribute('data-consent'));
  });
  document.querySelectorAll('[data-consent-open]').forEach(function (link) {
    link.addEventListener('click', function () {
      setOpen(true);
      var first = box.querySelector('button');
      if (first) first.focus();
    });
  });
})();
// Microsoft Clarity has a separate, versioned opt-in; never infer it from GA.
(function () {
  var settings = document.querySelector('[data-clarity-settings]');
  if (!settings) return;
  var eligible = settings.getAttribute('data-clarity-eligible') === 'true';
  var key = 'av-clarity-v1', tag = null, closing = false;
  var project = settings.getAttribute('data-clarity-project');
  if (!/^[a-z0-9]{6,20}$/.test(project)) return;
  var allow = settings.querySelector('[data-clarity-choice="granted"]');
  var decline = settings.querySelector('[data-clarity-choice="denied"]');
  function writable() {
    var probe = key + '-probe';
    try {
      localStorage.setItem(probe, '1');
      var ok = localStorage.getItem(probe) === '1';
      localStorage.removeItem(probe);
      return ok && localStorage.getItem(probe) === null;
    } catch (_) { return false; }
  }
  function fallbackBlock() {
    try { sessionStorage.setItem(key, 'denied'); } catch (_) {}
    try { document.cookie = 'av-clarity-block=1; path=/; max-age=31536000; Secure; SameSite=Lax'; } catch (_) {}
  }
  function deny() {
    // Delete stale grant before attempting to record the new state.
    try { localStorage.removeItem(key); } catch (_) {}
    try { localStorage.setItem(key, 'denied'); } catch (_) {}
    try {
      var saved = localStorage.getItem(key);
      if (saved === 'denied' || saved === null) return true;
    } catch (_) {}
    fallbackBlock();
    return false;
  }
  function markerURL() {
    var url = new URL(location.href);
    url.searchParams.set('av-no-clarity', '1');
    url.hash = '';
    return url.href;
  }
  function read() {
    try { if (/(?:^|;\s*)av-clarity-block=1(?:;|$)/.test(document.cookie)) return 'denied'; } catch (_) {}
    try { if (sessionStorage.getItem(key) === 'denied') return 'denied'; } catch (_) {}
    try {
      var saved = localStorage.getItem(key);
      return saved === 'granted' && !writable() ? null : saved;
    } catch (_) { return null; }
  }
  function buttons(value) {
    allow.setAttribute('aria-pressed', String(value === 'granted'));
    decline.setAttribute('aria-pressed', String(value === 'denied'));
  }
  function start() {
    if (!eligible || location.origin !== 'https://menavela.com' || location.search || location.hash || tag || closing || read() !== 'granted') return;
    document.body.setAttribute('data-clarity-mask', 'true');
    window.clarity = window.clarity || function () {
      (window.clarity.q = window.clarity.q || []).push(arguments);
    };
    window.clarity('consentv2', {analytics_Storage: 'granted', ad_Storage: 'denied'});
    tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.clarity.ms/tag/' + project;
    document.head.appendChild(tag);
  }
  function removeCookies() {
    ['_clck', '_clsk'].forEach(function (name) {
      var clear = name + '=; Max-Age=0; path=/; Secure';
      try {
        document.cookie = clear;
        document.cookie = clear + '; domain=menavela.com';
      } catch (_) {}
    });
  }
  function stop(persisted) {
    removeCookies();
    if (closing || (!tag && persisted)) return;
    closing = true;
    // Vendor deny starts cookieless tracking; stop() flushes a last beacon.
    // Hard navigation leaves the old page now and loads no tag from denied state.
    if (tag) tag.remove();
    if (window.clarity && window.clarity.q) window.clarity.q.length = 0;
    if (persisted) window.location.reload();
    else window.location.replace(markerURL());
  }
  // Capture the decision before page-level click handlers see the withdrawal.
  window.addEventListener('click', function (event) {
    var button = event.target.closest('[data-clarity-choice]');
    if (!button || !settings.contains(button)) return;
    if (button === decline) {
      event.stopImmediatePropagation();
      var persisted = deny();
      buttons('denied');
      stop(persisted);
      return;
    }
    if (!writable()) return;
    try {
      localStorage.setItem(key, 'granted');
      if (localStorage.getItem(key) !== 'granted') return;
    } catch (_) { return; }
    try { sessionStorage.removeItem(key); } catch (_) {}
    try { document.cookie = 'av-clarity-block=; path=/; max-age=0; Secure; SameSite=Lax'; } catch (_) {}
    if (new URLSearchParams(location.search).has('av-no-clarity')) {
      var url = new URL(location.href);
      url.searchParams.delete('av-no-clarity');
      window.location.replace(url.href);
      return;
    }
    buttons(read());
    start();
  }, true);
  window.addEventListener('storage', function (event) {
    if (event.key !== key && event.key !== null) return;
    var value = read();
    buttons(value);
    if (value !== 'granted' && tag) stop(value === 'denied' || deny());
  });
  window.addEventListener('pageshow', function (event) {
    if (event.persisted && read() !== 'granted' && tag) stop(deny());
  });
  if (new URLSearchParams(location.search).has('av-no-clarity')) {
    deny();
    buttons('denied');
  } else {
    buttons(read());
    start();
  }
})();
// Site search (Pagefind). The index under /pagefind/ is built after generate.py; it loads on first open only.
// Results whose title names the query come first: Pagefind's own score favours long pages that repeat a name.
(function () {
  var toggle = document.querySelector('.search-toggle'), panel = document.getElementById('site-search');
  if (!toggle || !panel) return;
  var input = panel.querySelector('.search-input'), list = panel.querySelector('.search-results'), more = panel.querySelector('.search-more');
  var pagefind = null, ready = false, tries = 0, ranked = [], shown = 0, seq = 0, timer = null, PAGE = 8, FIRST = 16, total = [], read = 0, curWords = [], titles = null;
  more.textContent = panel.getAttribute('data-more');
  // Query, marks and titles all pass through norm(): accents drop, but letters such as ø, ł, æ and non-Latin scripts stay.
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[-‐–]/g, ' ').replace(/[^\p{L}\p{N} ]/gu, ' ').replace(/\s+/g, ' ').trim(); }
  function load() {
    // A failed load is forgotten so the next search (or the retry button) tries again; browsers cache a failed
    // import() per URL, so each retry asks for a fresh one.
    if (!pagefind) pagefind = import('/pagefind/pagefind.js' + (tries ? '?retry=' + tries : '')).catch(function (err) { pagefind = null; tries++; throw err; });
    return pagefind;
  }
  function failed(q) {
    list.innerHTML = ''; more.hidden = true;
    var li = document.createElement('li'), b = document.createElement('button');
    li.className = 'search-error'; li.setAttribute('role', 'alert');
    li.appendChild(document.createTextNode(panel.getAttribute('data-error') + ' '));
    b.type = 'button'; b.className = 'search-retry'; b.textContent = panel.getAttribute('data-retry');
    b.addEventListener('click', function () { run(q); });
    li.appendChild(b); list.appendChild(li);
  }
  function item(d) {
    var li = document.createElement('li'), a = document.createElement('a'), p = document.createElement('p');
    a.href = d.url; a.textContent = d.meta.title; if (d.excerpt) p.innerHTML = d.excerpt; else p.textContent = d.desc || '';
    li.appendChild(a); li.appendChild(p);
    return li;
  }
  // A hit is real when one of its <mark>s, or its title, matches ANY query word: Pagefind's prefix fallback for an
  // unknown word ("xqzz" matches "x") is dropped, but "Bali hotels" keeps the Bali page that marks only "Bali"
  // (2026-11-02 audit A019; it used to test only the longest word).
  function real(d) {
    var t = norm(d.meta.title || '');
    return (d.excerpt.match(/<mark>[^<]*<\/mark>/g) || []).some(function (m) {
      var w = norm(m.replace(/<\/?mark>/g, ''));
      return curWords.some(function (key) { return w.indexOf(key.slice(0, 4)) === 0 || (w.length >= 4 && key.indexOf(w) === 0); });
    }) || curWords.some(function (key) { return key.length > 2 && t.indexOf(key) > -1; });
  }
  // Title index (/search/<lang>.json, written by generate.py): pages whose own title holds every query word are
  // listed first. Pagefind ranks a page that is about Bangkok below pages that mention it often, and only its
  // first 16 fragments are read, so "Bangkok" or "festival calendar" never reached the city guide or the calendar
  // (2026-11-02 audit A020). Loaded once with the index; a failed load just leaves Pagefind's order.
  function loadTitles() {
    if (!titles) titles = fetch('/search/' + panel.getAttribute('data-lang') + '.json').then(function (r) { return r.ok ? r.json() : []; })
      .then(function (rows) { return rows.map(function (x) { return { url: x[1], meta: { title: x[0] }, excerpt: '', desc: x[2] || '', n: norm(x[0] + (x[3] ? ' ' + x[3] : '')) }; }); })
      .catch(function () { titles = null; return []; });
    return titles;
  }
  function titleHits(rows, nq, words) {
    return rows.filter(function (d) { return words.every(function (w) { return d.n.indexOf(w) > -1; }); })
      .map(function (d) { return { url: d.url, meta: d.meta, excerpt: '', desc: d.desc, tier: d.n.indexOf(nq) === 0 ? 3 : d.n.indexOf(nq) > -1 ? 2 : 1, len: d.n.length }; })
      .sort(function (a, b) { return b.tier - a.tier || a.len - b.len; }).slice(0, PAGE);
  }
  function render() {
    var next = ranked.slice(shown, shown + PAGE);
    next.forEach(function (d) { list.appendChild(item(d)); });
    shown += next.length;
    more.hidden = shown >= ranked.length && read >= total.length;
  }
  // "More": show ranked results not yet listed; once those run out, read the next fragments in Pagefind's order.
  function showMore() {
    if (shown < ranked.length || read >= total.length) { render(); return; }
    var mine = seq, batch = total.slice(read, read + PAGE);
    read += batch.length;
    Promise.all(batch.map(function (x) { return x.data(); })).then(function (data) {
      if (mine !== seq) return;
      var seen = {};
      ranked.forEach(function (d) { seen[d.url] = 1; });
      ranked = ranked.concat(data.filter(function (d) { return real(d) && !seen[d.url]; }));
      render();
    });
  }
  function run(q, fallback) {
    var mine = ++seq;
    if (!q) { list.innerHTML = ''; more.hidden = true; return; }
    // The index loads on the first search (1-3 s): say so instead of showing nothing.
    if (!ready) {
      list.innerHTML = ''; more.hidden = true;
      var wait = document.createElement('li'); wait.className = 'search-loading'; wait.setAttribute('role', 'status');
      wait.textContent = panel.getAttribute('data-loading'); list.appendChild(wait);
    }
    var tq = loadTitles(), found = [];
    load().then(function (pf) { ready = true; return pf.search(q); }).then(function (r) {
      // Fragments are fetched one by one, so only the first 16 (two pages of results) are read; each "more" click
      // reads the next ones. 40 at once cost about 37 requests and 330 KB per query (2026-10-25 audit).
      total = r.results;
      return Promise.all([tq].concat(r.results.slice(0, FIRST).map(function (x) { return x.data().then(function (d) { d.score = x.score; return d; }); })));
    }).then(function (data) {
      if (mine !== seq) return;
      var nq = norm(q), words = nq.split(' ').filter(function (w) { return w.length > 1; });
      if (!words.length) words = [nq];
      found = nq ? titleHits(data.shift() || [], nq, words) : (data.shift(), []);
      // Pagefind falls back to shorter prefixes when a word is unknown ("xqzz" matches "x"): keep real matches only.
      curWords = words;
      var seen = {};
      found.forEach(function (d) { seen[d.url] = 1; });
      data = data.filter(function (d) { return real(d) && !seen[d.url]; });
      data.forEach(function (d) {
        var t = norm(d.meta.title || '');
        d.tier = t.indexOf(nq) === 0 ? 2 : t.indexOf(nq) > -1 ? 1 : 0;
      });
      ranked = found.concat(data.sort(function (a, b) { return b.tier - a.tier || b.score - a.score; }));
      read = Math.min(FIRST, total.length);
      list.innerHTML = ''; shown = 0;
      if (!ranked.length && fallback && fallback !== q) { input.value = fallback; run(fallback); return; }
      if (!ranked.length) {
        var li = document.createElement('li'); li.className = 'search-none';
        li.textContent = panel.getAttribute('data-none') + ' “' + q + '”';
        list.appendChild(li); more.hidden = true; return;
      }
      render();
    }).catch(function () { if (mine === seq) failed(q); });
  }
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { run(input.value.trim()); }, 250); });
  more.addEventListener('click', showMore);
  function setOpen(open) {
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) { load(); loadTitles(); input.focus(); } else { toggle.focus(); }
  }
  toggle.addEventListener('click', function () { setOpen(panel.hidden); });
  document.querySelectorAll('[data-search-open]').forEach(function (b) { b.addEventListener('click', function () { setOpen(true); }); });
  // 404 page: open the search with the missing URL's last segment ("/en/japan/osaka-castle/" -> "osaka castle").
  if (document.querySelector('[data-not-found]')) {
    // A segment that names a country (/en/japan/old-slug/) -> that country's guide list, shown first.
    var nf = document.querySelector('[data-not-found]'), segs = location.pathname.split('/').filter(Boolean);
    for (var si = 0; si < segs.length; si++) {
      var hit = nf.querySelector('.not-found-countries a[href$="/' + segs[si].replace(/[^a-z-]/g, '') + '/"]');
      if (hit && segs[si].length > 2) {
        var pc = document.createElement('p'); pc.className = 'not-found-country';
        var ac = document.createElement('a'); ac.className = 'primary-link'; ac.href = hit.getAttribute('href'); ac.textContent = hit.textContent + ' →';
        pc.appendChild(ac); var intro = nf.querySelector('.intro'); intro.parentNode.insertBefore(pc, intro.nextSibling); break;
      }
    }
    var guess = decodeURIComponent(location.pathname).split('/').filter(Boolean).pop() || '';
    guess = guess.replace(/\.html?$/, '').replace(/[-_+]+/g, ' ').trim();
    // No hit for the whole slug ("osaka castle" in German) -> its first real word, usually the place ("osaka").
    var word = guess.split(' ').filter(function (w) { return w.length > 3; })[0] || '';
    if (guess.length > 2 && !/^[a-z]{2}$/.test(guess)) { input.value = guess; setOpen(true); run(guess, word.length > 3 ? word : null); }
  }
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !panel.hidden) setOpen(false); });
  // A click outside the panel closes it, without moving the focus back to the search button.
  document.addEventListener('click', function (ev) {
    if (panel.hidden || panel.contains(ev.target) || toggle.contains(ev.target) || ev.target.closest('[data-search-open]')) return;
    panel.hidden = true; toggle.setAttribute('aria-expanded', 'false');
  });
})();
// The operator's address is written as "name [at] domain" in the HTML (spam harvesters); make it a link here.
document.querySelectorAll('.mail-link[data-u]').forEach(function (a) {
  var m = a.getAttribute('data-u') + '@' + a.getAttribute('data-d');
  a.href = 'mailto:' + m; a.textContent = m;
});

// Contact form (/<lang>/contact/), sent through FormSubmit's AJAX endpoint. data-to is FormSubmit's alias for the
// recipient, so the address never appears in the page; the mail uses the Japanese labels in data-labels.
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var f = form.elements, status = form.querySelector('.contact-status'), button = form.querySelector('button[type=submit]');
  var labels = JSON.parse(form.getAttribute('data-labels')), lang = form.getAttribute('data-lang');
  form.hidden = false;
  var opened = Date.now();
  function pick(topic) { if (labels[topic]) f.topic.value = topic; }
  pick(new URLSearchParams(location.search).get('topic'));
  document.querySelectorAll('[data-topic]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      pick(link.getAttribute('data-topic'));
      form.scrollIntoView({ behavior: 'smooth', block: 'start' });
      f.name.focus({ preventScroll: true });
    });
  });
  // Arriving from a guide (footer link): prefill the page the reader was on.
  try {
    var ref = new URL(document.referrer);
    if (ref.host === location.host && ref.pathname.indexOf('/contact/') < 0) f.page.value = ref.origin + ref.pathname;
  } catch (err) {}
  function show(text, cls) { status.textContent = text; status.className = 'contact-status' + (cls ? ' ' + cls : ''); }
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    // Bots fill the hidden field or send within seconds of loading the page.
    if (f._honey.value || Date.now() - opened < 3000) return;
    var topic = labels[f.topic.value] || f.topic.value;
    button.disabled = true;
    show(form.getAttribute('data-sending'));
    fetch('https://formsubmit.co/ajax/' + form.getAttribute('data-to'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        _subject: '[MenaVela] ' + topic + ' (' + lang + ')', _template: 'table', _honey: '',
        'カテゴリ': topic, 'お名前': f.name.value, '会社・団体': f.company.value, email: f.email.value,
        '該当ページ': f.page.value, '内容': f.message.value, '言語': lang, '送信元': location.origin + location.pathname
      })
    }).then(function (r) {
      return r.json().then(function (d) { if (!r.ok || String(d.success) !== 'true') throw new Error(d.message || r.status); });
    }).then(function () {
      form.reset();
      show(form.getAttribute('data-ok'), 'ok');
    }, function () {
      show(form.getAttribute('data-fail'), 'error');
    }).then(function () { button.disabled = false; });
  });
})();
// Asia festival calendar: month and country filters (every row stays visible without the script).
(function () {
  var form = document.querySelector('[data-cal-filter]');
  if (!form) return;
  var none = document.querySelector('.cal-none');
  form.hidden = false;
  function apply() {
    var m = form.month.value, c = form.country.value, total = 0;
    document.querySelectorAll('.cal-month').forEach(function (sec) {
      var shown = 0;
      sec.querySelectorAll('tbody tr').forEach(function (tr) {
        var ok = (!m || (' ' + tr.getAttribute('data-months') + ' ').indexOf(' ' + m + ' ') >= 0) && (!c || tr.getAttribute('data-country') === c);
        tr.hidden = !ok;
        if (ok) shown++;
      });
      sec.hidden = !shown;
      total += shown;
    });
    none.hidden = total > 0;
  }
  form.addEventListener('change', apply);
  form.addEventListener('submit', function (ev) { ev.preventDefault(); });
})();

// Trip-length filter on the itinerary theme page (generate.py itinerary_filter); without the script every card stays visible.
(function () {
  var form = document.querySelector('[data-days-filter]');
  if (!form) return;
  var none = form.nextElementSibling;
  document.querySelectorAll('.region-block .section-count').forEach(function (count) {
    count.setAttribute('data-total', count.textContent);
  });
  form.hidden = false;
  function fits(n, v) { return !v || (v === 'short' ? n <= 7 : v === 'mid' ? n >= 8 && n <= 14 : n >= 15); }
  form.addEventListener('change', function () {
    var v = form.days.value, total = 0;
    document.querySelectorAll('.guide-card[data-days]').forEach(function (a) {
      var ok = fits(parseInt(a.getAttribute('data-days'), 10), v);
      a.hidden = !ok;
      if (ok) total++;
    });
    document.querySelectorAll('.region-block').forEach(function (sec) {
      var shown = sec.querySelectorAll('.guide-card[data-days]:not([hidden])').length;
      sec.hidden = !shown;
      var count = sec.querySelector('.section-count');
      if (count) count.textContent = v ? String(shown).padStart(2, '0') : count.getAttribute('data-total');
    });
    none.hidden = total > 0;
  });
  form.addEventListener('submit', function (ev) { ev.preventDefault(); });
})();
// Header menu: one list open at a time; a click outside or Escape closes it.
(function () {
  var menus = document.querySelectorAll('.nav-menu');
  if (!menus.length) return;
  menus.forEach(function (m) {
    m.addEventListener('toggle', function () { if (m.open) menus.forEach(function (o) { if (o !== m) o.open = false; }); });
  });
  document.addEventListener('click', function (ev) {
    menus.forEach(function (m) { if (m.open && !m.contains(ev.target)) m.open = false; });
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    menus.forEach(function (m) { if (m.open) { m.open = false; m.querySelector('summary').focus(); } });
  });
})();
// Sources and photo credits (details.refs at the end of a guide): a #sources, #photo-credits or #credit-… link opens the list and
// scrolls to it; printing opens them all. Without the script the lists still open and close by hand.
(function () {
  var refs = document.querySelectorAll('details.refs');
  if (!refs.length) return;
  function reveal(id) {
    var target = id && document.getElementById(id);
    if (!target) return;
    var box = target.closest('details.refs') || target.querySelector('details.refs');
    if (!box) return;
    box.open = true;
    target.scrollIntoView();
  }
  function fromHash() { try { reveal(decodeURIComponent(location.hash.slice(1))); } catch (err) {} }
  fromHash();
  window.addEventListener('hashchange', fromHash);
  document.querySelectorAll('.toc a[href="#sources"]').forEach(function (a) {
    a.addEventListener('click', function () { if (location.hash === '#sources') reveal('sources'); });
  });
  window.addEventListener('beforeprint', function () { refs.forEach(function (d) { d.open = true; }); });
})();
// Itinerary hotel buttons (rules section 9): a stop's nights travel as data-stay-nights. On click, add
// checkin = today + 30 days and checkout = checkin + nights to the Stay22 link; first-party, no request is made
// here. Without JavaScript the link opens without dates and the reader picks them on Stay22.
(function () {
  function iso(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-stay-nights]') : null;
    if (!a) return;
    var nights = parseInt(a.getAttribute('data-stay-nights'), 10);
    if (!(nights > 0)) return;
    try {
      var url = new URL(a.href);
      if (url.searchParams.has('checkin')) return;
      var start = new Date(); start.setDate(start.getDate() + 30);
      var end = new Date(start.getTime()); end.setDate(end.getDate() + nights);
      url.searchParams.set('checkin', iso(start));
      url.searchParams.set('checkout', iso(end));
      a.href = url.toString();
    } catch (err) {}
  }, true);
})();
// Dated notices (site/alerts.json showFrom/showUntil): show each one only inside its window, by the reader's date,
// so a notice prepared in advance appears on its day without a rebuild.
(function () {
  var notes = document.querySelectorAll('.service-alert[data-show-from], .service-alert[data-show-until]');
  if (!notes.length) return;
  var d = new Date(), pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var today = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  Array.prototype.forEach.call(notes, function (n) {
    var from = n.getAttribute('data-show-from') || '', until = n.getAttribute('data-show-until') || '';
    n.hidden = (from && today < from) || (until && today > until) ? true : false;
  });
})();
// Contents list (a <details>): folded on narrow screens, always open in the side column on wide ones. The floating
// "↑ Contents" link shows only while the reader scrolls back up, past the list and above the footer, so it does not
// sit on the text being read (design review, November 2026).
(function () {
  var toc = document.getElementById('contents'), link = document.querySelector('.to-contents');
  if (!toc) return;
  var narrow = window.matchMedia('(max-width: 900px)');
  function fit() { toc.open = !narrow.matches; }
  fit();
  if (narrow.addEventListener) narrow.addEventListener('change', fit);
  toc.addEventListener('toggle', function () { if (!narrow.matches && !toc.open) toc.open = true; });
  window.addEventListener('beforeprint', function () { toc.open = true; });
  if (!link) return;
  link.addEventListener('click', function () { toc.open = true; });
  var root = document.documentElement, footer = document.querySelector('footer'), ticking = false, last = window.pageYOffset, shown = false;
  function update() {
    ticking = false;
    var y = window.pageYOffset, past = toc.getBoundingClientRect().bottom < -400;
    var atEnd = footer && footer.getBoundingClientRect().top < window.innerHeight;
    if (!past || atEnd || y > last + 4) shown = false;
    else if (y < last - 4) shown = true;
    last = y;
    root.classList.toggle('show-to-contents', shown);
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
})();
// Phone header: one button opens the destination and theme menus (they stay visible without this script).
(function () {
  var header = document.querySelector('.site-header'), btn = document.querySelector('.nav-toggle');
  if (!header || !btn) return;
  btn.hidden = false;
  header.classList.add('has-nav-toggle');
  btn.addEventListener('click', function () {
    var open = header.classList.toggle('nav-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();
