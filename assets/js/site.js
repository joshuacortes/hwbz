/* ============================================================
   HWBZ Staffing — site.js
   Behaviour for the shared header/footer only. No dependencies.
   - Hamburger menu: toggle, close on link click / Escape /
     outside tap, aria-expanded kept in sync.
   - Header .scrolled class once the page is scrolled.
   - Active-nav highlighting by current path
     (/career/* pages highlight "Find Jobs").
   - Footer year (elements with [data-site-year]).
   Deliberately does NOT define toggleMenu() — the old inline
   toggleMenu scripts are removed by scripts/apply_nav_footer.py —
   and does not touch js/app.js or any form scripts.
   ============================================================ */
(function () {
  'use strict';

  var header = document.querySelector('.site-header');
  var btn = document.querySelector('.site-menu-btn');
  var nav = document.getElementById('site-nav');

  function setOpen(open) {
    if (!header || !btn) return;
    header.classList.toggle('nav-open', open);
    btn.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }

  function isOpen() {
    return !!header && header.classList.contains('nav-open');
  }

  if (btn && nav) {
    btn.addEventListener('click', function () {
      setOpen(!isOpen());
    });

    // Close when a nav link is tapped.
    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) setOpen(false);
    });
  }

  // Close on Escape.
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && isOpen()) {
      setOpen(false);
      if (btn) btn.focus();
    }
  });

  // Close on a tap/click outside the header.
  document.addEventListener('click', function (event) {
    if (isOpen() && header && !header.contains(event.target)) {
      setOpen(false);
    }
  });

  // Header shadow once scrolled.
  function onScroll() {
    if (!header) return;
    header.classList.toggle('scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Active nav link for the current page.
  var path = window.location.pathname || '/';
  if (path.length > 1 && path.slice(-1) === '/') path = path.slice(0, -1);
  // Job detail / career landing pages belong under Find Jobs.
  var current = path.indexOf('/career/') === 0 ? '/jobs' : path;
  var links = document.querySelectorAll('.site-nav a[data-nav]');
  for (var i = 0; i < links.length; i++) {
    if (links[i].getAttribute('data-nav') === current) {
      links[i].classList.add('active');
      links[i].setAttribute('aria-current', 'page');
    }
  }

  // Footer year.
  var year = new Date().getFullYear();
  var yearEls = document.querySelectorAll('[data-site-year]');
  for (var j = 0; j < yearEls.length; j++) {
    yearEls[j].textContent = String(year);
  }
})();
