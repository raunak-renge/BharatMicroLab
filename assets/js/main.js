document.addEventListener('DOMContentLoaded', () => {
    const yearTarget = document.querySelector('[data-current-year]');
    if (yearTarget) yearTarget.textContent = new Date().getFullYear();

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

    /* ---------- Header: border on scroll, mobile menu, active link ---------- */
    const header = document.querySelector('.site-header');
    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });

    const toggle = document.querySelector('.nav-toggle');
    const nav = document.getElementById('site-nav');
    const closeNav = () => {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
    };
    toggle.addEventListener('click', () => {
        const open = nav.classList.toggle('is-open');
        toggle.setAttribute('aria-expanded', String(open));
    });
    nav.querySelectorAll('a').forEach((a) => a.addEventListener('click', closeNav));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeNav(); });

    const navLinks = [...nav.querySelectorAll('a[href^="#"]:not(.nav-cta)')];
    const targets = navLinks.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);
    if ('IntersectionObserver' in window) {
        const spy = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                navLinks.forEach((a) => a.classList.toggle('is-active', a.getAttribute('href') === `#${entry.target.id}`));
            });
        }, { rootMargin: '-45% 0px -50% 0px' });
        targets.forEach((t) => spy.observe(t));
    }

    /* ---------- Oscilloscope: sine-triangle PWM ---------- */
    const canvas = document.getElementById('scope-canvas');
    const slider = document.getElementById('mod-index');
    const sliderOut = document.getElementById('mod-index-out');
    if (canvas && canvas.getContext) {
        const ctx = canvas.getContext('2d');
        const css = getComputedStyle(document.documentElement);
        const color = (name) => css.getPropertyValue(name).trim();
        const C = {
            cyan: color('--cyan'), amber: color('--amber'), green: color('--green'),
            grid: '#e4ebe8', major: '#d2ddd9', axis: '#b9c8c3', label: '#6a7891',
        };

        let W = 0, H = 0, dpr = 1;
        let m = parseFloat(slider.value);
        let phase = 0;
        let running = !reduceMotion.matches;
        let visible = true;
        let last = 0;

        const CYCLES = 1.5;      // reference cycles on screen
        const RATIO = 9;         // carrier frequency / reference frequency

        const resize = () => {
            const rect = canvas.getBoundingClientRect();
            dpr = Math.min(window.devicePixelRatio || 1, 2);
            W = rect.width; H = rect.height;
            canvas.width = Math.round(W * dpr);
            canvas.height = Math.round(H * dpr);
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            draw();
        };

        const tri = (x) => {
            // triangle wave in [-1, 1], period 1
            const f = x - Math.floor(x);
            return f < 0.5 ? 4 * f - 1 : 3 - 4 * f;
        };

        const drawGrid = () => {
            const cols = 10, rows = 8;
            ctx.lineWidth = 1;
            for (let i = 1; i < cols; i++) {
                const x = Math.round((W / cols) * i) + 0.5;
                ctx.strokeStyle = i === cols / 2 ? C.axis : C.grid;
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
            }
            for (let j = 1; j < rows; j++) {
                const y = Math.round((H / rows) * j) + 0.5;
                ctx.strokeStyle = j === 5 ? C.major : C.grid;
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
            }
            // minor ticks on the centre axis
            ctx.strokeStyle = C.axis;
            const cx = W / 2;
            for (let k = 0; k <= cols * 5; k++) {
                const x = Math.round((W / (cols * 5)) * k) + 0.5;
                const y = Math.round(H * 5 / 8) + 0.5;
                ctx.beginPath(); ctx.moveTo(x, y - 3); ctx.lineTo(x, y + 3); ctx.stroke();
            }
            for (let k = 0; k <= rows * 5; k++) {
                const y = Math.round((H / (rows * 5)) * k) + 0.5;
                ctx.beginPath(); ctx.moveTo(cx - 3, y); ctx.lineTo(cx + 3, y); ctx.stroke();
            }
        };

        const draw = () => {
            if (!W) return;
            ctx.clearRect(0, 0, W, H);
            drawGrid();

            // upper band (rows 0.5–4.5): reference + carrier; lower band (rows 5.6–7.4): gate pulses
            const midA = H * (2.5 / 8);
            const ampA = H * (1.9 / 8);
            const hiB = H * (5.7 / 8);
            const loB = H * (7.4 / 8);

            const steps = Math.max(400, Math.round(W * 2));
            const t = (i) => (i / steps) * CYCLES; // in reference cycles
            const ref = (x) => m * Math.sin(2 * Math.PI * x + phase);
            const car = (x) => tri((x + phase / (2 * Math.PI)) * RATIO);

            // carrier
            ctx.lineWidth = 1.5;
            ctx.strokeStyle = C.amber;
            ctx.globalAlpha = 0.6;
            ctx.beginPath();
            for (let i = 0; i <= steps; i++) {
                const x = (i / steps) * W, y = midA - car(t(i)) * ampA;
                i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
            }
            ctx.stroke();
            ctx.globalAlpha = 1;

            // gate signal (filled lightly, stroked crisply)
            ctx.beginPath();
            let prev = null;
            for (let i = 0; i <= steps; i++) {
                const x = (i / steps) * W;
                const on = ref(t(i)) > car(t(i));
                const y = on ? hiB : loB;
                if (prev === null) ctx.moveTo(x, y);
                else if (on !== prev) { ctx.lineTo(x, prev ? hiB : loB); ctx.lineTo(x, y); }
                else ctx.lineTo(x, y);
                prev = on;
            }
            ctx.strokeStyle = C.green;
            ctx.lineWidth = 2;
            ctx.lineJoin = 'miter';
            ctx.stroke();
            ctx.lineTo(W, loB); ctx.lineTo(0, loB); ctx.closePath();
            ctx.fillStyle = 'rgba(73, 168, 43, 0.14)';
            ctx.fill();

            // reference sine on top, with a soft glow
            ctx.save();
            ctx.shadowColor = 'rgba(18, 167, 190, 0.35)';
            ctx.shadowBlur = 8;
            ctx.strokeStyle = C.cyan;
            ctx.lineWidth = 3;
            ctx.lineCap = 'round';
            ctx.beginPath();
            for (let i = 0; i <= steps; i++) {
                const x = (i / steps) * W, y = midA - ref(t(i)) * ampA;
                i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
            }
            ctx.stroke();
            ctx.restore();

            // channel markers on the left edge
            ctx.font = '600 11px Archivo, system-ui, sans-serif';
            ctx.fillStyle = C.label;
            ctx.fillText('CH1/2', 8, 16);
            ctx.fillText('CH3', 8, H * (5 / 8) + 16);
        };

        const loop = (now) => {
            if (!running || !visible) { last = 0; return; }
            const dt = last ? Math.min((now - last) / 1000, 0.05) : 0;
            last = now;
            phase -= dt * 1.6; // the waveform scrolls slowly left
            draw();
            requestAnimationFrame(loop);
        };
        const start = () => { if (running && visible) requestAnimationFrame(loop); };

        slider.addEventListener('input', () => {
            m = parseFloat(slider.value);
            sliderOut.textContent = m.toFixed(2);
            if (!running || !visible) draw();
        });

        reduceMotion.addEventListener?.('change', (e) => { running = !e.matches; draw(); start(); });

        if ('IntersectionObserver' in window) {
            new IntersectionObserver(([entry]) => {
                const was = visible;
                visible = entry.isIntersecting;
                if (visible && !was) start();
            }).observe(canvas);
        }
        document.addEventListener('visibilitychange', () => {
            visible = !document.hidden;
            if (visible) start();
        });

        if ('ResizeObserver' in window) new ResizeObserver(resize).observe(canvas);
        else window.addEventListener('resize', resize);
        resize();
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
        start();

        if (!running) document.querySelector('.scope-status')?.setAttribute('hidden', '');
    }

    /* ---------- Contact form: compose an email ---------- */
    const form = document.getElementById('contact-form');
    const errorBox = document.getElementById('form-error');
    if (form) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const name = form.elements.name.value.trim();
            const email = form.elements.email.value.trim();
            const interest = form.elements.interest.value;
            const message = form.elements.message.value.trim();

            const missing = [];
            [['name', name], ['email', email], ['message', message]].forEach(([id, val]) => {
                const el = form.elements[id];
                const bad = !val || (id === 'email' && !el.checkValidity());
                el.setAttribute('aria-invalid', String(bad));
                if (bad) missing.push(el);
            });
            if (missing.length) {
                errorBox.textContent = 'Add your name, a valid email and a short message, then try again.';
                errorBox.hidden = false;
                missing[0].focus();
                return;
            }
            errorBox.hidden = true;

            const subject = `${interest} enquiry from ${name}`;
            const body = `${message}\n\nName: ${name}\nEmail: ${email}\nInterest: ${interest}`;
            window.location.href = `mailto:mmrenge@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
        });
    }
});
