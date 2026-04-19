// StarCook — Main JS

// Header scroll shadow
const header = document.getElementById('site-header');
if (header) {
  window.addEventListener('scroll', () => {
    header.classList.toggle('scrolled', window.scrollY > 30);
  });
}

// Mobile menu toggle
function toggleMenu() {
  const menu = document.querySelector('.menu');
  if (menu) menu.classList.toggle('open');
}

// Close menu on outside click
document.addEventListener('click', e => {
  if (!e.target.closest('nav')) {
    document.querySelector('.menu')?.classList.remove('open');
  }
});

// Auto-dismiss flash messages
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(f => f.remove());
}, 5000);

// Smooth scroll to sections with offset for fixed header
document.querySelectorAll('a[href^="#"]').forEach(a => {
  const href = a.getAttribute('href');
  if (href.length > 1) {
    a.addEventListener('click', e => {
      const target = document.querySelector(href);
      if (target) {
        e.preventDefault();
        const y = target.getBoundingClientRect().top + window.scrollY - 80;
        window.scrollTo({ top: y, behavior: 'smooth' });
      }
    });
  }
});

// Recipe card lazy image fallback
document.querySelectorAll('.recipe-card img').forEach(img => {
  img.addEventListener('error', function() {
    this.src = 'https://images.unsplash.com/photo-1476224203421-9ac39bcb3327?w=600';
  });
});
