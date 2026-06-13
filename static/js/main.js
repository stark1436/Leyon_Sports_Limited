/* ====================================================================
   LEYON SPORTS LIMITED — Main JavaScript
   ==================================================================== */

// Toast notifications
function toast(msg, type = 'info', duration = 4000) {
  let c = document.getElementById('toast-container');
  if (!c) {
    c = document.createElement('div');
    c.id = 'toast-container';
    document.body.appendChild(c);
  }
  const icons = {
    success: 'fa-check-circle',
    error: 'fa-times-circle',
    info: 'fa-info-circle',
    warning: 'fa-exclamation-triangle',
  };
  const div = document.createElement('div');
  div.className = `toast toast-${type}`;
  div.innerHTML = `
    <i class="fas ${icons[type] || icons.info}"></i>
    <span style="flex:1;">${msg}</span>
    <button onclick="this.parentElement.remove()"
            style="background:none;border:none;color:#fff;cursor:pointer;font-size:18px;opacity:.7;">&times;</button>
  `;
  c.appendChild(div);
  if (duration > 0) setTimeout(() => div.remove(), duration);
}

// PWA service worker registration
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/service-worker.js').catch(() => {});
  });
}

// Mobile nav close on outside click
document.addEventListener('click', (e) => {
  const nav = document.getElementById('navLinks');
  if (nav && nav.classList.contains('open')
      && !nav.contains(e.target)
      && !e.target.closest('.lsl-hamburger')) {
    nav.classList.remove('open');
  }
});

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth' });
    }
  });
});

// Form loading states
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', () => {
    const btn = form.querySelector('button[type="submit"]');
    if (btn && !btn.disabled) {
      btn.dataset.original = btn.innerHTML;
      btn.innerHTML = '<span class="spinner"></span> Processing...';
      btn.disabled = true;
      // Re-enable after 10s safety net
      setTimeout(() => {
        if (btn.disabled) {
          btn.innerHTML = btn.dataset.original;
          btn.disabled = false;
        }
      }, 10000);
    }
  });
});

// Lazy-loading images
if ('IntersectionObserver' in window) {
  const imgObserver = new IntersectionObserver((entries, obs) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const img = entry.target;
        if (img.dataset.src) {
          img.src = img.dataset.src;
          img.removeAttribute('data-src');
        }
        obs.unobserve(img);
      }
    });
  });
  document.querySelectorAll('img[data-src]').forEach(img => imgObserver.observe(img));
}

// Animate counters on scroll
const animateCounter = (el, target, duration = 1500) => {
  const start = 0;
  const startTime = performance.now();
  const update = (now) => {
    const elapsed = now - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.floor(start + (target - start) * eased).toLocaleString('en-IN');
    if (progress < 1) requestAnimationFrame(update);
    else el.textContent = target.toLocaleString('en-IN') + '+';
  };
  requestAnimationFrame(update);
};

if ('IntersectionObserver' in window) {
  const statObserver = new IntersectionObserver((entries, obs) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const text = el.textContent.replace(/[^0-9]/g, '');
        const num = parseInt(text, 10);
        if (num && num > 0) animateCounter(el, num);
        obs.unobserve(el);
      }
    });
  });
  document.querySelectorAll('.lsl-stat-num').forEach(el => statObserver.observe(el));
}

console.log('%c LEYON SPORTS ', 'background:#E11822;color:#fff;padding:4px 10px;font-weight:700;', 'PLAY HARD. WE HANDLE THE REST.');
