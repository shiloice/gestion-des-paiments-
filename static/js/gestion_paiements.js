// Minimal animated background: moving gradient + simple particles that react to mouse
(function () {
  const canvas = document.getElementById('bg-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let w = (canvas.width = innerWidth);
  let h = (canvas.height = innerHeight);

  const particles = [];
  const PARTICLE_COUNT = Math.max(20, Math.floor((w * h) / 80000));

  function rand(min, max) { return Math.random() * (max - min) + min; }

  function onResize() {
    w = canvas.width = innerWidth;
    h = canvas.height = innerHeight;
  }

  addEventListener('resize', onResize);

  // create particles
  for (let i = 0; i < PARTICLE_COUNT; i++) {
    particles.push({
      x: Math.random() * w,
      y: Math.random() * h,
      r: rand(0.8, 3.2),
      vx: rand(-0.15, 0.15),
      vy: rand(-0.05, 0.05),
      hue: rand(180, 260),
      alpha: rand(0.06, 0.16)
    });
  }

  const mouse = { x: w / 2, y: h / 2, active: false };
  addEventListener('mousemove', (e) => {
    mouse.x = e.clientX; mouse.y = e.clientY; mouse.active = true;
  });
  addEventListener('mouseout', () => { mouse.active = false; });

  let t = 0;
  function draw() {
    t += 0.005;
    // animated gradient background
    const g = ctx.createLinearGradient(0, 0, w, h);
    const a1 = Math.floor(200 + 55 * Math.sin(t * 1.2));
    const a2 = Math.floor(140 + 80 * Math.cos(t * 0.9));
    g.addColorStop(0, `rgba(${a1}, ${120}, 255, 0.08)`);
    g.addColorStop(0.5, `rgba(34, 227, 176, 0.06)`);
    g.addColorStop(1, `rgba(${a2}, ${90}, 240, 0.08)`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    // subtle blur glow overlay
    ctx.globalCompositeOperation = 'lighter';

    // draw particles
    for (let p of particles) {
      p.x += p.vx + 0.2 * Math.sin(t + p.r);
      p.y += p.vy + 0.2 * Math.cos(t + p.r);

      // wrap
      if (p.x < -10) p.x = w + 10;
      if (p.x > w + 10) p.x = -10;
      if (p.y < -10) p.y = h + 10;
      if (p.y > h + 10) p.y = -10;

      // react to mouse
      let dx = p.x - mouse.x;
      let dy = p.y - mouse.y;
      let d = Math.sqrt(dx * dx + dy * dy);
      if (mouse.active && d < 140) {
        const force = (140 - d) / 140;
        p.x += (dx / d) * force * 3;
        p.y += (dy / d) * force * 3;
      }

      const grd = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 10);
      grd.addColorStop(0, `hsla(${p.hue}, 90%, 65%, ${p.alpha})`);
      grd.addColorStop(1, `hsla(${(p.hue + 60) % 360}, 90%, 55%, 0)`);
      ctx.fillStyle = grd;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r * 6, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalCompositeOperation = 'source-over';

    // gentle vignette
    const vg = ctx.createRadialGradient(w/2, h/2, Math.min(w,h)/6, w/2, h/2, Math.max(w,h));
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(0,0,0,0.08)');
    ctx.fillStyle = vg;
    ctx.fillRect(0,0,w,h);

    requestAnimationFrame(draw);
  }

  requestAnimationFrame(draw);

  // button hover spotlight (CSS variables update)
  document.addEventListener('pointermove', (e) => {
    const el = e.target.closest('.btn-neon');
    if (el) {
      const rect = el.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width) * 100;
      const y = ((e.clientY - rect.top) / rect.height) * 100;
      el.style.setProperty('--x', x + '%');
      el.style.setProperty('--y', y + '%');
    }
  });
})();

// Client-side search for students
(function () {
  const input = document.getElementById('studentSearch');
  if (!input) return;
  input.addEventListener('input', function () {
    const q = this.value.trim().toLowerCase();
    const rows = document.querySelectorAll('table tbody tr');
    rows.forEach(r => {
      const text = r.textContent.replace(/\s+/g,' ').toLowerCase();
      r.style.display = q === '' || text.indexOf(q) !== -1 ? '' : 'none';
    });
  });
})();

// Delete student modal logic
(function () {
  const modalEl = document.getElementById('deleteStudentModal');
  if (!modalEl) return;
  const textEl = document.getElementById('deleteStudentText');
  const formEl = document.getElementById('deleteStudentForm');
  const confirmBtn = document.getElementById('deleteStudentConfirmBtn');

  document.addEventListener('click', function (e) {
    const btn = e.target.closest('.btn-delete-student');
    if (!btn) return;
    const id = btn.getAttribute('data-student-id');
    const name = btn.getAttribute('data-student-name') || '';
    const hasPayments = btn.getAttribute('data-has-payments') === '1';
    const actionSimple = btn.getAttribute('data-action-simple');
    const actionFull = btn.getAttribute('data-action-full');

    textEl.textContent = hasPayments
      ? `Cet étudiant (${name}) a des paiements. Voulez-vous tout supprimer (paiements + étudiant) ?`
      : `Voulez-vous vraiment supprimer l'étudiant ${name} ?`;
    formEl.setAttribute('action', hasPayments ? actionFull : actionSimple);
    confirmBtn.textContent = hasPayments ? 'Supprimer (avec paiements)' : 'Supprimer';

    const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
    modal.show();
  });
})();
