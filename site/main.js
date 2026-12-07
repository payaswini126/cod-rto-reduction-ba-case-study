(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(pointer: fine)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---- mobile menu ---- */
  var btn = $('.menu-btn'), links = $('.links');
  if (btn && links) {
    btn.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    links.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { links.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  }

  /* ---- frosted nav shrinks on scroll + active section + approach progress ---- */
  var topbar = $('.topbar'), navLinks = $$('.links a'), secs = navLinks.map(function (a) { return document.querySelector(a.getAttribute('href')); });
  var flow = $('.sticky-wrap'), prog = $('.route-progress');
  var onNav = function () {
    var y = window.scrollY;
    if (topbar) topbar.classList.toggle('scrolled', y > 40);
    var cur = -1;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top < 160) cur = i; });
    navLinks.forEach(function (a, i) { a.classList.toggle('active', i === cur); });
    if (flow && prog) {
      var r = flow.getBoundingClientRect(), p = Math.min(1, Math.max(0, (innerHeight * 0.6 - r.top) / r.height));
      prog.style.setProperty('--prog', p.toFixed(3));
    }
  };
  window.addEventListener('scroll', onNav, { passive: true }); onNav();

  /* ---- Lenis smooth scroll (CDN, optional) ---- */
  var lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new window.Lenis({ duration: 1.15, easing: function (t) { return 1 - Math.pow(1 - t, 4); } });
    (function raf(t) { lenis.raf(t); requestAnimationFrame(raf); })(0);
    $$('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var id = a.getAttribute('href');
        var el = id.length > 1 && document.querySelector(id);
        if (el) { e.preventDefault(); lenis.scrollTo(el, { offset: -90 }); history.replaceState(null, '', id); }
      });
    });
  }

  /* ---- scroll reveal with stagger ---- */
  var reveals = $$('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('in'); });
  } else {
    // clip-path hidden elements report no intersection, so .wipe items are watched via their parent
    var watch = new Map();
    var io = new IntersectionObserver(function (entries) {
      var i = 0;
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        (watch.get(en.target) || []).forEach(function (el) {
          if (el.classList.contains('in')) return;
          el.style.transitionDelay = (i++ * 70) + 'ms';
          el.classList.add('in');
          setTimeout(function () { el.style.transitionDelay = ''; }, 1400);
        });
        io.unobserve(en.target);
      });
    }, { threshold: 0, rootMargin: '0px 0px -60px 0px' });
    reveals.forEach(function (el) {
      var t = (el.classList.contains('wipe') || el.tagName === 'FIGURE') ? el.parentNode : el;
      if (!watch.has(t)) { watch.set(t, []); io.observe(t); }
      watch.get(t).push(el);
    });
  }
  requestAnimationFrame(function () { var h = $('.hero'); if (h) h.classList.add('ready'); $$('.load').forEach(function (el) { el.classList.add('in'); }); });

  /* ---- count-up KPIs ---- */
  function fmt(v, dec) { return dec > 0 ? v.toFixed(dec) : Math.round(v).toLocaleString('en-US'); }
  var counters = $$('[data-count]');
  if (!reduce && 'IntersectionObserver' in window) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, end = parseFloat(el.dataset.count), dec = +el.dataset.dec || 0, t0 = null, dur = 1600;
        cio.unobserve(el);
        el.textContent = fmt(0, dec);
        (function step(t) {
          if (!t0) t0 = t;
          var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
          el.textContent = fmt(end * e, dec);
          if (p < 1) requestAnimationFrame(step); else el.textContent = fmt(end, dec);
        })(performance.now());
      });
    }, { threshold: 0.5 });
    counters.forEach(function (el) { cio.observe(el); });
  }

  /* ---- tilt on hover (fine pointers only) ---- */
  if (fine && !reduce) {
    $$('.tilt').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        el.style.setProperty('--ry', (x * 8).toFixed(2) + 'deg');
        el.style.setProperty('--rx', (-y * 8).toFixed(2) + 'deg');
      });
      el.addEventListener('pointerleave', function () { el.style.setProperty('--ry', '0deg'); el.style.setProperty('--rx', '0deg'); });
    });
    /* magnetic buttons */
    $$('.magnetic').forEach(function (b) {
      b.addEventListener('pointermove', function (e) {
        var r = b.getBoundingClientRect();
        b.style.transform = 'translate(' + ((e.clientX - r.left - r.width / 2) * 0.18) + 'px,' + ((e.clientY - r.top - r.height / 2) * 0.25) + 'px)';
      });
      b.addEventListener('pointerleave', function () { b.style.transform = ''; });
    });
  }

  /* ---- sliding pill toggles ---- */
  function placeInd(tg) {
    var on = $('[aria-selected="true"],[aria-pressed="true"]', tg), ind = $('.toggle-ind', tg);
    if (!on || !ind) return;
    ind.style.left = on.offsetLeft + 'px';
    ind.style.width = on.offsetWidth + 'px';
  }
  $$('.toggle').forEach(function (tg) {
    placeInd(tg);
    window.addEventListener('resize', function () { placeInd(tg); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { placeInd(tg); });
  });
  // findings: numbers / charts
  var tabs = $$('#findings [role="tab"]');
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      var swap = function () { tabs.forEach(function (o) {
        var sel = o === t;
        o.setAttribute('aria-selected', sel ? 'true' : 'false');
        $('#' + o.getAttribute('aria-controls')).hidden = !sel;
      }); };
      if (document.startViewTransition && !reduce) document.startViewTransition(swap); else swap();
      placeInd(t.parentNode);
    });
  });
  // levers: metric switch
  var levers = $('.levers');
  if (levers) {
    var mbtn = $$('[data-metric]', levers);
    var setM = function (m) {
      levers.dataset.m = m;
      var rows = $$('.lever-list li', levers), max = Math.max.apply(null, rows.map(function (r) { return +r.dataset[m]; }));
      rows.forEach(function (r) { r.querySelector('.lfill').style.setProperty('--w', (r.dataset[m] / max * 100).toFixed(1) + '%'); });
      mbtn.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.metric === m ? 'true' : 'false'); });
      placeInd($('.toggle', levers));
    };
    mbtn.forEach(function (b) { b.addEventListener('click', function () { setM(b.dataset.metric); }); });
    setM('rto');
  }

  /* ---- KPI owner filter ---- */
  var fbtn = $$('.filters .f'), krows = $$('.kpi tbody tr');
  fbtn.forEach(function (b) {
    b.addEventListener('click', function () {
      var o = b.dataset.owner;
      fbtn.forEach(function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      krows.forEach(function (r) { r.classList.toggle('hide', o !== 'all' && r.lastElementChild.textContent.trim() !== o); });
    });
  });

  /* ---- chart lightbox ---- */
  var lb = $('.lightbox');
  if (lb && lb.showModal) {
    $$('a.zoom').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var img = a.querySelector('img');
        $('img', lb).src = a.href; $('img', lb).alt = img.alt;
        $('.lb-cap', lb).textContent = (a.parentNode.querySelector('figcaption') || {}).textContent || '';
        lb.showModal();
      });
    });
    $('.lb-close', lb).addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  }

  /* ---- googly eyes follow the cursor ---- */
  var eyes = $$('.eye i');
  if (!reduce) {
    window.addEventListener('pointermove', function (e) {
      eyes.forEach(function (p) {
        var r = p.parentNode.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
        var d = Math.hypot(dx, dy) || 1, m = r.width * 0.2;
        p.style.setProperty('--ex', (dx / d * m).toFixed(1) + 'px');
        p.style.setProperty('--ey', (dy / d * m).toFixed(1) + 'px');
      });
    }, { passive: true });
  }

  /* ---- draggable stickers ---- */
  $$('.hero-art .sticker').forEach(function (s) {
    var sx, sy, ox = 0, oy = 0, drag = false;
    s.addEventListener('pointerdown', function (e) { drag = true; sx = e.clientX - ox; sy = e.clientY - oy; s.setPointerCapture(e.pointerId); s.style.animationPlayState = 'paused'; });
    s.addEventListener('pointermove', function (e) { if (!drag) return; ox = e.clientX - sx; oy = e.clientY - sy; s.style.translate = ox + 'px ' + oy + 'px'; });
    s.addEventListener('pointerup', function () { drag = false; s.style.animationPlayState = ''; });
  });

  /* ---- scroll parallax ---- */
  var par = [[$('.hero-art'), -0.12], [$('.blob-a'), 0.25], [$('.blob-b'), -0.18]].filter(function (p) { return p[0]; });
  if (!reduce) {
    var onScroll = function () {
      var y = window.scrollY;
      if (y > window.innerHeight * 1.4) return;
      par.forEach(function (p) { p[0].style.transform = 'translate3d(0,' + (y * p[1]).toFixed(1) + 'px,0)'; });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---- interactive hero: COD parcels drifting back to origin ---- */
  var cv = $('.parcel-field'), hero = $('.hero'), mascot = $('#mascot'), savedEl = $('#saved');
  if (cv && hero && mascot) {
    var ctx = cv.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2), W = 0, H = 0, parts = [], saved = 0;
    var mouse = { x: -999, y: -999, down: false, px: 0, py: 0, grab: null };
    var COLORS = ['#F26B5B', '#F7A8D8', '#A99BF0', '#F9D65C', '#6FA8F5'];
    var resize = function () {
      var r = hero.getBoundingClientRect(); W = r.width; H = r.height;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    var origin = function () {
      var hr = hero.getBoundingClientRect(), mr = mascot.getBoundingClientRect();
      return { x: mr.left - hr.left + mr.width / 2, y: mr.top - hr.top + mr.height * 0.55 };
    };
    var spawn = function () {
      var side = Math.random();
      var x = side < 0.5 ? Math.random() * W : (Math.random() < 0.5 ? -20 : W + 20);
      var y = side < 0.5 ? (Math.random() < 0.5 ? -20 : H + 20) : Math.random() * H;
      return { x: x, y: y, vx: (Math.random() - 0.5) * 1.5, vy: (Math.random() - 0.5) * 1.5, s: 14 + Math.random() * 12, rot: Math.random() * 6, vr: (Math.random() - 0.5) * 0.04, tag: COLORS[(Math.random() * COLORS.length) | 0], ok: 0, life: 1 };
    };
    var N = W < 600 ? 14 : 26;
    resize(); N = W < 600 ? 14 : 26;
    for (var i = 0; i < N; i++) { var p = spawn(); p.x = Math.random() * W; p.y = Math.random() * H; parts.push(p); }
    window.addEventListener('resize', resize);

    var local = function (e) { var r = hero.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
    var hit = function (pt) {
      for (var i = parts.length - 1; i >= 0; i--) { var p = parts[i]; if (!p.ok && Math.hypot(pt.x - p.x, pt.y - p.y) < p.s + 10) return p; }
      return null;
    };
    hero.addEventListener('pointermove', function (e) {
      var l = local(e); mouse.vx = l.x - mouse.x; mouse.vy = l.y - mouse.y; mouse.x = l.x; mouse.y = l.y;
      if (mouse.grab) { mouse.grab.x = l.x; mouse.grab.y = l.y; }
    }, { passive: true });
    hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -999; mouse.grab = null; });
    hero.addEventListener('pointerdown', function (e) {
      if (e.target.closest('a,button,.sticker')) return;
      var l = local(e), p = hit(l); mouse.x = l.x; mouse.y = l.y; mouse.vx = mouse.vy = 0;
      if (p) { mouse.grab = p; p.t0 = performance.now(); }
    });
    window.addEventListener('pointerup', function () {
      var p = mouse.grab; if (!p) return; mouse.grab = null;
      var flung = Math.hypot(mouse.vx || 0, mouse.vy || 0) > 4;
      if (flung) { p.vx = mouse.vx * 0.9; p.vy = mouse.vy * 0.9; }
      // a tap or fling delivers the parcel: it turns lime and leaves
      p.ok = 1; saved++; if (savedEl) savedEl.textContent = saved;
    });

    var lastY = window.scrollY, scrollBoost = 0;
    window.addEventListener('scroll', function () { scrollBoost = Math.min(6, Math.abs(window.scrollY - lastY) * 0.15); lastY = window.scrollY; }, { passive: true });

    var drawParcel = function (p) {
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.globalAlpha = p.life * (p.x < copyR && p.y < copyB ? 0.28 : 1);
      var s = p.s;
      ctx.lineWidth = 2; ctx.strokeStyle = '#141414';
      ctx.fillStyle = p.ok ? '#DFFF3A' : '#D9A66B';
      ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(-s / 2, -s / 2, s, s, 4); else ctx.rect(-s / 2, -s / 2, s, s); ctx.fill(); ctx.stroke();
      ctx.fillStyle = p.ok ? '#141414' : '#F9D65C'; ctx.fillRect(-s * 0.12, -s / 2 + 1, s * 0.24, s - 2);
      ctx.fillStyle = p.ok ? '#141414' : p.tag; ctx.beginPath(); ctx.arc(s / 2 - 1, -s / 2 + 1, s * 0.2, 0, 6.3); ctx.fill(); ctx.stroke();
      ctx.restore();
    };
    var visible = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; }).observe(hero);
    var copyR = 0, copyB = 0, copyEl = $('.hero-copy');
    var copyZone = function () { if (!copyEl || W < 960) { copyR = 0; return; } var hr = hero.getBoundingClientRect(), cr = copyEl.getBoundingClientRect(); copyR = cr.right - hr.left + 10; copyB = cr.bottom - hr.top + 10; };
    copyZone();
    var o = origin(), frame = 0;
    var tick = function () {
      requestAnimationFrame(tick);
      if (!visible || document.hidden) return;
      if (frame++ % 30 === 0) { o = origin(); copyZone(); }
      ctx.clearRect(0, 0, W, H);
      // dashed return routes
      ctx.setLineDash([4, 6]); ctx.strokeStyle = 'rgba(20,20,20,.12)'; ctx.lineWidth = 1.5;
      scrollBoost *= 0.92;
      for (var i = parts.length - 1; i >= 0; i--) {
        var p = parts[i];
        if (p === mouse.grab) { drawParcel(p); continue; }
        if (!p.ok) {
          var dx = o.x - p.x, dy = o.y - p.y, d = Math.hypot(dx, dy) || 1;
          var pull = 0.035 + scrollBoost * 0.03;
          p.vx += dx / d * pull + (-dy / d) * 0.02; p.vy += dy / d * pull + (dx / d) * 0.02; // spiral in
          var mx = p.x - mouse.x, my = p.y - mouse.y, md = Math.hypot(mx, my);
          if (md < 110) { p.vx += mx / md * 0.9; p.vy += my / md * 0.9; } // cursor pushes parcels away
          if (d < 260) { ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(o.x, o.y); ctx.stroke(); }
          if (d < 26) { // returned to origin
            mascot.classList.remove('gulp'); void mascot.offsetWidth; mascot.classList.add('gulp');
            parts[i] = spawn(); continue;
          }
        } else {
          p.vx *= 1.01; p.vy = p.vy * 1.01 - 0.12; p.life -= 0.012; // delivered: float away
          if (p.life <= 0) { parts[i] = spawn(); continue; }
        }
        p.vx *= 0.94; p.vy *= 0.94;
        var sp = Math.hypot(p.vx, p.vy), maxs = 2.2 + scrollBoost;
        if (sp > maxs && !p.ok) { p.vx = p.vx / sp * maxs; p.vy = p.vy / sp * maxs; }
        p.x += p.vx; p.y += p.vy; p.rot += p.vr + p.vx * 0.01;
        drawParcel(p);
      }
      ctx.setLineDash([]);
    };
    if (reduce) { parts.forEach(drawParcel); } else tick();
  }
})();
