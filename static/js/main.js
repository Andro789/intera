document.addEventListener('DOMContentLoaded', function () {

  /* --- Mobile nav toggle --- */
  var hamburger = document.querySelector('.hamburger');
  var nav = document.querySelector('.nav');
  if (hamburger && nav) {
    hamburger.addEventListener('click', function () {
      nav.classList.toggle('open');
    });
    document.addEventListener('click', function (e) {
      if (!hamburger.contains(e.target) && !nav.contains(e.target)) {
        nav.classList.remove('open');
      }
    });
  }

  /* --- Active nav link highlight --- */
  var links = document.querySelectorAll('.nav a');
  var currentPath = window.location.pathname;
  links.forEach(function (link) {
    var href = link.getAttribute('href');
    if (href === currentPath || (href !== '/' && currentPath.startsWith(href))) {
      link.classList.add('active');
    }
  });

  /* --- Scroll fade-in animation --- */
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.08 });

  document.querySelectorAll('.tour-card, .feature-card, .review-card, .team-card, .contact-card').forEach(function (el) {
    el.style.opacity = '0';
    el.style.transform = 'translateY(18px)';
    el.style.transition = 'opacity 0.45s ease, transform 0.45s ease';
    observer.observe(el);
  });

  /* --- Phone input mask (simple) --- */
  var phoneInput = document.getElementById('phone');
  if (phoneInput) {
    phoneInput.addEventListener('input', function () {
      var val = this.value.replace(/\D/g, '');
      if (val.length > 0) {
        if (val[0] === '7' || val[0] === '8') {
          val = '7' + val.slice(1);
        }
        var formatted = '+7';
        if (val.length > 1) formatted += ' (' + val.slice(1, 4);
        if (val.length >= 4) formatted += ') ' + val.slice(4, 7);
        if (val.length >= 7) formatted += '-' + val.slice(7, 9);
        if (val.length >= 9) formatted += '-' + val.slice(9, 11);
        this.value = formatted;
      }
    });
  }

  /* --- Password visibility toggle --- */
  document.querySelectorAll('.toggle-password').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var targetId = this.getAttribute('data-target');
      var input = document.getElementById(targetId);
      if (!input) return;
      if (input.type === 'password') {
        input.type = 'text';
        this.textContent = '🙈';
      } else {
        input.type = 'password';
        this.textContent = '👁';
      }
    });
  });

  /* --- Profile sidebar nav smooth scroll --- */
  document.querySelectorAll('.profile-nav-link').forEach(function (link) {
    link.addEventListener('click', function (e) {
      var href = this.getAttribute('href');
      if (href && href.startsWith('#')) {
        e.preventDefault();
        var target = document.querySelector(href);
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          document.querySelectorAll('.profile-nav-link').forEach(function (l) { l.classList.remove('active'); });
          link.classList.add('active');
        }
      }
    });
  });

  /* --- Tour counter animate --- */
  document.querySelectorAll('.stat-number').forEach(function (el) {
    var target = parseInt(el.textContent.replace(/\D/g, ''), 10);
    if (!target) return;
    var suffix = el.textContent.replace(/[0-9]/g, '');
    var start = 0;
    var duration = 1400;
    var step = target / (duration / 16);
    var timer = setInterval(function () {
      start = Math.min(start + step, target);
      el.textContent = Math.round(start) + suffix;
      if (start >= target) clearInterval(timer);
    }, 16);
  });

});
