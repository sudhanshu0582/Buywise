// BuyWise – app.js

// ── Sidebar toggle ─────────────────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}

// Close sidebar when clicking outside on mobile
document.addEventListener('click', (e) => {
  const sidebar = document.getElementById('sidebar');
  const hamburger = document.getElementById('hamburger');
  if (sidebar && hamburger &&
      !sidebar.contains(e.target) &&
      !hamburger.contains(e.target)) {
    sidebar.classList.remove('open');
  }
});

// ── Auto-dismiss flash messages ────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity .5s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    }, 4000);
  });

  // Form submission loading state
  const form = document.getElementById('decisionForm');
  const btn  = document.getElementById('submitBtn');
  if (form && btn) {
    form.addEventListener('submit', () => {
      btn.innerHTML = '<span>Analysing…</span><span class="btn-arrow">⏳</span>';
      btn.disabled = true;
    });
  }

  // Tooltip for notes icons
  document.querySelectorAll('.item-notes-icon').forEach(el => {
    el.addEventListener('mouseenter', () => {
      // already has title attribute
    });
  });
});

// ── Smooth number counter ───────────────────────────────────────────
function animateCounter(el, target, duration = 800) {
  const start = performance.now();
  const step = (now) => {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.floor(eased * target);
    if (progress < 1) requestAnimationFrame(step);
    else el.textContent = target;
  };
  requestAnimationFrame(step);
}

// Animate stat cards on load
window.addEventListener('load', () => {
  document.querySelectorAll('.stat-num').forEach(el => {
    const text = el.textContent.trim();
    const num = parseFloat(text.replace(/[₹,]/g, ''));
    if (!isNaN(num) && num > 0) {
      const prefix = text.startsWith('₹') ? '₹' : '';
      const raw = el.textContent;
      el.textContent = prefix + '0';
      setTimeout(() => {
        const start = performance.now();
        const step = (now) => {
          const p = Math.min((now - start) / 700, 1);
          const e = 1 - Math.pow(1 - p, 3);
          const cur = Math.floor(e * num);
          el.textContent = prefix + cur;
          if (p < 1) requestAnimationFrame(step);
          else el.textContent = raw;
        };
        requestAnimationFrame(step);
      }, 200);
    }
  });
});
