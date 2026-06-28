/* ============================================
   navigation.js — Header scroll-shrink behavior
   Persian Blog Frontend Template
   ============================================ */

(function () {
  'use strict';

  var header = document.querySelector('.site-header');

  if (!header) return;

  // Create a sentinel element at 50px from top
  var sentinel = document.createElement('div');
  sentinel.setAttribute('aria-hidden', 'true');
  sentinel.style.position = 'absolute';
  sentinel.style.top = '50px';
  sentinel.style.height = '1px';
  sentinel.style.width = '1px';
  sentinel.style.pointerEvents = 'none';
  document.body.appendChild(sentinel);

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        header.classList.remove('scrolled');
      } else {
        header.classList.add('scrolled');
      }
    });
  });

  observer.observe(sentinel);

})();
