/* ============================================
   scroll-reveal.js — IntersectionObserver-based
   fade-up animations (single shared observer)
   Persian Blog Frontend Template
   ============================================ */

(function () {
  'use strict';

  var reveals = document.querySelectorAll('.reveal');

  if (!reveals.length) return;

  // Check for reduced motion preference
  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (prefersReducedMotion) {
    reveals.forEach(function (el) {
      el.classList.add('visible');
    });
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.1,
    rootMargin: '0px 0px -40px 0px'
  });

  reveals.forEach(function (el) {
    observer.observe(el);
  });

})();
