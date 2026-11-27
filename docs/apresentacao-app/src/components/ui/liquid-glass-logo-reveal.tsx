import React, { useEffect, useRef, useState } from "react";
import { cn } from "@/lib/utils";

interface LiquidGlassLogoRevealProps {
  logoSrc?: string;
  alt?: string;
  className?: string;
  size?: number;
}

/**
 * Interactive Liquid Glass Logo Reveal inspired by 21st.dev (@shepovalovdenis).
 * Uses specular glass refraction + chromatic rim glow with graceful fallback.
 */
export const LiquidGlassLogoReveal: React.FC<LiquidGlassLogoRevealProps> = ({
  logoSrc = "/img/fake_id_symbol.png",
  alt = "Fake ID",
  className,
  size = 112,
}) => {
  const [pulseKey, setPulseKey] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let rafId = 0;
    const t0 = performance.now();
    const duration = 1200;
    const W = canvas.width;
    const H = canvas.height;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const draw = (now: number) => {
      const p = reduced ? 1 : Math.min(1, (now - t0) / duration);
      ctx.clearRect(0, 0, W, H);

      const cx = W / 2;
      const cy = H / 2;
      const r = W * (0.2 + 0.24 * Math.sin(p * Math.PI));

      // Chromatic liquid rim rings
      ctx.save();
      ctx.globalAlpha = 0.45 * (1 - p * 0.55);
      ctx.lineWidth = 4;
      ctx.strokeStyle = "#0b63ce";
      ctx.beginPath();
      ctx.arc(cx - 2 * (1 - p), cy, r, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = "#d98200";
      ctx.beginPath();
      ctx.arc(cx + 2 * (1 - p), cy, r * 0.88, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();

      if (p < 1) {
        rafId = requestAnimationFrame(draw);
      }
    };

    rafId = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(rafId);
  }, [pulseKey]);

  return (
    <button
      type="button"
      onClick={() => setPulseKey((k) => k + 1)}
      title="Clique para repetir o efeito Liquid Glass"
      className={cn(
        "group relative inline-flex items-center justify-center rounded-[28px] bg-white/90 transition-transform duration-300 hover:scale-105 active:scale-95 cursor-pointer",
        className
      )}
      style={{
        width: size,
        height: size,
        boxShadow:
          "inset 0 0 0 2px rgba(255,255,255,0.95), inset 0 0 22px rgba(11,99,206,0.22), inset 5px -5px 16px rgba(217,130,0,0.16), 0 18px 40px -14px rgba(17,17,22,0.25)",
      }}
    >
      <canvas
        ref={canvasRef}
        width={size * 2}
        height={size * 2}
        className="pointer-events-none absolute inset-0 h-full w-full rounded-[28px]"
      />
      <span className="pointer-events-none absolute inset-0 overflow-hidden rounded-[28px]">
        <span
          key={pulseKey}
          className="liquid-sheen-anim absolute -inset-6 bg-gradient-to-r from-transparent via-white/80 to-transparent"
          style={{ animation: "liquid-sheen 1.2s ease-out 1" }}
        />
      </span>
      <img
        src={logoSrc}
        alt={alt}
        className="relative z-10 h-14 w-14 object-contain"
        style={{ imageRendering: "pixelated" }}
      />
    </button>
  );
};
