(() => {
  const prefersReducedMotion = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // 1. Subtle domain-native electromagnetic spectrum waveform in Hero
  const initSpectrumCanvas = () => {
    const canvas = document.getElementById("spectrum-hero-canvas");
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext("2d");
    const hero = canvas.closest(".about-hero");

    let width = 0;
    let height = 0;
    let dpr = 1;
    let rafId = null;
    let visible = true;
    let pointerX = 0.5;
    let pointerStrength = 0;
    let targetStrength = 0;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, Math.floor(rect.width));
      height = Math.max(1, Math.floor(rect.height));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    const waves = [
      { freq: 0.011, speed: 0.00055, amp: 14, yRatio: 0.42, alphaLight: 0.16, alphaDark: 0.24, width: 1.4, phase: 0 },
      { freq: 0.017, speed: -0.00042, amp: 10, yRatio: 0.52, alphaLight: 0.11, alphaDark: 0.17, width: 1.1, phase: 2.1 },
      { freq: 0.007, speed: 0.0003, amp: 18, yRatio: 0.34, alphaLight: 0.08, alphaDark: 0.12, width: 1.0, phase: 4.3 },
    ];

    const draw = (time) => {
      ctx.clearRect(0, 0, width, height);
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      const rgb = isDark ? "55, 181, 207" : "19, 127, 152";
      pointerStrength += (targetStrength - pointerStrength) * 0.08;

      for (let w = 0; w < waves.length; w++) {
        const wave = waves[w];
        const baseY = height * wave.yRatio;
        const alpha = isDark ? wave.alphaDark : wave.alphaLight;

        ctx.beginPath();
        ctx.lineWidth = wave.width;
        ctx.strokeStyle = `rgba(${rgb}, ${alpha})`;

        const step = 4;
        for (let x = 0; x <= width; x += step) {
          const normX = x / width;
          // Smooth Gaussian envelope near pointer for subtle RF carrier perturbation
          const dist = normX - pointerX;
          const bump = Math.exp(-dist * dist * 22) * pointerStrength;
          const carrier = Math.sin(x * wave.freq + time * wave.speed + wave.phase);
          const harmonic = 0.35 * Math.sin(x * wave.freq * 2.4 - time * wave.speed * 1.4 + wave.phase);
          const edgeFade = Math.sin(normX * Math.PI);
          const y = baseY + (carrier + harmonic) * (wave.amp + bump * 12) * (0.35 + 0.65 * edgeFade);

          if (x === 0) {
            ctx.moveTo(x, y);
          } else {
            ctx.lineTo(x, y);
          }
        }
        ctx.stroke();
      }
    };

    const tick = (time) => {
      if (!visible) {
        rafId = null;
        return;
      }
      draw(time);
      rafId = window.requestAnimationFrame(tick);
    };

    resize();
    if (window.ResizeObserver) {
      const ro = new ResizeObserver(() => {
        resize();
        if (prefersReducedMotion()) draw(0);
      });
      ro.observe(canvas);
    } else {
      window.addEventListener("resize", resize, { passive: true });
    }

    if (prefersReducedMotion()) {
      draw(0);
      return;
    }

    if (hero) {
      hero.addEventListener(
        "pointermove",
        (e) => {
          const rect = hero.getBoundingClientRect();
          if (rect.width > 0) {
            pointerX = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
            targetStrength = 1;
          }
        },
        { passive: true }
      );
      hero.addEventListener(
        "pointerleave",
        () => {
          targetStrength = 0;
        },
        { passive: true }
      );
    }

    if (window.IntersectionObserver) {
      const io = new IntersectionObserver(
        (entries) => {
          visible = entries[0] && entries[0].isIntersecting;
          if (visible && !rafId) {
            rafId = window.requestAnimationFrame(tick);
          }
        },
        { threshold: 0.01 }
      );
      io.observe(canvas);
    }

    rafId = window.requestAnimationFrame(tick);
  };

  // 2. Live Google Scholar metrics + smooth count-up for Bento KPI cards
  const initScholarMetrics = () => {
    const nodes = document.querySelectorAll("[data-gs-metric]");
    if (!nodes.length) return;

    const formatNumber = (n) => {
      const num = parseInt(String(n).replace(/[^\d]/g, ""), 10);
      return Number.isFinite(num) ? num.toLocaleString("en-US") : String(n);
    };

    const animateValue = (el, targetVal) => {
      const target = parseInt(String(targetVal).replace(/[^\d]/g, ""), 10);
      if (!Number.isFinite(target) || prefersReducedMotion() || el.dataset.countup !== "true") {
        el.textContent = formatNumber(targetVal);
        return;
      }
      const start = Math.max(0, Math.floor(target * 0.65));
      const duration = 520;
      const t0 = performance.now();

      const step = (now) => {
        const progress = Math.min(1, (now - t0) / duration);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.round(start + (target - start) * eased);
        el.textContent = current.toLocaleString("en-US");
        if (progress < 1) {
          window.requestAnimationFrame(step);
        } else {
          el.textContent = target.toLocaleString("en-US");
        }
      };
      window.requestAnimationFrame(step);
    };

    const applyMetrics = (data) => {
      nodes.forEach((el) => {
        const key = el.getAttribute("data-gs-metric");
        if (data[key] != null) {
          animateValue(el, data[key]);
        }
      });
    };

    const cacheKey = "hz_gs_metrics_v1";
    try {
      const cached = sessionStorage.getItem(cacheKey);
      if (cached) {
        applyMetrics(JSON.parse(cached));
        return;
      }
    } catch (_) {
      // Ignore storage restrictions
    }

    const fetchJson = (url) => {
      const ctrl = new AbortController();
      const timer = window.setTimeout(() => ctrl.abort(), 5000);
      return fetch(url, { signal: ctrl.signal })
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null)
        .finally(() => window.clearTimeout(timer));
    };

    const base = "https://cdn.jsdelivr.net/gh/haozhangcn/haozhangcn.github.io@gs";
    Promise.all([fetchJson(`${base}/citation.json`), fetchJson(`${base}/h.json`)]).then(([cit, h]) => {
      const data = {};
      if (cit && cit.message) data.citations = cit.message;
      if (h && h.message) data.hindex = h.message;
      if (Object.keys(data).length > 0) {
        applyMetrics(data);
        try {
          sessionStorage.setItem(cacheKey, JSON.stringify(data));
        } catch (_) {
          // Ignore storage restrictions
        }
      }
    });
  };

  // 3. Progressive scroll-triggered section reveal
  const initScrollReveal = () => {
    const sections = document.querySelectorAll(".reveal-section");
    if (!sections.length || prefersReducedMotion() || !window.IntersectionObserver) return;

    document.documentElement.classList.add("js-reveal");
    const viewportHeight = window.innerHeight || 800;

    const io = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -36px 0px", threshold: 0.05 }
    );

    sections.forEach((sec) => {
      const rect = sec.getBoundingClientRect();
      if (rect.top < viewportHeight * 0.92) {
        sec.classList.add("is-visible");
      } else {
        io.observe(sec);
      }
    });
  };

  // 4. Sidebar section spy navigation on homepage
  const initSectionSpy = () => {
    const links = Array.from(document.querySelectorAll(".sidebar-toc-link[data-spy-target]"));
    if (!links.length) return;

    const pairs = links
      .map((link) => {
        const id = link.getAttribute("data-spy-target");
        const target = document.getElementById(id);
        return target ? { link, target } : null;
      })
      .filter(Boolean);

    if (!pairs.length) return;

    const setActive = (activeLink) => {
      links.forEach((l) => l.classList.toggle("is-active", l === activeLink));
    };

    let ticking = false;
    const updateActive = () => {
      ticking = false;
      const offset = 130;
      let current = pairs[0];
      for (let i = 0; i < pairs.length; i++) {
        const top = pairs[i].target.getBoundingClientRect().top;
        if (top <= offset) {
          current = pairs[i];
        } else {
          break;
        }
      }
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 24) {
        current = pairs[pairs.length - 1];
      }
      setActive(current.link);
    };

    window.addEventListener(
      "scroll",
      () => {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(updateActive);
        }
      },
      { passive: true }
    );

    updateActive();
  };

  // 5. Lazy-loaded global visitor world map in footer (non-blocking, custom teal theme)
  const initVisitorMap = () => {
    const container = document.querySelector(".footer-visitor-map[data-visitor-map-id]");
    if (!container) return;
    const token = container.getAttribute("data-visitor-map-id");
    if (!token) return;

    let loaded = false;
    const mount = () => {
      if (loaded) return;
      loaded = true;
      const script = document.createElement("script");
      script.type = "text/javascript";
      script.id = "mapmyvisitors";
      script.src =
        "https://mapmyvisitors.com/map.js?cl=37b5cf&w=240&t=tt&co=13262f&ct=e8eaed&cmo=38bdf8&cmn=fbbf24&d=" +
        encodeURIComponent(token);
      script.onload = () => {
        container.classList.add("is-loaded");
      };
      script.onerror = () => {
        container.remove();
      };
      container.appendChild(script);
    };

    const footer = container.closest("footer") || container;
    if (window.IntersectionObserver) {
      const io = new IntersectionObserver(
        (entries, observer) => {
          if (entries[0] && entries[0].isIntersecting) {
            mount();
            observer.disconnect();
          }
        },
        { rootMargin: "320px 0px" }
      );
      io.observe(footer);
    } else {
      window.addEventListener("load", mount, { once: true });
    }
  };

  const boot = () => {
    initSpectrumCanvas();
    initScholarMetrics();
    initScrollReveal();
    initSectionSpy();
    initVisitorMap();
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
