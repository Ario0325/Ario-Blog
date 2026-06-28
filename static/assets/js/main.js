/* ============================================
   main.js — Shared init: mobile menu, dropdowns,
   password toggle, back-to-top, search toggle
   Persian Blog Frontend Template
   ============================================ */

(function () {
  'use strict';

  /* --- Mobile Drawer --- */
  const hamburger = document.querySelector('.hamburger');
  const drawer = document.querySelector('.mobile-drawer');
  const overlay = document.querySelector('.mobile-drawer-overlay');

  function openDrawer() {
    hamburger.classList.add('active');
    drawer.classList.add('open');
    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
    hamburger.setAttribute('aria-expanded', 'true');
  }

  function closeDrawer() {
    hamburger.classList.remove('active');
    drawer.classList.remove('open');
    overlay.classList.remove('open');
    document.body.style.overflow = '';
    hamburger.setAttribute('aria-expanded', 'false');
  }

  if (hamburger && drawer && overlay) {
    hamburger.addEventListener('click', function () {
      if (drawer.classList.contains('open')) {
        closeDrawer();
      } else {
        openDrawer();
      }
    });

    overlay.addEventListener('click', closeDrawer);

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && drawer.classList.contains('open')) {
        closeDrawer();
      }
    });
  }

  /* --- Mobile Submenu Accordion --- */
  const mobileNavToggles = document.querySelectorAll('.mobile-nav-toggle');

  mobileNavToggles.forEach(function (toggle) {
    toggle.addEventListener('click', function () {
      const parent = this.closest('.mobile-nav-item');
      const isOpen = parent.classList.contains('open');

      // Close all other open submenus
      document.querySelectorAll('.mobile-nav-item.open').forEach(function (item) {
        if (item !== parent) {
          item.classList.remove('open');
          var btn = item.querySelector('.mobile-nav-toggle');
          if (btn) btn.setAttribute('aria-expanded', 'false');
        }
      });

      parent.classList.toggle('open', !isOpen);
      this.setAttribute('aria-expanded', String(!isOpen));
    });
  });

  /* --- Desktop Dropdown / Mega-menu --- */
  const navItems = document.querySelectorAll('.nav-item');

  navItems.forEach(function (item) {
    const trigger = item.querySelector('.nav-link');
    const hasDropdown = item.querySelector('.dropdown-menu, .mega-menu');

    if (!hasDropdown || !trigger) return;

    let openTimeout, closeTimeout;

    // Hover open/close with delay
    item.addEventListener('mouseenter', function () {
      clearTimeout(closeTimeout);
      openTimeout = setTimeout(function () {
        item.classList.add('open');
        trigger.setAttribute('aria-expanded', 'true');
      }, 100);
    });

    item.addEventListener('mouseleave', function () {
      clearTimeout(openTimeout);
      closeTimeout = setTimeout(function () {
        item.classList.remove('open');
        trigger.setAttribute('aria-expanded', 'false');
      }, 200);
    });

    // Click toggle (for touch laptops / keyboard)
    trigger.addEventListener('click', function (e) {
      e.preventDefault();
      const isOpen = item.classList.contains('open');

      // Close others
      navItems.forEach(function (other) {
        if (other !== item) {
          other.classList.remove('open');
          var link = other.querySelector('.nav-link');
          if (link) link.setAttribute('aria-expanded', 'false');
        }
      });

      item.classList.toggle('open', !isOpen);
      trigger.setAttribute('aria-expanded', String(!isOpen));
    });

    // Keyboard: Escape closes
    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        item.classList.remove('open');
        trigger.setAttribute('aria-expanded', 'false');
        trigger.focus();
      }
    });
  });

  /* --- Search Toggle (Header) --- */
  const searchToggle = document.querySelector('.search-toggle');
  const searchInput = document.querySelector('.search-input');

  if (searchToggle && searchInput) {
    searchToggle.addEventListener('click', function () {
      searchInput.classList.toggle('active');
      if (searchInput.classList.contains('active')) {
        searchInput.focus();
      }
    });

    searchInput.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        searchInput.classList.remove('active');
      }
    });
  }

  /* --- Password Toggle --- */
  const passwordToggles = document.querySelectorAll('.password-toggle');

  passwordToggles.forEach(function (toggle) {
    toggle.addEventListener('click', function () {
      const input = this.closest('.password-wrapper').querySelector('input');
      const icon = this.querySelector('i');

      if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('bx-show');
        icon.classList.add('bx-hide');
      } else {
        input.type = 'password';
        icon.classList.remove('bx-hide');
        icon.classList.add('bx-show');
      }
    });
  });

  /* --- Back to Top --- */
  const backToTop = document.querySelector('.back-to-top');

  if (backToTop) {
    var sentinel = document.createElement('div');
    sentinel.style.height = '1px';
    sentinel.style.position = 'absolute';
    sentinel.style.top = '400px';
    sentinel.style.left = '0';
    sentinel.style.pointerEvents = 'none';
    document.body.appendChild(sentinel);

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          backToTop.classList.remove('visible');
        } else {
          backToTop.classList.add('visible');
        }
      });
    });

    observer.observe(sentinel);

    backToTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* --- Close dropdowns on outside click --- */
  document.addEventListener('click', function (e) {
    navItems.forEach(function (item) {
      if (!item.contains(e.target)) {
        item.classList.remove('open');
        var link = item.querySelector('.nav-link');
        if (link) link.setAttribute('aria-expanded', 'false');
      }
    });

    var userMenu = document.querySelector('.user-menu');
    if (userMenu && !userMenu.contains(e.target)) {
      userMenu.classList.remove('open');
    }
  });

  /* --- User menu toggle --- */
  var userBtn = document.querySelector('.user-avatar-btn');
  if (userBtn) {
    userBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var menu = this.closest('.user-menu');
      if (menu) menu.classList.toggle('open');
    });
  }

})();
