(function () {
  "use strict";

  const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let activeScene = 0;
  let scannerStart = null;
  let scannerStop = null;

  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  function playLiquidIntro(opts) {
    const force = Boolean(opts && opts.force);
    const overlay = document.getElementById("liquidIntro");
    if (!overlay) return;

    const hasSlideParam = new URLSearchParams(window.location.search).has("slide");
    if (!force && (hasSlideParam || reducedMotionQuery.matches)) {
      overlay.hidden = true;
      overlay.classList.remove("is-done");
      return;
    }

    const fill = overlay.querySelector(".liquid-capsule-fill");
    const pctEl = overlay.querySelector(".liquid-pct");
    let rafId = null;
    let closed = false;
    const duration = 1600;
    const t0 = performance.now();

    overlay.hidden = false;
    overlay.classList.remove("is-done");
    if (fill) fill.style.width = "0%";
    if (pctEl) pctEl.textContent = "0%";

    function closeIntro() {
      if (closed) return;
      closed = true;
      if (rafId !== null) cancelAnimationFrame(rafId);
      overlay.removeEventListener("click", closeIntro);
      window.removeEventListener("keydown", onKeySkip, true);
      overlay.classList.add("is-done");
      window.setTimeout(() => {
        if (closed) overlay.hidden = true;
      }, 450);
    }

    function onKeySkip(e) {
      if (e.key === "ArrowRight" || e.key === " " || e.key === "Escape" || e.key === "Enter") {
        closeIntro();
      }
    }

    overlay.addEventListener("click", closeIntro);
    window.addEventListener("keydown", onKeySkip, true);

    if (reducedMotionQuery.matches) {
      if (fill) fill.style.width = "100%";
      if (pctEl) pctEl.textContent = "100%";
      window.setTimeout(closeIntro, 250);
      return;
    }

    function step(now) {
      if (closed) return;
      const elapsed = now - t0;
      const p = Math.min(1, elapsed / duration);
      const eased = easeInOutCubic(p);
      const pct = Math.round(eased * 100);
      if (fill) fill.style.width = `${pct}%`;
      if (pctEl) pctEl.textContent = `${pct}%`;
      if (p < 1) {
        rafId = requestAnimationFrame(step);
      } else {
        window.setTimeout(closeIntro, 180);
      }
    }

    rafId = requestAnimationFrame(step);
  }

  function mountVoxelLattice(container, gridSize) {
    if (!container) return;
    const size = Math.max(2, Number(gridSize) || 4);
    container.innerHTML = "";
    container.style.gridTemplateColumns = `repeat(${size}, minmax(0, 1fr))`;
    const center = (size - 1) / 2;

    for (let i = 0; i < size * size; i++) {
      const row = Math.floor(i / size);
      const col = i % size;
      const distance = Math.hypot(row - center, col - center);
      const delay = (distance * 0.12).toFixed(2);
      const cell = document.createElement("div");
      cell.className = "voxel-cell";
      cell.style.animationDelay = `${delay}s`;
      container.appendChild(cell);
    }
  }

  function mountSphereScanner(canvas) {
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const W = canvas.width || 180;
    const H = canvas.height || 180;
    const cx = W / 2;
    const cy = H / 2;
    const radius = W * 0.39;
    const numDots = 220;

    const dots = Array.from({ length: numDots }, (_, i) => {
      const theta = Math.acos(1 - 2 * (i / numDots));
      const phi = Math.sqrt(numDots * Math.PI) * theta;
      return {
        x: radius * Math.sin(theta) * Math.cos(phi),
        y: radius * Math.sin(theta) * Math.sin(phi),
        z: radius * Math.cos(theta)
      };
    });

    let rafId = null;
    let lastTs = 0;
    let time = 0.6;

    function drawFrame() {
      ctx.clearRect(0, 0, W, H);
      const rotX = Math.sin(time * 0.3) * 0.5;
      const rotY = time * 0.5;
      const easedTime = easeInOutCubic((Math.sin(time * 2.5) + 1) / 2);
      const scanLine = (easedTime * 2 - 1) * radius;
      const scanWidth = 24;

      for (let i = 0; i < dots.length; i++) {
        let { x, y, z } = dots[i];
        const nX = x * Math.cos(rotY) - z * Math.sin(rotY);
        let nZ = x * Math.sin(rotY) + z * Math.cos(rotY);
        x = nX;
        z = nZ;
        const nY = y * Math.cos(rotX) - z * Math.sin(rotX);
        nZ = y * Math.sin(rotX) + z * Math.cos(rotX);
        y = nY;
        z = nZ;

        const scale = (z + radius * 1.5) / (radius * 2.5);
        const pX = cx + x;
        const pY = cy + y;
        const distToScan = Math.abs(y - scanLine);
        const scanInfluence = distToScan < scanWidth
          ? Math.cos((distToScan / scanWidth) * (Math.PI / 2))
          : 0;
        const dotSize = Math.max(0.6, scale * 2.0 + scanInfluence * 2.2);
        const opacity = Math.max(0.12, Math.min(1, scale * 0.65 + scanInfluence * 0.35));

        ctx.beginPath();
        ctx.arc(pX, pY, dotSize, 0, Math.PI * 2);
        ctx.fillStyle = scanInfluence > 0.35
          ? `rgba(217, 130, 0, ${opacity.toFixed(3)})`
          : `rgba(11, 99, 206, ${opacity.toFixed(3)})`;
        ctx.fill();
      }
    }

    function loop(ts) {
      if (activeScene !== 6 || reducedMotionQuery.matches) {
        rafId = null;
        return;
      }
      if (!lastTs) lastTs = ts;
      const dt = Math.min(50, ts - lastTs);
      lastTs = ts;
      time += dt * 0.0005 * 0.65;
      drawFrame();
      rafId = requestAnimationFrame(loop);
    }

    scannerStart = function () {
      if (reducedMotionQuery.matches) {
        drawFrame();
        return;
      }
      if (rafId === null) {
        lastTs = 0;
        rafId = requestAnimationFrame(loop);
      }
    };

    scannerStop = function () {
      if (rafId !== null) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    };

    drawFrame();
  }

  function setActiveScene(idx) {
    activeScene = idx;
    if (idx === 6) {
      if (scannerStart) scannerStart();
    } else if (scannerStop) {
      scannerStop();
    }
  }

  window.FakeIDFX = {
    playLiquidIntro,
    mountVoxelLattice,
    mountSphereScanner,
    setActiveScene
  };
})();
