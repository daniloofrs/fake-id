import React, { useEffect, useState } from "react";

interface LoadingScreenGlassProps {
  visible: boolean;
  onDone: () => void;
}

const easeInOutCubic = (t: number) =>
  t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

/**
 * Liquid Glass Preloader inspired by 21st.dev (@admin-pstzxid).
 */
export const LoadingScreenGlass: React.FC<LoadingScreenGlassProps> = ({
  visible,
  onDone,
}) => {
  const [pct, setPct] = useState(0);
  const [fading, setFading] = useState(false);

  useEffect(() => {
    if (!visible) return;
    setPct(0);
    setFading(false);

    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) {
      onDone();
      return;
    }

    let rafId = 0;
    let closed = false;
    const duration = 1500;
    const t0 = performance.now();

    const close = () => {
      if (closed) return;
      closed = true;
      cancelAnimationFrame(rafId);
      setFading(true);
      window.setTimeout(onDone, 360);
    };

    const onKey = (e: KeyboardEvent) => {
      if (["ArrowRight", " ", "Escape", "Enter"].includes(e.key)) {
        close();
      }
    };
    window.addEventListener("keydown", onKey, true);

    const step = (now: number) => {
      if (closed) return;
      const p = Math.min(1, (now - t0) / duration);
      setPct(Math.round(easeInOutCubic(p) * 100));
      if (p < 1) {
        rafId = requestAnimationFrame(step);
      } else {
        window.setTimeout(close, 160);
      }
    };

    rafId = requestAnimationFrame(step);
    return () => {
      closed = true;
      cancelAnimationFrame(rafId);
      window.removeEventListener("keydown", onKey, true);
    };
  }, [visible, onDone]);

  if (!visible) return null;

  return (
    <div
      onClick={() => {
        setFading(true);
        window.setTimeout(onDone, 250);
      }}
      className={`fixed inset-0 z-50 flex cursor-pointer flex-col items-center justify-center gap-6 bg-[radial-gradient(circle_at_50%_42%,#ffffff_0%,#eef0f6_65%,#e5e8f0_100%)] transition-all duration-300 ${
        fading ? "pointer-events-none scale-105 opacity-0" : "opacity-100"
      }`}
    >
      <div
        className="relative flex h-36 w-36 items-center justify-center overflow-hidden rounded-[36px] bg-gradient-to-br from-white to-[#ebf1fc]"
        style={{
          boxShadow:
            "inset 0 0 0 2px rgba(255,255,255,0.95), inset 0 0 24px rgba(11,99,206,0.22), inset 6px -6px 18px rgba(217,130,0,0.16), 0 28px 60px -18px rgba(17,17,22,0.26)",
        }}
      >
        <div
          className="liquid-sheen-anim pointer-events-none absolute -inset-10 bg-gradient-to-r from-transparent via-white/85 to-transparent"
          style={{ animation: "liquid-sheen 1.4s ease-in-out infinite" }}
        />
        <img
          src="/img/fake_id_symbol.png"
          alt="Fake ID"
          className="relative z-10 h-20 w-20 object-contain"
          style={{ imageRendering: "pixelated" }}
        />
      </div>

      <div className="h-3.5 w-72 overflow-hidden rounded-full bg-black/10 p-0.5 shadow-inner">
        <div
          className="h-full rounded-full bg-gradient-to-r from-[#0b63ce] via-[#2299ff] to-[#d98200] shadow-[0_0_12px_rgba(11,99,206,0.45)] transition-[width] duration-75"
          style={{ width: `${pct}%` }}
        />
      </div>

      <div className="flex items-center gap-3 text-sm font-bold text-[#2e2e3a]">
        <span>FAKE ID · 11 DIMENSÕES</span>
        <span className="font-pixel text-[#0b63ce]">{pct}%</span>
      </div>
    </div>
  );
};
